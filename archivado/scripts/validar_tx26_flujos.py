"""
Validación TX26 - Replicar flujos del Excel exactamente
"""

from datetime import date
import pandas as pd
from niif_valuation import CalendarManager, MarketProvider, InflationLinkedAmortizingBond


def crear_tx26_con_cer_exacto():
    """Crea TX26 con los CER exactos del Excel."""
    
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    
    # CER exactos del Excel + datos históricos para lag
    cer_data = {
        '2020-07-01': 22.5440,  # Histórico antes de emisión
        '2020-08-01': 22.5440,
        '2020-08-21': 22.5440,  # CER base
        '2020-09-04': 22.5440,  # Emisión
        '2020-10-01': 22.5440,
        '2021-04-20': 29.5090,  # Para lag T-10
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
        '2026-01-02': 668.2343,  # Valuación
        '2026-05-11': 668.2340,
        '2026-11-09': 668.2343,
    }
    
    # Cargar CER como serie
    dates = [pd.to_datetime(d) for d in cer_data.keys()]
    values = list(cer_data.values())
    df_cer = pd.DataFrame({'value': values}, index=pd.DatetimeIndex(dates))
    market.load_index_data('CER', df_cer)
    
    print(f"[OK] CER cargados: {len(cer_data)} fechas")
    print(f"[OK] CER Base: {cer_data['2020-08-21']}")
    print(f"[OK] CER Liquidación: {cer_data['2026-01-02']}")
    
    # Cronograma TX26: 8 pagos solo intereses + 5 pagos con amortización 20%
    amortization_schedule = [
        0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,  # Pagos 1-8
        0.20, 0.20, 0.20, 0.20, 0.20  # Pagos 9-13
    ]
    
    tx26 = InflationLinkedAmortizingBond(
        nominal=100,  # VN=100 para comparar con Excel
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
    
    # Precio de compra: $1,970.01 para VN=100 = multiplicador 19.7001
    tx26.set_purchase_info(date(2024, 11, 1), 19.7001)
    # Precio de mercado: $1,153.50 para VN=100 = multiplicador 11.5350
    tx26.set_valuation_context(date(2026, 1, 2), market, 11.5350)
    
    return tx26, market


def calcular_flujos_manual(market):
    """Calcula flujos manualmente replicando Excel."""
    
    print("\n" + "=" * 120)
    print("FLUJO DE FONDOS AJUSTADO POR CER (REPLICANDO EXCEL)")
    print("=" * 120)
    
    # Datos del Excel
    fechas_pago = [
        date(2020, 9, 4),   # Emisión
        date(2021, 5, 10),
        date(2021, 11, 9),
        date(2022, 5, 9),
        date(2022, 11, 9),
        date(2023, 5, 9),
        date(2023, 11, 9),
        date(2024, 5, 9),
        date(2024, 11, 11),  # Primera amortización
        date(2025, 5, 9),
        date(2025, 11, 10),
        date(2026, 5, 11),
        date(2026, 11, 9)
    ]
    
    dias_periodo = [0, 246, 179, 180, 180, 180, 180, 180, 182, 178, 181, 181, 178]
    amortizaciones_pct = [0, 0, 0, 0, 0, 0, 0, 0, 0.20, 0.20, 0.20, 0.20, 0.20]
    
    cer_base = market.get_index_value('CER', date(2020, 8, 21))
    vn = 100  # VN=100 como en Excel
    tna = 0.02
    
    print(f"\nCER Base: {cer_base:.4f}")
    print(f"VN: {vn}")
    print(f"TNA: {tna:.2%}\n")
    
    print(f"{'#':<4} {'Fecha':<12} {'CER':<12} {'Cap.Inicio':<15} {'Amort':<15} {'Interés':<15} {'Total':<15}")
    print("-" * 120)
    
    saldo_nominal = 100.0  # VN=100 como en Excel
    fecha_valuacion = date(2026, 1, 2)
    
    flujos_futuros = []
    
    for i in range(1, len(fechas_pago)):
        fecha = fechas_pago[i]
        dias = dias_periodo[i]
        amort_pct = amortizaciones_pct[i]
        
        # Obtener CER
        cer_fecha = market.get_index_value('CER', fecha)
        ratio_cer = cer_fecha / cer_base
        
        # Capital al inicio ajustado
        capital_inicio = saldo_nominal * ratio_cer
        
        # Interés = Capital_inicio * TNA * (días/360)
        interes = capital_inicio * tna * (dias / 360.0)
        
        # Amortización ajustada
        amort_nominal = vn * amort_pct
        amort_ajustada = amort_nominal * ratio_cer
        
        # Total
        total = amort_ajustada + interes
        
        # Marcar si es futuro
        es_futuro = fecha > fecha_valuacion
        marca = " **" if es_futuro else ""
        
        print(f"{i:<4} {fecha.strftime('%d/%m/%Y'):<12} {cer_fecha:<12.4f} ${capital_inicio:<14.2f} "
              f"${amort_ajustada:<14.2f} ${interes:<14.2f} ${total:<14.2f}{marca}")
        
        if es_futuro:
            flujos_futuros.append({
                'fecha': fecha,
                'cer': cer_fecha,
                'capital_inicio': capital_inicio,
                'amortizacion': amort_ajustada,
                'interes': interes,
                'total': total
            })
        
        # Actualizar saldo nominal
        saldo_nominal -= amort_nominal
    
    print("-" * 120)
    
    # Resumen flujos futuros
    print("\n" + "=" * 120)
    print("FLUJOS FUTUROS DESDE 02/01/2026")
    print("=" * 120)
    
    total_amort = sum(f['amortizacion'] for f in flujos_futuros)
    total_interes = sum(f['interes'] for f in flujos_futuros)
    total_flujo = sum(f['total'] for f in flujos_futuros)
    
    print(f"\n{'Fecha':<15} {'Amortización':<20} {'Interés':<20} {'Total':<20}")
    print("-" * 120)
    
    for f in flujos_futuros:
        print(f"{f['fecha'].strftime('%d/%m/%Y'):<15} ${f['amortizacion']:<19.2f} "
              f"${f['interes']:<19.2f} ${f['total']:<19.2f}")
    
    print("-" * 120)
    print(f"{'TOTALES':<15} ${total_amort:<19.2f} ${total_interes:<19.2f} ${total_flujo:<19.2f}")
    
    return flujos_futuros


def comparar_con_generacion_automatica(tx26, market):
    """Compara los flujos manuales con los generados automáticamente."""
    
    print("\n" + "=" * 120)
    print("COMPARACIÓN: MANUAL vs AUTOMÁTICO")
    print("=" * 120)
    
    # Flujos del método automático
    flujos_auto = tx26.generate_cash_flows(market, date(2026, 1, 2))
    
    print("\nFlujos generados automáticamente:")
    print(flujos_auto)
    
    if flujos_auto is not None and not flujos_auto.empty:
        print(f"\nTotal amortización (auto): ${flujos_auto['principal'].sum():.2f}")
        if 'coupon' in flujos_auto.columns:
            print(f"Total cupón (auto): ${flujos_auto['coupon'].sum():.2f}")
        if 'interest' in flujos_auto.columns:
            print(f"Total interés (auto): ${flujos_auto['interest'].sum():.2f}")


def calcular_metricas(tx26, market, flujos_futuros):
    """Calcula las métricas del bono."""
    
    print("\n" + "=" * 120)
    print("MÉTRICAS DEL BONO")
    print("=" * 120)
    
    # Valores esperados del Excel (para VN=100, valores absolutos)
    excel = {
        'Valor de Compra': 1970.01,      # $1,970.01
        'Precio dirty': 1153.50,          # $1,153.50
        'Valor residual': 0.40,           # $0.40
        'Valor técnico': 1189.08,         # $1,189.08
        'TIR de Compra': 0.0733,
        'TIR de Mercado': 0.1166,
        'Valor Contable': 1126.61,        # $1,126.61
        'Intereses corridos': 3.43,       # $3.43
        'Días al vencimiento': 311,
        'Devengamiento Nov 2025': 30.40,
        'Devengamiento Dic 2025': 37.04
    }
    
    print(f"\n{'Métrica':<35} {'Excel':<20} {'Calculado':<20} {'Diferencia':<20}")
    print("-" * 120)
    
    # Valor de Compra
    calc = tx26.valor_compra
    print(f"{'Valor de Compra':<35} ${excel['Valor de Compra']:<19.2f} ${calc:<19.2f} ${calc - excel['Valor de Compra']:<19.2f}")
    
    # Valor de Mercado (Precio dirty)
    calc = tx26.valor_mercado
    print(f"{'Valor de Mercado':<35} ${excel['Precio dirty']:<19.2f} ${calc:<19.2f} ${calc - excel['Precio dirty']:<19.2f}")
    
    # Valor Contable
    calc = tx26.valor_contable
    print(f"{'Valor Contable':<35} ${excel['Valor Contable']:<19.2f} ${calc:<19.2f} ${calc - excel['Valor Contable']:<19.2f}")
    
    # Valor Técnico
    calc = tx26.valor_tecnico if tx26.valor_tecnico else 0
    print(f"{'Valor Técnico':<35} ${excel['Valor técnico']:<19.2f} ${calc:<19.2f} ${calc - excel['Valor técnico']:<19.2f}")
    
    # TIR
    calc_tir_compra = tx26.tir_compra if tx26.tir_compra else 0
    print(f"{'TIR de Compra':<35} {excel['TIR de Compra']:<19.2%} {calc_tir_compra:<19.2%} {(calc_tir_compra - excel['TIR de Compra']):<19.2%}")
    
    calc_tir_mercado = tx26.tir_mercado if tx26.tir_mercado else 0
    print(f"{'TIR de Mercado':<35} {excel['TIR de Mercado']:<19.2%} {calc_tir_mercado:<19.2%} {(calc_tir_mercado - excel['TIR de Mercado']):<19.2%}")
    
    # Intereses devengados
    calc = tx26.intereses_devengados
    print(f"{'Intereses Devengados':<35} ${excel['Intereses corridos']:<19.2f} ${calc:<19.2f} ${calc - excel['Intereses corridos']:<19.2f}")
    
    # Días al vencimiento
    calc = tx26.duracion_dias
    print(f"{'Días al vencimiento':<35} {excel['Días al vencimiento']:<20} {calc:<20} {calc - excel['Días al vencimiento']:<20}")
    
    # Flujos futuros totales
    total_flujos = sum(f['total'] for f in flujos_futuros)
    excel_flujos = excel['Valor técnico']  # Aproximación
    print(f"{'Flujos Futuros Totales':<35} ${excel_flujos:<19.2f} ${total_flujos:<19.2f} ${total_flujos - excel_flujos:<19.2f}")


if __name__ == "__main__":
    print("=" * 120)
    print("VALIDACIÓN TX26 - REPLICAR EXACTAMENTE FLUJOS DEL EXCEL")
    print("=" * 120)
    
    # Crear bono
    tx26, market = crear_tx26_con_cer_exacto()
    
    # Calcular flujos manualmente
    flujos_futuros = calcular_flujos_manual(market)
    
    # Comparar con generación automática
    comparar_con_generacion_automatica(tx26, market)
    
    # Calcular métricas
    calcular_metricas(tx26, market, flujos_futuros)
    
    print("\n" + "=" * 120)
    print("VALIDACIÓN COMPLETADA")
    print("=" * 120)
