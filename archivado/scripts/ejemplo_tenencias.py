"""
Ejemplo de uso de tenencias (VN) diferentes en bonos TX26.
Demuestra cómo el parámetro tenencia escala correctamente los flujos y cálculos.
"""

from datetime import date
import pandas as pd
import requests
import warnings
warnings.filterwarnings('ignore')

from niif_valuation.calendars import CalendarManager
from bond_tx26 import BondTX26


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
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date', 'value'])
    df = df.sort_values('date').reset_index(drop=True)
    return df


def main():
    print("=" * 80)
    print("EJEMPLO: BONOS TX26 CON DIFERENTES TENENCIAS (VN)")
    print("=" * 80)
    print()
    
    # ==========================================
    # CONFIGURACIÓN
    # ==========================================
    print("Configurando datos...")
    
    if not descargar_cer_bcra():
        return
    
    df_cer = leer_cer_bcra()
    
    # Configurar calendario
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
        '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',
        # 2025
        '2025-01-01', '2025-03-03', '2025-03-04', '2025-03-24',
        '2025-04-02', '2025-04-17', '2025-04-18', '2025-05-01',
        '2025-05-25', '2025-06-16', '2025-06-20', '2025-07-09',
        '2025-08-18', '2025-10-12', '2025-10-13', '2025-11-06', '2025-11-21', '2025-11-24',
        '2025-12-08', '2025-12-24', '2025-12-25', '2025-12-31',
        # 2026
        '2026-01-01', '2026-02-16', '2026-02-17', '2026-03-24',
        '2026-04-02', '2026-04-03', '2026-05-01', '2026-05-25',
        '2026-06-15', '2026-06-20', '2026-07-09', '2026-08-17',
        '2026-10-12', '2026-11-06', '2026-11-20', '2026-11-23', '2026-12-08',
        '2026-12-25',
    ]
    
    calendar_manager = CalendarManager()
    calendar_manager.load_holidays(feriados_argentina)
    
    print(f"✓ CER cargado: {len(df_cer)} registros")
    print(f"✓ Calendario configurado: {len(feriados_argentina)} feriados")
    print()
    
    # ==========================================
    # CREAR BONOS CON DIFERENTES TENENCIAS
    # ==========================================
    print("=" * 80)
    print("BONOS CON DIFERENTES TENENCIAS")
    print("=" * 80)
    print()
    
    print("Todos los bonos se compran el mismo día y al mismo precio,")
    print("pero con diferentes valores nominales (tenencias).")
    print()
    
    # Crear bonos con diferentes tenencias
    fecha_compra = date(2024, 11, 1)
    fecha_reporte = date(2026, 1, 2)
    precio_compra = 1970.01  # Por VN=100
    precio_mercado = 1153.50  # Por VN=100
    
    tenencias = [100, 250, 500, 1000]
    bonos = []
    
    for tenencia in tenencias:
        bond = BondTX26(
            tenencia=tenencia,
            fecha_compra=fecha_compra,
            fecha_reporte=fecha_reporte,
            precio_compra=precio_compra,
            precio_mercado=precio_mercado,
            df_cer=df_cer,
            calendar_manager=calendar_manager
        )
        bonos.append(bond)
    
    # ==========================================
    # COMPARAR RESULTADOS
    # ==========================================
    print("=" * 80)
    print("COMPARACIÓN DE RESULTADOS")
    print("=" * 80)
    print()
    
    print(f"Fecha de compra:  {fecha_compra}")
    print(f"Fecha de reporte: {fecha_reporte}")
    print(f"Precio (VN=100):  ${precio_compra:,.2f}")
    print()
    
    print("=" * 80)
    print(f"{'VN':<10} {'Inversión Real':<20} {'Valor Contable':<20} {'TIR Compra':<15}")
    print("=" * 80)
    
    for bond in bonos:
        print(f"{bond.tenencia:<10,.0f} ${bond.inversion_real:>18,.2f} ${bond.valor_contable:>18,.2f} {bond.tir_compra*100:>14,.4f}%")
    
    print()
    print("OBSERVACIONES:")
    print()
    print("1. TIR: Las TIRs son IDÉNTICAS para todos los bonos")
    print("   → La TIR es independiente de la tenencia")
    print("   → Solo depende de precio/flujos relativos")
    print()
    print("2. ESCALAMIENTO LINEAL:")
    print(f"   → VN=100:  Inversión = ${bonos[0].inversion_real:,.2f}")
    print(f"   → VN=250:  Inversión = ${bonos[1].inversion_real:,.2f} = {bonos[1].inversion_real/bonos[0].inversion_real:.1f}x")
    print(f"   → VN=500:  Inversión = ${bonos[2].inversion_real:,.2f} = {bonos[2].inversion_real/bonos[0].inversion_real:.1f}x")
    print(f"   → VN=1000: Inversión = ${bonos[3].inversion_real:,.2f} = {bonos[3].inversion_real/bonos[0].inversion_real:.1f}x")
    print()
    
    # ==========================================
    # FLUJOS REALES
    # ==========================================
    print("=" * 80)
    print("FLUJOS FUTUROS REALES (desde fecha de reporte)")
    print("=" * 80)
    print()
    
    for i, bond in enumerate(bonos):
        print(f"VN = {bond.tenencia:,.0f}:")
        for flujo in bond.flujos_actualizados_reporte:
            print(f"  {flujo['fecha']}: ${flujo['monto_actualizado']:,.2f}")
        print()
    
    print("OBSERVACIÓN:")
    print("Los flujos también escalan linealmente con la tenencia.")
    print(f"Por ejemplo, flujo de 11/05/2026:")
    print(f"  VN=100:  ${bonos[0].flujos_actualizados_reporte[0]['monto_actualizado']:,.2f}")
    print(f"  VN=250:  ${bonos[1].flujos_actualizados_reporte[0]['monto_actualizado']:,.2f}")
    print(f"  VN=500:  ${bonos[2].flujos_actualizados_reporte[0]['monto_actualizado']:,.2f}")
    print(f"  VN=1000: ${bonos[3].flujos_actualizados_reporte[0]['monto_actualizado']:,.2f}")
    print()
    
    # ==========================================
    # PORTAFOLIO CON TENENCIAS DIFERENTES
    # ==========================================
    print("=" * 80)
    print("PORTAFOLIO CON TENENCIAS DIFERENTES")
    print("=" * 80)
    print()
    
    print("Creando portafolio sumando bonos con diferentes tenencias...")
    portafolio = bonos[0] + bonos[1] + bonos[2] + bonos[3]
    
    print(f"Portafolio: {portafolio}")
    print()
    
    print("RESUMEN DEL PORTAFOLIO:")
    print(f"  Cantidad de bonos:    {len(portafolio.bonos)}")
    print(f"  Tenencia total:       {sum(b.tenencia for b in portafolio.bonos):,.0f}")
    print(f"  Inversión total:      ${portafolio.inversion_total:,.2f}")
    print(f"  Valor contable total: ${portafolio.valor_contable_total:,.2f}")
    print(f"  Valor mercado total:  ${portafolio.precio_mercado_total:,.2f}")
    print()
    print(f"  TIR de compra:        {portafolio.tir_compra_portafolio * 100:.4f}%")
    print(f"  TIR de mercado:       {portafolio.tir_mercado_portafolio * 100:.4f}%")
    print(f"  TIR de rendimiento:   {portafolio.tir_rendimiento_portafolio * 100:.4f}%")
    print()
    
    print("OBSERVACIÓN:")
    print("La TIR del portafolio es igual a la TIR individual porque")
    print("todos los bonos tienen el mismo precio y fecha de compra,")
    print("solo difieren en tenencia (que escala linealmente).")
    print()
    
    # ==========================================
    # FLUJOS CONSOLIDADOS
    # ==========================================
    print("=" * 80)
    print("FLUJOS CONSOLIDADOS DEL PORTAFOLIO")
    print("=" * 80)
    print()
    
    flujos_consolidados = portafolio._consolidar_flujos_futuros()
    
    print("Suma de flujos de todos los bonos por fecha:")
    for fecha, monto in sorted(flujos_consolidados.items()):
        print(f"  {fecha}: ${monto:,.2f}")
    
    print()
    print("VERIFICACIÓN:")
    tenencia_total = sum(b.tenencia for b in portafolio.bonos)
    primer_flujo_vn100 = bonos[0].flujos_actualizados_reporte[0]['monto_actualizado']
    primer_flujo_total = primer_flujo_vn100 * (tenencia_total / 100)
    print(f"  Flujo esperado (11/05/2026) para VN={tenencia_total:,.0f}:")
    print(f"    ${primer_flujo_total:,.2f}")
    print(f"  Flujo consolidado real:")
    print(f"    ${list(sorted(flujos_consolidados.values()))[0]:,.2f}")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
