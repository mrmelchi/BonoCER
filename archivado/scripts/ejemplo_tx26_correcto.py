"""
TX26 con cronograma personalizado correcto
El TX26 tiene 13 pagos semestrales:
- Pagos 1-8: Solo intereses (sin amortización)
- Pagos 9-13: Amortización 20% + intereses
"""

from datetime import date
import pandas as pd
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    InflationLinkedAmortizingBond
)


def crear_tx26_correcto():
    """
    TX26 con cronograma correcto:
    - 13 pagos semestrales desde 09/11/2020
    - Primeros 8 pagos: Solo intereses
    - Últimos 5 pagos: 20% amortización + intereses cada uno
    """
    
    print("=" * 120)
    print("TX26 - CRONOGRAMA CORRECTO")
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
        growth_rate=0.70
    )
    
    # Forzar CER base exacto
    fecha_emision_cer = pd.to_datetime('2020-08-21')
    df_cer_base = pd.DataFrame({'value': [22.5440]}, index=[fecha_emision_cer])
    cer_data = market._data.get('CER')
    cer_data = cer_data[cer_data.index != fecha_emision_cer]
    cer_data = pd.concat([cer_data, df_cer_base]).sort_index()
    market._data['CER'] = cer_data
    
    # Agregar CER liquidación
    fecha_liq = pd.to_datetime('2026-01-02')
    df_cer_liq = pd.DataFrame({'value': [668.2343]}, index=[fecha_liq])
    cer_data = market._data.get('CER')
    cer_data = cer_data[cer_data.index != fecha_liq]
    cer_data = pd.concat([cer_data, df_cer_liq]).sort_index()
    market._data['CER'] = cer_data
    
    print(f"[OK] CER Base (21/08/2020): {market.get_index_value('CER', date(2020, 8, 21)):.4f}")
    print(f"[OK] CER Liquidación (02/01/2026): {market.get_index_value('CER', date(2026, 1, 2)):.4f}")
    
    # Cronograma de amortización TX26:
    # 13 pagos semestrales
    # Pagos 1-8: 0% amortización (solo intereses)
    # Pagos 9-13: 20% amortización cada uno
    amortization_schedule = [
        0.0,   # Pago 1: 09/11/2020
        0.0,   # Pago 2: 09/05/2021
        0.0,   # Pago 3: 09/11/2021
        0.0,   # Pago 4: 09/05/2022
        0.0,   # Pago 5: 09/11/2022
        0.0,   # Pago 6: 09/05/2023
        0.0,   # Pago 7: 09/11/2023
        0.0,   # Pago 8: 09/05/2024
        0.20,  # Pago 9: 09/11/2024 - Primera amortización 20%
        0.20,  # Pago 10: 09/05/2025 - Segunda amortización 20%
        0.20,  # Pago 11: 09/11/2025 - Tercera amortización 20%
        0.20,  # Pago 12: 09/05/2026 - Cuarta amortización 20%
        0.20   # Pago 13: 09/11/2026 - Quinta amortización 20% (final)
    ]
    
    print(f"\n[INFO] Cronograma de amortización: {sum(amortization_schedule):.0%} total")
    print(f"[INFO] Pagos sin amortización: 8")
    print(f"[INFO] Pagos con amortización 20%: 5")
    
    # Crear bono TX26 con cronograma personalizado
    tx26 = InflationLinkedAmortizingBond(
        nominal=10000,  # VN = 10,000 para que Valor de Compra = 1970
        issue_date='2020-09-04',
        maturity_date='2026-11-09',
        coupon_rate=0.02,  # 2% anual
        payment_frequency='semiannual',
        amortization_method='custom',  # Cronograma personalizado
        amortization_schedule=amortization_schedule,  # TX26 específico
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business',
        day_count_basis='30/360'
    )
    
    # Configurar compra
    tx26.set_purchase_info(
        purchase_date=date(2024, 11, 1),
        purchase_price=0.1970  # 19.70%
    )
    
    # Configurar valuación
    tx26.set_valuation_context(
        valuation_date=date(2026, 1, 2),
        market_provider=market,
        market_price=11.5350  # 1153.50% del VN
    )
    
    return tx26, market


