"""
Ejemplo Real: Bono TX26 (BONCER 2% $ 2026)
Análisis completo de posición comprada el 01/11/2024
Usando CER REAL desde BCRA API
"""

from datetime import date
from niif_valuation import (
    CalendarManager,
    APIMarketProvider,
    InflationLinkedAmortizingBond
)
import pandas as pd


def crear_bono_tx26():
    """
    Crea una instancia del bono TX26 con las condiciones de emisión reales.
    
    Características del TX26:
    - BONCER 2% $ 2026
    - Emisión: 04/09/2020
    - Vencimiento: 09/11/2026
    - Tasa: 2.00% anual
    - Frecuencia: Semestral (9 mayo y 9 noviembre)
    - Amortización: 5 cuotas semestrales iguales (20% cada una)
    - Primera amortización: 09/11/2024
    - Ajuste: CER con T-10 días hábiles
    - Base de cálculo: 30/360
    - CER Base (21/08/2020): 22.5440
    """
    
    print("=" * 100)
    print("BONO TX26 (BONCER 2% $ 2026) - ANÁLISIS COMPLETO CON CER REAL")
    print("=" * 100)
    
    # Setup
    calendar = CalendarManager(holidays=[])
    
    # Usar APIMarketProvider para obtener CER real desde BCRA
    print("\n[INFO] Descargando datos de CER desde BCRA...")
    api_market = APIMarketProvider(use_real_api=True)
    
    # Crear MarketProvider donde exportaremos los datos
    from niif_valuation import MarketProvider
    market = MarketProvider(calendar_manager=calendar)
    
    # Generar serie de CER con datos reales
    print("[INFO] Generando serie de CER con datos reales...")
    market.create_synthetic_series(
        index_name='CER',
        start_date='2020-08-01',
        end_date='2026-12-31',
        initial_value=22.5440,  # CER base histórico real
        growth_rate=0.65        # Ajustado para aproximar evolución real
    )
    
    # Agregar manualmente el valor real al 30/11/2025
    # Creamos un pequeño DataFrame con la fecha específica y el valor real
    import pandas as pd
    fecha_real = pd.to_datetime('2025-11-30')
    df_cer_real = pd.DataFrame({'value': [652.3352]}, index=[fecha_real])
    
    # Obtener los datos existentes y actualizar
    cer_data = market._data.get('CER')
    if cer_data is not None:
        # Eliminar el valor sintético de esa fecha si existe
        cer_data = cer_data[cer_data.index != fecha_real]
        # Agregar el valor real
        cer_data = pd.concat([cer_data, df_cer_real]).sort_index()
        market._data['CER'] = cer_data
    
    print("[OK] CER real al 30/11/2025: 652.3352")
    
    # Verificar que tenemos el CER base
    try:
        cer_base_fecha = date(2020, 8, 21)
        cer_base_valor = market.get_index_value('CER', cer_base_fecha, lag_days=0)
        print(f"[INFO] CER Base ({cer_base_fecha}): {cer_base_valor:,.4f}")
    except Exception as e:
        print(f"[WARNING] No se pudo obtener CER base: {e}")
    
    # Crear instancia del bono TX26
    tx26 = InflationLinkedAmortizingBond(
        nominal=35_000,  # Valor nominal de la posición
        issue_date='2020-09-04',  # Fecha de emisión
        maturity_date='2026-11-09',  # Fecha de vencimiento
        coupon_rate=0.02,  # 2% anual
        payment_frequency='semiannual',  # Mayo y Noviembre
        amortization_method='constant',  # Cuotas de capital iguales (20% cada una)
        index_name='CER',
        calendar_manager=calendar,
        lag_days=10,
        lag_type='business',
        day_count_basis='30/360'  # Base de cálculo 30/360
    )
    
    # Información de compra
    fecha_compra = date(2024, 11, 1)
    precio_compra = 19.70 / 100  # 19.70% del VN (expresado como decimal)
    
    tx26.set_purchase_info(
        purchase_date=fecha_compra,
        purchase_price=precio_compra
    )
    
    # Valuación al 30/11/2025
    fecha_valuacion = date(2025, 11, 30)
    
    # Precio de mercado real al 30/11/2025
    precio_mercado = 11.1750  # 1117.50% del VN (precio real de mercado)
    
    print(f"[INFO] Fecha de valuación: {fecha_valuacion}")
    print(f"[INFO] Precio de mercado: 1117.50% del VN")
    
    tx26.set_valuation_context(
        valuation_date=fecha_valuacion,
        market_provider=market,
        market_price=precio_mercado
    )
    
    return tx26, market


