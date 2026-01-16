"""
Análisis para entender cómo Excel calcula TIR de Compra y TIR de Mercado
"""

from datetime import date
import pandas as pd
from niif_valuation import CalendarManager, MarketProvider, InflationLinkedAmortizingBond
from niif_valuation import math_engine

# Setup
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

cer_data = {
    '2020-07-01': 22.5440, '2020-08-21': 22.5440, '2021-05-10': 29.5090,
    '2021-11-09': 36.0530, '2022-05-09': 45.1230, '2022-11-09': 64.8880,
    '2023-05-09': 91.3400, '2023-11-09': 148.5560, '2024-05-09': 346.5450,
    '2024-11-11': 486.0500, '2025-05-09': 566.6060, '2025-11-10': 643.6470,
    '2026-01-02': 668.2343, '2026-05-11': 668.2340, '2026-11-09': 668.2343,
}

dates = [pd.to_datetime(d) for d in cer_data.keys()]
values = list(cer_data.values())
df_cer = pd.DataFrame({'value': values}, index=pd.DatetimeIndex(dates))
market.load_index_data('CER', df_cer)

amortization_schedule = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.20, 0.20, 0.20, 0.20, 0.20]

tx26 = InflationLinkedAmortizingBond(
    nominal=100, issue_date='2020-09-04', maturity_date='2026-11-09',
    coupon_rate=0.02, payment_frequency='semiannual',
    amortization_method='custom', amortization_schedule=amortization_schedule,
    index_name='CER', calendar_manager=calendar,
    lag_days=10, lag_type='business', day_count_basis='30/360'
)

print("=" * 100)
print("ANÁLISIS DE CÁLCULO DE TIR")
print("=" * 100)

# Datos del Excel
fecha_compra = date(2024, 11, 1)
precio_compra = 1970.01
fecha_valuacion = date(2026, 1, 2)
precio_mercado = 1153.50
valor_contable_excel = 1126.61
tir_compra_excel = 0.0733
tir_mercado_excel = 0.1166

# Generar todos los flujos desde compra
flujos_desde_compra = tx26.generate_cash_flows(market, fecha_compra)
print(f"\nTODOS LOS FLUJOS DESDE COMPRA ({fecha_compra}):")
print(flujos_desde_compra[['date', 'total']])

# Separar flujos cobrados y futuros
flujos_cobrados = flujos_desde_compra[flujos_desde_compra['date'].apply(lambda x: x <= fecha_valuacion)]
flujos_futuros = flujos_desde_compra[flujos_desde_compra['date'].apply(lambda x: x > fecha_valuacion)]

print(f"\nFLUJOS YA COBRADOS (≤ {fecha_valuacion}):")
print(flujos_cobrados[['date', 'total']])
total_cobrado = flujos_cobrados['total'].sum()
print(f"Total cobrado: ${total_cobrado:.2f}")

print(f"\nFLUJOS FUTUROS (> {fecha_valuacion}):")
print(flujos_futuros[['date', 'total']])
total_futuro = flujos_futuros['total'].sum()
print(f"Total futuro: ${total_futuro:.2f}")

# HIPÓTESIS 1: TIR de Compra con TODOS los flujos (compra hasta vencimiento)
print(f"\n{'=' * 100}")
print("HIPÓTESIS 1: TIR de Compra = XIRR(compra hasta vencimiento)")
print("=" * 100)
fechas_h1 = [fecha_compra] + flujos_desde_compra['date'].tolist()
montos_h1 = [-precio_compra] + flujos_desde_compra['total'].tolist()
print(f"Inversión: ${precio_compra:.2f}")
print(f"Total flujos: ${sum(montos_h1[1:]):.2f}")
try:
    tir_h1 = math_engine.xirr(montos_h1, fechas_h1, guess=0.07)
    print(f"TIR calculada: {tir_h1:.4%}")
    print(f"Excel esperado: {tir_compra_excel:.4%}")
    print(f"✓ MATCH" if abs(tir_h1 - tir_compra_excel) < 0.001 else f"✗ Diferencia: {(tir_h1 - tir_compra_excel):.4%}")
