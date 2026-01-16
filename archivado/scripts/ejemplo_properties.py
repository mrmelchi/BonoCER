"""
Ejemplo de uso de @property en clases de bonos
Demuestra el acceso a atributos calculados: TIR, valores, devengamiento, etc.
"""

from datetime import date, timedelta
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    FixedRateBond,
    InflationLinkedBond,
    DualBond
)


def ejemplo_1_bono_fijo_con_properties():
    """
    Ejemplo 1: Bono de tasa fija con acceso a propiedades calculadas.
    """
    print("=" * 80)
    print("EJEMPLO 1: BONO TASA FIJA - Propiedades Calculadas")
    print("=" * 80)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear bono
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2026-01-01',
        coupon_rate=0.15,  # 15% anual
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    print(f"\n{'Características del Bono':^80}")
    print("-" * 80)
    print(f"Valor Nominal:        ${bono.valor_nominal:>15,.2f}")
    print(f"Tasa Cupon:          {bono.coupon_rate:>15.2%}")
    print(f"Frecuencia:          {bono.payment_frequency:>15}")
    print(f"Fecha Emision:       {bono.issue_date}")
    print(f"Fecha Vencimiento:   {bono.maturity_date}")
    
    # Configurar información de compra
    fecha_compra = date(2024, 6, 15)
    precio_compra = 0.98  # 98% del nominal
    
    bono.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra
    )
    
    print(f"\n{'Informacion de Compra':^80}")
    print("-" * 80)
    print(f"Fecha de Compra:     {bono.purchase_date}")
    print(f"Precio de Compra:    {bono.purchase_price:>15.2%} del nominal")
    print(f"Valor de Compra:     ${bono.valor_compra:>15,.2f}")
    
    # Configurar contexto de valuación
    fecha_valuacion = date(2025, 3, 15)
    precio_mercado = 1.05  # 105% del nominal
    
    bono.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market,
        market_price=precio_mercado
    )
    
    print(f"\n{'Valuacion al {}'.format(fecha_valuacion):^80}")
    print("-" * 80)
    print(f"Fecha de Valuacion:  {bono.valuation_date}")
    print(f"Precio de Mercado:   {bono.market_price:>15.2%} del nominal")
    print(f"Valor de Mercado:    ${bono.valor_mercado:>15,.2f}")
    print(f"Valor Contable:      ${bono.valor_contable:>15,.2f}  (aproximado)")
    print(f"Valor Tecnico:       ${bono.valor_tecnico:>15,.2f}")
    
    print(f"\n{'Tasas de Retorno':^80}")
    print("-" * 80)
    tir_compra = bono.tir_compra
    tir_mercado = bono.tir_mercado
    
    if tir_compra:
        print(f"TIR de Compra:       {tir_compra:>15.2%}")
    else:
        print(f"TIR de Compra:       {'N/A':>15}")
    
    if tir_mercado:
        print(f"TIR de Mercado:      {tir_mercado:>15.2%}")
    else:
        print(f"TIR de Mercado:      {'N/A':>15}")
    
    print(f"\n{'Devengamiento':^80}")
    print("-" * 80)
    print(f"Intereses Devengados: ${bono.intereses_devengados:>14,.2f}")
    print(f"Devengamiento Diario: ${bono.devengamiento_diario:>14,.2f} por dia")
    
    print(f"\n{'Informacion Temporal':^80}")
    print("-" * 80)
    print(f"Duracion (dias):     {bono.duracion_dias:>15,} dias")
    print(f"Proxima Fecha Pago:  {bono.proxima_fecha_pago}")
    print(f"Pagos Futuros:       {bono.cantidad_pagos_futuros:>15} pagos")
    
    # Calcular P&L
    if bono.valor_mercado and bono.valor_compra:
        ganancia = bono.valor_mercado - bono.valor_compra
        rendimiento = ganancia / bono.valor_compra
        
        print(f"\n{'Resultados (Mark-to-Market)':^80}")
        print("-" * 80)
        print(f"Ganancia/Perdida:    ${ganancia:>15,.2f}")
        print(f"Rendimiento:         {rendimiento:>15.2%}")
    
    print()