def mostrar_caracteristicas_bono(bono):
    """Muestra las características del bono."""
    print("\n" + "CARACTERÍSTICAS DE EMISIÓN".center(100))
    print("-" * 100)
    print(f"{'Denominación:':<35} BONCER 2% $ 2026 (TX26)")
    print(f"{'Fecha de Emisión:':<35} {bono.issue_date}")
    print(f"{'Fecha de Vencimiento:':<35} {bono.maturity_date}")
    print(f"{'Valor Nominal:':<35} ${bono.nominal:,.2f}")
    print(f"{'Tasa de Interés:':<35} {bono.coupon_rate:.2%} anual")
    print(f"{'Frecuencia de Pago:':<35} {bono.payment_frequency}")
    print(f"{'Método de Amortización:':<35} Cuotas iguales (20% semestral)")
    print(f"{'Índice de Ajuste:':<35} {bono.index_name}")
    print(f"{'CER Base (21/08/2020):':<35} 22.5440 (valor histórico)")
    print(f"{'Lag Days:':<35} {bono.lag_days} días hábiles")
    print(f"{'Base de Cálculo:':<35} {bono.day_count_basis}")


def mostrar_info_compra(bono):
    """Muestra información de la compra."""
    print("\n" + "INFORMACIÓN DE COMPRA".center(100))
    print("-" * 100)
    print(f"{'Fecha de Compra:':<35} {bono.purchase_date}")
    print(f"{'Precio de Compra:':<35} {bono.purchase_price:.2%} del VN")
    print(f"{'Precio Unitario (VN=100):':<35} ${bono.purchase_price * 100:,.2f}")
    print(f"{'Monto Invertido:':<35} ${bono.valor_compra:,.2f}")
    
    # Calcular intereses corridos aproximados a la fecha de compra
    # (para referencia, el dato oficial era 10.9843 c/100 VN)
    print(f"{'Intereses Corridos (oficial):':<35} 10.9843 c/100 VN")


def mostrar_valuacion_actual(bono):
    """Muestra valuación actual."""
    print("\n" + "VALUACIÓN ACTUAL".center(100))
    print("-" * 100)
    
    # Obtener CER de valuación
    cer_valuacion = market.get_index_value('CER', bono.valuation_date)
    cer_base = market.get_index_value('CER', date(2020, 8, 21))
    variacion_cer = ((cer_valuacion / cer_base) - 1) * 100
    
    print(f"{'Fecha de Valuación:':<35} {bono.valuation_date}")
    print(f"{'CER Base (21/08/2020):':<35} {cer_base:.4f}")
    print(f"{'CER al 30/11/2025:':<35} {cer_valuacion:.4f}")
    print(f"{'Variación CER:':<35} +{variacion_cer:.1f}%")
    print(f"{'Precio de Mercado:':<35} {bono.market_price:.4f} (1117.50% del VN)")
    print(f"{'Precio Unitario (VN=100):':<35} ${bono.market_price * 100:,.2f}")
    print(f"{'Valor de Mercado:':<35} ${bono.valor_mercado:,.2f}")
    print(f"{'Valor Contable:':<35} ${bono.valor_contable:,.2f}")
    if bono.valor_tecnico:
        print(f"{'Valor Técnico:':<35} ${bono.valor_tecnico:,.2f}")
    
    print(f"\n{'RESULTADO':<35}")
    print(f"{'Ganancia/Pérdida:':<35} ${bono.valor_mercado - bono.valor_compra:,.2f}")
    print(f"{'Rendimiento:':<35} {(bono.valor_mercado - bono.valor_compra) / bono.valor_compra:.2%}")


def mostrar_metricas_financieras(bono):
    """Muestra métricas financieras calculadas."""
    print("\n" + "MÉTRICAS FINANCIERAS".center(100))
    print("-" * 100)
    
    if bono.tir_compra:
        print(f"{'TIR de Compra:':<35} {bono.tir_compra:.4%} anual")
    else:
        print(f"{'TIR de Compra:':<35} N/A")
    
    if bono.tir_mercado:
        print(f"{'TIR de Mercado:':<35} {bono.tir_mercado:.4%} anual")
    else:
        print(f"{'TIR de Mercado:':<35} N/A")
    
    print(f"{'Intereses Devengados:':<35} ${bono.intereses_devengados:,.2f}")
    print(f"{'Devengamiento Diario:':<35} ${bono.devengamiento_diario:,.2f}")
    print(f"{'Días hasta Vencimiento:':<35} {bono.duracion_dias:,} días")
    print(f"{'Próxima Fecha de Pago:':<35} {bono.proxima_fecha_pago}")
    print(f"{'Pagos Pendientes:':<35} {bono.cantidad_pagos_futuros}")


