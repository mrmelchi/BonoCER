"""
Ejemplo de Uso del Generador de Reportes
Demuestra cómo crear reportes de cartera en Excel y PDF.
"""

from datetime import date
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    PortfolioReporter,
    FixedRateBond,
    InflationLinkedBond,
    DualBond,
    AmortizingBond
)


def crear_cartera_ejemplo():
    """
    Crea una cartera de ejemplo con diferentes tipos de bonos.
    """
    print("=" * 80)
    print("GENERADOR DE REPORTES - Ejemplo Práctico")
    print("=" * 80)
    print()
    
    # 1. Configurar calendario y datos de mercado
    print("Paso 1: Configurando datos de mercado...")
    calendar = CalendarManager(holidays=['2025-01-01', '2025-05-01', '2025-12-25'])
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear series sintéticas de índices
    market.create_synthetic_series(
        'CER',
        '2024-01-01',
        '2026-12-31',
        1000.0,  # Valor inicial
        0.30     # 30% de inflación anual
    )
    
    market.create_synthetic_series(
        'USD_OFICIAL',
        '2024-01-01',
        '2026-12-31',
        350.0,   # Valor inicial
        0.50     # 50% de devaluación anual
    )
    
    print("[OK] Series de CER y USD creadas")
    print()
    
    # 2. Crear diferentes tipos de bonos
    print("Paso 2: Creando instrumentos financieros...")
    
    # Bono 1: Tasa Fija
    bono_fijo = FixedRateBond(
        nominal=100_000.0,
        issue_date='2024-06-01',
        maturity_date='2026-06-01',
        coupon_rate=0.20,  # 20% anual
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    print("  [OK] Bono Tasa Fija 20% creado")
    
    # Bono 2: CER + tasa
    bono_cer = InflationLinkedBond(
        nominal=150_000.0,
        issue_date='2024-06-01',
        maturity_date='2026-06-01',
        coupon_rate=0.05,  # 5% + CER
        payment_frequency='quarterly',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business'
    )
    print("  [OK] Bono CER + 5% creado")
    
    # Bono 3: Dual (CER o USD)
    bono_dual = DualBond(
        nominal=200_000.0,
        issue_date='2024-06-01',
        maturity_date='2026-06-01',
        coupon_rate=0.03,  # 3% + max(CER, USD)
        payment_frequency='quarterly',
        cer_index_name='CER',
        usd_index_name='USD_OFICIAL',
        calendar_manager=calendar,
        cer_lag_days=10,
        cer_lag_type='business',
        usd_lag_days=10,
        usd_lag_type='business'
    )
    print("  [OK] Bono Dual (CER/USD) + 3% creado")
    
    # Bono 4: Amortizable
    bono_amort = AmortizingBond(
        nominal=100_000.0,
        issue_date='2024-06-01',
        maturity_date='2026-06-01',
        coupon_rate=0.15,  # 15% anual
        payment_frequency='quarterly',
        amortization_method='constant',  # Sistema alemán
        calendar_manager=calendar
    )
    print("  [OK] Bono Amortizable 15% creado")
    print()
    
    # 3. Crear el reporte de cartera
    print("Paso 3: Construyendo cartera...")
    reporter = PortfolioReporter()
    reporter.valuation_date = date(2025, 1, 15)  # Fecha de valuación
    
    # Agregar posición 1: Bono Fijo
    reporter.add_position(
        bond_name='BONO NACION 20% 2026',
        bond=bono_fijo,
        quantity=500_000,        # VN total invertido
        purchase_price=0.95,     # Comprado al 95%
        purchase_date=date(2024, 7, 1),
        market_provider=market,
        current_market_price=1.08  # Ahora cotiza al 108%
    )
    print("  [OK] Posición 1 agregada: BONO NACION 20%")
    
    # Agregar posición 2: Bono CER
    reporter.add_position(
        bond_name='BONO CER + 5% 2026',
        bond=bono_cer,
        quantity=300_000,
        purchase_price=0.98,
        purchase_date=date(2024, 7, 1),
        market_provider=market,
        current_market_price=1.12
    )
    print("  [OK] Posición 2 agregada: BONO CER + 5%")
    
    # Agregar posición 3: Bono Dual
    reporter.add_position(
        bond_name='BONO DUAL CER/USD 2026',
        bond=bono_dual,
        quantity=400_000,
        purchase_price=0.92,
        purchase_date=date(2024, 7, 1),
        market_provider=market,
        current_market_price=1.25
    )
    print("  [OK] Posición 3 agregada: BONO DUAL")
    
    # Agregar posición 4: Bono Amortizable
    reporter.add_position(
        bond_name='BONO AMORT 15% 2026',
        bond=bono_amort,
        quantity=250_000,
        purchase_price=1.00,
        purchase_date=date(2024, 7, 1),
        market_provider=market,
        current_market_price=1.03
    )
    print("  [OK] Posición 4 agregada: BONO AMORTIZABLE")
    print()
    
    return reporter


def mostrar_resumen(reporter):
    """
    Muestra el resumen de la cartera en pantalla.
    """
    print("=" * 80)
    print("RESUMEN DE CARTERA")
    print("=" * 80)
    print()
    
    # Obtener DataFrame de resumen
    summary = reporter.generate_summary_df()
    
    # Mostrar tabla completa
    print(summary.to_string(index=False))
    print()
    
    # Calcular totales
    total_inversion = summary['Inversión Total'].sum()
    total_mercado = summary['Valor Mercado'].sum()
    total_ganancia = summary['Ganancia/Pérdida'].sum()
    retorno_total = (total_ganancia / total_inversion) * 100 if total_inversion > 0 else 0
    
    print("-" * 80)
    print(f"TOTALES DE CARTERA:")
    print(f"  Inversión Total:      ${total_inversion:,.2f}")
    print(f"  Valor de Mercado:     ${total_mercado:,.2f}")
    print(f"  Ganancia/Pérdida:     ${total_ganancia:,.2f}")
    print(f"  Retorno de Cartera:   {retorno_total:.2f}%")
    print("-" * 80)
    print()


def mostrar_flujos(reporter):
    """
    Muestra el cronograma de flujos de caja.
    """
    print("=" * 80)
    print("CRONOGRAMA DE FLUJOS DE CAJA FUTUROS")
    print("=" * 80)
    print()
    
    schedule = reporter.generate_cash_flow_schedule()
    
    if not schedule.empty:
        # Mostrar primeros 15 flujos
        print("Próximos flujos de caja (primeros 15):")
        print()
        print(schedule.head(15).to_string(index=False))
        print()
        
        if len(schedule) > 15:
            print(f"... y {len(schedule) - 15} flujos más")
            print()
        
        # Total de flujos futuros
        total_flujos = schedule['Total'].sum()
        print(f"Total de flujos futuros: ${total_flujos:,.2f}")
    else:
        print("No hay flujos de caja futuros desde la fecha de valuación.")
    
    print()


def generar_reportes(reporter):
    """
    Genera los reportes en Excel y PDF.
    """
    print("=" * 80)
    print("GENERACIÓN DE REPORTES")
    print("=" * 80)
    print()
    
    # Generar Excel
    print("Generando reporte en Excel...")
    try:
        reporter.export_to_excel('cartera_ejemplo.xlsx')
        print("[OK] Archivo creado: cartera_ejemplo.xlsx")
        print()
        print("Estructura del archivo Excel:")
        print("  - Hoja 1: Resumen Cartera")
        print("  - Hoja 2: Flujos de Caja")
        print("  - Hoja 3-6: Detalle por Bono (4 hojas)")
        print()
    except Exception as e:
        print(f"[ERROR] No se pudo generar Excel: {e}")
        print()
    
    # Generar PDF
    print("Generando reporte en PDF...")
    try:
        reporter.export_to_pdf('cartera_ejemplo.pdf')
        print("[OK] Archivo creado: cartera_ejemplo.pdf")
        print()
        print("Contenido del PDF:")
        print("  - Portada con fecha y totales")
        print("  - Tabla de resumen de cartera")
        print("  - Cronograma de flujos consolidados")
        print("  - Detalle de flujos por cada bono")
        print()
    except ImportError:
        print("[AVISO] No se pudo generar PDF - reportlab no instalado")
        print("Para instalar: pip install reportlab")
        print()
        print("Se generó reporte de texto alternativo: cartera_ejemplo.txt")
        print()
    except Exception as e:
        print(f"[ERROR] Error al generar PDF: {e}")
        print()


def ejemplo_exportar_solo_resumen():
    """
    Ejemplo adicional: exportar solo el resumen a Excel.
    """
    print("=" * 80)
    print("EJEMPLO ADICIONAL: Exportar Solo Resumen")
    print("=" * 80)
    print()
    
    # Recrear cartera rápidamente
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.15,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    reporter = PortfolioReporter()
    reporter.add_position(
        bond_name='BONO EJEMPLO',
        bond=bono,
        quantity=100_000,
        purchase_price=0.98,
        purchase_date=date(2024, 6, 1),
        market_provider=market,
        current_market_price=1.05
    )
    
    # Exportar solo el resumen a Excel manualmente
    summary = reporter.generate_summary_df()
    
    try:
        summary.to_excel('resumen_simple.xlsx', index=False, sheet_name='Resumen')
        print("[OK] Resumen simple exportado a: resumen_simple.xlsx")
    except Exception as e:
        print(f"[ERROR] {e}")
    
    print()


def main():
    """
    Función principal - ejecuta el ejemplo completo.
    """
    print()
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "GENERADOR DE REPORTES - Ejemplo de Uso" + " " * 20 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    try:
        # 1. Crear cartera de ejemplo
        reporter = crear_cartera_ejemplo()
        
        input("Presiona ENTER para ver el resumen de cartera...")
        print()
        
        # 2. Mostrar resumen
        mostrar_resumen(reporter)
        
        input("Presiona ENTER para ver el cronograma de flujos...")
        print()
        
        # 3. Mostrar flujos
        mostrar_flujos(reporter)
        
        input("Presiona ENTER para generar los reportes en Excel y PDF...")
        print()
        
        # 4. Generar reportes
        generar_reportes(reporter)
        
        # 5. Ejemplo adicional
        ejemplo_exportar_solo_resumen()
        
        print("=" * 80)
        print("EJEMPLO COMPLETADO")
        print("=" * 80)
        print()
        print("Archivos generados:")
        print("  1. cartera_ejemplo.xlsx - Reporte completo en Excel")
        print("  2. cartera_ejemplo.pdf  - Reporte profesional en PDF")
        print("  3. resumen_simple.xlsx  - Resumen simple")
        print()
        print("Abre los archivos para ver los reportes generados.")
        print()
        
    except KeyboardInterrupt:
        print("\n\nEjemplo interrumpido por el usuario.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
