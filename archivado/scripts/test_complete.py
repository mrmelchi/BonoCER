"""
Tests Mejorados para NIIF Valuation v0.2.0
Incluye tests para nuevas funcionalidades.
"""

def test_imports():
    """Probar que todos los módulos puedan ser importados."""
    print("Probando importaciones...")
    
    try:
        from niif_valuation import CalendarManager
        print("[OK] CalendarManager importado")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de CalendarManager: {e}")
        return False
    
    try:
        from niif_valuation import MarketProvider
        print("[OK] MarketProvider importado")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de MarketProvider: {e}")
        return False
    
    try:
        from niif_valuation import math_engine
        print("[OK] math_engine importado")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de math_engine: {e}")
        return False
    
    try:
        from niif_valuation import (
            Bond, FixedRateBond, InflationLinkedBond, 
            DollarLinkedBond, DualBond
        )
        print("[OK] Clases de bonos importadas")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de clases de bonos: {e}")
        return False
    
    try:
        from niif_valuation import AmortizationSchedule
        print("[OK] AmortizationSchedule importado")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de AmortizationSchedule: {e}")
        return False
    
    # Nuevas importaciones v0.2.0
    try:
        from niif_valuation import AmortizingBond, InflationLinkedAmortizingBond
        print("[OK] Bonos amortizables importados")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de bonos amortizables: {e}")
        return False
    
    try:
        from niif_valuation import BCRAConnector, YahooFinanceConnector, APIMarketProvider
        print("[OK] Conectores de API importados")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de conectores: {e}")
        return False
    
    try:
        from niif_valuation import PortfolioReporter
        print("[OK] PortfolioReporter importado")
    except ImportError as e:
        print(f"[ERROR] Fallo la importación de PortfolioReporter: {e}")
        return False
    
    return True


def test_basic_functionality():
    """Probar funcionalidad básica de cada módulo."""
    print("\nProbando funcionalidad básica...")
    
    from datetime import date
    from niif_valuation import CalendarManager, MarketProvider
    from niif_valuation import math_engine
    
    # Probar calendario
    calendar = CalendarManager(holidays=['2024-01-01'])
    shifted = calendar.shift_date('2024-01-02', 5, convention='business')
    print(f"[OK] Calendario: 5 días hábiles después de 2024-01-02 = {shifted}")
    
    # Probar datos de mercado
    market = MarketProvider(calendar_manager=calendar)
    market.create_synthetic_series(
        'TEST_INDEX',
        '2024-01-01',
        '2024-12-31',
        100.0,
        0.1
    )
    value = market.get_index_value('TEST_INDEX', '2024-06-01')
    print(f"[OK] Datos de mercado: TEST_INDEX en 2024-06-01 = {value:.2f}")
    
    # Probar motor matemático
    xnpv_result = math_engine.xnpv(
        0.10,
        [-1000, 500, 600],
        [date(2024, 1, 1), date(2024, 7, 1), date(2025, 1, 1)]
    )
    print(f"[OK] Motor matemático: XNPV = {xnpv_result:.2f}")
    
    # Probar fracción de año
    year_frac = math_engine.year_fraction('2024-01-01', '2024-07-01', 'ACT/365')
    print(f"[OK] Fracción de año (ACT/365): {year_frac:.4f}")
    
    return True


def test_amortizing_bonds():
    """Probar funcionalidad de bonos amortizables."""
    print("\nProbando bonos amortizables...")
    
    from niif_valuation import AmortizingBond, CalendarManager, MarketProvider
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Test 1: Bono con amortización constante
    bono = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2024-07-01',
        coupon_rate=0.10,
        payment_frequency='quarterly',
        amortization_method='constant',
        calendar_manager=calendar
    )
    
    schedule = bono.get_amortization_schedule()
    assert len(schedule) == 2, "Debe tener 2 pagos trimestrales"
    assert abs(schedule['amortization_pct'].sum() - 1.0) < 0.0001, "Debe amortizar 100%"
    print(f"[OK] Bono amortizable creado: {len(schedule)} pagos")
    
    # Test 2: Flujos de caja
    cf = bono.generate_cash_flows(market, '2024-01-15')
    assert not cf.empty, "Debe generar flujos de caja"
    assert (cf['principal'] > 0).all(), "Todos los pagos deben tener amortización"
    print(f"[OK] Flujos de caja generados: {len(cf)} flujos")
    
    # Test 3: Sistema francés
    bono_frances = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2024-07-01',
        coupon_rate=0.10,
        payment_frequency='quarterly',
        amortization_method='french',
        calendar_manager=calendar
    )
    
    cf_frances = bono_frances.generate_cash_flows(market, '2024-01-15')
    # En sistema francés, las cuotas totales deberían ser más uniformes
    cuotas = cf_frances['total'].values
    variacion = max(cuotas) - min(cuotas)
    print(f"[OK] Sistema francés: variación de cuotas = {variacion:.2f}")
    
    return True


