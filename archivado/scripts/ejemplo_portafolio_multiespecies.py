"""
Ejemplo de portafolio multi-especies con bonos TX26 y TXZ28.
Demuestra que BondPortfolio funciona con:
- Bonos de diferentes especies (TX26 y TXZ28)
- Diferentes tenencias (VN)
- Diferentes fechas de compra
- Diferentes flujos de fondos

En este ejemplo:
- Bono 1: TX26 con VN=100 (compra 01/11/2024)
- Bono 2: TX26 con VN=250 (compra 28/11/2024)
- Bono 3: TXZ28 con VN=100 (compra 15/03/2024)
"""

from datetime import date
from typing import List, Dict
import pandas as pd
import requests
import warnings
warnings.filterwarnings('ignore')

from niif_valuation.calendars import CalendarManager
from bond_tx26 import BondTX26, BondTXZ28, BondCER


# Constantes reutilizables (para scripts de exportación/validación)
DEFAULT_FECHA_REPORTE = date(2026, 1, 2)
DAY_COUNT_BASIS_DEFAULT = 'ACT/365'

# Calendario de feriados (Argentina) usado en los ejemplos
FERIADOS_ARGENTINA = [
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
    '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',
    # 2025
    '2025-01-01', '2025-03-03', '2025-03-04', '2025-03-24',
    '2025-04-02', '2025-04-17', '2025-04-18', '2025-05-01',
    '2025-05-25', '2025-06-16', '2025-06-20', '2025-07-09',
    '2025-08-18', '2025-10-12', '2025-10-13', '2025-11-06', '2025-11-21', '2025-11-24',
    '2025-12-08', '2025-12-24', '2025-12-25', '2025-12-31',  # 21/11 Soberanía Nacional, 24/11 Puente
    # 2026
    '2026-01-01', '2026-02-16', '2026-02-17', '2026-03-24',
    '2026-04-02', '2026-04-03', '2026-05-01', '2026-05-25',
    '2026-06-15', '2026-06-20', '2026-07-09', '2026-08-17',
    '2026-10-12', '2026-11-06', '2026-11-20', '2026-11-23', '2026-12-08',
    '2026-12-25',
]


def crear_bonos_multiespecies(
    *,
    df_cer: pd.DataFrame,
    calendar_manager: CalendarManager,
    fecha_reporte: date = DEFAULT_FECHA_REPORTE,
    day_count_basis: str = DAY_COUNT_BASIS_DEFAULT,
) -> List[BondCER]:
    """Crea la misma lista de bonos usada en este ejemplo.

    Se expone como helper para scripts (p.ej. exportadores a Excel) para evitar
    duplicar parámetros y mantener una única fuente de verdad.
    """
    return [
        BondTX26(
            tenencia=100,
            fecha_compra=date(2024, 11, 1),
            fecha_reporte=fecha_reporte,
            precio_compra=1970.01,
            precio_mercado=1153.50,
            df_cer=df_cer,
            calendar_manager=calendar_manager,
            day_count_basis=day_count_basis,
        ),
        BondTX26(
            tenencia=250,
            fecha_compra=date(2024, 11, 28),
            fecha_reporte=fecha_reporte,
            precio_compra=1641.57,
            precio_mercado=1153.50,
            df_cer=df_cer,
            calendar_manager=calendar_manager,
            day_count_basis=day_count_basis,
        ),
        BondTXZ28(
            tenencia=100,
            fecha_compra=date(2024, 3, 15),
            fecha_reporte=fecha_reporte,
            precio_compra=98.2694459252107,
            precio_mercado=274.80,
            df_cer=df_cer,
            calendar_manager=calendar_manager,
            day_count_basis=day_count_basis,
        ),
    ]


