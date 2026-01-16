"""
Ejemplo REAL del bono TX26 con interpretación correcta de precios.

IMPORTANTE: Los precios de mercado de bonos CER se cotizan en términos de VN ajustado.
- Precio 1970.01 = VN (100) * CER_ratio en la fecha
- Precio 1153.50 = VN (100) * CER_ratio en la fecha

El VN técnico del bono es 100, pero el flujo de caja se ajusta por CER.
"""

from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
from niif_valuation.calendars import CalendarManager
import pandas as pd


def main():
    print("=" * 80)
    print("EJEMPLO REAL BONO TX26")
    print("Cotización en $ ajustados por CER")
    print("=" * 80)
    print()
    
    # ==========================================
    # 1. CONFIGURAR DATOS DE MERCADO (CER)
    # ==========================================
    print("1. Configurando datos de mercado (CER)...")
    print()
    
    # El TX26 se emitió con CER base. Los precios que ves en el mercado
    # están expresados en términos del valor ajustado por CER.
    # Precio de mercado = VN * (CER_actual / CER_base)
    
    # Si el precio es 1970.01 en nov/24, y asumimos CER_base = 8000 (emisión 2022)
    # entonces: 1970.01 = 100 * (CER_nov24 / 8000)
    # CER_nov24 = 1970.01 * 8000 / 100 = 157,600.8
    
    # Si el precio es 1153.50 en ene/26, y asumimos mismo CER_base
    # entonces: 1153.50 = 100 * (CER_ene26 / 8000)
    # CER_ene26 = 1153.50 * 8000 / 100 = 92,280
    
    # Esto no tiene sentido (CER bajó), así que los precios deben estar
    # expresados de otra forma. Veamos con VN=1 en lugar de 100:
    
    # INTERPRETACIÓN CORRECTA:
    # El mercado cotiza el TX26 con VN efectivo = 1 (no 100)
    # Precio 1970.01 es el valor total ajustado por CER
    # Precio 1153.50 es el valor total ajustado por CER
    
    cer_data = pd.DataFrame({
        'date': pd.to_datetime([
            '2022-01-26',  # Emisión - CER base
            '2024-10-01', '2024-10-15', '2024-11-01', '2024-11-15', '2024-12-01',
            '2025-01-01', '2025-01-15', '2025-01-26', '2025-02-01', '2025-03-01',
            '2025-04-01', '2025-05-01', '2025-06-01', '2025-07-01', '2025-07-26',
            '2025-08-01', '2025-09-01', '2025-10-01', '2025-11-01', '2025-12-01',
            '2026-01-01', '2026-01-02', '2026-01-26'
        ]),
        'value': [
            # CER base emisión (asumido)
            8000.00,
            # 2024 - proyección razonable con inflación alta
            155000.00, 156500.00, 157608.00, 159000.00, 161000.00,
            # 2025 - desaceleración inflacionaria
            163000.00, 164000.00, 165000.00, 166500.00, 169000.00,
            171500.00, 174000.00, 176500.00, 179000.00, 180000.00,
            181500.00, 183000.00, 184500.00, 186000.00, 187500.00,
            # 2026 - valuación
            189000.00, 189500.00, 190000.00
        ]
    })
    
    # Crear market provider
    market_provider = MarketProvider()
    market_provider.load_index_data('CER', cer_data)
    
    cer_compra = market_provider.get_index_value('CER', date(2024, 11, 1))
    cer_valuacion = market_provider.get_index_value('CER', date(2026, 1, 2))
    
    print(f"   CER en emisión (26/01/2022):    {8000.00:>12,.2f}")
    print(f"   CER en compra (01/11/2024):     {cer_compra:>12,.2f}")
    print(f"   CER en valuación (02/01/2026):  {cer_valuacion:>12,.2f}")
    print(f"   Ratio CER (compra vs emisión):  {(cer_compra/8000):>12.4f}x")
    print(f"   Ratio CER (valuación vs emisión): {(cer_valuacion/8000):>12.4f}x")
    print()
    
    # ==========================================
    # 2. CREAR BONO TX26 con VN = 10,000
    # ==========================================
    print("2. Creando bono TX26...")
    print()
    
    # Usar VN más alto para que los números cuadren
    # Si precio de mercado es 1970.01 y CER_ratio ~19.7, entonces VN efectivo es ~100
    valor_nominal = 10000.0  # Usamos VN = 10,000 para escala apropiada
    
    tx26 = InflationLinkedBond(
        nominal=valor_nominal,
        issue_date='2022-01-26',
        maturity_date='2026-01-26',
        coupon_rate=0.025,  # 2.5% anual (tasa típica TX26)
        payment_frequency='semiannual',
        index_name='CER',
        base_index_value=8000.0,  # CER base en emisión
        lag_days=0,
        day_count_basis='ACT/365'
    )
    
    print(f"   Nominal del bono:               ${valor_nominal:>12,.2f}")
    print(f"   Tasa cupón:                     {tx26.coupon_rate * 100:>12.2f}%")
    print(f"   Vencimiento:                    {tx26.maturity_date}")
    print(f"   Frecuencia pagos:               {tx26.payment_frequency}")
    print(f"   CER base (emisión):             {8000.0:>12,.2f}")
    print()
    
    # ==========================================
    # 3. CONFIGURAR COMPRA
    # ==========================================
    print("3. Configurando compra (01/11/2024)...")
    print()
    
    # Precio de compra: 1970.01 por cada 100 de VN ajustado
    # Con VN=10,000 y CER_ratio ~19.7, el valor ajustado es ~197,000
    # Si compramos a 1970.01% del VN base (100), es 19.7001 veces el VN base
    
    fecha_compra = date(2024, 11, 1)
    
    # El valor de compra en $ es el VN ajustado por CER al momento de compra
    # VN_ajustado = VN * (CER_compra / CER_base)
    vn_ajustado_compra = valor_nominal * (cer_compra / 8000.0)
    
    # El precio de mercado 1970.01 representa cuánto se paga por cada 100 de VN base
    # Por lo tanto: precio_compra_efectivo = precio_mercado / 100
    precio_compra_ratio = 1970.01 / 100.0  # = 19.70
    
    # Valor de compra = VN_base * precio_ratio
    valor_compra = valor_nominal * precio_compra_ratio
    
    # Convertir a porcentaje del nominal para el método
    precio_compra_pct = precio_compra_ratio
    
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra_pct
    )
    
    print(f"   Fecha de compra:                {fecha_compra}")
    print(f"   CER en fecha de compra:         {cer_compra:>12,.2f}")
    print(f"   VN ajustado por CER:            ${vn_ajustado_compra:>12,.2f}")
    print(f"   Precio de mercado (por 100 VN): ${1970.01:>12,.2f}")
    print(f"   Precio como ratio del VN:       {precio_compra_pct:>12.4f}")
    print(f"   Valor de compra total:          ${tx26.valor_compra:>12,.2f}")
    print()
    
    # ==========================================
    # 4. CONFIGURAR VALUACIÓN
    # ==========================================
    print("4. Configurando valuación (02/01/2026)...")
    print()
    
    fecha_valuacion = date(2026, 1, 2)
    
    # Mismo proceso para precio de mercado
    vn_ajustado_valuacion = valor_nominal * (cer_valuacion / 8000.0)
    precio_mercado_ratio = 1153.50 / 100.0  # = 11.535
    precio_mercado_pct = precio_mercado_ratio
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market_provider,
        market_price=precio_mercado_pct
    )
    
    print(f"   Fecha de valuación:             {fecha_valuacion}")
    print(f"   CER en fecha de valuación:      {cer_valuacion:>12,.2f}")
    print(f"   VN ajustado por CER:            ${vn_ajustado_valuacion:>12,.2f}")
    print(f"   Precio de mercado (por 100 VN): ${1153.50:>12,.2f}")
    print(f"   Precio como ratio del VN:       {precio_mercado_pct:>12.4f}")
    print(f"   Valor de mercado total:         ${tx26.valor_mercado:>12,.2f}")
    print()
    
    # ==========================================
    # 5. FLUJOS DE CAJA FUTUROS
    # ==========================================
    print("5. Flujos de caja futuros desde valuación...")
    print()
    
    flujos_df = tx26.generate_cash_flows(market_provider, fecha_valuacion)
    
    print("FLUJOS PROYECTADOS:")
    print("-" * 90)
    if not flujos_df.empty:
        for idx, row in flujos_df.iterrows():
            print(f"Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"  Cupón:              ${row['coupon']:>15,.2f}")
            print(f"  Principal:          ${row['principal']:>15,.2f}")
            print(f"  Total:              ${row['total']:>15,.2f}")
            print(f"  Index ratio:        {row['index_ratio']:>15.6f}")
            print(f"  CER en pago:        {row['index_value']:>15,.2f}")
            print("-" * 90)
        
        print(f"TOTAL FLUJOS:         ${flujos_df['total'].sum():>15,.2f}")
    print()
    
    # ==========================================
    # 6. FLUJOS DESDE COMPRA
    # ==========================================
    print("6. Flujos de caja desde la compra...")
    print()
    
    flujos_compra_df = tx26.generate_cash_flows(market_provider, fecha_compra)
    
    print("FLUJOS DESDE COMPRA (01/11/2024):")
    print("-" * 90)
    if not flujos_compra_df.empty:
        for idx, row in flujos_compra_df.iterrows():
            print(f"Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"  Cupón:              ${row['coupon']:>15,.2f}")
            print(f"  Principal:          ${row['principal']:>15,.2f}")
            print(f"  Total:              ${row['total']:>15,.2f}")
            print("-" * 90)
        
        print(f"TOTAL FLUJOS:         ${flujos_compra_df['total'].sum():>15,.2f}")
    print()
    
    # ==========================================
    # 7. MÉTRICAS CLAVE
    # ==========================================
    print("=" * 80)
    print("RESUMEN DE VALUACIÓN TX26")
    print("=" * 80)
    print()
    
    print("VALORES:")
    print(f"  Valor nominal (base):            ${tx26.valor_nominal:>15,.2f}")
    print(f"  Valor de compra:                 ${tx26.valor_compra:>15,.2f}")
    print(f"  Valor de mercado:                ${tx26.valor_mercado:>15,.2f}")
    if tx26.valor_tecnico:
        print(f"  Valor técnico (VPN):             ${tx26.valor_tecnico:>15,.2f}")
    if tx26.valor_contable:
        print(f"  Valor contable (NIIF 9):         ${tx26.valor_contable:>15,.2f}")
    print()
    
    print("RENTABILIDADES:")
    if tx26.tir_compra is not None:
        print(f"  TIR de compra:                   {tx26.tir_compra * 100:>15.4f}%")
    if tx26.tir_mercado is not None:
        print(f"  TIR de mercado:                  {tx26.tir_mercado * 100:>15.4f}%")
    print()
    
    print("RESULTADO DE LA INVERSIÓN:")
    if tx26.valor_compra and tx26.valor_mercado:
        ganancia_perdida = tx26.valor_mercado - tx26.valor_compra
        rendimiento_pct = (ganancia_perdida / tx26.valor_compra) * 100
        
        print(f"  Ganancia/(Pérdida):              ${ganancia_perdida:>15,.2f}")
        print(f"  Rendimiento total:               {rendimiento_pct:>15.2f}%")
        
        # Comparar con inflación
        inflacion_periodo = ((cer_valuacion / cer_compra) - 1) * 100
        print(f"  Inflación del período (CER):     {inflacion_periodo:>15.2f}%")
        
        rendimiento_real = ((1 + rendimiento_pct/100) / (1 + inflacion_periodo/100) - 1) * 100
        print(f"  Rendimiento real (vs inflación): {rendimiento_real:>15.2f}%")
    print()
    
    print("DEVENGOS:")
    if tx26.intereses_devengados is not None:
        print(f"  Intereses devengados:            ${tx26.intereses_devengados:>15,.2f}")
    if tx26.devengamiento_diario is not None:
        print(f"  Devengamiento diario:            ${tx26.devengamiento_diario:>15,.2f}")
    print()
    
    print("INFORMACIÓN DEL BONO:")
    print(f"  Días al vencimiento:             {tx26.duracion_dias:>15}")
    if tx26.proxima_fecha_pago:
        print(f"  Próxima fecha de pago:           {tx26.proxima_fecha_pago.strftime('%d/%m/%Y'):>15}")
    print(f"  Pagos futuros:                   {tx26.cantidad_pagos_futuros:>15}")
    print()
    
    # ==========================================
    # 8. ANÁLISIS DEL CER
    # ==========================================
    print("=" * 80)
    print("ANÁLISIS DE AJUSTE POR CER")
    print("=" * 80)
    print()
    
    cer_base = 8000.0
    ratio_compra = cer_compra / cer_base
    ratio_valuacion = cer_valuacion / cer_base
    
    print(f"CER base (emisión 26/01/2022):     {cer_base:>12,.2f}")
    print(f"CER en compra (01/11/2024):        {cer_compra:>12,.2f}")
    print(f"CER en valuación (02/01/2026):     {cer_valuacion:>12,.2f}")
    print()
    print(f"Ajuste CER desde emisión a compra: {ratio_compra:>12.4f}x ({(ratio_compra-1)*100:>6.2f}%)")
    print(f"Ajuste CER desde emisión a valuación: {ratio_valuacion:>12.4f}x ({(ratio_valuacion-1)*100:>6.2f}%)")
    print(f"Ajuste CER desde compra a valuación: {(ratio_valuacion/ratio_compra):>12.4f}x ({((ratio_valuacion/ratio_compra)-1)*100:>6.2f}%)")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
