"""
Ejemplo de uso de la clase BondTX26 para análisis de bonos CER-linked.
"""

from datetime import date
from bond_tx26 import BondTX26
from ejemplo_tx26_flujos_reales import descargar_cer_bcra, leer_cer_bcra
from niif_valuation.calendars import CalendarManager


def main():
    print("=" * 80)
    print("EJEMPLO DE USO DE LA CLASE BondTX26")
    print("=" * 80)
    print()
    
    # ==========================================
    # 1. PREPARAR DATOS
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
    # 3. DEFINIR DATOS DEL BONO TX26
    # ==========================================
    print("3. Configurando bono TX26...")
    
    fecha_emision = date(2020, 9, 4)
    fecha_compra = date(2024, 11, 1)
    fecha_reporte = date(2026, 1, 2)
    precio_compra = 1970.01
    precio_mercado = 1153.50
    
    flujos_base = [
        {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
        {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
        {'fecha': date(2025, 11, 10), 'monto': 20.60333333},
        {'fecha': date(2026, 5, 11), 'monto': 20.40222222},
        {'fecha': date(2026, 11, 9), 'monto': 20.19777778},
    ]
    
    print(f"   Emisión:  {fecha_emision}")
    print(f"   Compra:   {fecha_compra} (${precio_compra:,.2f})")
    print(f"   Reporte:  {fecha_reporte} (${precio_mercado:,.2f})")
    print(f"   Flujos:   {len(flujos_base)}")
    print()
    
    # ==========================================
    # 4. CREAR INSTANCIA DE BondTX26
    # ==========================================
    print("4. Creando instancia de BondTX26...")
    print()
    
    bond = BondTX26(
        fecha_emision=fecha_emision,
        fecha_compra=fecha_compra,
        fecha_reporte=fecha_reporte,
        precio_compra=precio_compra,
        precio_mercado=precio_mercado,
        flujos_base=flujos_base,
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print(bond)
    print()
    
    # ==========================================
    # 5. ACCEDER A PROPIEDADES
    # ==========================================
    print("=" * 80)
    print("PROPIEDADES DEL BONO")
    print("=" * 80)
    print()
    
    print("CER:")
    fecha_cer_emision, cer_emision = bond.cer_emision
    fecha_cer_compra, cer_compra = bond.cer_compra
    fecha_cer_reporte, cer_reporte = bond.cer_reporte
    
    print(f"  Emisión:  {cer_emision:,.4f} (fijación: {fecha_cer_emision})")
    print(f"  Compra:   {cer_compra:,.4f} (fijación: {fecha_cer_compra})")
    print(f"  Reporte:  {cer_reporte:,.4f} (fijación: {fecha_cer_reporte})")
    print()
    
    print("TIR:")
    print(f"  TIR de compra:      {bond.tir_compra * 100:.4f}%")
    print(f"  TIR de mercado:     {bond.tir_mercado * 100:.4f}%")
    print(f"  TIR de rendimiento: {bond.tir_rendimiento * 100:.4f}%")
    print()
    
    print("VALORES:")
    print(f"  Valor contable:     ${bond.valor_contable:,.2f}")
    print(f"  Precio de mercado:  ${bond.precio_mercado:,.2f}")
    print(f"  Diferencia:         ${bond.precio_mercado - bond.valor_contable:,.2f}")
    print()
    
    print("FLUJOS COBRADOS (compra → reporte):")
    for f in bond.flujos_cobrados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f} (CER {f['cer']:,.4f})")
    total_flujos = sum(f['monto_actualizado'] for f in bond.flujos_cobrados_reporte)
    print(f"  TOTAL: ${total_flujos:,.2f}")
    print()
    
    print("RESULTADO:")
    print(f"  Ganancia/(Pérdida): ${bond.ganancia_perdida:,.2f}")
    print(f"  Rendimiento:        {(bond.ganancia_perdida / bond.precio_compra) * 100:.2f}%")
    print(f"  Inflación (CER):    {bond.inflacion_periodo:.2f}%")
    print(f"  Rendimiento real:   {bond.rendimiento_real:.2f}%")
    print()
    
    # ==========================================
    # 6. CALCULAR DEVENGO CONTABLE
    # ==========================================
    print("=" * 80)
    print("DEVENGO CONTABLE")
    print("=" * 80)
    print()
    
    fecha_inicio = date(2025, 11, 1)
    fecha_fin = date(2025, 12, 1)
    
    print(f"Período: {fecha_inicio} → {fecha_fin}")
    print()
    
    devengo = bond.calcular_devengo_contable(fecha_inicio, fecha_fin)
    
    print(f"Valor contable al {fecha_inicio}: ${devengo['valor_contable_inicio']:,.2f}")
    print(f"  CER: {devengo['cer_inicio'][1]:,.4f} (fijación: {devengo['cer_inicio'][0]})")
    print()
    
    if devengo['flujos_cobrados']:
        print("Flujos cobrados en el período:")
        for f in devengo['flujos_cobrados']:
            print(f"  {f['fecha']}: ${f['monto']:,.2f}")
        print(f"  TOTAL: ${devengo['total_flujos_cobrados']:,.2f}")
    else:
        print("Sin flujos cobrados en el período")
    print()
    
    print(f"Valor contable al {fecha_fin}: ${devengo['valor_contable_fin']:,.2f}")
    print(f"  CER: {devengo['cer_fin'][1]:,.4f} (fijación: {devengo['cer_fin'][0]})")
    print()
    
    print(f"DEVENGO CONTABLE: ${devengo['devengo_contable']:,.2f}")
    print()
    
    # ==========================================
    # 7. RESUMEN COMPLETO
    # ==========================================
    print("=" * 80)
    print("RESUMEN COMPLETO (método .resumen())")
    print("=" * 80)
    print()
    
    resumen = bond.resumen()
    
    print("Fechas:")
    for k, v in resumen['fechas'].items():
        print(f"  {k:12s}: {v}")
    print()
    
    print("TIR (%):")
    for k, v in resumen['tir'].items():
        print(f"  {k:12s}: {v:.4f}%")
    print()
    
    print("Resultado:")
    for k, v in resumen['resultado'].items():
        if 'porcentaje' in k or 'inflacion' in k or 'rendimiento' in k:
            print(f"  {k:20s}: {v:.2f}%")
        else:
            print(f"  {k:20s}: ${v:,.2f}")
    print()
    
    # ==========================================
    # 8. CALCULAR VALOR CONTABLE EN OTRAS FECHAS
    # ==========================================
    print("=" * 80)
    print("VALOR CONTABLE EN DIFERENTES FECHAS")
    print("=" * 80)
    print()
    
    fechas_interes = [
        date(2024, 12, 31),
        date(2025, 6, 30),
        date(2025, 11, 1),
        date(2025, 12, 31),
        date(2026, 1, 2)
    ]
    
    for fecha in fechas_interes:
        try:
            vc = bond.calcular_valor_contable(fecha)
            print(f"  {fecha}: ${vc:,.2f}")
        except Exception as e:
            print(f"  {fecha}: Error - {e}")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
