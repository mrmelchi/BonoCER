"""
Ejemplo TX26 - Configuración final con valores correctos
VN=100, Precio compra=$1,970.01, Precio mercado=$1,153.50
"""

from datetime import date
import pandas as pd
from niif_valuation import CalendarManager, MarketProvider, InflationLinkedAmortizingBond

# Setup
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

# CER exactos del Excel
cer_data = {
    '2020-07-01': 22.5440,
    '2020-08-21': 22.5440,  # Base
    '2021-05-10': 29.5090,
    '2021-11-09': 36.0530,
    '2022-05-09': 45.1230,
    '2022-11-09': 64.8880,
    '2023-05-09': 91.3400,
    '2023-11-09': 148.5560,
    '2024-05-09': 346.5450,
    '2024-11-11': 486.0500,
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

# Cronograma TX26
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

# Configurar compra y valuación
tx26.set_purchase_info(date(2024, 11, 1), 19.7001)  # $1,970.01 para VN=100
tx26.set_valuation_context(date(2026, 1, 2), market, 11.5350)  # $1,153.50 para VN=100

print("=" * 100)
print("TX26 - RESUMEN COMPLETO")
print("=" * 100)

print(f"\nDATOS DEL BONO:")
print(f"  VN: {tx26.nominal}")
print(f"  Emisión: {tx26.issue_date}")
print(f"  Vencimiento: {tx26.maturity_date}")
print(f"  Cupón: {tx26.coupon_rate:.2%} anual")
print(f"  Frecuencia: {tx26.payment_frequency}")

print(f"\nDATOS DE COMPRA:")
print(f"  Fecha: {tx26.purchase_date}")
print(f"  Precio: ${tx26.valor_compra:.2f}")

print(f"\nDATOS DE VALUACIÓN:")
print(f"  Fecha: {tx26._valuation_date}")
print(f"  Precio de mercado: ${tx26.valor_mercado:.2f}")

print(f"\nMÉTRICAS CALCULADAS:")
print(f"  Valor de Compra:       ${tx26.valor_compra:>12.2f}")
print(f"  Valor de Mercado:      ${tx26.valor_mercado:>12.2f}")
print(f"  Valor Contable:        ${tx26.valor_contable:>12.2f}")
print(f"  Valor Técnico:         ${tx26.valor_tecnico:>12.2f}")
print(f"  TIR de Compra:         {tx26.tir_compra:>12.4%}")
print(f"  TIR de Mercado:        {tx26.tir_mercado:>12.4%}")
print(f"  Intereses Devengados:  ${tx26.intereses_devengados:>12.2f}")
print(f"  Días al vencimiento:   {tx26.duracion_dias:>12}")

print(f"\nVALORES ESPERADOS (EXCEL):")
print(f"  Valor de Compra:       $     1,970.01")
print(f"  Valor de Mercado:      $     1,153.50")
print(f"  Valor Contable:        $     1,126.61")
print(f"  Valor Técnico:         $     1,189.08")
print(f"  TIR de Compra:               7.33%")
print(f"  TIR de Mercado:             11.66%")
print(f"  Intereses Devengados:  $         3.43")
print(f"  Días al vencimiento:            311")

print(f"\nFLUJOS FUTUROS (desde valuación):")
flujos = tx26.generate_cash_flows(market, date(2026, 1, 2))
print(flujos[['date', 'coupon', 'amortization', 'total']])
print(f"\nTotal flujos futuros: ${flujos['total'].sum():.2f}")

print("\n" + "=" * 100)