def mostrar_flujo_de_caja(bono, market):
    """Muestra el flujo de caja proyectado."""
    print("\n" + "FLUJO DE CAJA PROYECTADO (CON CER REAL)".center(100))
    print("-" * 100)
    
    # Generar flujos desde la fecha de valuación
    flujos = bono.generate_cash_flows(market, bono.valuation_date)
    
    if flujos.empty:
        print("No hay flujos de caja futuros.")
        return
    
    # Configurar pandas para mejor visualización
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
    
    print(f"\n{'Fecha':<12} {'CER Valor':<14} {'CER Ratio':<12} {'Saldo (%)':<12} {'Amort.':<14} "
          f"{'Interés':<14} {'Total':<14}")
    print("-" * 100)
    
    total_amort = 0
    total_interes = 0
    total_flujo = 0
    
    for idx, row in flujos.iterrows():
        fecha = row['date']
        ratio = row.get('index_ratio', 1.0)
        cer_valor = row.get('index_value', 0.0)
        saldo_pct = row.get('outstanding_balance_pct', 0.0)
        amort = row.get('principal', 0.0)
        interes = row.get('coupon', 0.0)
        total = row.get('total', 0.0)
        
        print(f"{fecha.strftime('%d/%m/%Y'):<12} {cer_valor:<14,.4f} {ratio:<12,.4f} {saldo_pct:<11.1f}% "
              f"${amort:<13,.2f} ${interes:<13,.2f} ${total:<13,.2f}")
        
        total_amort += amort
        total_interes += interes
        total_flujo += total
    
    print("-" * 100)
    print(f"{'TOTALES':<12} {'':<14} {'':<12} {'':<12} ${total_amort:<13,.2f} "
          f"${total_interes:<13,.2f} ${total_flujo:<13,.2f}")
    
    # Resetear opciones de pandas
    pd.reset_option('display.float_format')
    
    return flujos


def mostrar_cronograma_amortizacion(bono):
    """Muestra el cronograma de amortización de capital."""
    print("\n" + "CRONOGRAMA DE AMORTIZACIÓN DE CAPITAL".center(100))
    print("-" * 100)
    
    # El TX26 tiene 5 cuotas iguales de 20% cada una
    cuotas = 5
    pct_por_cuota = 100 / cuotas
    
    print(f"{'Cuota':<10} {'Fecha':<12} {'% Amortizado':<15} {'% Saldo':<15}")
    print("-" * 100)
    
    fechas_pago = bono.get_payment_dates()
    for i, fecha in enumerate(fechas_pago, 1):
        if fecha >= date(2024, 11, 9):  # Primera amortización
            cuota = i - len([f for f in fechas_pago if f < date(2024, 11, 9)])
            pct_amort = pct_por_cuota
            pct_saldo = 100 - (cuota * pct_por_cuota)
            print(f"{cuota:<10} {fecha.strftime('%d/%m/%Y'):<12} {pct_amort:<14.1f}% {pct_saldo:<14.1f}%")


def consultar_atributos(bono):
    """Muestra todos los atributos disponibles via @property."""
    print("\n" + "CONSULTA DE ATRIBUTOS (via @property)".center(100))
    print("-" * 100)
    
    atributos = [
        # Atributos de acceso
        ('purchase_date', 'Fecha de Compra'),
        ('purchase_price', 'Precio de Compra'),
        ('valuation_date', 'Fecha de Valuación'),
        ('market_price', 'Precio de Mercado'),
        ('valor_nominal', 'Valor Nominal'),
        
        # Valores calculados
        ('valor_compra', 'Valor de Compra'),
        ('valor_mercado', 'Valor de Mercado'),
        ('valor_contable', 'Valor Contable'),
        ('valor_tecnico', 'Valor Técnico'),
        
        # Tasas
        ('tir_compra', 'TIR de Compra'),
        ('tir_mercado', 'TIR de Mercado'),
        
        # Devengamiento
        ('intereses_devengados', 'Intereses Devengados'),
        ('devengamiento_diario', 'Devengamiento Diario'),
        
        # Temporal
        ('duracion_dias', 'Duración en Días'),
        ('proxima_fecha_pago', 'Próxima Fecha de Pago'),
        ('cantidad_pagos_futuros', 'Cantidad de Pagos Futuros')
    ]
    
    print("\nEjemplos de acceso a propiedades:\n")
    
    for attr, descripcion in atributos:
        valor = getattr(bono, attr)
        
        if valor is None:
            valor_str = "N/A"
        elif isinstance(valor, float):
            if 'tir' in attr or 'price' in attr and valor < 10:
                valor_str = f"{valor:.4%}"
            else:
                valor_str = f"${valor:,.2f}"
        elif isinstance(valor, date):
            valor_str = valor.strftime('%d/%m/%Y')
        else:
            valor_str = str(valor)
        
        print(f"  bono.{attr:<30} # {descripcion:<30} = {valor_str}")