def comparar_con_excel(tx26, market):
    """Compara con valores del Excel."""
    
    print("\n" + "=" * 120)
    print("COMPARACIÓN CON EXCEL")
    print("=" * 120)
    
    excel_values = {
        'Valor de Compra': 1970.01,
        'Valor Contable': 1126.61,  # VN=100
        'Valor Técnico': 1189.08,    # VN=100
        'TIR de Compra': 0.0733,
        'TIR de Mercado': 0.1166,
        'Intereses corridos': 3.43,  # VN=100
        'Días al vencimiento': 311
    }
    
    vn_100_factor = tx26.nominal / 100
    
    print(f"\n{'Concepto':<30} {'Excel':<20} {'Calculado':<20} {'Diferencia':<20}")
    print("-" * 120)
    
    # Valor de Compra
    calc = tx26.valor_compra
    excel = excel_values['Valor de Compra']
    print(f"{'Valor de Compra':<30} ${excel:<19.2f} ${calc:<19.2f} ${calc-excel:<19.2f}")
    
    # Valor Contable
    calc = tx26.valor_contable / vn_100_factor
    excel = excel_values['Valor Contable']
    print(f"{'Valor Contable (VN=100)':<30} ${excel:<19.2f} ${calc:<19.2f} ${calc-excel:<19.2f}")
    
    # Valor Técnico
    calc = tx26.valor_tecnico / vn_100_factor
    excel = excel_values['Valor Técnico']
    print(f"{'Valor Técnico (VN=100)':<30} ${excel:<19.2f} ${calc:<19.2f} ${calc-excel:<19.2f}")
    
    # TIR de Compra
    calc = tx26.tir_compra if tx26.tir_compra else 0
    excel = excel_values['TIR de Compra']
    print(f"{'TIR de Compra':<30} {excel:<19.2%} {calc:<19.2%} {(calc-excel):<19.2%}")
    
    # TIR de Mercado
    calc = tx26.tir_mercado if tx26.tir_mercado else 0
    excel = excel_values['TIR de Mercado']
    print(f"{'TIR de Mercado':<30} {excel:<19.2%} {calc:<19.2%} {(calc-excel):<19.2%}")
    
    # Intereses devengados
    calc = tx26.intereses_devengados / vn_100_factor
    excel = excel_values['Intereses corridos']
    print(f"{'Intereses corridos (VN=100)':<30} ${excel:<19.2f} ${calc:<19.2f} ${calc-excel:<19.2f}")
    
    # Días al vencimiento
    calc = tx26.duracion_dias
    excel = excel_values['Días al vencimiento']
    print(f"{'Días al vencimiento':<30} {excel:<20} {calc:<20} {calc-excel:<20}")


def mostrar_cronograma(tx26):
    """Muestra el cronograma de pagos."""
    
    print("\n" + "=" * 120)
    print("CRONOGRAMA DE PAGOS TX26")
    print("=" * 120)
    
    schedule = tx26.get_amortization_schedule()
    
    print(f"\n{'#':<5} {'Fecha':<15} {'Amort %':<15} {'Saldo %':<15} {'Descripción':<30}")
    print("-" * 120)
    
    for idx, row in schedule.iterrows():
        pago_num = row['payment_number']
        fecha = row['date']
        amort_pct = row['amortization_pct'] * 100
        
        # Calcular saldo restante
        saldo_pct = 100 - (sum(schedule.loc[:idx, 'amortization_pct']) * 100)
        
        if amort_pct == 0:
            desc = "Solo intereses"
        else:
            desc = f"Amortización {amort_pct:.0f}% + intereses"
        
        # Marcar los pagos pasados al 02/01/2026
        pasado = " (PASADO)" if fecha < date(2026, 1, 2) else ""
        
        print(f"{pago_num:<5} {fecha.strftime('%d/%m/%Y'):<15} {amort_pct:<15.1f} {saldo_pct:<15.1f} {desc:<30}{pasado}")


def mostrar_flujos_futuros(tx26, market):
    """Muestra los flujos futuros desde la fecha de valuación."""
    
    print("\n" + "=" * 120)
    print("FLUJOS FUTUROS DESDE 02/01/2026")
    print("=" * 120)
    
    flujos = tx26.generate_cash_flows(market, tx26.valuation_date)
    
    if flujos is not None and not flujos.empty:
        vn_100_factor = tx26.nominal / 100
        
        print(f"\n{'Fecha':<15} {'CER':<12} {'Amortización':<20} {'Interés':<20} {'Total':<20} {'VN=100':<15}")
        print("-" * 120)
        
        total_flujo = 0
        
        for idx, row in flujos.iterrows():
            fecha = row['date']
            cer_val = market.get_index_value('CER', fecha, lag_days=10, lag_type='business')
            amort = row.get('principal', 0)
            interes = row.get('interest', 0)
            total = amort + interes
            total_100 = total / vn_100_factor
            
            total_flujo += total
            
            print(f"{fecha.strftime('%d/%m/%Y'):<15} {cer_val:<12.4f} ${amort:<19.2f} ${interes:<19.2f} ${total:<19.2f} ${total_100:<14.2f}")
        
        print("-" * 120)
        print(f"{'TOTAL':<40} ${total_flujo:<19.2f} ${total_flujo/vn_100_factor:<14.2f}")


if __name__ == "__main__":
    tx26, market = crear_tx26_correcto()
    mostrar_cronograma(tx26)
    comparar_con_excel(tx26, market)
    mostrar_flujos_futuros(tx26, market)
    
    print("\n" + "=" * 120)
    print("ANÁLISIS COMPLETADO")
    print("=" * 120)