except Exception as e:
    print(f"ERROR: {e}")

# HIPÓTESIS 2: TIR de Compra = XIRR(compra, flujos cobrados, valor contable actual)
print(f"\n{'=' * 100}")
print("HIPÓTESIS 2: TIR de Compra = XIRR(compra, cobrados, valor_contable)")
print("=" * 100)
fechas_h2 = [fecha_compra] + flujos_cobrados['date'].tolist() + [fecha_valuacion]
montos_h2 = [-precio_compra] + flujos_cobrados['total'].tolist() + [valor_contable_excel]
print(f"Flujos: Inversión ${precio_compra:.2f}, Cobrados ${total_cobrado:.2f}, VC ${valor_contable_excel:.2f}")
try:
    tir_h2 = math_engine.xirr(montos_h2, fechas_h2, guess=0.07)
    print(f"TIR calculada: {tir_h2:.4%}")
    print(f"Excel esperado: {tir_compra_excel:.4%}")
    print(f"✓ MATCH" if abs(tir_h2 - tir_compra_excel) < 0.001 else f"✗ Diferencia: {(tir_h2 - tir_compra_excel):.4%}")
except Exception as e:
    print(f"ERROR: {e}")

# HIPÓTESIS 3: TIR de Mercado = XIRR(precio mercado, flujos futuros)
print(f"\n{'=' * 100}")
print("HIPÓTESIS 3: TIR de Mercado = XIRR(precio_mercado, flujos futuros)")
print("=" * 100)
fechas_h3 = [fecha_valuacion] + flujos_futuros['date'].tolist()
montos_h3 = [-precio_mercado] + flujos_futuros['total'].tolist()
print(f"Inversión (precio mercado): ${precio_mercado:.2f}")
print(f"Total flujos futuros: ${total_futuro:.2f}")
try:
    tir_h3 = math_engine.xirr(montos_h3, fechas_h3, guess=0.11)
    print(f"TIR calculada: {tir_h3:.4%}")
    print(f"Excel esperado: {tir_mercado_excel:.4%}")
    print(f"✓ MATCH" if abs(tir_h3 - tir_mercado_excel) < 0.001 else f"✗ Diferencia: {(tir_h3 - tir_mercado_excel):.4%}")
except Exception as e:
    print(f"ERROR: {e}")

# HIPÓTESIS 4: TIR de Mercado usando intereses devengados
print(f"\n{'=' * 100}")
print("HIPÓTESIS 4: TIR de Mercado considerando precio clean")
print("=" * 100)
# Precio clean = Precio dirty - Intereses devengados
precio_clean_excel = 1117.50  # Del Excel
intereses_dev_excel = 3.43
print(f"Precio dirty: ${precio_mercado:.2f}")
print(f"Precio clean: ${precio_clean_excel:.2f}")
print(f"Intereses: ${intereses_dev_excel:.2f}")
print(f"Suma: ${precio_clean_excel + intereses_dev_excel:.2f}")

# Intentar con precio clean
fechas_h4 = [fecha_valuacion] + flujos_futuros['date'].tolist()
montos_h4 = [-precio_clean_excel] + flujos_futuros['total'].tolist()
try:
    tir_h4 = math_engine.xirr(montos_h4, fechas_h4, guess=0.11)
    print(f"\nTIR con precio clean: {tir_h4:.4%}")
    print(f"Excel esperado: {tir_mercado_excel:.4%}")
    print(f"✓ MATCH" if abs(tir_h4 - tir_mercado_excel) < 0.001 else f"✗ Diferencia: {(tir_h4 - tir_mercado_excel):.4%}")
except Exception as e:
    print(f"ERROR: {e}")

print(f"\n{'=' * 100}")
