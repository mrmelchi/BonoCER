"""
Test de propiedades @property en clases de bonos
Verifica que todas las propiedades funcionan correctamente
"""

from datetime import date
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    FixedRateBond,
    InflationLinkedBond,
    DualBond
)


def test_properties_basicas():
    """Test de propiedades básicas de acceso."""
    print("\n[TEST 1] Propiedades de Acceso")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.12,
        payment_frequency='quarterly',
        calendar_manager=calendar
    )
    
    # Sin configurar nada
    assert bono.purchase_date is None, "purchase_date debe ser None"
    assert bono.purchase_price is None, "purchase_price debe ser None"
    assert bono.valuation_date is None, "valuation_date debe ser None"
    assert bono.market_price is None, "market_price debe ser None"
    assert bono.valor_nominal == 100_000, "valor_nominal debe ser 100,000"
    
    # Configurar compra
    bono.set_purchase_info(date(2024, 6, 1), 0.98)
    assert bono.purchase_date == date(2024, 6, 1), "purchase_date mal configurado"
    assert bono.purchase_price == 0.98, "purchase_price mal configurado"
    
    # Configurar valuación
    bono.set_valuation_context(date(2025, 3, 15), market, 1.05)
    assert bono.valuation_date == date(2025, 3, 15), "valuation_date mal configurado"
    assert bono.market_price == 1.05, "market_price mal configurado"
    
    print("✅ Propiedades de acceso funcionan correctamente")


def test_valores_calculados():
    """Test de valores calculados."""
    print("\n[TEST 2] Valores Calculados")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.15,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    # Sin configurar
    assert bono.valor_compra is None, "valor_compra debe ser None sin configurar"
    assert bono.valor_mercado is None, "valor_mercado debe ser None sin configurar"
    
    # Configurar
    bono.set_purchase_info(date(2024, 6, 1), 0.98)
    bono.set_valuation_context(date(2025, 3, 15), market, 1.05)
    
    # Verificar cálculos
    assert bono.valor_compra == 98_000, f"valor_compra incorrecto: {bono.valor_compra}"
    assert bono.valor_mercado == 105_000, f"valor_mercado incorrecto: {bono.valor_mercado}"
    assert bono.valor_contable is not None, "valor_contable debe calcularse"
    assert 98_000 <= bono.valor_contable <= 100_000, "valor_contable fuera de rango esperado"
    
    print(f"  valor_compra:   ${bono.valor_compra:>10,.2f}")
    print(f"  valor_mercado:  ${bono.valor_mercado:>10,.2f}")
    print(f"  valor_contable: ${bono.valor_contable:>10,.2f}")
    print(f"  valor_tecnico:  ${bono.valor_tecnico:>10,.2f}" if bono.valor_tecnico else "  valor_tecnico:  N/A")
    print("✅ Valores calculados correctamente")


def test_tir():
    """Test de cálculo de TIR."""
    print("\n[TEST 3] Tasas de Retorno (TIR)")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.15,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    # Sin configurar
    assert bono.tir_compra is None, "tir_compra debe ser None sin configurar"
    assert bono.tir_mercado is None, "tir_mercado debe ser None sin configurar"
    
    # Configurar
    bono.set_purchase_info(date(2024, 6, 1), 0.98)
    bono.set_valuation_context(date(2025, 3, 15), market, 1.05)
    
    # Verificar TIR
    assert bono.tir_compra is not None, "tir_compra debe calcularse"
    assert bono.tir_mercado is not None, "tir_mercado debe calcularse"
    assert isinstance(bono.tir_compra, float), "tir_compra debe ser float"
    assert isinstance(bono.tir_mercado, float), "tir_mercado debe ser float"
    
    # TIR de compra debe ser mayor si compramos con descuento
    # y el precio sube
    assert bono.tir_compra > bono.tir_mercado, "tir_compra debe ser > tir_mercado en este caso"
    
    print(f"  tir_compra:   {bono.tir_compra:>8.2%}")
    print(f"  tir_mercado:  {bono.tir_mercado:>8.2%}")
    print("✅ TIR calculadas correctamente")


