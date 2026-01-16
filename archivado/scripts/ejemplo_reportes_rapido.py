"""
Ejemplo Rápido de Reportes - Sin pausas interactivas
"""

from datetime import date
from niif_valuation import (
    CalendarManager, MarketProvider, PortfolioReporter,
    FixedRateBond, InflationLinkedBond, DualBond
)

# Configuración
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

market.create_synthetic_series('CER', '2024-01-01', '2026-12-31', 1000.0, 0.30)
market.create_synthetic_series('USD_OFICIAL', '2024-01-01', '2026-12-31', 350.0, 0.50)

print("\n" + "="*80)
print("EJEMPLO: Generador de Reportes de Cartera")
print("="*80 + "\n")

# Crear bonos
print("Creando bonos...")
bono1 = FixedRateBond(
    nominal=100_000, issue_date='2024-06-01', maturity_date='2026-06-01',
    coupon_rate=0.20, payment_frequency='semiannual', calendar_manager=calendar
)

bono2 = InflationLinkedBond(
    nominal=150_000, issue_date='2024-06-01', maturity_date='2026-06-01',
    coupon_rate=0.05, payment_frequency='quarterly', index_name='CER',
    calendar_manager=calendar, lag_days=10, lag_type='business'
)

bono3 = DualBond(
    nominal=200_000, issue_date='2024-06-01', maturity_date='2026-06-01',
    coupon_rate=0.03, payment_frequency='quarterly',
    cer_index_name='CER', usd_index_name='USD_OFICIAL',
    calendar_manager=calendar, cer_lag_days=10, cer_lag_type='business',
    usd_lag_days=10, usd_lag_type='business'
)
print("[OK] 3 bonos creados\n")

# Crear cartera
print("Construyendo cartera...")
reporter = PortfolioReporter()
reporter.valuation_date = date(2025, 1, 15)

reporter.add_position('BONO NACION 20%', bono1, 500_000, 0.95, 
                     date(2024,7,1), market, 1.08)
reporter.add_position('BONO CER + 5%', bono2, 300_000, 0.98,
                     date(2024,7,1), market, 1.12)
reporter.add_position('BONO DUAL CER/USD', bono3, 400_000, 0.92,
                     date(2024,7,1), market, 1.25)
print("[OK] 3 posiciones agregadas\n")

# Mostrar resumen
print("="*80)
print("RESUMEN DE CARTERA")
print("="*80 + "\n")
summary = reporter.generate_summary_df()
print(summary.to_string(index=False))
print()

totales = {
    'Inversión': summary['Inversión Total'].sum(),
    'Mercado': summary['Valor Mercado'].sum(),
    'P&L': summary['Ganancia/Pérdida'].sum()
}
totales['Retorno%'] = (totales['P&L'] / totales['Inversión']) * 100

print("-"*80)
print(f"TOTALES:  Inversión: ${totales['Inversión']:,.0f}  |  "
      f"Mercado: ${totales['Mercado']:,.0f}  |  "
      f"P&L: ${totales['P&L']:,.0f} ({totales['Retorno%']:.1f}%)")
print("-"*80 + "\n")

# Cronograma de flujos
print("="*80)
print("CRONOGRAMA DE FLUJOS (Próximos 10)")
print("="*80 + "\n")
schedule = reporter.generate_cash_flow_schedule()
print(schedule.head(10).to_string(index=False))
print(f"\n... Total: {len(schedule)} fechas de pago\n")

# Generar archivos
print("="*80)
print("GENERANDO ARCHIVOS")
print("="*80 + "\n")

try:
    reporter.export_to_excel('mi_cartera.xlsx')
    print("[OK] Excel generado: mi_cartera.xlsx")
    print("     Contiene 5 hojas: Resumen, Flujos, Detalle por bono")
except Exception as e:
    print(f"[ERROR] Excel: {e}")

try:
    reporter.export_to_pdf('mi_cartera.pdf')
    print("[OK] PDF generado: mi_cartera.pdf")
    print("     Incluye: resumen, flujos consolidados y detalle")
except ImportError:
    print("[INFO] PDF no disponible - instala: pip install reportlab")
    print("[OK] Reporte de texto: mi_cartera.txt")
except Exception as e:
    print(f"[ERROR] PDF: {e}")

print("\n" + "="*80)
print("ARCHIVOS GENERADOS - Revisa mi_cartera.xlsx y mi_cartera.pdf")
print("="*80 + "\n")
