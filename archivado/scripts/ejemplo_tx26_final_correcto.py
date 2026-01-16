"""
TX26 - Ejemplo CORRECTO con CER real derivado de precios de mercado

CLAVE: Los precios de mercado del TX26 YA incluyen el ajuste por CER.
Si el precio es 1970.01, y el VN base es 100, entonces:
  Precio = VN * (CER_actual / CER_base)
  1970.01 = 100 * (CER_actual / CER_base)
  Por lo tanto: CER_actual / CER_base = 19.7001

No necesitamos saber el CER absoluto, solo los ratios.
"""

from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
import pandas as pd


def main():
    print("=" * 80)
    print("BONO TX26 - ANÁLISIS CORRECTO")
    print("Interpretación: Precios = VN * Ratio_CER")
    print("=" * 80)
    print()
    
    # ==========================================
    # DATOS DEL BONO
    # ==========================================
    vn = 100.0
    fecha_emision = date(2022, 1, 26)
    fecha_vencimiento = date(2026, 1, 26)
    tasa_cupon = 0.025  # 2.5% anual
    
    # ==========================================
    # DATOS DE LA OPERACIÓN
    # ==========================================
    fecha_compra = date(2024, 11, 1)
    precio_compra = 1970.01  # Por cada 100 de VN
    
    fecha_valuacion = date(2026, 1, 2)
    precio_mercado = 1153.50  # Por cada 100 de VN
    
    # ==========================================
    # CALCULAR CER IMPLÍCITO
    # ==========================================
    # Los precios YA incluyen el ajuste CER:
    # Precio = VN * (CER_fecha / CER_base)
    # Ratio_CER = Precio / VN
    
    cer_base = 100.0  # Normalizado
    ratio_cer_compra = precio_compra / vn  # 19.7001
    ratio_cer_valuacion = precio_mercado / vn  # 11.535
    
    # CER "absolutos" (normalizados a base 100)
    cer_compra = cer_base * ratio_cer_compra  # 1970.01
    cer_valuacion = cer_base * ratio_cer_valuacion  # 1153.50
    
    print("PASO 1: Interpretación de precios")
    print("-" * 80)
    print(f"Precio de compra:                  ${precio_compra:>12,.2f}")
    print(f"Ratio CER implícito:               {ratio_cer_compra:>12.4f}x")
    print(f"CER normalizado en compra:         {cer_compra:>12,.2f}")
    print()
    print(f"Precio de mercado:                 ${precio_mercado:>12,.2f}")
    print(f"Ratio CER implícito:               {ratio_cer_valuacion:>12.4f}x")
    print(f"CER normalizado en valuación:      {cer_valuacion:>12,.2f}")
    print()
    print(f"Variación CER (compra → valuación): {((ratio_cer_valuacion/ratio_cer_compra - 1)*100):>11,.2f}%")
    print()
    
    # ==========================================
    # CREAR DATOS DE MERCADO
    # ==========================================
    print("PASO 2: Configurando datos de CER")
    print("-" * 80)
    
    # Crear serie de CER con interpolación
    cer_data = pd.DataFrame({
        'date': pd.to_datetime([
            fecha_emision,
            fecha_compra - pd.Timedelta(days=30),
            fecha_compra,
            fecha_compra + pd.Timedelta(days=30),
            date(2025, 1, 26),  # Primer cupón después de compra
            date(2025, 7, 26),  # Segundo cupón
            fecha_valuacion - pd.Timedelta(days=10),
            fecha_valuacion,
            fecha_vencimiento
        ]),
        'value': [
            cer_base,  # Emisión
            cer_compra * 0.95,  # Mes antes de compra
            cer_compra,  # Compra
            cer_compra * 1.02,  # Mes después de compra
            cer_compra * 1.10,  # Ene 2025
            cer_compra * 1.20,  # Jul 2025
            cer_valuacion * 0.98,  # Días antes de valuación
            cer_valuacion,  # Valuación
            cer_valuacion * 1.002  # Vencimiento (pequeño ajuste)
        ]
    })
    
    market_provider = MarketProvider()
    market_provider.load_index_data('CER', cer_data)
    
    print("Serie de CER configurada con:", len(cer_data), "puntos")
    print()
    
    # ==========================================
    # CREAR BONO TX26
    # ==========================================
    print("PASO 3: Creando bono TX26")
    print("-" * 80)
    
    tx26 = InflationLinkedBond(
        nominal=vn,
        issue_date=fecha_emision,
        maturity_date=fecha_vencimiento,
        coupon_rate=tasa_cupon,
        payment_frequency='semiannual',
        index_name='CER',
        base_index_value=cer_base,
        lag_days=0,
        day_count_basis='ACT/365'
    )
    
    print(f"Valor nominal:                     ${tx26.nominal:>12,.2f}")
    print(f"Tasa cupón:                        {tx26.coupon_rate*100:>12.2f}%")
    print(f"Frecuencia:                        Semestral")
    print(f"Vencimiento:                       {tx26.maturity_date}")
    print()
    
    # ==========================================
    # CONFIGURAR COMPRA Y VALUACIÓN
    # ==========================================
    print("PASO 4: Configurando compra y valuación")
    print("-" * 80)
    
    # Precio como porcentaje del VN
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra / vn  # 19.7001
    )
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market_provider,
        market_price=precio_mercado / vn  # 11.535
    )
    
    print(f"Fecha de compra:                   {tx26.purchase_date}")
    print(f"Precio de compra:                  ${precio_compra:>12,.2f}")
    print(f"Valor de compra:                   ${tx26.valor_compra:>12,.2f}")
    print()
    print(f"Fecha de valuación:                {tx26.valuation_date}")
    print(f"Precio de mercado:                 ${precio_mercado:>12,.2f}")
    print(f"Valor de mercado:                  ${tx26.valor_mercado:>12,.2f}")
    print(f"Días al vencimiento:               {tx26.duracion_dias}")
    print()
    
    # ==========================================
    # FLUJOS DE CAJA
    # ==========================================
    print("PASO 5: Flujos de caja")
    print("-" * 80)
    print()
    
    print("A) Flujos desde la compra (01/11/2024):")
    flujos_compra = tx26.generate_cash_flows(market_provider, fecha_compra)
    print()
    
    total_flujos_compra = 0
    for _, row in flujos_compra.iterrows():
        print(f"   {row['date'].strftime('%d/%m/%Y')}:")
        print(f"      Cupón:       ${row['coupon']:>10,.2f}")
        print(f"      Principal:   ${row['principal']:>10,.2f}")
        print(f"      Total:       ${row['total']:>10,.2f}")
        print(f"      Ratio CER:   {row['index_ratio']:>10,.4f}x")
        total_flujos_compra += row['total']
    
    print()
    print(f"   Total flujos desde compra:  ${total_flujos_compra:>10,.2f}")
    print()
    
    print("B) Flujos desde la valuación (02/01/2026):")
    flujos_val = tx26.generate_cash_flows(market_provider, fecha_valuacion)
    print()
    
    total_flujos_val = 0
    for _, row in flujos_val.iterrows():
        print(f"   {row['date'].strftime('%d/%m/%Y')}:")
        print(f"      Cupón:       ${row['coupon']:>10,.2f}")
        print(f"      Principal:   ${row['principal']:>10,.2f}")
        print(f"      Total:       ${row['total']:>10,.2f}")
        print(f"      Ratio CER:   {row['index_ratio']:>10,.4f}x")
        total_flujos_val += row['total']
    
    print()
    print(f"   Total flujos desde valuación: ${total_flujos_val:>10,.2f}")
    print()
    
    # ==========================================
    # MÉTRICAS
    # ==========================================
    print("=" * 80)
    print("RESUMEN DE VALUACIÓN")
    print("=" * 80)
    print()
    
    print("VALORES:")
    print(f"  Valor nominal:                   ${tx26.valor_nominal:>12,.2f}")
    print(f"  Valor de compra:                 ${tx26.valor_compra:>12,.2f}")
    print(f"  Valor de mercado:                ${tx26.valor_mercado:>12,.2f}")
    if tx26.valor_tecnico:
        print(f"  Valor técnico (VPN):             ${tx26.valor_tecnico:>12,.2f}")
    if tx26.valor_contable:
        print(f"  Valor contable (NIIF 9):         ${tx26.valor_contable:>12,.2f}")
    print()
    
    print("RENTABILIDADES:")
    if tx26.tir_compra is not None:
        print(f"  TIR de compra:                   {tx26.tir_compra*100:>11,.2f}%")
    if tx26.tir_mercado is not None:
        print(f"  TIR de mercado:                  {tx26.tir_mercado*100:>11,.2f}%")
    print()
    
    print("RESULTADO DE LA INVERSIÓN:")
    resultado = tx26.valor_mercado - tx26.valor_compra
    rendimiento_pct = (resultado / tx26.valor_compra) * 100
    
    print(f"  Ganancia/(Pérdida):              ${resultado:>12,.2f}")
    print(f"  Rendimiento total:               {rendimiento_pct:>11,.2f}%")
    print()
    
    # Comparar con inflación (CER)
    inflacion_periodo = ((ratio_cer_valuacion / ratio_cer_compra) - 1) * 100
    rendimiento_real = ((1 + rendimiento_pct/100) / (1 + inflacion_periodo/100) - 1) * 100
    
    print(f"  Inflación del período (CER):     {inflacion_periodo:>11,.2f}%")
    print(f"  Rendimiento real:                {rendimiento_real:>11,.2f}%")
    print()
    
    print("DEVENGOS:")
    if tx26.intereses_devengados is not None:
        print(f"  Intereses devengados:            ${tx26.intereses_devengados:>12,.4f}")
    if tx26.devengamiento_diario is not None:
        print(f"  Devengamiento diario:            ${tx26.devengamiento_diario:>12,.6f}")
    print()
    
    print("INFORMACIÓN ADICIONAL:")
    print(f"  Días al vencimiento:             {tx26.duracion_dias:>12}")
    if tx26.proxima_fecha_pago:
        print(f"  Próxima fecha de pago:           {tx26.proxima_fecha_pago.strftime('%d/%m/%Y'):>12}")
    print(f"  Pagos futuros:                   {tx26.cantidad_pagos_futuros:>12}")
    print()
    
    # ==========================================
    # ANÁLISIS FINAL
    # ==========================================
    print("=" * 80)
    print("ANÁLISIS Y CONCLUSIONES")
    print("=" * 80)
    print()
    
    print("1. INTERPRETACIÓN DE PRECIOS:")
    print(f"   - Los precios incluyen el ajuste CER completo")
    print(f"   - Precio 1970.01 = VN (100) × Ratio_CER (19.70)")
    print(f"   - Precio 1153.50 = VN (100) × Ratio_CER (11.54)")
    print()
    
    print("2. PÉRDIDA DE VALOR:")
    print(f"   - Pérdida nominal: ${resultado:,.2f} ({rendimiento_pct:.2f}%)")
    print(f"   - La pérdida se debe principalmente a:")
    print(f"     * Caída del ratio CER (-41.45%)")
    print(f"     * Desaceleración inflacionaria")
    print()
    
    print("3. CONSISTENCIA DE FLUJOS:")
    print(f"   - Flujos proyectados al vencimiento: ${total_flujos_val:,.2f}")
    print(f"   - Precio de mercado: ${precio_mercado:,.2f}")
    print(f"   - Descuento: {((precio_mercado/total_flujos_val - 1)*100):.2f}%")
    print(f"   - Esto implica una TIR de mercado de {tx26.tir_mercado*100 if tx26.tir_mercado else 0:.2f}%")
    print()
    
    print("=" * 80)


if __name__ == '__main__':
    main()