def test_devengamiento():
    """Test de devengamiento de intereses."""
    print("\n[TEST 4] Devengamiento de Intereses")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.12,
        payment_frequency='semiannual',
        calendar_manager=calendar
    )
    
    # Sin configurar
    assert bono.intereses_devengados is None, "intereses_devengados debe ser None"
    assert bono.devengamiento_diario is None, "devengamiento_diario debe ser None"
    
    # Configurar
    bono.set_valuation_context(date(2025, 3, 15), market)
    
    # Verificar
    assert bono.intereses_devengados is not None, "intereses_devengados debe calcularse"
    assert bono.devengamiento_diario is not None, "devengamiento_diario debe calcularse"
    assert bono.intereses_devengados > 0, "Debe haber intereses devengados"
    assert bono.devengamiento_diario > 0, "Devengamiento diario debe ser positivo"
    
    print(f"  intereses_devengados: ${bono.intereses_devengados:>10,.2f}")
    print(f"  devengamiento_diario: ${bono.devengamiento_diario:>10,.2f}")
    print("✅ Devengamiento calculado correctamente")


def test_info_temporal():
    """Test de información temporal."""
    print("\n[TEST 5] Información Temporal")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.12,
        payment_frequency='quarterly',
        calendar_manager=calendar
    )
    
    # Sin configurar
    assert bono.duracion_dias is None, "duracion_dias debe ser None"
    assert bono.proxima_fecha_pago is None, "proxima_fecha_pago debe ser None"
    assert bono.cantidad_pagos_futuros is None, "cantidad_pagos_futuros debe ser None"
    
    # Configurar
    bono.set_valuation_context(date(2025, 3, 15), market)
    
    # Verificar
    assert bono.duracion_dias is not None, "duracion_dias debe calcularse"
    assert bono.proxima_fecha_pago is not None, "proxima_fecha_pago debe calcularse"
    assert bono.cantidad_pagos_futuros is not None, "cantidad_pagos_futuros debe calcularse"
    assert bono.duracion_dias > 0, "Debe haber días hasta vencimiento"
    assert bono.cantidad_pagos_futuros > 0, "Debe haber pagos futuros"
    
    print(f"  duracion_dias:           {bono.duracion_dias:>5,} días")
    print(f"  proxima_fecha_pago:      {bono.proxima_fecha_pago}")
    print(f"  cantidad_pagos_futuros:  {bono.cantidad_pagos_futuros:>5,} pagos")
    print("✅ Información temporal correcta")


def test_bono_cer():
    """Test de propiedades en bono CER."""
    print("\n[TEST 6] Propiedades en Bono CER")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    market.create_synthetic_series('CER', '2024-01-01', '2026-12-31', 1000.0, growth_rate=0.30)
    
    bono = InflationLinkedBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.05,
        payment_frequency='quarterly',
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10
    )
    
    bono.set_purchase_info(date(2024, 6, 1), 0.97)
    bono.set_valuation_context(date(2025, 3, 15), market, 1.08)
    
    # Verificar que todas las propiedades funcionan
    assert bono.valor_compra == 97_000
    assert bono.valor_mercado == 108_000
    assert bono.valor_contable is not None
    assert bono.intereses_devengados is not None
    assert bono.devengamiento_diario is not None
    assert bono.duracion_dias is not None
    
    print(f"  valor_compra:   ${bono.valor_compra:>10,.2f}")
    print(f"  valor_mercado:  ${bono.valor_mercado:>10,.2f}")
    print(f"  duracion_dias:  {bono.duracion_dias:>10,}")
    print("✅ Propiedades funcionan en bonos CER")