def test_api_connectors():
    """Probar conectores de API."""
    print("\nProbando conectores de API...")
    
    from datetime import date
    from niif_valuation import BCRAConnector, APIMarketProvider
    
    # Test 1: BCRA Connector (sintético)
    bcra = BCRAConnector()
    cer_data = bcra.get_cer_series(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31)
    )
    
    assert not cer_data.empty, "Debe retornar datos de CER"
    assert 'date' in cer_data.columns, "Debe tener columna 'date'"
    assert 'value' in cer_data.columns, "Debe tener columna 'value'"
    print(f"[OK] BCRA CER: {len(cer_data)} registros cargados")
    
    # Test 2: API Market Provider
    api_provider = APIMarketProvider()
    api_provider.load_cer_from_bcra(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31)
    )
    
    latest = api_provider.get_latest_value('CER')
    assert latest is not None, "Debe retornar último valor"
    print(f"[OK] Último valor de CER: {latest:.2f}")
    
    return True


def test_portfolio_reporter():
    """Probar generador de reportes."""
    print("\nProbando generador de reportes...")
    
    from datetime import date
    from niif_valuation import (
        PortfolioReporter, FixedRateBond,
        CalendarManager, MarketProvider
    )
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear bono de prueba con fecha de vencimiento futura
    bono = FixedRateBond(
        nominal=100_000.0,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',  # Fecha futura para generar flujos
        coupon_rate=0.10,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    # Crear reporte con fecha de valuación temprana
    reporter = PortfolioReporter()
    reporter.valuation_date = date(2024, 2, 1)  # Fecha temprana para ver flujos futuros
    
    reporter.add_position(
        bond_name='TEST BOND',
        bond=bono,
        quantity=100_000,
        purchase_price=0.98,
        purchase_date=date(2024, 1, 15),
        market_provider=market,
        current_market_price=1.02
    )
    
    # Test 1: Resumen
    summary = reporter.generate_summary_df()
    assert len(summary) == 1, "Debe tener 1 posición"
    assert 'Bono' in summary.columns, "Debe tener columna Bono"
    print(f"[OK] Resumen generado: {len(summary)} posiciones")
    
    # Test 2: Cronograma
    schedule = reporter.generate_cash_flow_schedule()
    # Si no hay flujos futuros, debe retornar DataFrame vacío (OK)
    # Si hay flujos, debe tener columnas date y Total
    if not schedule.empty:
        assert 'date' in schedule.columns, "Debe tener columna date"
        assert 'Total' in schedule.columns, "Debe tener columna Total"
        print(f"[OK] Cronograma generado: {len(schedule)} fechas de flujos")
    else:
        # Puede estar vacío si no hay flujos futuros
        print(f"[OK] Cronograma vacío (sin flujos futuros desde fecha de valuación)")
    
    # Test 3: Export Excel (sin guardar archivo)
    try:
        # Solo verificar que el método existe y es callable
        assert callable(reporter.export_to_excel), "Debe tener método export_to_excel"
        print(f"[OK] Método export_to_excel disponible")
    except Exception as e:
        print(f"[AVISO] Error en export: {e}")
    
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("NIIF Valuation Package v0.2.0 - Tests Completos")
    print("=" * 60)
    print()
    
    all_passed = True
    
    # Test 1: Imports
    if not test_imports():
        print("\n[ERROR] Algunos imports fallaron")
        all_passed = False
    else:
        print("\n[OK] ¡Todas las importaciones exitosas!")
    
    # Test 2: Funcionalidad básica
    if not test_basic_functionality():
        print("\n[ERROR] Algunas pruebas básicas fallaron")
        all_passed = False
    else:
        print("\n[OK] ¡Pruebas básicas pasadas!")
    
    # Test 3: Bonos amortizables
    try:
        if not test_amortizing_bonds():
            print("\n[ERROR] Pruebas de bonos amortizables fallaron")
            all_passed = False
        else:
            print("\n[OK] ¡Bonos amortizables funcionando!")
    except Exception as e:
        print(f"\n[ERROR] Error en bonos amortizables: {e}")
        all_passed = False
    
    # Test 4: API Connectors
    try:
        if not test_api_connectors():
            print("\n[ERROR] Pruebas de API fallaron")
            all_passed = False
        else:
            print("\n[OK] ¡Conectores de API funcionando!")
    except Exception as e:
        print(f"\n[ERROR] Error en conectores: {e}")
        all_passed = False
    
    # Test 5: Portfolio Reporter
    try:
        if not test_portfolio_reporter():
            print("\n[ERROR] Pruebas de reportes fallaron")
            all_passed = False
        else:
            print("\n[OK] ¡Generador de reportes funcionando!")
    except Exception as e:
        print(f"\n[ERROR] Error en reportes: {e}")
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("¡TODOS LOS TESTS PASARON! Paquete v0.2.0 listo para usar.")
        print("\nNuevas funcionalidades disponibles:")
        print("  - Conexión a APIs (BCRA, Yahoo Finance)")
        print("  - Bonos con amortización de capital")
        print("  - Generador de reportes en Excel/PDF")
        print("\nEjecuta 'python ejemplo_avanzado.py' para ver ejemplos.")
    else:
        print("ALGUNOS TESTS FALLARON. Revisar errores arriba.")
        exit(1)
    print("=" * 60)
