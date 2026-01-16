"""
Ejemplo completo del bono TX26 con flujos de fondos reales.

Características del TX26:
- Bono vinculado a CER (inflación)
- Vencimiento: 26 de enero de 2026
- Tasa cupón: 2.5% anual
- Pagos: semestrales
- Nominal: 100
"""

from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
from niif_valuation.calendars import CalendarManager
import pandas as pd


def main():
    print("=" * 80)
    print("EJEMPLO BONO TX26 - FLUJOS DE FONDOS REALES")
    print("=" * 80)
    print()
    
    # ==========================================
    # 1. CONFIGURAR DATOS DE MERCADO (CER)
    # ==========================================
    print("1. Configurando datos de mercado (CER)...")
    
    # Datos históricos de CER (valores aproximados reales)
    # El TX26 tiene VN=100 pero se cotiza ajustado por CER
    # Si el precio es 1970.01 en nov/24, eso incluye el ajuste por CER
    # CER base del bono (emisión 2022): asumimos ~8000
    cer_data = pd.DataFrame({
        'date': pd.to_datetime([
            '2022-01-26',  # Emisión
            '2024-01-01', '2024-02-01', '2024-03-01', '2024-04-01',
            '2024-05-01', '2024-06-01', '2024-07-01', '2024-08-01',
            '2024-09-01', '2024-10-01', '2024-11-01', '2024-12-01',
            '2025-01-01', '2025-01-26', '2025-02-01', '2025-03-01', 
            '2025-04-01', '2025-05-01', '2025-06-01', '2025-07-01', 
            '2025-07-26', '2025-08-01', '2025-09-01', '2025-10-01', 
            '2025-11-01', '2025-12-01', '2026-01-01', '2026-01-02', 
            '2026-01-26'
        ]),
        'value': [
            8000.00,  # CER base en emisión
            10200.00, 10600.00, 11050.00, 11550.00,  # 2024
            12100.00, 12700.00, 13400.00, 14150.00,
            14950.00, 15800.00, 16700.00, 17700.00,
            18800.00, 19700.00, 20700.00, 21800.00,  # 2025
            23000.00, 24300.00, 25700.00, 27200.00,
            28800.00, 30500.00, 32300.00, 34200.00,
            36200.00, 38300.00, 40500.00, 42800.00,  # 2026
            43500.00
        ]
    })
    
    # Crear market provider
    market_provider = MarketProvider()
    market_provider.load_index_data('CER', cer_data)
    
    print(f"   ✓ CER en 01/11/2024: {market_provider.get_index_value('CER', date(2024, 11, 1)):.2f}")
    print(f"   ✓ CER en 02/01/2026: {market_provider.get_index_value('CER', date(2026, 1, 2)):.2f}")
    print()
    
    # ==========================================
    # 2. CREAR BONO TX26
    # ==========================================
    print("2. Creando bono TX26...")
    
    tx26 = InflationLinkedBond(
        nominal=100.0,              # Valor nominal 100
        issue_date='2022-01-26',    # Fecha de emisión
        maturity_date='2026-01-26', # Vencimiento
        coupon_rate=0.025,          # 2.5% anual
        payment_frequency='semiannual',  # Pagos semestrales
        index_name='CER',
        base_index_value=None,      # Se tomará del mercado
        lag_days=0,                 # Sin lag para simplificar
        day_count_basis='ACT/365'
    )
    
    print(f"   ✓ Nominal: ${tx26.nominal}")
    print(f"   ✓ Tasa cupón: {tx26.coupon_rate * 100}% anual")
    print(f"   ✓ Vencimiento: {tx26.maturity_date}")
    print(f"   ✓ Frecuencia: {tx26.payment_frequency}")
    print()
    
    # ==========================================
    # 3. CONFIGURAR INFORMACIÓN DE COMPRA
    # ==========================================
    print("3. Configurando información de compra...")
    
    precio_compra_porcentual = 1970.01 / 100  # Precio como % del nominal
    fecha_compra = date(2024, 11, 1)
    
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra_porcentual
    )
    
    print(f"   ✓ Fecha de compra: {fecha_compra}")
    print(f"   ✓ Precio de compra: ${precio_compra_porcentual * 100:.2f}% del nominal")
    print(f"   ✓ Valor de compra: ${tx26.valor_compra:.2f}")
    print()
    
    # ==========================================
    # 4. CONFIGURAR CONTEXTO DE VALUACIÓN
    # ==========================================
    print("4. Configurando contexto de valuación al 02/01/2026...")
    
    precio_mercado_porcentual = 1153.50 / 100  # Precio como % del nominal
    fecha_valuacion = date(2026, 1, 2)
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market_provider,
        market_price=precio_mercado_porcentual
    )
    
    print(f"   ✓ Fecha de valuación: {fecha_valuacion}")
    print(f"   ✓ Precio de mercado: ${precio_mercado_porcentual * 100:.2f}% del nominal")
    print(f"   ✓ Valor de mercado: ${tx26.valor_mercado:.2f}")
    print()
    
    # ==========================================
    # 5. GENERAR FLUJOS DE CAJA
    # ==========================================
    print("5. Generando flujos de caja futuros desde la fecha de valuación...")
    print()
    
    flujos_df = tx26.generate_cash_flows(market_provider, fecha_valuacion)
    
    if not flujos_df.empty:
        print("FLUJOS DE CAJA PROYECTADOS:")
        print("-" * 100)
        
        for idx, row in flujos_df.iterrows():
            print(f"Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"  - Cupón:     ${row['coupon']:>12,.2f}")
            print(f"  - Principal: ${row['principal']:>12,.2f}")
            print(f"  - Total:     ${row['total']:>12,.2f}")
            print(f"  - Ratio CER: {row['index_ratio']:>12.6f}")
            print(f"  - Valor CER: {row['index_value']:>12,.2f}")
            print("-" * 100)
        
        print()
        print(f"TOTAL FLUJOS FUTUROS: ${flujos_df['total'].sum():,.2f}")
    else:
        print("   ⚠ No hay flujos futuros desde la fecha de valuación")
    
    print()
    
    # ==========================================
    # 6. GENERAR FLUJOS DESDE FECHA DE COMPRA
    # ==========================================
    print("6. Generando flujos de caja desde la fecha de compra...")
    print()
    
    flujos_compra_df = tx26.generate_cash_flows(market_provider, fecha_compra)
    
    if not flujos_compra_df.empty:
        print("FLUJOS DE CAJA DESDE COMPRA (01/11/2024):")
        print("-" * 100)
        
        for idx, row in flujos_compra_df.iterrows():
            print(f"Fecha: {row['date'].strftime('%d/%m/%Y')}")
            print(f"  - Cupón:     ${row['coupon']:>12,.2f}")
            print(f"  - Principal: ${row['principal']:>12,.2f}")
            print(f"  - Total:     ${row['total']:>12,.2f}")
            print("-" * 100)
        
        print()
        print(f"TOTAL FLUJOS DESDE COMPRA: ${flujos_compra_df['total'].sum():,.2f}")
    
    print()
    
    # ==========================================
    # 7. CALCULAR MÉTRICAS CLAVE
    # ==========================================
    print("7. Calculando métricas clave...")
    print()
    
    print("=" * 80)
    print("RESUMEN DE VALUACIÓN - TX26")
    print("=" * 80)
    print()
    
    print("VALORES:")
    print(f"  • Valor nominal:          ${tx26.valor_nominal:>15,.2f}")
    print(f"  • Valor de compra:        ${tx26.valor_compra:>15,.2f}")
    print(f"  • Valor de mercado:       ${tx26.valor_mercado:>15,.2f}")
    print(f"  • Valor técnico (VPN):    ${tx26.valor_tecnico:>15,.2f}" if tx26.valor_tecnico else "  • Valor técnico (VPN):    No disponible")
    print(f"  • Valor contable (NIIF9): ${tx26.valor_contable:>15,.2f}" if tx26.valor_contable else "  • Valor contable (NIIF9): No disponible")
    print()
    
    print("RENTABILIDADES:")
    if tx26.tir_compra is not None:
        print(f"  • TIR de compra:          {tx26.tir_compra * 100:>15.4f}%")
    else:
        print("  • TIR de compra:          No disponible")
    
    if tx26.tir_mercado is not None:
        print(f"  • TIR de mercado:         {tx26.tir_mercado * 100:>15.4f}%")
    else:
        print("  • TIR de mercado:         No disponible")
    print()
    
    print("RESULTADOS:")
    if tx26.valor_compra and tx26.valor_mercado:
        resultado_mtm = tx26.valor_mercado - tx26.valor_compra
        print(f"  • Resultado MTM:          ${resultado_mtm:>15,.2f}")
        print(f"  • Rendimiento total:      {(resultado_mtm / tx26.valor_compra * 100):>15.2f}%")
    print()
    
    print("DEVENGOS:")
    if tx26.intereses_devengados is not None:
        print(f"  • Intereses devengados:   ${tx26.intereses_devengados:>15,.2f}")
    if tx26.devengamiento_diario is not None:
        print(f"  • Devengamiento diario:   ${tx26.devengamiento_diario:>15,.2f}")
    print()
    
    print("INFORMACIÓN ADICIONAL:")
    if tx26.duracion_dias is not None:
        print(f"  • Días al vencimiento:    {tx26.duracion_dias:>15} días")
    if tx26.proxima_fecha_pago:
        print(f"  • Próxima fecha de pago:  {tx26.proxima_fecha_pago.strftime('%d/%m/%Y'):>15}")
    if tx26.cantidad_pagos_futuros is not None:
        print(f"  • Pagos futuros:          {tx26.cantidad_pagos_futuros:>15}")
    print()
    
    # ==========================================
    # 8. ANÁLISIS DE SENSIBILIDAD CER
    # ==========================================
    print("=" * 80)
    print("8. ANÁLISIS DE SENSIBILIDAD - IMPACTO DEL CER")
    print("=" * 80)
    print()
    
    cer_actual = market_provider.get_index_value('CER', fecha_valuacion)
    cer_compra = market_provider.get_index_value('CER', fecha_compra)
    
    print(f"CER en fecha de compra (01/11/2024):  {cer_compra:>12,.2f}")
    print(f"CER en fecha de valuación (02/01/2026): {cer_actual:>12,.2f}")
    print(f"Variación del CER:                     {((cer_actual / cer_compra - 1) * 100):>12.2f}%")
    print()
    
    # ==========================================
    # 9. EXPORTAR DATOS
    # ==========================================
    print("=" * 80)
    print("9. Exportando resultados...")
    print("=" * 80)
    print()
    
    # Exportar flujos de caja
    if not flujos_df.empty:
        flujos_df.to_csv('tx26_flujos_futuros.csv', index=False)
        print(f"   ✓ Flujos futuros guardados en: tx26_flujos_futuros.csv")
    
    if not flujos_compra_df.empty:
        flujos_compra_df.to_csv('tx26_flujos_completos.csv', index=False)
        print(f"   ✓ Flujos completos guardados en: tx26_flujos_completos.csv")
    
    # Crear resumen
    resumen = {
        'Fecha de valuación': fecha_valuacion.strftime('%d/%m/%Y'),
        'Fecha de compra': fecha_compra.strftime('%d/%m/%Y'),
        'Valor nominal': tx26.valor_nominal,
        'Valor de compra': tx26.valor_compra,
        'Valor de mercado': tx26.valor_mercado,
        'Valor técnico': tx26.valor_tecnico,
        'Valor contable': tx26.valor_contable,
        'TIR de compra (%)': tx26.tir_compra * 100 if tx26.tir_compra else None,
        'TIR de mercado (%)': tx26.tir_mercado * 100 if tx26.tir_mercado else None,
        'Intereses devengados': tx26.intereses_devengados,
        'Días al vencimiento': tx26.duracion_dias,
        'Pagos futuros': tx26.cantidad_pagos_futuros,
        'CER compra': cer_compra,
        'CER valuación': cer_actual,
        'Variación CER (%)': (cer_actual / cer_compra - 1) * 100
    }
    
    resumen_df = pd.DataFrame([resumen])
    resumen_df.to_csv('tx26_resumen.csv', index=False)
    print(f"   ✓ Resumen guardado en: tx26_resumen.csv")
    print()
    
    print("=" * 80)
    print("¡ANÁLISIS COMPLETO!")
    print("=" * 80)


if __name__ == '__main__':
    main()
