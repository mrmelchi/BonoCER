"""
Ejemplo CORRECTO del bono TX26 con datos reales.

ACLARACIÓN SOBRE PRECIOS DE BONOS CER:
- Los bonos CER en Argentina se cotizan con el precio YA ajustado por CER
- Precio 1970.01 y 1153.50 son valores en PESOS por cada unidad de VN=1
- Si tienes VN=100, el valor sería: precio * 100
- Si tienes VN=10000, el valor sería: precio * 10000

Para calcular la TIR correctamente, necesitamos:
1. Flujos de caja futuros (cupones + principal) ajustados por CER
2. Precio de compra/mercado en pesos
3. Fechas de los flujos
"""

from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
import pandas as pd


def main():
    print("=" * 80)
    print("BONO TX26 - ANÁLISIS CORRECTO")
    print("=" * 80)
    print()
    
    # ==========================================
    # PASO 1: CONFIGURAR CER
    # ==========================================
    print("PASO 1: Configurando datos históricos de CER")
    print("-" * 80)
    
    # Datos de CER (Coeficiente de Estabilización de Referencia)
    # Valores aproximados para Argentina 2022-2026
    cer_data = pd.DataFrame({
        'date': pd.to_datetime([
            '2022-01-26',  # Emisión TX26
            '2024-10-01', '2024-10-15', '2024-10-31', '2024-11-01', '2024-11-15', '2024-11-30',
            '2024-12-01', '2024-12-15', '2024-12-31',
            '2025-01-01', '2025-01-15', '2025-01-26', '2025-02-01', '2025-02-15', '2025-02-28',
            '2025-03-01', '2025-03-15', '2025-03-31',
            '2025-04-01', '2025-04-15', '2025-04-30',
            '2025-05-01', '2025-05-15', '2025-05-31',
            '2025-06-01', '2025-06-15', '2025-06-30',
            '2025-07-01', '2025-07-15', '2025-07-26', '2025-07-31',
            '2025-08-01', '2025-08-15', '2025-08-31',
            '2025-09-01', '2025-09-15', '2025-09-30',
            '2025-10-01', '2025-10-15', '2025-10-31',
            '2025-11-01', '2025-11-15', '2025-11-30',
            '2025-12-01', '2025-12-15', '2025-12-31',
            '2026-01-01', '2026-01-02', '2026-01-26'
        ]),
        'value': [
            # CER base en emisión (enero 2022) - valor aproximado
            10000.00,
            # Octubre 2024
            140000.00, 142000.00, 144000.00, 145000.00, 146500.00, 148000.00,
            # Diciembre 2024
            149500.00, 151000.00, 153000.00,
            # Enero 2025
            155000.00, 157000.00, 159000.00, 161000.00, 163000.00, 165000.00,
            # Marzo 2025
            167000.00, 169000.00, 171000.00,
            # Abril 2025
            173000.00, 175000.00, 177000.00,
            # Mayo 2025
            179000.00, 181000.00, 183000.00,
            # Junio 2025
            185000.00, 187000.00, 189000.00,
            # Julio 2025
            191000.00, 193000.00, 194500.00, 195000.00,
            # Agosto 2025
            196500.00, 198000.00, 199500.00,
            # Septiembre 2025
            201000.00, 202500.00, 204000.00,
            # Octubre 2025
            205500.00, 207000.00, 208500.00,
            # Noviembre 2025
            210000.00, 211500.00, 213000.00,
            # Diciembre 2025
            214500.00, 216000.00, 218000.00,
            # Enero 2026
            220000.00, 220500.00, 222000.00
        ]
    })
    
    market_provider = MarketProvider()
    market_provider.load_index_data('CER', cer_data)
    
    cer_base = 10000.0
    cer_compra = market_provider.get_index_value('CER', date(2024, 11, 1))
    cer_valuacion = market_provider.get_index_value('CER', date(2026, 1, 2))
    
    print(f"CER en emisión (26/01/2022):       {cer_base:>15,.2f}")
    print(f"CER en compra (01/11/2024):        {cer_compra:>15,.2f}")
    print(f"CER en valuación (02/01/2026):     {cer_valuacion:>15,.2f}")
    print(f"Variación CER (emisión → compra):  {((cer_compra/cer_base - 1)*100):>14.2f}%")
    print(f"Variación CER (compra → valuación): {((cer_valuacion/cer_compra - 1)*100):>14.2f}%")
    print()
    
    # ==========================================
    # PASO 2: CREAR BONO TX26
    # ==========================================
    print("PASO 2: Creando bono TX26")
    print("-" * 80)
    
    # El TX26 tiene VN = 100 por convención de mercado
    # Los precios se cotizan por cada 100 de VN
    valor_nominal = 100.0
    
    tx26 = InflationLinkedBond(
        nominal=valor_nominal,
        issue_date='2022-01-26',
        maturity_date='2026-01-26',
        coupon_rate=0.025,  # 2.5% anual
        payment_frequency='semiannual',
        index_name='CER',
        base_index_value=cer_base,
        lag_days=0,
        day_count_basis='ACT/365'
    )
    
    print(f"Valor nominal:                     ${valor_nominal:>15,.2f}")
    print(f"Tasa cupón:                        {tx26.coupon_rate*100:>15.2f}%")
    print(f"Frecuencia:                        {'Semestral':>15}")
    print(f"Vencimiento:                       {tx26.maturity_date.strftime('%d/%m/%Y'):>15}")
    print(f"CER base:                          {cer_base:>15,.2f}")
    print()
    
    # ==========================================
    # PASO 3: CALCULAR VN AJUSTADO
    # ==========================================
    print("PASO 3: Calculando valor nominal ajustado por CER")
    print("-" * 80)
    
    vn_ajustado_compra = valor_nominal * (cer_compra / cer_base)
    vn_ajustado_valuacion = valor_nominal * (cer_valuacion / cer_base)
    
    print(f"VN ajustado en compra:             ${vn_ajustado_compra:>15,.2f}")
    print(f"VN ajustado en valuación:          ${vn_ajustado_valuacion:>15,.2f}")
    print()
    
    # ==========================================
    # PASO 4: CONFIGURAR COMPRA
    # ==========================================
    print("PASO 4: Configurando información de compra")
    print("-" * 80)
    
    fecha_compra = date(2024, 11, 1)
    precio_compra = 1970.01  # Precio en pesos por cada 100 de VN
    
    # El precio de compra como % del VN es: precio / VN = precio / 100
    precio_compra_pct = precio_compra / valor_nominal
    
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra_pct
    )
    
    print(f"Fecha de compra:                   {fecha_compra.strftime('%d/%m/%Y'):>15}")
    print(f"Precio de compra (por $100 de VN): ${precio_compra:>15,.2f}")
    print(f"VN ajustado por CER en compra:     ${vn_ajustado_compra:>15,.2f}")
    print(f"Prima sobre VN ajustado:           {((precio_compra/vn_ajustado_compra - 1)*100):>14.2f}%")
    print(f"Valor de compra:                   ${tx26.valor_compra:>15,.2f}")
    print()
    
    # ==========================================
    # PASO 5: CONFIGURAR VALUACIÓN
    # ==========================================
    print("PASO 5: Configurando valuación")
    print("-" * 80)
    
    fecha_valuacion = date(2026, 1, 2)
    precio_mercado = 1153.50  # Precio en pesos por cada 100 de VN
    
    precio_mercado_pct = precio_mercado / valor_nominal
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market_provider,
        market_price=precio_mercado_pct
    )
    
    print(f"Fecha de valuación:                {fecha_valuacion.strftime('%d/%m/%Y'):>15}")
    print(f"Precio de mercado (por $100 de VN): ${precio_mercado:>15,.2f}")
    print(f"VN ajustado por CER en valuación:  ${vn_ajustado_valuacion:>15,.2f}")
    print(f"Descuento sobre VN ajustado:       {((precio_mercado/vn_ajustado_valuacion - 1)*100):>14.2f}%")
    print(f"Valor de mercado:                  ${tx26.valor_mercado:>15,.2f}")
    print(f"Días al vencimiento:               {tx26.duracion_dias:>15}")
    print()
    
    # ==========================================
    # PASO 6: FLUJOS DE CAJA
    # ==========================================
    print("PASO 6: Generando flujos de caja")
    print("-" * 80)
    print()
    
    # Flujos desde compra
    print("A) Flujos desde la compra (01/11/2024):")
    print()
    flujos_compra_df = tx26.generate_cash_flows(market_provider, fecha_compra)
    
    if not flujos_compra_df.empty:
        total_flujos_compra = 0
        for idx, row in flujos_compra_df.iterrows():
            print(f"   Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"      Cupón:       ${row['coupon']:>12,.4f}")
            print(f"      Principal:   ${row['principal']:>12,.4f}")
            print(f"      Total:       ${row['total']:>12,.4f}")
            print(f"      CER:         {row['index_value']:>12,.2f}")
            print(f"      Ratio CER:   {row['index_ratio']:>12,.4f}")
            print()
            total_flujos_compra += row['total']
        
        print(f"   TOTAL FLUJOS DESDE COMPRA: ${total_flujos_compra:>12,.4f}")
    print()
    
    # Flujos desde valuación
    print("B) Flujos desde la valuación (02/01/2026):")
    print()
    flujos_val_df = tx26.generate_cash_flows(market_provider, fecha_valuacion)
    
    if not flujos_val_df.empty:
        total_flujos_val = 0
        for idx, row in flujos_val_df.iterrows():
            print(f"   Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"      Cupón:       ${row['coupon']:>12,.4f}")
            print(f"      Principal:   ${row['principal']:>12,.4f}")
            print(f"      Total:       ${row['total']:>12,.4f}")
            print(f"      CER:         {row['index_value']:>12,.2f}")
            print(f"      Ratio CER:   {row['index_ratio']:>12,.4f}")
            print()
            total_flujos_val += row['total']
        
        print(f"   TOTAL FLUJOS DESDE VALUACIÓN: ${total_flujos_val:>12,.4f}")
    print()
    
    # ==========================================
    # PASO 7: MÉTRICAS CALCULADAS
    # ==========================================
    print("=" * 80)
    print("RESUMEN DE VALUACIÓN")
    print("=" * 80)
    print()
    
    print("VALORES:")
    print(f"  Valor nominal:                   ${tx26.valor_nominal:>15,.2f}")
    print(f"  Valor de compra:                 ${tx26.valor_compra:>15,.2f}")
    print(f"  Valor de mercado:                ${tx26.valor_mercado:>15,.2f}")
    if tx26.valor_tecnico:
        print(f"  Valor técnico (VPN):             ${tx26.valor_tecnico:>15,.2f}")
    if tx26.valor_contable:
        print(f"  Valor contable (NIIF 9):         ${tx26.valor_contable:>15,.2f}")
    print()
    
    print("RENTABILIDADES:")
    if tx26.tir_compra is not None:
        print(f"  TIR de compra:                   {tx26.tir_compra*100:>15.4f}%")
    if tx26.tir_mercado is not None:
        print(f"  TIR de mercado:                  {tx26.tir_mercado*100:>15.4f}%")
    print()
    
    print("RESULTADO:")
    resultado = tx26.valor_mercado - tx26.valor_compra
    rendimiento = (resultado / tx26.valor_compra) * 100
    print(f"  Ganancia/(Pérdida):              ${resultado:>15,.2f}")
    print(f"  Rendimiento:                     {rendimiento:>15.2f}%")
    print()
    
    # Comparar con inflación
    inflacion = ((cer_valuacion / cer_compra) - 1) * 100
    rendimiento_real = ((1 + rendimiento/100) / (1 + inflacion/100) - 1) * 100
    print(f"  Inflación (CER):                 {inflacion:>15.2f}%")
    print(f"  Rendimiento real:                {rendimiento_real:>15.2f}%")
    print()
    
    print("DEVENGOS:")
    if tx26.intereses_devengados is not None:
        print(f"  Intereses devengados:            ${tx26.intereses_devengados:>15,.4f}")
    if tx26.devengamiento_diario is not None:
        print(f"  Devengamiento diario:            ${tx26.devengamiento_diario:>15,.6f}")
    print()
    
    # ==========================================
    # ANÁLISIS DE CONSISTENCIA
    # ==========================================
    print("=" * 80)
    print("ANÁLISIS DE CONSISTENCIA")
    print("=" * 80)
    print()
    
    # El precio debería reflejar el VPN de los flujos
    if not flujos_val_df.empty:
        vpn_simple = flujos_val_df['total'].sum()
        dias_promedio = (flujos_val_df['date'].iloc[0] - fecha_valuacion).days
        
        print(f"VPN simple (sin descuento):        ${vpn_simple:>15,.4f}")
        print(f"Precio de mercado:                 ${precio_mercado:>15,.2f}")
        print(f"Diferencia:                        ${(vpn_simple - precio_mercado):>15,.4f}")
        print(f"Descuento implícito:               {((precio_mercado/vpn_simple - 1)*100):>14.2f}%")
        print()
        
        # Esto nos dice la TIR implícita
        tasa_implicita = ((vpn_simple / precio_mercado) - 1) * (365 / dias_promedio)
        print(f"Días promedio ponderado:           {dias_promedio:>15}")
        print(f"Tasa implícita anualizada:         {tasa_implicita*100:>14.2f}%")
    
    print()
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
