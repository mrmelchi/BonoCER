"""
Prueba de verificación rápida para paquete niif_valuation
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


if __name__ == "__main__":
    print("=" * 60)
    print("Paquete de Valuación NIIF - Prueba Rápida")
    print("=" * 60)
    print()
    
    if test_imports():
        print("\n[OK] ¡Todas las importaciones exitosas!")
    else:
        print("\n[ERROR] Algunas importaciones fallaron")
        exit(1)
    
    if test_basic_functionality():
        print("\n[OK] ¡Pruebas de funcionalidad básica pasadas!")
    else:
        print("\n[ERROR] Algunas pruebas de funcionalidad fallaron")
        exit(1)
    
    print("\n" + "=" * 60)
    print("¡Todas las pruebas pasadas! El paquete está listo para usar.")
    print("Ejecuta 'python main.py' para un ejemplo completo.")
    print("=" * 60)
