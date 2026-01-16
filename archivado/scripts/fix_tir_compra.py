"""
Fix TIR de Compra - Considerando todos los flujos desde compra hasta vencimiento
"""

from datetime import date
import pandas as pd
from niif_valuation import CalendarManager, MarketProvider, InflationLinkedAmortizingBond
from niif_valuation import math_engine

# Setup
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

cer_data = {
    '2020-07-01': 22.5440,
    '2020-08-21': 22.5440,
    '2021-05-10': 29.5090,
    '2021-11-09': 36.0530,
    '2022-05-09': 45.1230,
    '2022-11-09': 64.8880,
    '2023-05-09': 91.3400,
    '2023-11-09': 148.5560,
    '2024-05-09': 346.5450,
    '2024-11-11': 486.0500,  # Primera amortización
    '2025-05-09': 566.6060,
    '2025-11-10': 643.6470,
    '2026-01-02': 668.2343,
    '2026-05-11': 668.2340,
    '2026-11-09': 668.2343,
}

dates = [pd.to_datetime(d) for d in cer_data.keys()]
values = list(cer_data.values())
df_cer = pd.DataFrame({'value': values}, index=pd.DatetimeIndex(dates))
market.load_index_data('CER', df_cer)

amortization_schedule = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.20, 0.20, 0.20, 0.20, 0.20]

tx26 = InflationLinkedAmortizingBond(
    nominal=100,
    issue_date='2020-09-04',
    maturity_date='2026-11-09',
    coupon_rate=0.02,
    payment_frequency='semiannual',
    amortization_method='custom',
    amortization_schedule=amortization_schedule,
    index_name='CER',
    calendar_manager=calendar,
    lag_days=10,
    lag_type='business',
    day_count_basis='30/360'
)

tx26.set_purchase_info(date(2024, 11, 1), 0.1970)
tx26.set_valuation_context(date(2026, 1, 2), market, 11.5350)

print("=" * 80)
print("ANÁLISIS TIR DE COMPRA")
print("=" * 80)

# Generar todos los flujos desde la compra
fecha_compra = date(2024, 11, 1)
flujos_desde_compra = tx26.generate_cash_flows(market, fecha_compra)

print(f"\nFlujos desde compra ({fecha_compra}):")
print(flujos_desde_compra[['date', 'total']])

# Separar flujos pasados y futuros
fecha_valuacion = date(2026, 1, 2)
flujos_pasados = flujos_desde_compra[flujos_desde_compra['date'] <= pd.Timestamp(fecha_valuacion)]
flujos_futuros = flujos_desde_compra[flujos_desde_compra['date'] > pd.Timestamp(fecha_valuacion)]

print(f"\nFlujos YA COBRADOS (antes de {fecha_valuacion}):")
print(flujos_pasados[['date', 'total']])
print(f"Total cobrado: ${flujos_pasados['total'].sum():.2f}")

print(f"\nFlujos FUTUROS (después de {fecha_valuacion}):")
print(flujos_futuros[['date', 'total']])
print(f"Total por cobrar: ${flujos_futuros['total'].sum():.2f}")

# Para TIR de compra, necesitamos TODOS los flujos
fechas_tir = [fecha_compra] + flujos_desde_compra['date'].tolist()
montos_tir = [-19.70] + flujos_desde_compra['total'].tolist()

print(f"\n" + "=" * 80)
print("CÁLCULO TIR DE COMPRA")
print("=" * 80)

print(f"\nFlujos para TIR:")
for f, m in zip(fechas_tir, montos_tir):
    print(f"  {f}: ${m:>10.2f}")

print(f"\nInversión inicial: ${-montos_tir[0]:.2f}")
print(f"Total flujos recibidos: ${sum(montos_tir[1:]):.2f}")
print(f"Ganancia total: ${sum(montos_tir):.2f}")
print(f"Retorno: {(sum(montos_tir[1:]) / -montos_tir[0] - 1) * 100:.2f}%")

print(f"\nIntentando calcular TIR con XIRR...")
try:
    tir = math_engine.xirr(montos_tir, fechas_tir, guess=0.07)
    print(f"✅ TIR de Compra: {tir:.4%}")
    print(f"   Excel esperado: 7.33%")
    print(f"   Diferencia: {(tir - 0.0733):.4%}")
except Exception as e:
    print(f"❌ ERROR: {e}")
    
    # Probar con diferentes guess
    for guess in [0.01, 0.05, 0.10, 0.15, 0.20, 0.50, 1.0]:
        try:
            print(f"\n  Probando con guess={guess:.0%}...")
            tir = math_engine.xirr(montos_tir, fechas_tir, guess=guess)
            print(f"  ✅ TIR encontrada: {tir:.4%}")
            break
        except:
            pass

# TIR de Mercado: desde valuación con precio de mercado
print(f"\n" + "=" * 80)
print("CÁLCULO TIR DE MERCADO")
print("=" * 80)

fechas_mkt = [fecha_valuacion] + flujos_futuros['date'].tolist()
montos_mkt = [-1153.50] + flujos_futuros['total'].tolist()

print(f"\nFlujos para TIR Mercado:")
for f, m in zip(fechas_mkt, montos_mkt):
    print(f"  {f}: ${m:>10.2f}")

print(f"\nIntentando calcular TIR Mercado...")
try:
    tir_mkt = math_engine.xirr(montos_mkt, fechas_mkt, guess=0.11)
    print(f"✅ TIR de Mercado: {tir_mkt:.4%}")
    print(f"   Excel esperado: 11.66%")
    print(f"   Diferencia: {(tir_mkt - 0.1166):.4%}")
except Exception as e:
    print(f"❌ ERROR: {e}")