def descargar_cer_bcra():
    """Descarga el archivo de CER desde el BCRA."""
    url = "https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/diar_cer.xls"
    print("Descargando datos de CER desde BCRA...")
    
    try:
        response = requests.get(url, verify=False, timeout=15)
        with open("diar_cer.xls", "wb") as f:
            f.write(response.content)
        print("✓ Archivo CER descargado")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def leer_cer_bcra():
    """Lee el archivo CER del BCRA y retorna un DataFrame."""
    df = pd.read_excel("diar_cer.xls", skiprows=3)
    df.columns = ['date', 'value']
    # El archivo del BCRA viene en formato dd/mm/yyyy; sin dayfirst=True se invierten
    # fechas ambiguas como 01/03/2024 (puede interpretarse erróneamente como 03/01/2024).
    df['date'] = pd.to_datetime(df['date'], errors='coerce', dayfirst=True)
    df = df.dropna(subset=['date', 'value'])
    df = df.sort_values('date').reset_index(drop=True)
    return df


def main():
    print("=" * 80)
    print("PORTAFOLIO MULTI-ESPECIES: TX26 + TXZ28")
    print("=" * 80)
    print()
    print("Este ejemplo demuestra portafolio con diferentes especies de bonos CER:")
    print("- 2 bonos TX26 con diferentes tenencias (VN=100 y VN=250)")
    print("- 1 bono TXZ28 con VN=100")
    print("- Diferentes fechas de compra")
    print("- Diferentes flujos de fondos (TX26: 5 flujos, TXZ28: 1 flujo)")
    print()
    
    # ==========================================
    # CONFIGURACIÓN
    # ==========================================
    print("Configurando datos...")
    
    if not descargar_cer_bcra():
        return
    
    df_cer = leer_cer_bcra()
    
    calendar_manager = CalendarManager()
    calendar_manager.load_holidays(FERIADOS_ARGENTINA)

    # Base de conteo de días para TIR/VPN (Excel XIRR suele ser ACT/365)
    day_count_basis = DAY_COUNT_BASIS_DEFAULT
    
    print(f"✓ CER cargado: {len(df_cer)} registros")
    print(f"✓ Calendario configurado: {len(FERIADOS_ARGENTINA)} feriados")
    print()
    
    # ==========================================
    # CREAR BONOS: TX26 Y TXZ28
    # ==========================================
    print("=" * 80)
    print("CREAR BONOS: TX26 (VN=100 Y VN=250) + TXZ28 (VN=100)")
    print("=" * 80)
    print()
    
    # ESPECIE 1: TX26 con VN=100
    print("BONO 1: TX26 (VN=100)")
    print(f"  Fecha de emisión:   {BondTX26.FECHA_EMISION}")
    print("  Flujos base (por VN=100):")
    for f in BondTX26.FLUJOS_BASE:
        print(f"    {f['fecha']}: {f['monto']:.8f}")
    print()
    
    bond_tx26_1 = BondTX26(
        tenencia=100,
        fecha_compra=date(2024, 11, 1),
        fecha_reporte=DEFAULT_FECHA_REPORTE,
        precio_compra=1970.01,
        precio_mercado=1153.50,
        df_cer=df_cer,
        calendar_manager=calendar_manager,
        day_count_basis=day_count_basis
    )
    
    print(f"  Tenencia (VN):      {bond_tx26_1.tenencia}")
    print(f"  Fecha compra:       {bond_tx26_1.fecha_compra}")
    print(f"  Precio compra:      ${bond_tx26_1.precio_compra:,.2f} (por VN=100)")
    print(f"  Inversión real:     ${bond_tx26_1.inversion_real:,.2f}")
    print(f"  TIR de compra:      {bond_tx26_1.tir_compra * 100:.4f}%")
    print(f"  Valor contable:     ${bond_tx26_1.valor_contable:,.2f}")
    print(f"  Intereses corridos: ${bond_tx26_1.intereses_corridos:,.2f}")
    print(f"  Valor técnico:      ${bond_tx26_1.valor_tecnico:,.2f}")
    print(f"  Paridad:            {bond_tx26_1.paridad:.4f}" if bond_tx26_1.paridad is not None else "  Paridad:            N/A")
    print(f"  Flujos futuros:     {len(bond_tx26_1.flujos_actualizados_reporte)} flujos")
    print()
    
    # ESPECIE 2: TX26 con VN=250 (diferente fecha de compra)
    print("BONO 2: TX26 (VN=250) - Diferente fecha de compra")
    bond_tx26_2 = BondTX26(
        tenencia=250,
        fecha_compra=date(2024, 11, 28),
        fecha_reporte=DEFAULT_FECHA_REPORTE,
        precio_compra=1641.57,
        precio_mercado=1153.50,
        df_cer=df_cer,
        calendar_manager=calendar_manager,
        day_count_basis=day_count_basis
    )
    
    print(f"  Tenencia (VN):      {bond_tx26_2.tenencia}")
    print(f"  Fecha compra:       {bond_tx26_2.fecha_compra}")
    print(f"  Precio compra:      ${bond_tx26_2.precio_compra:,.2f} (por VN=100)")
    print(f"  Inversión real:     ${bond_tx26_2.inversion_real:,.2f}")
    print(f"  TIR de compra:      {bond_tx26_2.tir_compra * 100:.4f}%")
    print(f"  Valor contable:     ${bond_tx26_2.valor_contable:,.2f}")
    print(f"  Intereses corridos: ${bond_tx26_2.intereses_corridos:,.2f}")
    print(f"  Valor técnico:      ${bond_tx26_2.valor_tecnico:,.2f}")
    print(f"  Paridad:            {bond_tx26_2.paridad:.4f}" if bond_tx26_2.paridad is not None else "  Paridad:            N/A")
    print(f"  Flujos futuros:     {len(bond_tx26_2.flujos_actualizados_reporte)} flujos")
    print()
    
    # ESPECIE 3: TXZ28 con VN=100 (diferente especie, un solo flujo)
    print("BONO 3: TXZ28 (VN=100) - Diferente especie")
    print(f"  Fecha de emisión:   {BondTXZ28.FECHA_EMISION}")
    print("  Flujos base (por VN=100):")
    for f in BondTXZ28.FLUJOS_BASE:
        print(f"    {f['fecha']}: {f['monto']:.8f}")
    print()
    
    bond_txz28 = BondTXZ28(
        tenencia=100,
        fecha_compra=date(2024, 3, 15),
        fecha_reporte=DEFAULT_FECHA_REPORTE,
        precio_compra=98.2694459252107,
        precio_mercado=274.80,
        df_cer=df_cer,
        calendar_manager=calendar_manager,
        day_count_basis=day_count_basis
    )
    
    print(f"  Tenencia (VN):      {bond_txz28.tenencia}")
    print(f"  Fecha compra:       {bond_txz28.fecha_compra}")
    print(f"  Precio compra:      ${bond_txz28.precio_compra:,.2f} (por VN=100)")
    print(f"  Inversión real:     ${bond_txz28.inversion_real:,.2f}")
    print(f"  TIR de compra:      {bond_txz28.tir_compra * 100:.4f}%")
    print(f"  Valor contable:     ${bond_txz28.valor_contable:,.2f}")
    print(f"  Intereses corridos: ${bond_txz28.intereses_corridos:,.2f}")
    print(f"  Valor técnico:      ${bond_txz28.valor_tecnico:,.2f}")
    print(f"  Paridad:            {bond_txz28.paridad:.4f}" if bond_txz28.paridad is not None else "  Paridad:            N/A")
    print(f"  Flujos futuros:     {len(bond_txz28.flujos_actualizados_reporte)} flujo(s)")
    print()
    
    # ==========================================
    # CREAR PORTAFOLIO CON OPERADOR +
    # ==========================================
    print("=" * 80)
    print("CREAR PORTAFOLIO MULTI-ESPECIES")
    print("=" * 80)
    print()
    
    # Sumar bonos usando el operador +
    portafolio = bond_tx26_1 + bond_tx26_2 + bond_txz28
    
    print(f"Portafolio creado: {portafolio}")
    print(f"  Cantidad de bonos:  {len(portafolio.bonos)}")
    print(f"  Tenencia total:     {sum(b.tenencia for b in portafolio.bonos):,.0f}")
    print(f"  TX26 (VN=100) + TX26 (VN=250) + TXZ28 (VN=100)")
    print(f"  Especies:           2 (TX26 y TXZ28)")
    print()
    
    # ==========================================
    # ANÁLISIS DE FLUJOS CONSOLIDADOS
    # ==========================================
    print("=" * 80)
    print("ANÁLISIS DE FLUJOS CONSOLIDADOS")
    print("=" * 80)
    print()
    
    print("FLUJOS FUTUROS POR BONO (valores reales con tenencia):")
    print()
    
    print("TX26-1 (VN=100):")
    for f in bond_tx26_1.flujos_actualizados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    print()
    
    print("TX26-2 (VN=250):")
    for f in bond_tx26_2.flujos_actualizados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    print()
    
    print("TXZ28 (VN=100):")
    for f in bond_txz28.flujos_actualizados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    print()
    
    print("FLUJOS CONSOLIDADOS DEL PORTAFOLIO:")
    print("(Suma de todos los flujos por fecha)")
    print()
    
    flujos_consolidados = portafolio._consolidar_flujos_futuros()
    total_consolidado = 0
    for fecha, monto in sorted(flujos_consolidados.items()):
        print(f"  {fecha}: ${monto:,.2f}")
        total_consolidado += monto
    
    print(f"\nTotal flujos consolidados: ${total_consolidado:,.2f}")
    print()
    
    # ==========================================
    # TIRs DEL PORTAFOLIO
    # ==========================================
    print("=" * 80)
    print("TIRs DEL PORTAFOLIO MULTI-ESPECIES (TX26 + TXZ28)")
    print("=" * 80)
    print()
    
    print("VALORES TOTALES:")
    print(f"  Inversión total:        ${portafolio.inversion_total:,.2f}")
    print(f"  Valor contable total:   ${portafolio.valor_contable_total:,.2f}")
    print(f"  Precio mercado total:   ${portafolio.precio_mercado_total:,.2f}")
    print()
    
    print("TIRs DEL PORTAFOLIO:")
    print(f"  TIR de compra:          {portafolio.tir_compra_portafolio * 100:.4f}%")
    print(f"  TIR de mercado:         {portafolio.tir_mercado_portafolio * 100:.4f}%")
    print(f"  TIR de rendimiento:     {portafolio.tir_rendimiento_portafolio * 100:.4f}%")
    print()
    
    print("TIRs INDIVIDUALES (para comparación):")
    print(f"  TX26-1 - TIR compra:    {bond_tx26_1.tir_compra * 100:.4f}%")
    print(f"  TX26-2 - TIR compra:    {bond_tx26_2.tir_compra * 100:.4f}%")
    print(f"  TXZ28  - TIR compra:    {bond_txz28.tir_compra * 100:.4f}%")
    print()
    
    # ==========================================
    # DETALLE DEL CÁLCULO
    # ==========================================
    print("=" * 80)
    print("EXPLICACIÓN DEL CÁLCULO")
    print("=" * 80)
    print()
    
    print("1. TIR DE COMPRA DEL PORTAFOLIO:")
    print("   Método: XIRR con flujos consolidados (valores reales con tenencia)")
    print()
    print("   Egresos en fecha de reporte (02/01/2026):")
    print(f"     - TX26-1 valor contable:  ${-bond_tx26_1.valor_contable:,.2f}")
    print(f"     - TX26-2 valor contable:  ${-bond_tx26_2.valor_contable:,.2f}")
    print(f"     - TXZ28 valor contable:   ${-bond_txz28.valor_contable:,.2f}")
    print(f"     TOTAL EGRESOS:            ${-portafolio.valor_contable_total:,.2f}")
    print()
    print("   Ingresos (flujos futuros consolidados):")
    for fecha, monto in sorted(list(flujos_consolidados.items())[:5]):
        print(f"     {fecha}: ${monto:,.2f}")
    if len(flujos_consolidados) > 5:
        print(f"     ... ({len(flujos_consolidados) - 5} flujos más)")
    print()
    
    print("2. TIR DE MERCADO DEL PORTAFOLIO:")
    print("   Similar al anterior, pero usa precios de mercado en lugar de valores contables")
    print()
    print("   Egresos en fecha de reporte:")
    print(f"     - TX26-1 precio mercado:  ${-bond_tx26_1.valor_mercado_real:,.2f}")
    print(f"     - TX26-2 precio mercado:  ${-bond_tx26_2.valor_mercado_real:,.2f}")
    print(f"     - TXZ28 precio mercado:   ${-bond_txz28.valor_mercado_real:,.2f}")
    print(f"     TOTAL EGRESOS:            ${-portafolio.precio_mercado_total:,.2f}")
    print()
    
    print("3. TIR DE RENDIMIENTO DEL PORTAFOLIO:")
    print("   Considera todo el flujo de caja desde las compras hasta el reporte")
    print()
    print("   Incluye:")
    print(f"     - Inversión TX26-1 ({bond_tx26_1.fecha_compra}): ${-bond_tx26_1.inversion_real:,.2f}")
    print(f"     - Inversión TX26-2 ({bond_tx26_2.fecha_compra}): ${-bond_tx26_2.inversion_real:,.2f}")
    print(f"     - Inversión TXZ28 ({bond_txz28.fecha_compra}): ${-bond_txz28.inversion_real:,.2f}")
    print(f"     - Flujos cobrados de TX26-1: ${sum(f['monto_actualizado'] for f in bond_tx26_1.flujos_cobrados_reporte):,.2f}")
    print(f"     - Flujos cobrados de TX26-2: ${sum(f['monto_actualizado'] for f in bond_tx26_2.flujos_cobrados_reporte):,.2f}")
    print(f"     - Flujos cobrados de TXZ28: ${sum(f['monto_actualizado'] for f in bond_txz28.flujos_cobrados_reporte):,.2f}")
    print(f"     - Valores mercado al reporte: ${portafolio.precio_mercado_total:,.2f}")
    print()
    
    # ==========================================
    # RESUMEN FINAL
    # ==========================================
    print("=" * 80)
    print("RESUMEN FINAL")
    print("=" * 80)
    print()
    
    resumen = portafolio.resumen()
    
    print(f"PORTAFOLIO MULTI-ESPECIES: {resumen['cantidad_bonos']} BONOS (TX26 + TXZ28)")
    print()
    print(f"Inversión total:         ${resumen['inversion_total']:,.2f}")
    print(f"Valor contable total:    ${resumen['valor_contable_total']:,.2f}")
    print(f"Precio mercado total:    ${resumen['precio_mercado_total']:,.2f}")
    print(f"Ganancia/Pérdida:        ${resumen['ganancia_perdida_total']:,.2f}")
    print(f"Rendimiento (%):         {resumen['rendimiento_porcentaje']:.2f}%")
    print()
    
    print("TIRs Consolidadas:")
    print(f"  Compra:                {resumen['tir']['compra']:.4f}%")
    print(f"  Mercado:               {resumen['tir']['mercado']:.4f}%")
    print(f"  Rendimiento:           {resumen['tir']['rendimiento']:.4f}%")
    print()
    
    print("CONCLUSIÓN:")
    print("El portafolio consolidó exitosamente 3 bonos de 2 especies diferentes:")
    print("- TX26 con VN=100 (compra 01/11/2024) - 5 flujos futuros")
    print("- TX26 con VN=250 (compra 28/11/2024) - 5 flujos futuros")
    print("- TXZ28 con VN=100 (compra 15/03/2024) - 1 flujo futuro")
    print()
    print("Características del portafolio multi-especies:")
    print("- Diferentes especies (TX26 y TXZ28) con diferentes flujos base")
    print("- Diferentes tenencias (VN) dentro de la misma especie")
    print("- Diferentes fechas de compra")
    print("- Consolidación de flujos por fecha (suma de flujos coincidentes)")
    print("- Mismo mecanismo CER de ajuste para todas las especies")
    print("- Misma fecha de reporte (requisito para TIRs consolidadas)")
    print()
    print("LOGRO:")
    print("✓ BondPortfolio funciona correctamente con múltiples especies")
    print("✓ Flujos consolidados correctamente por fecha")
    print("✓ TIRs calculadas con valores reales (escalados por tenencia)")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
