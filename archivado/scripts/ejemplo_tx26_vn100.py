"""
Ejemplo TX26 con Valor Nominal = 100
Para comparar con resultados esperados del Excel
"""

from datetime import date
import pandas as pd
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    InflationLinkedAmortizingBond
)


def crear_tx26_vn100():
    """
    Crea TX26 con VN=100 para comparar con Excel.
    
    Datos del usuario:
    - Compra: 01/11/2024 a 19.70% del VN
    - CER Base (21/08/2020): 22.5440
    - CER al 30/11/2025: 652.3352
    - Precio de mercado al 30/11/2025: 1117.50% del VN
    """
    
    print("=" * 100)
    print("TX26 - ANÁLISIS CON VN=100 (PARA COMPARACIÓN CON EXCEL)")
    print("=" * 100)
    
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
        growth_rate=0.65
    )
    
    # Agregar valor real al 30/11/2025
    fecha_real = pd.to_datetime('2025-11-30')
    df_cer_real = pd.DataFrame({'value': [652.3352]}, index=[fecha_real])
    cer_data = market._data.get('CER')
    if cer_data is not None:
        cer_data = cer_data[cer_data.index != fecha_real]
        cer_data = pd.concat([cer_data, df_cer_real]).sort_index()
        market._data['CER'] = cer_data
    
    # Verificar CERs
    cer_base = market.get_index_value('CER', date(2020, 8, 21))
    cer_valuacion = market.get_index_value('CER', date(2025, 11, 30))
    print(f"[OK] CER Base (21/08/2020): {cer_base:.4f}")
    print(f"[OK] CER al 30/11/2025: {cer_valuacion:.4f}")
    
    # Crear bono TX26 con VN=100
    tx26 = InflationLinkedAmortizingBond(
        nominal=100,  # VN = 100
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
    
    # Valuación al 30/11/2025
    fecha_valuacion = date(2025, 11, 30)
    precio_mercado = 11.1750  # 1117.50% del VN
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market,
        market_price=precio_mercado
    )
    
    return tx26, market


def mostrar_resumen_comparativo(tx26, market):
    """Muestra un resumen de los valores principales para comparar con Excel."""
    
    print("\n" + "=" * 100)
    print("RESUMEN DE VALORES (VN=100)")
    print("=" * 100)
    
    # Datos de compra
    print("\n--- COMPRA ---")
    print(f"Fecha de Compra:           {tx26.purchase_date}")
    print(f"Precio de Compra:          {tx26.purchase_price:.4f} ({tx26.purchase_price*100:.2f}% del VN)")
    print(f"Valor de Compra:           ${tx26.valor_compra:.2f}")
    
    # CER
    print("\n--- CER ---")
    cer_base = market.get_index_value('CER', date(2020, 8, 21))
    cer_compra = market.get_index_value('CER', tx26.purchase_date, lag_days=10, lag_type='business')
    cer_valuacion = market.get_index_value('CER', tx26.valuation_date)
    
    print(f"CER Base (21/08/2020):     {cer_base:.4f}")
    print(f"CER Compra (T-10):         {cer_compra:.4f}")
    print(f"CER Valuación (30/11/25):  {cer_valuacion:.4f}")
    print(f"Ratio CER (valuación/base): {cer_valuacion/cer_base:.4f}")
    
    # Valuación
    print("\n--- VALUACIÓN AL 30/11/2025 ---")
    print(f"Fecha de Valuación:        {tx26.valuation_date}")
    print(f"Precio de Mercado:         {tx26.market_price:.4f} ({tx26.market_price*100:.2f}% del VN)")
    print(f"Valor de Mercado:          ${tx26.valor_mercado:.2f}")
    print(f"Valor Contable:            ${tx26.valor_contable:.2f}")
    print(f"Valor Técnico:             ${tx26.valor_tecnico:.2f}")
    
    # Resultados
    print("\n--- RESULTADOS ---")
    ganancia = tx26.valor_mercado - tx26.valor_compra
    rendimiento = (ganancia / tx26.valor_compra) * 100
    print(f"Ganancia:                  ${ganancia:.2f}")
    print(f"Rendimiento:               {rendimiento:.2f}%")
    
    # Métricas
    print("\n--- MÉTRICAS ---")
    print(f"TIR de Compra:             {tx26.tir_compra:.4%} anual" if tx26.tir_compra else "TIR de Compra:             N/A")
    print(f"TIR de Mercado:            {tx26.tir_mercado:.4%} anual" if tx26.tir_mercado else "TIR de Mercado:            N/A")
    print(f"Intereses Devengados:      ${tx26.intereses_devengados:.2f}")
    print(f"Devengamiento Diario:      ${tx26.devengamiento_diario:.4f}")
    print(f"Días hasta Vencimiento:    {tx26.duracion_dias}")
    print(f"Próxima Fecha de Pago:     {tx26.proxima_fecha_pago}")
    print(f"Pagos Pendientes:          {tx26.cantidad_pagos_futuros}")


