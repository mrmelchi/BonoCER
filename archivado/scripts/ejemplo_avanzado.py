"""
Ejemplo Completo con Nuevas Funcionalidades
Demuestra: APIs, bonos amortizables y reportes.
"""

from datetime import date
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    APIMarketProvider,
    AmortizingBond,
    InflationLinkedAmortizingBond,
    FixedRateBond,
    DualBond,
    PortfolioReporter
)


def ejemplo_api_connectors():
    """Ejemplo de conexión a APIs para datos de mercado."""
    print("=" * 80)
    print("EJEMPLO 1: Conexión a APIs de Mercado")
    print("=" * 80)
    print()
    
    # Crear proveedor de API
    api_provider = APIMarketProvider(use_real_api=True)
    
    # Cargar CER desde BCRA (o sintético si falla)
    print("Cargando datos de CER desde BCRA...")
    cer_data = api_provider.load_cer_from_bcra(
        start_date=date(2010, 1, 1),
        end_date=date(2025, 12, 31)
    )
    print(f"  Primeros 5 registros:")
    print(cer_data.head().to_string(index=False))
    print()
    
    # Cargar USD desde BCRA
    print("Cargando datos de USD Oficial desde BCRA...")
    usd_data = api_provider.load_usd_from_bcra(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31)
    )
    print(f"  Últimos valores: CER={api_provider.get_latest_value('CER'):.2f}, "
          f"USD={api_provider.get_latest_value('USD_OFICIAL'):.2f}")
    print()
    
    # Exportar a MarketProvider estándar
    calendar = CalendarManager(holidays=['2024-01-01'])
    market_provider = MarketProvider(calendar_manager=calendar)
    
    api_provider.export_to_market_provider(market_provider)
    print("[OK] Datos exportados a MarketProvider")
    print()
    
    return market_provider


def ejemplo_bono_amortizable():
    """Ejemplo de bono con amortización de capital."""
    print("=" * 80)
    print("EJEMPLO 2: Bono con Amortización de Capital")
    print("=" * 80)
    print()
    
    # Crear calendario y market provider
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear bono con amortización constante (sistema alemán)
    print("Creando bono con amortización CONSTANTE...")
    bono_aleman = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2025-01-01',
        coupon_rate=0.10,  # 10% anual
        payment_frequency='quarterly',
        amortization_method='constant',  # Amortización constante
        calendar_manager=calendar
    )
    
    print(f"  Nominal: ${bono_aleman.nominal:,.0f}")
    print(f"  Tasa de Cupón: {bono_aleman.coupon_rate:.1%}")
    print(f"  Pagos: {len(bono_aleman.get_payment_dates())}")
    print()
    
    # Ver cronograma de amortización
    print("Cronograma de Amortización:")
    amort_schedule = bono_aleman.get_amortization_schedule()
    print(amort_schedule.to_string(index=False))
    print()
    
    # Generar flujos de caja
    print("Flujos de Caja Proyectados:")
    cash_flows = bono_aleman.generate_cash_flows(market, valuation_date='2024-01-15')
    print(cash_flows.to_string(index=False))
    print()
    
    # Crear bono con sistema francés (cuota constante)
    print("Creando bono con sistema FRANCÉS (cuota constante)...")
    bono_frances = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2025-01-01',
        coupon_rate=0.10,
        payment_frequency='quarterly',
        amortization_method='french',  # Cuota constante
        calendar_manager=calendar
    )
    
    print("Flujos de Caja (Sistema Francés):")
    cash_flows_french = bono_frances.generate_cash_flows(market, valuation_date='2024-01-15')
    print(cash_flows_french[['date', 'coupon', 'principal', 'total']].to_string(index=False))
    print()
    
    return bono_aleman, bono_frances


