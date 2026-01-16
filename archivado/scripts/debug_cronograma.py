"""Debug del cronograma de amortización"""

from datetime import date
import pandas as pd
from niif_valuation import CalendarManager, MarketProvider, InflationLinkedAmortizingBond
from niif_valuation.amortized_cost import AmortizationSchedule

# Setup
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

# CER exactos
cer_data = {
    '2020-07-01': 22.5440,
    '2020-08-01': 22.5440,
    '2020-08-21': 22.5440,
    '2020-09-04': 22.5440,
    '2020-10-01': 22.5440,
    '2021-04-20': 29.5090,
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
amortization_schedule = [
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.20, 0.20, 0.20, 0.20, 0.20
]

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

print("=" * 120)
print("CRONOGRAMA DE AMORTIZACIÓN NIIF 9")
print("=" * 120)

# Crear AmortizationSchedule
amort_obj = AmortizationSchedule(
    bond=tx26,
    market_provider=market,
    purchase_date=date(2024, 11, 1),
    purchase_price=tx26.valor_compra,
    transaction_costs=0.0
)

print(f"\nTIE (TIR de Compra): {amort_obj.get_eir():.4%}")

schedule_df = amort_obj.generate_schedule()

print(f"\nTotal de períodos: {len(schedule_df)}")
print("\nPRIMEROS 3 PERÍODOS:")
print(schedule_df.head(3).to_string())

print("\n\nÚLTIMOS 3 PERÍODOS:")
print(schedule_df.tail(3).to_string())

print("\n\nFecha de valuación: 02/01/2026")
print("Buscando período activo...")

# Buscar período para 02/01/2026
future_periods = schedule_df[schedule_df['end_date'] >= date(2026, 1, 2)]
print(f"\nPeríodos futuros desde 02/01/2026: {len(future_periods)}")

if not future_periods.empty:
    periodo_actual = future_periods.iloc[0]
    print(f"\nPRIMER PERÍODO FUTURO:")
    print(f"  Período: {periodo_actual['period']}")
    print(f"  Fecha inicio: {periodo_actual['start_date']}")
    print(f"  Fecha fin: {periodo_actual['end_date']}")
    print(f"  Balance apertura: ${periodo_actual['balance_opening_functional']:.2f}")
    print(f"  Balance cierre: ${periodo_actual['balance_closing_functional']:.2f}")
    print(f"  Interés: ${periodo_actual['interest_income']:.2f}")
    print(f"  Cash flow total: ${periodo_actual['cash_flow_total']:.2f}")

print("\n\nCOMPARACIÓN CON EXCEL:")
print(f"Excel Valor Contable (VN=100): $1,126.61")
print(f"Calculado: ${periodo_actual['balance_opening_functional']:.2f}" if not future_periods.empty else "N/A")
print(f"Diferencia: ${periodo_actual['balance_opening_functional'] - 1126.61:.2f}" if not future_periods.empty else "N/A")

# Mostrar también el TIR de compra
print(f"\n\nTIR de Compra desde @property: {tx26.tir_compra:.4%}" if tx26.tir_compra else "N/A")
print(f"TIR de Compra desde AmortizationSchedule (EIR): {amort_obj.get_eir():.4%}")