def mostrar_flujos_detallados(tx26, market):
    """Muestra el flujo de caja proyectado detallado."""
    
    print("\n" + "=" * 100)
    print("FLUJO DE CAJA PROYECTADO (VN=100)")
    print("=" * 100)
    
    flujos = tx26.generate_cash_flows(market, tx26.valuation_date)
    
    if flujos is not None and not flujos.empty:
        print("\n{:<15} {:<12} {:<12} {:<15} {:<15} {:<15} {:<15}".format(
            "Fecha", "CER", "Ratio CER", "Saldo (%)", "Amortización", "Interés", "Total"
        ))
        print("-" * 100)
        
        total_amort = 0
        total_interes = 0
        total_flujo = 0
        
        cer_base = market.get_index_value('CER', date(2020, 8, 21))
        
        for idx, row in flujos.iterrows():
            fecha = row['date']
            cer_val = market.get_index_value('CER', fecha, lag_days=10, lag_type='business')
            cer_ratio = cer_val / cer_base
            
            amort = row.get('principal', 0)
            interes = row.get('interest', 0)
            total = amort + interes
            saldo = row.get('remaining_principal_pct', 0)
            
            total_amort += amort
            total_interes += interes
            total_flujo += total
            
            print("{:<15} {:<12.4f} {:<12.4f} {:<15.2f} ${:<14.2f} ${:<14.2f} ${:<14.2f}".format(
                fecha.strftime('%d/%m/%Y'),
                cer_val,
                cer_ratio,
                saldo * 100,
                amort,
                interes,
                total
            ))
        
        print("-" * 100)
        print("{:<40} ${:<14.2f} ${:<14.2f} ${:<14.2f}".format(
            "TOTALES",
            total_amort,
            total_interes,
            total_flujo
        ))


def mostrar_cronograma_amortizacion(tx26):
    """Muestra el cronograma completo de amortización."""
    
    print("\n" + "=" * 100)
    print("CRONOGRAMA DE AMORTIZACIÓN COMPLETO")
    print("=" * 100)
    
    schedule = tx26.get_amortization_schedule()
    
    if schedule is not None and not schedule.empty:
        print("\n{:<10} {:<15} {:<18} {:<18}".format(
            "Cuota", "Fecha", "% Amortizado", "% Saldo"
        ))
        print("-" * 100)
        
        for idx, row in schedule.iterrows():
            fecha = row['date']
            pct_amort = row['amortization_pct'] * 100
            pct_saldo = row['remaining_principal_pct'] * 100
            
            print("{:<10} {:<15} {:<18.1f} {:<18.1f}".format(
                idx + 1,
                fecha.strftime('%d/%m/%Y'),
                pct_amort,
                pct_saldo
            ))


if __name__ == "__main__":
    # Crear bono
    tx26, market = crear_tx26_vn100()
    
    # Mostrar resumen comparativo
    mostrar_resumen_comparativo(tx26, market)
    
    # Mostrar flujos detallados
    mostrar_flujos_detallados(tx26, market)
    
    # Mostrar cronograma
    mostrar_cronograma_amortizacion(tx26)
    
    print("\n" + "=" * 100)
    print("ANÁLISIS COMPLETADO")
    print("=" * 100)
    print("\nPor favor, compara estos valores con los del Excel proporcionado.")
    print("Si hay diferencias, proporciona los valores esperados del Excel para ajustar.")
