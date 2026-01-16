"""
Script de Ejemplo Principal
Demuestra el flujo de trabajo completo de valuación NIIF.
"""

from datetime import date, timedelta
import pandas as pd
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    DualBond,
    AmortizationSchedule
)


def main():
    print("=" * 80)
    print("Paquete de Valuación NIIF 9 - Ejemplo Completo")
    print("=" * 80)
    print()
    
    # ========================================================================
    # Paso 1: Configurar Gestor de Calendario con feriados de ejemplo
    # ========================================================================
    print("Paso 1: Configurando Gestor de Calendario...")
    print("-" * 80)
    
    # Definir algunos feriados de ejemplo (ej: feriados nacionales en 2024-2025)
    holidays = [
        '2024-01-01',  # Año Nuevo
        '2024-05-01',  # Día del Trabajador
        '2024-05-25',  # Día Nacional
        '2024-07-09',  # Día de la Independencia
        '2024-12-25',  # Navidad
        '2025-01-01',  # Año Nuevo
        '2025-05-01',  # Día del Trabajador
        '2025-05-25',  # Día Nacional
        '2025-07-09',  # Día de la Independencia
        '2025-12-25',  # Navidad
    ]
    
    calendar_manager = CalendarManager(holidays=holidays)
    print(f"[OK] Cargados {len(calendar_manager.get_holidays())} feriados")
    print(f"  Feriados: {', '.join([str(h) for h in calendar_manager.get_holidays()[:5]])}...")
    print()
    
    # Probar cálculo de días hábiles
    test_date = date(2024, 5, 1)  # Día del Trabajador (feriado)
    shifted = calendar_manager.shift_date(test_date, 5, convention='business')
    print(f"  Prueba: 5 días hábiles después de {test_date} = {shifted}")
    print()
    
    # ========================================================================
    # Paso 2: Cargar datos de mercado de ejemplo (CER y USD)
    # ========================================================================
    print("Paso 2: Cargando Datos de Mercado...")
    print("-" * 80)
    
    market_provider = MarketProvider(calendar_manager=calendar_manager)
    
    # Crear serie sintética de CER (índice de inflación)
    # Comenzando en 1000 el 2024-01-01, creciendo aproximadamente 25% anual
    print("  Creando serie de CER (Índice de Inflación)...")
    market_provider.create_synthetic_series(
        index_name='CER',
        start_date='2024-01-01',
        end_date='2026-12-31',
        initial_value=1000.0,
        growth_rate=0.25,  # 25% inflación anual
        frequency='D'  # Diario
    )
    
    # Crear serie sintética de USD
    # Comenzando en 350 el 2024-01-01, creciendo aproximadamente 50% anual
    print("  Creando serie de USD_OFFICIAL (Tipo de Cambio)...")
    market_provider.create_synthetic_series(
        index_name='USD_OFFICIAL',
        start_date='2024-01-01',
        end_date='2026-12-31',
        initial_value=350.0,
        growth_rate=0.50,  # 50% devaluación anual
        frequency='D'  # Diario
    )
    
    # Establecer parámetros de proyección para fechas futuras
    market_provider.set_projection_params('CER', method='constant_growth', growth_rate=0.25)
    market_provider.set_projection_params('USD_OFFICIAL', method='constant_growth', growth_rate=0.50)
    
    # Mostrar datos de muestra
    cer_range = market_provider.get_index_date_range('CER')
    usd_range = market_provider.get_index_date_range('USD_OFFICIAL')
    
    print(f"[OK] Datos de CER cargados: {cer_range[0]} hasta {cer_range[1]}")
    print(f"[OK] Datos de USD cargados: {usd_range[0]} hasta {usd_range[1]}")
    
    # Mostrar algunos valores de muestra
    sample_date = date(2024, 6, 1)
    cer_value = market_provider.get_index_value('CER', sample_date)
    usd_value = market_provider.get_index_value('USD_OFFICIAL', sample_date)
    print(f"\n  Valores de muestra en {sample_date}:")
    print(f"    CER: {cer_value:.2f}")
    print(f"    USD: {usd_value:.2f}")
    print()
    
    # ========================================================================
    # Paso 3: Crear un Bono Dual con 10 días hábiles de lag
    # ========================================================================
    print("Paso 3: Creando Bono Dual...")
    print("-" * 80)
    
    dual_bond = DualBond(
        nominal=100_000.0,  # ARS 100.000 nominal
        issue_date='2024-06-01',
        maturity_date='2025-12-01',  # 18 meses de vencimiento
        coupon_rate=0.05,  # Cupón anual 5%
        payment_frequency='quarterly',  # Pagos trimestrales
        cer_index_name='CER',
        usd_index_name='USD_OFFICIAL',
        calendar_manager=calendar_manager,
        cer_lag_days=10,  # 10 días hábiles de lag para CER
        cer_lag_type='business',
        usd_lag_days=10,  # 10 días hábiles de lag para USD
        usd_lag_type='business'
    )
    
    print(f"[OK] Bono Dual creado:")
    print(f"    Nominal: ARS {dual_bond.nominal:,.0f}")
    print(f"    Fecha de Emisión: {dual_bond.issue_date}")
    print(f"    Fecha de Vencimiento: {dual_bond.maturity_date}")
    print(f"    Tasa de Cupón: {dual_bond.coupon_rate:.1%} anual")
    print(f"    Frecuencia de Pago: {dual_bond.payment_frequency}")
    print(f"    Lag CER: {dual_bond.cer_lag_days} días {dual_bond.cer_lag_type}")
    print(f"    Lag USD: {dual_bond.usd_lag_days} días {dual_bond.usd_lag_type}")
    print()
    
    # Mostrar fechas de pago
    payment_dates = dual_bond.get_payment_dates()
    print(f"  Cronograma de Pagos ({len(payment_dates)} pagos):")
    for i, pmt_date in enumerate(payment_dates, 1):
        print(f"    Pago {i}: {pmt_date}")
    print()
    
    # ========================================================================
    # Paso 4: Generar Flujos de Caja
    # ========================================================================
    print("Paso 4: Generando Flujos de Caja Proyectados...")
    print("-" * 80)
    
    valuation_date = date(2024, 6, 15)  # Valuación poco después de la emisión
    cash_flows = dual_bond.generate_cash_flows(
        market_provider=market_provider,
        valuation_date=valuation_date
    )
    
    print(f"[OK] Flujos de caja generados desde {valuation_date}")
    print(f"\n  Resumen de Flujos de Caja:")
    print(cash_flows.to_string(index=False))
    print()
    
    # ========================================================================
    # Paso 5: Calcular Cronograma de Amortización (NIIF 9)
    # ========================================================================
    print("Paso 5: Calculando Cronograma de Amortización (NIIF 9)...")
    print("-" * 80)
    
    # Asumir que compramos el bono al 98% del nominal (descuento)
    purchase_date = date(2024, 6, 15)
    purchase_price = dual_bond.nominal * 0.98  # 2% descuento
    transaction_costs = 500.0  # ARS 500 costos de transacción
    
    print(f"  Detalles de Compra:")
    print(f"    Fecha: {purchase_date}")
    print(f"    Precio: ARS {purchase_price:,.2f} (98% del nominal)")
    print(f"    Costos de Transacción: ARS {transaction_costs:,.2f}")
    print(f"    Inversión Total: ARS {purchase_price + transaction_costs:,.2f}")
    print()
    
    amortization = AmortizationSchedule(
        bond=dual_bond,
        market_provider=market_provider,
        purchase_date=purchase_date,
        purchase_price=purchase_price,
        transaction_costs=transaction_costs,
        functional_currency='ARS'
    )
    
    print(f"[OK] Tasa de Interés Efectiva (TIE): {amortization.get_eir():.4%}")
    print()
    
    # Generar el cronograma completo
    schedule = amortization.generate_schedule()
    
    # ========================================================================
    # Paso 6: Mostrar Resultados
    # ========================================================================
    print("Paso 6: Resultados del Cronograma de Amortización")
    print("=" * 80)
    print()
    
    # Mostrar las primeras 5 filas
    print("Primeras 5 filas del Cronograma de Amortización:")
    print("-" * 80)
    
    # Seleccionar columnas clave para mostrar
    display_columns = [
        'period',
        'end_date',
        'balance_opening_functional',
        'interest_income',
        'principal_adjustment',
        'cash_flow_total',
        'balance_closing_functional'
    ]
    
    display_df = schedule[display_columns].head(5)
    
    # Formatear para mejor visualización
    pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    
    print(display_df.to_string(index=False))
    print()
    
    # Estadísticas de resumen
    print("Estadísticas de Resumen:")
    print("-" * 80)
    summary = amortization.get_summary()
    
    print(f"  Inversión Inicial: ARS {summary['initial_carrying_amount']:,.2f}")
    print(f"  Tasa de Interés Efectiva: {summary['effective_interest_rate']:.4%}")
    print(f"  Flujos de Caja Totales: ARS {summary['total_cash_flows_received']:,.2f}")
    print(f"  Ingreso Total por Intereses: ARS {summary['total_interest_income']:,.2f}")
    print(f"  Ajuste Total de Principal: ARS {summary['total_principal_adjustment']:,.2f}")
    print(f"  Retorno Total: ARS {summary['total_return']:,.2f}")
    print(f"  Número de Períodos: {summary['number_of_periods']}")
    print()
    
    # Mostrar qué opción fue seleccionada en cada período
    print("Bono Dual - Selección de Opción por Período:")
    print("-" * 80)
    selection_df = cash_flows[['date', 'cer_flow', 'usd_flow', 'total', 'selected']].copy()
    print(selection_df.to_string(index=False))
    print()
    
    # Generar asientos contables para el primer período
    print("Asientos Contables de Muestra (Período 1):")
    print("-" * 80)
    entries = amortization.get_accounting_entries(period=1)
    print(entries.to_string(index=False))
    print()
    
    print("=" * 80)
    print("¡Ejemplo completado exitosamente!")
    print("=" * 80)


if __name__ == "__main__":
    main()