def ejemplo_bono_amortizable_cer():
    """Ejemplo de bono amortizable ajustado por CER."""
    print("=" * 80)
    print("EJEMPLO 3: Bono Amortizable Ajustado por CER")
    print("=" * 80)
    print()
    
    # Setup
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear serie de CER (empezar antes para acomodar lag)
    market.create_synthetic_series(
        'CER',
        '2023-11-01',
        '2025-12-31',
        1000.0,
        0.25  # 25% anual
    )
    
    # Bono amortizable + CER
    print("Creando bono amortizable vinculado a CER...")
    bono_cer_amort = InflationLinkedAmortizingBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2024-07-01',
        coupon_rate=0.03,  # 3% + CER
        payment_frequency='quarterly',
        amortization_method='constant',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business'
    )
    
    print(f"  Nominal: ${bono_cer_amort.nominal:,.0f}")
    print(f"  Tasa Real: {bono_cer_amort.coupon_rate:.1%} + CER")
    print(f"  Método: Amortización constante")
    print()
    
    # Flujos ajustados
    print("Flujos de Caja Ajustados por CER:")
    cash_flows = bono_cer_amort.generate_cash_flows(market, valuation_date='2024-01-15')
    print(cash_flows[['date', 'coupon', 'principal', 'total', 'index_ratio']].to_string(index=False))
    print()
    
    return bono_cer_amort


def ejemplo_reporte_cartera():
    """Ejemplo de generación de reportes de cartera."""
    print("=" * 80)
    print("EJEMPLO 4: Reporte de Cartera")
    print("=" * 80)
    print()
    
    # Setup
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    market.create_synthetic_series('CER', '2023-11-01', '2026-12-31', 1000.0, 0.25)
    market.create_synthetic_series('USD_OFICIAL', '2023-11-01', '2026-12-31', 350.0, 0.50)
    
    # Crear cartera con diferentes bonos
    print("Creando cartera de bonos...")
    
    # Bono 1: Tasa fija
    bono_fijo = FixedRateBond(
        nominal=100_000.0,
        issue_date='2024-06-01',
        maturity_date='2025-06-01',
        coupon_rate=0.15,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    # Bono 2: Amortizable
    bono_amort = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-06-01',
        maturity_date='2025-12-01',
        coupon_rate=0.12,
        payment_frequency='quarterly',
        amortization_method='constant',
        calendar_manager=calendar
    )
    
    # Bono 3: Dual
    bono_dual = DualBond(
        nominal=100_000.0,
        issue_date='2024-06-01',
        maturity_date='2025-12-01',
        coupon_rate=0.05,
        payment_frequency='quarterly',
        cer_index_name='CER',
        usd_index_name='USD_OFICIAL',
        calendar_manager=calendar,
        cer_lag_days=10,
        cer_lag_type='business',
        usd_lag_days=10,
        usd_lag_type='business'
    )
    
    # Crear reporte
    reporter = PortfolioReporter()
    reporter.valuation_date = date(2024, 7, 1)
    
    print("Agregando posiciones a la cartera...")
    
    # Agregar posiciones
    reporter.add_position(
        bond_name='BONO FIJO 15%',
        bond=bono_fijo,
        quantity=100_000,  # VN total
        purchase_price=0.98,
        purchase_date=date(2024, 6, 15),
        market_provider=market,
        current_market_price=1.02
    )
    
    reporter.add_position(
        bond_name='BONO AMORT 12%',
        bond=bono_amort,
        quantity=100_000,
        purchase_price=1.00,
        purchase_date=date(2024, 6, 15),
        market_provider=market,
        current_market_price=1.01
    )
    
    reporter.add_position(
        bond_name='BONO DUAL CER/USD',
        bond=bono_dual,
        quantity=100_000,
        purchase_price=0.95,
        purchase_date=date(2024, 6, 15),
        market_provider=market,
        current_market_price=1.15
    )
    
    print("[OK] 3 posiciones agregadas")
    print()
    
    # Mostrar resumen
    print("RESUMEN DE CARTERA:")
    print("-" * 80)
    summary = reporter.generate_summary_df()
    print(summary.to_string(index=False))
    print()
    
    # Cronograma de flujos
    print("CRONOGRAMA DE FLUJOS DE CAJA:")
    print("-" * 80)
    schedule = reporter.generate_cash_flow_schedule()
    print(schedule.head(10).to_string(index=False))
    print()
    
    # Exportar a Excel
    print("Exportando reportes...")
    reporter.export_to_excel('reporte_cartera.xlsx')
    
    # Intentar exportar a PDF
    try:
        reporter.export_to_pdf('reporte_cartera.pdf')
    except:
        print("AVISO: No se pudo generar PDF (requiere reportlab)")
    
    print()