def ejemplo_2_bono_cer_con_properties():
    """
    Ejemplo 2: Bono CER con propiedades calculadas.
    """
    print("=" * 80)
    print("EJEMPLO 2: BONO CER - Propiedades con Ajuste por Inflacion")
    print("=" * 80)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear serie CER
    market.create_synthetic_series(
        index_name='CER',
        start_date='2024-01-01',
        end_date='2026-12-31',
        initial_value=1000.0,
        growth_rate=0.30  # 30% anual
    )
    
    # Crear bono CER
    bono_cer = InflationLinkedBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2026-01-01',
        coupon_rate=0.05,  # 5% + CER
        payment_frequency='quarterly',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business'
    )
    
    print(f"\n{'Caracteristicas del Bono CER':^80}")
    print("-" * 80)
    print(f"Valor Nominal:       ${bono_cer.valor_nominal:>15,.2f}")
    print(f"Tasa (+ CER):        {bono_cer.coupon_rate:>15.2%}")
    print(f"Frecuencia:          {bono_cer.payment_frequency:>15}")
    print(f"Lag Days:            {bono_cer.lag_days:>15} dias habiles")
    
    # Configurar compra y valuación
    fecha_compra = date(2024, 6, 15)
    precio_compra = 0.97
    
    bono_cer.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra
    )
    
    fecha_valuacion = date(2025, 3, 15)
    precio_mercado = 1.08
    
    bono_cer.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market,
        market_price=precio_mercado
    )
    
    print(f"\n{'Valuacion':^80}")
    print("-" * 80)
    print(f"Valor de Compra:     ${bono_cer.valor_compra:>15,.2f}")
    print(f"Valor de Mercado:    ${bono_cer.valor_mercado:>15,.2f}")
    print(f"Valor Contable:      ${bono_cer.valor_contable:>15,.2f}")
    
    print(f"\n{'TIR y Devengamiento':^80}")
    print("-" * 80)
    
    if bono_cer.tir_compra:
        print(f"TIR de Compra:       {bono_cer.tir_compra:>15.2%}")
    if bono_cer.tir_mercado:
        print(f"TIR de Mercado:      {bono_cer.tir_mercado:>15.2%}")
    
    print(f"Intereses Devengados: ${bono_cer.intereses_devengados:>14,.2f}")
    print(f"Devengamiento Diario: ${bono_cer.devengamiento_diario:>14,.2f}")
    
    print()


