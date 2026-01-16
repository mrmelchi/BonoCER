"""
Validación TX26 contra Excel
Comparación directa con valores esperados del Excel
"""

from datetime import date
import pandas as pd
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    InflationLinkedAmortizingBond
)


def crear_tx26_validacion():
    """
    Crea TX26 con los parámetros exactos del Excel.
    
    Valores del Excel:
    - Fecha de liquidación: 02/01/2026
    - Fecha de Compra: 01/11/2024
    - CER emisión: 22.5440
    - CER liquidación: 668.2343
    - Precio dirty: 1,153.50
    - Valor de Compra: 1970.01
    """
    
    print("=" * 120)
    print("TX26 - VALIDACIÓN CONTRA EXCEL")
    print("=" * 120)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    
    # Generar serie de CER
    print("\n[INFO] Generando serie de CER...")
    market.create_synthetic_series(
        index_name='CER',
        start_date='2020-08-01',
        end_date='2026-12-31',
        initial_value=22.5440,
        growth_rate=0.70  # Ajustado para que llegue correctamente a 668.23
    )
    
    # Forzar el CER base exacto del Excel
    fecha_emision_cer = pd.to_datetime('2020-08-21')
    df_cer_base = pd.DataFrame({'value': [22.5440]}, index=[fecha_emision_cer])
    cer_data = market._data.get('CER')
    if cer_data is not None:
        cer_data = cer_data[cer_data.index != fecha_emision_cer]
        cer_data = pd.concat([cer_data, df_cer_base]).sort_index()
        market._data['CER'] = cer_data
    
    # Agregar valor real al 02/01/2026
    fecha_liquidacion = pd.to_datetime('2026-01-02')
    df_cer_liq = pd.DataFrame({'value': [668.2343]}, index=[fecha_liquidacion])
    cer_data = market._data.get('CER')
    if cer_data is not None:
        cer_data = cer_data[cer_data.index != fecha_liquidacion]
        cer_data = pd.concat([cer_data, df_cer_liq]).sort_index()
        market._data['CER'] = cer_data
    
    # También agregar CER de compra (T-10 desde 01/11/2024)
    # El Excel dice CER de Compra = 480.6857 con fecha 21/08/2020
    # Pero esto parece ser el CER en la fecha de compra con T-10
    fecha_cer_compra = pd.to_datetime('2024-10-18')  # Aproximadamente T-10 de 01/11/2024
    df_cer_compra = pd.DataFrame({'value': [480.6857]}, index=[fecha_cer_compra])
    cer_data = market._data.get('CER')
    if cer_data is not None:
        cer_data = cer_data[cer_data.index != fecha_cer_compra]
        cer_data = pd.concat([cer_data, df_cer_compra]).sort_index()
        market._data['CER'] = cer_data
    
    # Verificar CERs
    cer_emision = market.get_index_value('CER', date(2020, 8, 21))
    cer_liquidacion = market.get_index_value('CER', date(2026, 1, 2))
    print(f"[OK] CER Emisión (21/08/2020): {cer_emision:.4f}")
    print(f"[OK] CER Liquidación (02/01/2026): {cer_liquidacion:.4f}")
    
    # Determinar el VN desde el Valor de Compra
    # Valor de Compra = 1970.01
    # Precio de Compra = 19.70% = 0.1970
    # VN = Valor de Compra / Precio de Compra = 1970.01 / 0.1970 ≈ 10,000
    vn_calculado = 1970.01 / 0.1970
    print(f"[INFO] VN calculado desde Valor de Compra: {vn_calculado:.2f}")
    
    # Crear bono TX26 con VN=10000
    tx26 = InflationLinkedAmortizingBond(
        nominal=10000,  # VN calculado
        issue_date='2020-09-04',
        maturity_date='2026-11-09',
        coupon_rate=0.02,  # 2% anual
        payment_frequency='semiannual',
        amortization_method='constant',  # 5 cuotas de 20% cada una
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business',
        day_count_basis='30/360'
    )
    
    # Información de compra
    fecha_compra = date(2024, 11, 1)
    precio_compra = 0.1970  # 19.70% del VN
    
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra
    )
    
    # Valuación al 02/01/2026
    fecha_valuacion = date(2026, 1, 2)
    # Precio dirty = 1,153.50 sobre VN=100
    # Como % = 1153.50 / 100 = 11.5350
    precio_mercado = 11.5350
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market,
        market_price=precio_mercado
    )
    
    return tx26, market