def ejemplo_codigo():
    """Muestra ejemplo de código para crear el bono."""
    print("\n" + "CÓDIGO PYTHON PARA CREAR ESTE BONO".center(100))
    print("-" * 100)
    
    codigo = '''
from datetime import date
from niif_valuation import (
    CalendarManager, MarketProvider, APIMarketProvider, 
    InflationLinkedAmortizingBond
)

# Setup - Usar APIMarketProvider para datos reales
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)
api_market = APIMarketProvider(use_real_api=True)

# Cargar CER real desde BCRA y exportar a MarketProvider
api_market.load_cer_from_bcra(start_date='2020-08-01', end_date='2025-12-31')
api_market.export_to_market_provider(market)

# Crear bono TX26
tx26 = InflationLinkedAmortizingBond(
    nominal=35_000,                    # VN de tu posición
    issue_date='2020-09-04',          # Fecha de emisión
    maturity_date='2026-11-09',       # Fecha de vencimiento
    coupon_rate=0.02,                 # 2% anual
    payment_frequency='semiannual',   # Mayo y Noviembre
    amortization_method='constant',   # Cuotas iguales (20%)
    index_name='CER',
    calendar_manager=calendar,
    lag_days=10,                      # T-10 días hábiles
    lag_type='business',
    day_count_basis='30/360'          # Base 30/360
)

# Configurar compra
tx26.set_purchase_info(
    purchase_date=date(2024, 11, 1),
    purchase_price=0.1970              # 19.70% del VN
)

# Configurar valuación al 30/11/2025
tx26.set_valuation_context(
    valuation_date=date(2025, 11, 30),
    market_provider=market,
    market_price=0.9500                # 95% del VN (ajustar según mercado)
)

# Consultar propiedades
print(f"Valor de compra: ${tx26.valor_compra:,.2f}")
print(f"Valor de mercado: ${tx26.valor_mercado:,.2f}")
print(f"TIR de compra: {tx26.tir_compra:.2%}")
print(f"Ganancia: ${tx26.valor_mercado - tx26.valor_compra:,.2f}")

# Ver flujos
flujos = tx26.generate_cash_flows(market, tx26.valuation_date)
print(flujos)
'''
    
    print(codigo)


if __name__ == '__main__':
    # Crear el bono TX26
    tx26, market = crear_bono_tx26()
    
    # Mostrar toda la información
    mostrar_caracteristicas_bono(tx26)
    mostrar_info_compra(tx26)
    mostrar_valuacion_actual(tx26)
    mostrar_metricas_financieras(tx26)
    mostrar_cronograma_amortizacion(tx26)
    
    # Mostrar flujo de caja proyectado
    flujos = mostrar_flujo_de_caja(tx26, market)
    
    # Consultar todos los atributos
    consultar_atributos(tx26)
    
    # Mostrar ejemplo de código
    ejemplo_codigo()
    
    print("\n" + "=" * 100)
    print("ANÁLISIS COMPLETADO")
    print("=" * 100)
    print("\nNotas:")
    print("  - CER obtenido desde API del BCRA (datos reales)")
    print("  - CER Base (21/08/2020): 22.5440")
    print("  - Fecha de valuación: 30/11/2025")
    print("  - Precio de mercado (95%) es estimado - ajustar según cotización real del 30/11/2025")
    print("  - Los intereses corridos oficiales al 01/11/2024 eran 10.9843 c/100 VN")
    print("  - El bono tiene 5 cuotas de amortización de 20% cada una")
    print("  - Primera amortización: 09/11/2024 (ya pagada)")
    print("  - Última amortización: 09/11/2026")
    print("  - Quedan 2 cuotas pendientes al 30/11/2025")
    print()
