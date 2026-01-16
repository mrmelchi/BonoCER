"""
Ejemplo de portafolio con dos compras del bono TX26.
Calcula la TIR individual de cada compra y la TIR del portafolio combinado.
"""

from datetime import date
from bond_tx26 import BondTX26
from ejemplo_tx26_flujos_reales import descargar_cer_bcra, leer_cer_bcra
from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine


def main():
    print("=" * 80)
    print("PORTAFOLIO TX26 - DOS COMPRAS DEL MISMO BONO")
    print("=" * 80)
    print()
    
    # ==========================================
    # 1. PREPARAR DATOS COMUNES
    # ==========================================
    print("1. Descargando CER del BCRA...")
    if not descargar_cer_bcra():
        print("   ✗ Error al descargar CER")
        return
    
    df_cer = leer_cer_bcra()
    if df_cer is None:
        print("   ✗ Error al leer CER")
        return
    print(f"   ✓ CER cargado: {len(df_cer)} registros")
    print()
    
    # ==========================================
    # 2. CONFIGURAR CALENDARIO
    # ==========================================
    print("2. Configurando calendario con feriados...")
    
    feriados_argentina = [
        # 2020
        '2020-01-01', '2020-02-24', '2020-02-25', '2020-03-24',
        '2020-04-02', '2020-04-10', '2020-05-01', '2020-05-25',
        '2020-06-15', '2020-06-20', '2020-07-09', '2020-08-17',
        '2020-10-12', '2020-11-06', '2020-11-23', '2020-12-08', '2020-12-25',
        # 2021
        '2021-01-01', '2021-02-15', '2021-02-16', '2021-03-24',
        '2021-04-01', '2021-04-02', '2021-05-01', '2021-05-25',
        '2021-06-20', '2021-06-21', '2021-07-09', '2021-08-16',
        '2021-10-11', '2021-11-06', '2021-11-22', '2021-12-08', '2021-12-24',
        '2021-12-25', '2021-12-31',
        # 2022
        '2022-01-01', '2022-02-28', '2022-03-01', '2022-03-24',
        '2022-04-02', '2022-04-14', '2022-04-15', '2022-05-02',
        '2022-05-18', '2022-05-25', '2022-06-17', '2022-06-20',
        '2022-07-09', '2022-08-15', '2022-10-07', '2022-10-10',
        '2022-11-06', '2022-11-20', '2022-11-21', '2022-12-08', '2022-12-09',
        '2022-12-25',
        # 2023
        '2023-01-01', '2023-02-20', '2023-02-21', '2023-03-24',
        '2023-04-02', '2023-04-06', '2023-04-07', '2023-05-01',
        '2023-05-25', '2023-06-17', '2023-06-20', '2023-07-09',
        '2023-08-21', '2023-10-13', '2023-10-16', '2023-11-06', '2023-11-20',
        '2023-12-08', '2023-12-25',
        # 2024
        '2024-01-01', '2024-02-12', '2024-02-13', '2024-03-24',
        '2024-03-28', '2024-03-29', '2024-04-01', '2024-04-02',
        '2024-05-01', '2024-05-25', '2024-06-17', '2024-06-20',
        '2024-07-09', '2024-08-17', '2024-10-11', '2024-10-12',
        '2024-11-06', '2024-11-18', '2024-11-20', '2024-12-08', '2024-12-25',
        # 2025
        '2025-01-01', '2025-03-03', '2025-03-04', '2025-03-24',
        '2025-04-02', '2025-04-17', '2025-04-18', '2025-05-01',
        '2025-05-25', '2025-06-16', '2025-06-20', '2025-07-09',
        '2025-08-18', '2025-10-12', '2025-10-13', '2025-11-06', '2025-11-20',
        '2025-11-24', '2025-12-08', '2025-12-25',
        # 2026
        '2026-01-01', '2026-02-16', '2026-02-17', '2026-03-24',
        '2026-04-02', '2026-04-03', '2026-05-01', '2026-05-25',
        '2026-06-15', '2026-06-20', '2026-07-09', '2026-08-17',
        '2026-10-12', '2026-11-06', '2026-11-20', '2026-11-23', '2026-12-08',
        '2026-12-25',
    ]
    
    calendar_manager = CalendarManager()
    calendar_manager.load_holidays(feriados_argentina)
    print(f"   ✓ {len(feriados_argentina)} feriados configurados")
    print()
    
    # ==========================================
    # 3. DEFINIR DATOS COMUNES DEL BONO TX26
    # ==========================================
    print("3. Datos comunes del bono TX26...")
    
    fecha_emision = date(2020, 9, 4)
    fecha_reporte = date(2026, 1, 2)
    precio_mercado = 1153.50
    
    flujos_base = [
        {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
        {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
        {'fecha': date(2025, 11, 10), 'monto': 20.60333333},
        {'fecha': date(2026, 5, 11), 'monto': 20.40222222},
        {'fecha': date(2026, 11, 9), 'monto': 20.19777778},
    ]
    
    print(f"   Emisión:        {fecha_emision}")
    print(f"   Reporte:        {fecha_reporte}")
    print(f"   Precio mercado: ${precio_mercado:,.2f}")
    print(f"   Flujos base:    {len(flujos_base)}")
    print()
    
    # ==========================================
    # 4. CREAR PRIMERA COMPRA (01/11/2024)
    # ==========================================
    print("=" * 80)
    print("COMPRA 1: 01/11/2024")
    print("=" * 80)
    print()
    
    fecha_compra_1 = date(2024, 11, 1)
    precio_compra_1 = 1970.01
    
    print(f"Fecha de compra:  {fecha_compra_1}")
    print(f"Precio de compra: ${precio_compra_1:,.2f}")
    print()
    
    bond1 = BondTX26(
        fecha_emision=fecha_emision,
        fecha_compra=fecha_compra_1,
        fecha_reporte=fecha_reporte,
        precio_compra=precio_compra_1,
        precio_mercado=precio_mercado,
        flujos_base=flujos_base,
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print(f"TIR de compra:      {bond1.tir_compra * 100:.4f}%")
    print(f"TIR de mercado:     {bond1.tir_mercado * 100:.4f}%")
    print(f"TIR de rendimiento: {bond1.tir_rendimiento * 100:.4f}%")
    print(f"Valor contable:     ${bond1.valor_contable:,.2f}")
    print()
    
    print("Flujos cobrados:")
    for f in bond1.flujos_cobrados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    total_flujos_1 = sum(f['monto_actualizado'] for f in bond1.flujos_cobrados_reporte)
    print(f"  TOTAL: ${total_flujos_1:,.2f}")
    print()
    
    # ==========================================
    # 5. CREAR SEGUNDA COMPRA (28/11/2024)
    # ==========================================
    print("=" * 80)
    print("COMPRA 2: 28/11/2024")
    print("=" * 80)
    print()
    
    fecha_compra_2 = date(2024, 11, 28)
    precio_compra_2 = 1641.5726
    
    print(f"Fecha de compra:  {fecha_compra_2}")
    print(f"Precio de compra: ${precio_compra_2:,.4f}")
    print()
    
    bond2 = BondTX26(
        fecha_emision=fecha_emision,
        fecha_compra=fecha_compra_2,
        fecha_reporte=fecha_reporte,
        precio_compra=precio_compra_2,
        precio_mercado=precio_mercado,
        flujos_base=flujos_base,
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print(f"TIR de compra:      {bond2.tir_compra * 100:.4f}%")
    print(f"TIR de mercado:     {bond2.tir_mercado * 100:.4f}%")
    print(f"TIR de rendimiento: {bond2.tir_rendimiento * 100:.4f}%")
    print(f"Valor contable:     ${bond2.valor_contable:,.2f}")
    print()
    
    print("Flujos cobrados:")
    for f in bond2.flujos_cobrados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    total_flujos_2 = sum(f['monto_actualizado'] for f in bond2.flujos_cobrados_reporte)
    print(f"  TOTAL: ${total_flujos_2:,.2f}")
    print()
    
    # ==========================================
    # 6. CALCULAR TIR DEL PORTAFOLIO
    # ==========================================
    print("=" * 80)
    print("TIR DEL PORTAFOLIO")
    print("=" * 80)
    print()
    
    # Consolidar todos los flujos de ambos bonos
    print("Consolidando flujos del portafolio...")
    print()
    
    # Diccionario para acumular flujos por fecha
    flujos_consolidados = {}
    
    # Agregar inversión inicial del bono 1
    if fecha_compra_1 not in flujos_consolidados:
        flujos_consolidados[fecha_compra_1] = 0
    flujos_consolidados[fecha_compra_1] -= precio_compra_1
    
    # Agregar flujos cobrados del bono 1
    for f in bond1.flujos_cobrados_reporte:
        if f['fecha'] not in flujos_consolidados:
            flujos_consolidados[f['fecha']] = 0
        flujos_consolidados[f['fecha']] += f['monto_actualizado']
    
    # Agregar inversión inicial del bono 2
    if fecha_compra_2 not in flujos_consolidados:
        flujos_consolidados[fecha_compra_2] = 0
    flujos_consolidados[fecha_compra_2] -= precio_compra_2
    
    # Agregar flujos cobrados del bono 2
    for f in bond2.flujos_cobrados_reporte:
        if f['fecha'] not in flujos_consolidados:
            flujos_consolidados[f['fecha']] = 0
        flujos_consolidados[f['fecha']] += f['monto_actualizado']
    
    # Agregar valor de mercado al reporte (suma de ambos bonos)
    if fecha_reporte not in flujos_consolidados:
        flujos_consolidados[fecha_reporte] = 0
    flujos_consolidados[fecha_reporte] += precio_mercado * 2  # Dos bonos
    
    # Ordenar flujos por fecha
    fechas_portafolio = sorted(flujos_consolidados.keys())
    montos_portafolio = [flujos_consolidados[f] for f in fechas_portafolio]
    
    # Mostrar flujos consolidados
    print("Flujos del portafolio:")
    inversion_total = 0
    ingresos_total = 0
    
    for fecha, monto in zip(fechas_portafolio, montos_portafolio):
        if monto < 0:
            print(f"  {fecha}: ${monto:,.2f} (inversión)")
            inversion_total += abs(monto)
        else:
            print(f"  {fecha}: ${monto:,.2f}")
            ingresos_total += monto
    print()
    
    print(f"Inversión total:     ${inversion_total:,.2f}")
    print(f"Ingresos totales:    ${ingresos_total:,.2f}")
    print(f"Ganancia/(Pérdida):  ${ingresos_total - inversion_total:,.2f}")
    print()
    
    # Calcular TIR del portafolio (rendimiento)
    tir_portafolio = math_engine.xirr(montos_portafolio, fechas_portafolio)
    
    print(f"TIR DE RENDIMIENTO DEL PORTAFOLIO: {tir_portafolio * 100:.4f}%")
    print()
    
    # ==========================================
    # 6.5 CALCULAR TIR DE COMPRA Y MERCADO DEL PORTAFOLIO
    # ==========================================
    
    # TIR de compra del portafolio: Promedio ponderado por inversión
    peso_1 = precio_compra_1 / inversion_total
    peso_2 = precio_compra_2 / inversion_total
    tir_compra_portafolio_ponderada = (bond1.tir_compra * peso_1 + bond2.tir_compra * peso_2)
    
    print(f"TIR de compra del portafolio (ponderada):")
    print(f"  Peso bono 1: {peso_1*100:.2f}% × {bond1.tir_compra*100:.4f}% = {bond1.tir_compra*peso_1*100:.4f}%")
    print(f"  Peso bono 2: {peso_2*100:.2f}% × {bond2.tir_compra*100:.4f}% = {bond2.tir_compra*peso_2*100:.4f}%")
    print(f"  TIR de compra portafolio: {tir_compra_portafolio_ponderada*100:.4f}%")
    print()
    
    # TIR de mercado del portafolio: Es la misma para ambos bonos
    # (mismo precio de mercado en la misma fecha de reporte)
    tir_mercado_portafolio = bond1.tir_mercado  # Igual a bond2.tir_mercado
    
    print(f"TIR de mercado del portafolio: {tir_mercado_portafolio*100:.4f}%")
    print(f"  (Igual para ambos bonos ya que tienen el mismo precio de mercado)")
    print()
    
    # ==========================================
    # 7. RESUMEN COMPARATIVO
    # ==========================================
    print("=" * 80)
    print("RESUMEN COMPARATIVO")
    print("=" * 80)
    print()
    
    print(f"{'Métrica':<25} {'Bono 1':>15} {'Bono 2':>15} {'Portafolio':>15}")
    print("-" * 80)
    print(f"{'Fecha de compra':<25} {fecha_compra_1!s:>15} {fecha_compra_2!s:>15} {'-':>15}")
    print(f"{'Precio de compra':<25} ${precio_compra_1:>14,.2f} ${precio_compra_2:>14,.4f} ${inversion_total:>14,.2f}")
    print(f"{'TIR de compra':<25} {bond1.tir_compra*100:>14.4f}% {bond2.tir_compra*100:>14.4f}% {tir_compra_portafolio_ponderada*100:>14.4f}%")
    print(f"{'TIR de mercado':<25} {bond1.tir_mercado*100:>14.4f}% {bond2.tir_mercado*100:>14.4f}% {tir_mercado_portafolio*100:>14.4f}%")
    print(f"{'TIR de rendimiento':<25} {bond1.tir_rendimiento*100:>14.4f}% {bond2.tir_rendimiento*100:>14.4f}% {tir_portafolio*100:>14.4f}%")
    print(f"{'Valor contable':<25} ${bond1.valor_contable:>14,.2f} ${bond2.valor_contable:>14,.2f} ${bond1.valor_contable + bond2.valor_contable:>14,.2f}")
    print(f"{'Valor de mercado':<25} ${precio_mercado:>14,.2f} ${precio_mercado:>14,.2f} ${precio_mercado*2:>14,.2f}")
    print(f"{'Flujos cobrados':<25} ${total_flujos_1:>14,.2f} ${total_flujos_2:>14,.2f} ${total_flujos_1 + total_flujos_2:>14,.2f}")
    print(f"{'Ganancia/(Pérdida)':<25} ${bond1.ganancia_perdida:>14,.2f} ${bond2.ganancia_perdida:>14,.2f} ${bond1.ganancia_perdida + bond2.ganancia_perdida:>14,.2f}")
    print()
    
    # ==========================================
    # 8. ANÁLISIS ADICIONAL
    # ==========================================
    print("=" * 80)
    print("ANÁLISIS ADICIONAL")
    print("=" * 80)
    print()
    
    print("Período de tenencia:")
    dias_tenencia_1 = (fecha_reporte - fecha_compra_1).days
    dias_tenencia_2 = (fecha_reporte - fecha_compra_2).days
    print(f"  Bono 1: {dias_tenencia_1} días ({dias_tenencia_1/365:.2f} años)")
    print(f"  Bono 2: {dias_tenencia_2} días ({dias_tenencia_2/365:.2f} años)")
    print()
    
    print("Inflación (CER):")
    print(f"  Bono 1: {bond1.inflacion_periodo:.2f}%")
    print(f"  Bono 2: {bond2.inflacion_periodo:.2f}%")
    print()
    
    print("Rendimiento real:")
    print(f"  Bono 1: {bond1.rendimiento_real:.2f}%")
    print(f"  Bono 2: {bond2.rendimiento_real:.2f}%")
    print()
    
    # Calcular rendimiento real del portafolio
    inflacion_promedio = (bond1.inflacion_periodo + bond2.inflacion_periodo) / 2
    rendimiento_real_portafolio = ((1 + tir_portafolio) / (1 + inflacion_promedio/100) - 1) * 100
    print(f"  Portafolio: {rendimiento_real_portafolio:.2f}%")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