def comparar_con_excel(tx26, market):
    """Compara los valores calculados con los valores esperados del Excel."""
    
    print("\n" + "=" * 120)
    print("COMPARACIÓN CON VALORES DEL EXCEL")
    print("=" * 120)
    
    # Valores esperados del Excel
    excel_values = {
        'Fecha de liquidación': '02/01/2026',
        'Precio dirty': 1153.50,
        'Valor residual': 0.40,
        'Valor técnico': 1189.08,
        'Fecha de Compra': '01/11/2024',
        'Valor de Compra': 1970.01,
        'TIR de Compra': 0.0733,  # 7.33%
        'TIR de Mercado': 0.1166,  # 11.66%
        'Valor Contable': 1126.61,
        'CER de Compra': 480.6857,
        'CER emisión': 22.5440,
        'CER liquidación': 668.2343,
        'Duration': 0.60,
        'Paridad': 0.970,  # 97.0%
        'Intereses corridos': 3.43,
        'Días al vencimiento': 311,
        'Devengamiento Nov 2025': 30.40,
        'Devengamiento Dic 2025': 37.04
    }
    
    # Valores calculados
    cer_emision = market.get_index_value('CER', date(2020, 8, 21))
    cer_liquidacion = market.get_index_value('CER', date(2026, 1, 2))
    
    # Para valores sobre VN=100, dividir por 100
    vn_100_factor = tx26.nominal / 100
    
    print("\n{:<35} {:<20} {:<20} {:<15}".format(
        "Concepto", "Excel", "Calculado", "Diferencia"
    ))
    print("-" * 120)
    
    # Comparaciones
    comparaciones = []
    
    # Valor de Compra
    calc_valor_compra = tx26.valor_compra
    diff = calc_valor_compra - excel_values['Valor de Compra']
    comparaciones.append(('Valor de Compra', excel_values['Valor de Compra'], calc_valor_compra, diff))
    
    # Valor de Mercado (Precio dirty x VN)
    calc_valor_mercado = tx26.valor_mercado
    excel_valor_mercado = excel_values['Precio dirty'] * vn_100_factor
    diff = calc_valor_mercado - excel_valor_mercado
    comparaciones.append(('Valor de Mercado', excel_valor_mercado, calc_valor_mercado, diff))
    
    # Valor Contable
    calc_valor_contable = tx26.valor_contable
    excel_valor_contable = excel_values['Valor Contable'] * vn_100_factor
    diff = calc_valor_contable - excel_valor_contable
    comparaciones.append(('Valor Contable', excel_valor_contable, calc_valor_contable, diff))
    
    # Valor Técnico
    calc_valor_tecnico = tx26.valor_tecnico
    excel_valor_tecnico = excel_values['Valor técnico'] * vn_100_factor
    diff = calc_valor_tecnico - excel_valor_tecnico
    comparaciones.append(('Valor Técnico', excel_valor_tecnico, calc_valor_tecnico, diff))
    
    # TIR de Compra
    calc_tir_compra = tx26.tir_compra if tx26.tir_compra else 0
    diff = calc_tir_compra - excel_values['TIR de Compra']
    comparaciones.append(('TIR de Compra', f"{excel_values['TIR de Compra']:.2%}", f"{calc_tir_compra:.2%}", f"{diff:.2%}"))
    
    # TIR de Mercado
    calc_tir_mercado = tx26.tir_mercado if tx26.tir_mercado else 0
    diff = calc_tir_mercado - excel_values['TIR de Mercado']
    comparaciones.append(('TIR de Mercado', f"{excel_values['TIR de Mercado']:.2%}", f"{calc_tir_mercado:.2%}", f"{diff:.2%}"))
    
    # Intereses Devengados
    calc_intereses = tx26.intereses_devengados
    excel_intereses = excel_values['Intereses corridos'] * vn_100_factor
    diff = calc_intereses - excel_intereses
    comparaciones.append(('Intereses Devengados', excel_intereses, calc_intereses, diff))
    
    # Días al vencimiento
    calc_dias = tx26.duracion_dias
    diff = calc_dias - excel_values['Días al vencimiento']
    comparaciones.append(('Días al vencimiento', excel_values['Días al vencimiento'], calc_dias, diff))
    
    # CER
    comparaciones.append(('CER Emisión', excel_values['CER emisión'], cer_emision, cer_emision - excel_values['CER emisión']))
    comparaciones.append(('CER Liquidación', excel_values['CER liquidación'], cer_liquidacion, cer_liquidacion - excel_values['CER liquidación']))
    
    # Imprimir comparaciones
    for concepto, excel_val, calc_val, diff in comparaciones:
        if isinstance(excel_val, str):
            print(f"{concepto:<35} {excel_val:<20} {calc_val:<20} {diff}")
        elif concepto in ['TIR de Compra', 'TIR de Mercado']:
            print(f"{concepto:<35} {excel_val:<20} {calc_val:<20} {diff}")
        else:
            print(f"{concepto:<35} ${excel_val:<19.2f} ${calc_val:<19.2f} ${diff:>14.2f}")
    
    print("\n" + "=" * 120)
    
    # Análisis de diferencias
    print("\nANÁLISIS DE DIFERENCIAS:")
    print("-" * 120)
    
    if abs(calc_valor_compra - excel_values['Valor de Compra']) > 0.1:
        print(f"⚠ Valor de Compra: Diferencia de ${calc_valor_compra - excel_values['Valor de Compra']:.2f}")
    else:
        print("✓ Valor de Compra: OK")
    
    if abs(calc_tir_compra - excel_values['TIR de Compra']) > 0.001:
        print(f"⚠ TIR de Compra: Diferencia de {(calc_tir_compra - excel_values['TIR de Compra'])*100:.2f}%")
    else:
        print("✓ TIR de Compra: OK")
    
    if abs(calc_tir_mercado - excel_values['TIR de Mercado']) > 0.001:
        print(f"⚠ TIR de Mercado: Diferencia de {(calc_tir_mercado - excel_values['TIR de Mercado'])*100:.2f}%")
    else:
        print("✓ TIR de Mercado: OK")