def test_bono_dual():
    """Test de propiedades en bono Dual."""
    print("\n[TEST 7] Propiedades en Bono Dual")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    market.create_synthetic_series('CER', '2024-01-01', '2026-12-31', 1000.0, growth_rate=0.25)
    market.create_synthetic_series('USD_OFICIAL', '2024-01-01', '2026-12-31', 350.0, growth_rate=0.40)
    
    bono = DualBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-12-01',
        coupon_rate=0.03,
        payment_frequency='quarterly',
        cer_index_name='CER',
        usd_index_name='USD_OFICIAL',
        calendar_manager=calendar,
        cer_lag_days=10,
        usd_lag_days=10
    )
    
    bono.set_purchase_info(date(2024, 6, 1), 0.92)
    bono.set_valuation_context(date(2025, 3, 15), market, 1.15)
    
    # Verificar (con tolerancia para floating point)
    assert abs(bono.valor_compra - 92_000) < 1, f"valor_compra esperado 92,000 pero fue {bono.valor_compra}"
    assert abs(bono.valor_mercado - 115_000) < 1, f"valor_mercado esperado 115,000 pero fue {bono.valor_mercado}"
    assert bono.valor_contable is not None
    
    print(f"  valor_compra:   ${bono.valor_compra:>10,.2f}")
    print(f"  valor_mercado:  ${bono.valor_mercado:>10,.2f}")
    print("✅ Propiedades funcionan en bonos Dual")


def test_casos_edge():
    """Test de casos especiales."""
    print("\n[TEST 8] Casos Especiales")
    print("-" * 60)
    
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    bono = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2025-01-01',
        coupon_rate=0.10,
        payment_frequency='annual',
        calendar_manager=calendar
    )
    
    # Caso 1: Valuación después del vencimiento
    bono.set_valuation_context(date(2025, 6, 1), market, 1.00)
    assert bono.duracion_dias == 0, "duracion_dias debe ser 0 después del vencimiento"
    assert bono.cantidad_pagos_futuros == 0, "cantidad_pagos_futuros debe ser 0"
    
    print("  ✓ Valuación post-vencimiento manejada correctamente")
    
    # Caso 2: Precio de compra = precio de mercado
    bono2 = FixedRateBond(
        nominal=100_000,
        issue_date='2024-01-01',
        maturity_date='2026-01-01',
        coupon_rate=0.10,
        payment_frequency='annual',
        calendar_manager=calendar
    )
    bono2.set_purchase_info(date(2024, 6, 1), 1.00)
    bono2.set_valuation_context(date(2025, 3, 15), market, 1.00)
    
    ganancia = bono2.valor_mercado - bono2.valor_compra
    assert ganancia == 0, "Ganancia debe ser 0 si precio no cambió"
    
    print("  ✓ Precio sin cambio manejado correctamente")
    print("✅ Casos especiales manejados correctamente")


if __name__ == '__main__':
    print("=" * 60)
    print("TEST DE PROPIEDADES @property EN CLASES DE BONOS")
    print("=" * 60)
    
    try:
        test_properties_basicas()
        test_valores_calculados()
        test_tir()
        test_devengamiento()
        test_info_temporal()
        test_bono_cer()
        test_bono_dual()
        test_casos_edge()
        
        print("\n" + "=" * 60)
        print("✅ TODOS LOS TESTS PASARON EXITOSAMENTE")
        print("=" * 60)
        print("\nResumen:")
        print("  - 8 tests ejecutados")
        print("  - Todas las propiedades @property funcionan correctamente")
        print("  - Probado en: FixedRateBond, InflationLinkedBond, DualBond")
        print("  - Casos especiales manejados correctamente")
        print()
        
    except AssertionError as e:
        print("\n" + "=" * 60)
        print("❌ TEST FALLÓ")
        print("=" * 60)
        print(f"Error: {e}")
        raise
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ ERROR INESPERADO")
        print("=" * 60)
        print(f"Error: {e}")
        raise