def ejemplo_3_comparacion_bonos():
    """
    Ejemplo 3: Comparación de múltiples bonos usando propiedades.
    """
    print("=" * 80)
    print("EJEMPLO 3: COMPARACION DE BONOS")
    print("=" * 80)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    market.create_synthetic_series('CER', '2024-01-01', '2027-12-31', 1000.0, growth_rate=0.25)
    market.create_synthetic_series('USD_OFICIAL', '2024-01-01', '2027-12-31', 350.0, growth_rate=0.40)
    
    fecha_valuacion = date(2025, 6, 1)
    
    # Crear 3 bonos diferentes
    bonos = []
    
    # Bono 1: Tasa Fija
    bono1 = FixedRateBond(
        nominal=100_000,
        issue_date='2024-06-01',
        maturity_date='2027-06-01',
        coupon_rate=0.20,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    bono1.set_purchase_info(date(2024, 7, 1), 0.95)
    bono1.set_valuation_context(fecha_valuacion, market, 1.10)
    bonos.append(('BONO FIJO 20%', bono1))
    
    # Bono 2: CER
    bono2 = InflationLinkedBond(
        nominal=100_000,
        issue_date='2024-06-01',
        maturity_date='2027-06-01',
        coupon_rate=0.05,
        payment_frequency='quarterly',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10
    )
    bono2.set_purchase_info(date(2024, 7, 1), 0.98)
    bono2.set_valuation_context(fecha_valuacion, market, 1.15)
    bonos.append(('BONO CER + 5%', bono2))
    
    # Bono 3: Dual
    bono3 = DualBond(
        nominal=100_000,
        issue_date='2024-06-01',
        maturity_date='2027-06-01',
        coupon_rate=0.03,
        payment_frequency='quarterly',
        cer_index_name='CER',
        usd_index_name='USD_OFICIAL',
        calendar_manager=calendar,
        cer_lag_days=10,
        usd_lag_days=10
    )
    bono3.set_purchase_info(date(2024, 7, 1), 0.92)
    bono3.set_valuation_context(fecha_valuacion, market, 1.22)
    bonos.append(('BONO DUAL', bono3))
    
    # Imprimir tabla comparativa
    print(f"\n{'Fecha de Valuacion: ' + str(fecha_valuacion):^80}")
    print("-" * 80)
    print(f"{'Bono':<20} {'Compra':>12} {'Mercado':>12} {'P&L':>12} {'TIR Compra':>12} {'TIR Mercado':>12}")
    print("-" * 80)
    
    for nombre, bono in bonos:
        compra = bono.valor_compra if bono.valor_compra else 0
        mercado = bono.valor_mercado if bono.valor_mercado else 0
        ganancia = mercado - compra if compra and mercado else 0
        tir_c = bono.tir_compra if bono.tir_compra else 0
        tir_m = bono.tir_mercado if bono.tir_mercado else 0
        
        print(f"{nombre:<20} ${compra:>10,.0f} ${mercado:>10,.0f} ${ganancia:>10,.0f} {tir_c:>11.2%} {tir_m:>11.2%}")
    
    print()
    
    # Detalles de devengamiento
    print(f"\n{'Devengamiento Diario por Bono':^80}")
    print("-" * 80)
    print(f"{'Bono':<20} {'Devengado':>15} {'Diario':>15} {'Dias Rest.':>15}")
    print("-" * 80)
    
    for nombre, bono in bonos:
        devengado = bono.intereses_devengados if bono.intereses_devengados else 0
        diario = bono.devengamiento_diario if bono.devengamiento_diario else 0
        dias = bono.duracion_dias if bono.duracion_dias else 0
        
        print(f"{nombre:<20} ${devengado:>13,.2f} ${diario:>13,.2f} {dias:>14,} dias")
    
    print()


def ejemplo_4_tracking_temporal():
    """
    Ejemplo 4: Tracking temporal de un bono en diferentes fechas.
    """
    print("=" * 80)
    print("EJEMPLO 4: TRACKING TEMPORAL - Evolucion del Bono")
    print("=" * 80)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear bono
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.12,
        payment_frequency='quarterly',
        calendar_manager=calendar
    )
    
    # Compra
    bono.set_purchase_info(date(2024, 3, 1), 0.96)
    
    print(f"\n{'Bono: Tasa Fija 12% - Trimestral':^80}")
    print(f"{'Compra: 01/03/2024 a 96%':^80}")
    print("-" * 80)
    print(f"{'Fecha':<12} {'Precio Mkt':>12} {'Valor Mkt':>14} {'Devengado':>14} {'TIR Mkt':>10} {'Dias':>8}")
    print("-" * 80)
    
    # Simular evolución en el tiempo
    fechas_valuacion = [
        (date(2024, 6, 1), 0.98),
        (date(2024, 9, 1), 1.00),
        (date(2024, 12, 1), 1.03),
        (date(2025, 3, 1), 1.05),
        (date(2025, 6, 1), 1.08),
        (date(2025, 9, 1), 1.06)
    ]
    
    for fecha, precio in fechas_valuacion:
        bono.set_valuation_context(fecha, market, precio)
        
        valor_mkt = bono.valor_mercado if bono.valor_mercado else 0
        devengado = bono.intereses_devengados if bono.intereses_devengados else 0
        tir = bono.tir_mercado if bono.tir_mercado else 0
        dias = bono.duracion_dias if bono.duracion_dias else 0
        
        print(f"{fecha.strftime('%d/%m/%Y'):<12} {precio:>11.2%} ${valor_mkt:>12,.0f} ${devengado:>12,.2f} {tir:>9.2%} {dias:>7,}")
    
    print()