def mostrar_detalle_flujos(tx26, market):
    """Muestra detalle de flujos de caja."""
    
    print("\n" + "=" * 120)
    print("FLUJO DE CAJA PROYECTADO DESDE 02/01/2026")
    print("=" * 120)
    
    flujos = tx26.generate_cash_flows(market, tx26.valuation_date)
    
    if flujos is not None and not flujos.empty:
        print("\n{:<15} {:<12} {:<15} {:<15} {:<15} {:<15}".format(
            "Fecha", "CER", "Amortización", "Interés", "Total", "VN=100"
        ))
        print("-" * 120)
        
        vn_100_factor = tx26.nominal / 100
        
        total_amort = 0
        total_interes = 0
        total_flujo = 0
        
        for idx, row in flujos.iterrows():
            fecha = row['date']
            cer_val = market.get_index_value('CER', fecha, lag_days=10, lag_type='business')
            
            amort = row.get('principal', 0)
            interes = row.get('interest', 0)
            total = amort + interes
            
            total_amort += amort
            total_interes += interes
            total_flujo += total
            
            # Valores sobre VN=100
            amort_100 = amort / vn_100_factor
            interes_100 = interes / vn_100_factor
            total_100 = total / vn_100_factor
            
            print("{:<15} {:<12.4f} ${:<14.2f} ${:<14.2f} ${:<14.2f} ${:<14.2f}".format(
                fecha.strftime('%d/%m/%Y'),
                cer_val,
                amort,
                interes,
                total,
                total_100
            ))
        
        print("-" * 120)
        print("{:<28} ${:<14.2f} ${:<14.2f} ${:<14.2f}".format(
            "TOTALES",
            total_amort,
            total_interes,
            total_flujo
        ))


if __name__ == "__main__":
    # Crear bono
    tx26, market = crear_tx26_validacion()
    
    # Comparar con Excel
    comparar_con_excel(tx26, market)
    
    # Mostrar flujos
    mostrar_detalle_flujos(tx26, market)
    
    print("\n" + "=" * 120)
    print("VALIDACIÓN COMPLETADA")
    print("=" * 120)