def ejemplo_comparacion_amortizacion():
    """Comparación entre diferentes métodos de amortización."""
    print("=" * 80)
    print("EJEMPLO 5: Comparación de Métodos de Amortización")
    print("=" * 80)
    print()
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Parámetros comunes
    params = {
        'nominal': 100_000.0,
        'issue_date': '2024-01-01',
        'maturity_date': '2025-01-01',
        'coupon_rate': 0.10,
        'payment_frequency': 'quarterly',
        'calendar_manager': calendar
    }
    
    # Crear bonos con diferentes métodos
    bono_constante = AmortizingBond(**params, amortization_method='constant')
    bono_frances = AmortizingBond(**params, amortization_method='french')
    bono_custom = AmortizingBond(
        **params,
        amortization_method='custom',
        amortization_schedule=[0.10, 0.20, 0.30, 0.40]  # Creciente
    )
    
    # Comparar cronogramas
    print("Comparación de Cronogramas de Amortización:")
    print("-" * 80)
    
    for nombre, bono in [
        ('CONSTANTE (Alemán)', bono_constante),
        ('FRANCÉS (Cuota Fija)', bono_frances),
        ('PERSONALIZADO', bono_custom)
    ]:
        print(f"\n{nombre}:")
        schedule = bono.get_amortization_schedule()
        print(schedule[['payment_number', 'date', 'amortization_pct', 'amortization_amount']].to_string(index=False))
    
    print()
    
    # Comparar flujos de caja totales
    print("\nComparación de Flujos de Caja:")
    print("-" * 80)
    
    for nombre, bono in [
        ('CONSTANTE', bono_constante),
        ('FRANCÉS', bono_frances),
        ('CUSTOM', bono_custom)
    ]:
        cf = bono.generate_cash_flows(market, '2024-01-15')
        print(f"\n{nombre}:")
        print(cf[['date', 'coupon', 'principal', 'total', 'outstanding_balance_end']].to_string(index=False))
    
    print()


def main():
    """Ejecutar todos los ejemplos."""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 15 + "EJEMPLOS AVANZADOS - NIIF Valuation v0.2.0" + " " * 21 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    try:
        # Ejemplo 1: APIs
        market_provider = ejemplo_api_connectors()
        input("\nPresiona ENTER para continuar...")
        
        # Ejemplo 2: Bonos amortizables
        bono_aleman, bono_frances = ejemplo_bono_amortizable()
        input("\nPresiona ENTER para continuar...")
        
        # Ejemplo 3: Bono amortizable + CER
        bono_cer = ejemplo_bono_amortizable_cer()
        input("\nPresiona ENTER para continuar...")
        
        # Ejemplo 4: Reportes
        ejemplo_reporte_cartera()
        input("\nPresiona ENTER para continuar...")
        
        # Ejemplo 5: Comparación
        ejemplo_comparacion_amortizacion()
        
        print()
        print("=" * 80)
        print("EJEMPLOS COMPLETADOS")
        print("=" * 80)
        print()
        print("Archivos generados:")
        print("  - reporte_cartera.xlsx")
        print("  - reporte_cartera.pdf (si reportlab está instalado)")
        print()
        
    except KeyboardInterrupt:
        print("\n\nEjemplos interrumpidos por el usuario.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