def ejemplo_5_todos_los_properties():
    """
    Ejemplo 5: Lista completa de todos los @property disponibles.
    """
    print("=" * 80)
    print("EJEMPLO 5: TODOS LOS @PROPERTY DISPONIBLES")
    print("=" * 80)
    
    # Setup completo
    calendar = CalendarManager(holidays=[])
    market = MarketProvider(calendar_manager=calendar)
    market.create_synthetic_series('CER', '2024-01-01', '2026-12-31', 1000.0, growth_rate=0.30)
    
    # Crear y configurar bono
    bono = InflationLinkedBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2026-01-01',
        coupon_rate=0.08,
        payment_frequency='semiannual',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10
    )
    
    bono.set_purchase_info(date(2024, 6, 1), 0.97)
    bono.set_valuation_context(date(2025, 3, 15), market, 1.09)
    
    print("\n" + "PROPIEDADES DE ACCESO".center(80))
    print("-" * 80)
    print(f"purchase_date:           {bono.purchase_date}")
    print(f"purchase_price:          {bono.purchase_price}")
    print(f"valuation_date:          {bono.valuation_date}")
    print(f"market_price:            {bono.market_price}")
    print(f"valor_nominal:           ${bono.valor_nominal:,.2f}")
    
    print("\n" + "VALORES CALCULADOS".center(80))
    print("-" * 80)
    print(f"valor_compra:            ${bono.valor_compra:,.2f}" if bono.valor_compra else "valor_compra:            N/A")
    print(f"valor_mercado:           ${bono.valor_mercado:,.2f}" if bono.valor_mercado else "valor_mercado:           N/A")
    print(f"valor_contable:          ${bono.valor_contable:,.2f}" if bono.valor_contable else "valor_contable:          N/A")
    print(f"valor_tecnico:           ${bono.valor_tecnico:,.2f}" if bono.valor_tecnico else "valor_tecnico:           N/A")
    
    print("\n" + "TASAS DE RETORNO".center(80))
    print("-" * 80)
    print(f"tir_compra:              {bono.tir_compra:.4%}" if bono.tir_compra else "tir_compra:              N/A")
    print(f"tir_mercado:             {bono.tir_mercado:.4%}" if bono.tir_mercado else "tir_mercado:             N/A")
    
    print("\n" + "DEVENGAMIENTO".center(80))
    print("-" * 80)
    print(f"intereses_devengados:    ${bono.intereses_devengados:,.2f}" if bono.intereses_devengados else "intereses_devengados:    N/A")
    print(f"devengamiento_diario:    ${bono.devengamiento_diario:,.2f}" if bono.devengamiento_diario else "devengamiento_diario:    N/A")
    
    print("\n" + "INFORMACION TEMPORAL".center(80))
    print("-" * 80)
    print(f"duracion_dias:           {bono.duracion_dias:,} dias" if bono.duracion_dias else "duracion_dias:           N/A")
    print(f"proxima_fecha_pago:      {bono.proxima_fecha_pago}" if bono.proxima_fecha_pago else "proxima_fecha_pago:      N/A")
    print(f"cantidad_pagos_futuros:  {bono.cantidad_pagos_futuros}" if bono.cantidad_pagos_futuros else "cantidad_pagos_futuros:  N/A")
    
    print()


if __name__ == '__main__':
    ejemplo_1_bono_fijo_con_properties()
    print("\n" * 2)
    
    ejemplo_2_bono_cer_con_properties()
    print("\n" * 2)
    
    ejemplo_3_comparacion_bonos()
    print("\n" * 2)
    
    ejemplo_4_tracking_temporal()
    print("\n" * 2)
    
    ejemplo_5_todos_los_properties()
    
    print("=" * 80)
    print("TODOS LOS EJEMPLOS COMPLETADOS")
    print("=" * 80)
    print("\nPropiedades @property implementadas:")
    print("  - Acceso a atributos: purchase_date, purchase_price, valuation_date, market_price")
    print("  - Valores: valor_nominal, valor_compra, valor_mercado, valor_contable, valor_tecnico")
    print("  - Tasas: tir_compra, tir_mercado")
    print("  - Devengamiento: intereses_devengados, devengamiento_diario")
    print("  - Temporal: duracion_dias, proxima_fecha_pago, cantidad_pagos_futuros")
    print()
