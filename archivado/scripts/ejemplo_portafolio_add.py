"""
Ejemplo de uso del método __add__ para crear portafolios de bonos TX26.
Demuestra cómo sumar bonos y calcular TIRs del portafolio correctamente.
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
    print("EJEMPLO: PORTAFOLIO DE BONOS TX26 USANDO __add__")
    print("=" * 80)
    print()
    
    # ==========================================
    # PASO 1: CONFIGURAR DATOS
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
        '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',  # 18/11 Soberanía Nacional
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
    
    calendar_manager = CalendarManager()
    calendar_manager.load_holidays(feriados_argentina)
    
    print(f"✓ CER cargado: {len(df_cer)} registros")
    print(f"✓ Calendario configurado: {len(feriados_argentina)} feriados")
    print()
    
    # ==========================================
    # PASO 2: CREAR BONOS INDIVIDUALES
    # ==========================================
    print("=" * 80)
    print("PASO 2: Crear bonos individuales")
    print("=" * 80)
    print()
    
    # Bono 1: Compra 01/11/2024 con VN=100
    print("Bono 1 - Compra 01/11/2024 (VN=100)")
    bond1 = BondTX26(
        tenencia=100,
        fecha_compra=date(2024, 11, 1),
        fecha_reporte=date(2026, 1, 2),
        precio_compra=1970.01,  # Por VN=100
        precio_mercado=1153.50,  # Por VN=100
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print(f"  Tenencia (VN):      {bond1.tenencia}")
    print(f"  Precio compra:      ${bond1.precio_compra:,.2f} (por VN=100)")
    print(f"  Inversión real:     ${bond1.inversion_real:,.2f}")
    print(f"  TIR de compra:      {bond1.tir_compra * 100:.4f}%")
    print(f"  TIR de mercado:     {bond1.tir_mercado * 100:.4f}%")
    print(f"  TIR de rendimiento: {bond1.tir_rendimiento * 100:.4f}%")
    print(f"  Valor contable:     ${bond1.valor_contable:,.2f}")
    print()
    
    # Bono 2: Compra 28/11/2024 con VN=100
    print("Bono 2 - Compra 28/11/2024 (VN=100)")
    bond2 = BondTX26(
        tenencia=100,
        fecha_compra=date(2024, 11, 28),
        fecha_reporte=date(2026, 1, 2),
        precio_compra=1641.57,  # Por VN=100
        precio_mercado=1153.50,  # Por VN=100
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print(f"  Tenencia (VN):      {bond2.tenencia}")
    print(f"  Precio compra:      ${bond2.precio_compra:,.2f} (por VN=100)")
    print(f"  Inversión real:     ${bond2.inversion_real:,.2f}")
    print(f"  TIR de compra:      {bond2.tir_compra * 100:.4f}%")
    print(f"  TIR de mercado:     {bond2.tir_mercado * 100:.4f}%")
    print(f"  TIR de rendimiento: {bond2.tir_rendimiento * 100:.4f}%")
    print(f"  Valor contable:     ${bond2.valor_contable:,.2f}")
    print()
    
    # ==========================================
    # PASO 3: CREAR PORTAFOLIO USANDO __add__
    # ==========================================
    print("=" * 80)
    print("PASO 3: Crear portafolio usando el operador +")
    print("=" * 80)
    print()
    
    # Sumar bonos usando el operador +
    portafolio = bond1 + bond2
    
    print(f"Portafolio creado: {portafolio}")
    print()
    
    # ==========================================
    # PASO 4: ANALIZAR PORTAFOLIO
    # ==========================================
    print("=" * 80)
    print("PASO 4: Análisis del portafolio")
    print("=" * 80)
    print()
    
    print("VALORES TOTALES:")
    print(f"  Inversión total:        ${portafolio.inversion_total:,.2f}")
    print(f"  Valor contable total:   ${portafolio.valor_contable_total:,.2f}")
    print(f"  Precio mercado total:   ${portafolio.precio_mercado_total:,.2f}")
    print(f"  Ganancia/Pérdida:       ${portafolio.ganancia_perdida_total:,.2f}")
    print()
    
    print("TIRs DEL PORTAFOLIO:")
    print(f"  TIR de compra:          {portafolio.tir_compra_portafolio * 100:.4f}%")
    print(f"  TIR de mercado:         {portafolio.tir_mercado_portafolio * 100:.4f}%")
    print(f"  TIR de rendimiento:     {portafolio.tir_rendimiento_portafolio * 100:.4f}%")
    print()
    
    # ==========================================
    # PASO 5: EXPLICACIÓN DE LOS CÁLCULOS
    # ==========================================
    print("=" * 80)
    print("PASO 5: Explicación de cálculos")
    print("=" * 80)
    print()
    
    print("MÉTODO DE CÁLCULO:")
    print()
    
    print("1. TIR DE COMPRA DEL PORTAFOLIO:")
    print("   Usa XIRR con:")
    print(f"   - Valor contable bono 1: ${-bond1.valor_contable:,.2f} (02/01/2026)")
    print(f"   - Valor contable bono 2: ${-bond2.valor_contable:,.2f} (02/01/2026)")
    print("   - Flujos futuros consolidados (positivos)")
    
    flujos_consolidados = portafolio._consolidar_flujos_futuros()
    for fecha, monto in sorted(flujos_consolidados.items()):
        print(f"     {fecha}: ${monto:,.2f}")
    print()
    
    print("2. TIR DE MERCADO DEL PORTAFOLIO:")
    print("   Usa XIRR con:")
    print(f"   - Precio mercado bono 1: ${-bond1.valor_mercado_real:,.2f} (02/01/2026)")
    print(f"   - Precio mercado bono 2: ${-bond2.valor_mercado_real:,.2f} (02/01/2026)")
    print("   - Flujos futuros consolidados (positivos)")
    for fecha, monto in sorted(flujos_consolidados.items()):
        print(f"     {fecha}: ${monto:,.2f}")
    print()
    
    print("3. TIR DE RENDIMIENTO DEL PORTAFOLIO:")
    print("   Usa XIRR con flujos consolidados completos:")
    print(f"   - Inversión bono 1: ${-bond1.inversion_real:,.2f} ({bond1.fecha_compra})")
    print(f"   - Inversión bono 2: ${-bond2.inversion_real:,.2f} ({bond2.fecha_compra})")
    print("   - Flujos cobrados por cada bono (positivos)")
    print(f"   - Valor mercado bono 1: ${bond1.valor_mercado_real:,.2f} (02/01/2026)")
    print(f"   - Valor mercado bono 2: ${bond2.valor_mercado_real:,.2f} (02/01/2026)")
    print()
    
    # ==========================================
    # PASO 6: VERIFICACIÓN DEL CÁLCULO DE TIR DE COMPRA
    # ==========================================
    print("=" * 80)
    print("PASO 6: Verificación del cálculo de TIR de compra del portafolio")
    print("=" * 80)
    print()
    
    print("MÉTODO CORRECTO - Consolidación de flujos:")
    print()
    print("1. Valores contables como flujos NEGATIVOS en fecha de reporte:")
    print(f"   Fecha: {portafolio.fecha_reporte}")
    print(f"   - Valor contable bono 1: ${-bond1.valor_contable:,.2f}")
    print(f"   - Valor contable bono 2: ${-bond2.valor_contable:,.2f}")
    print(f"   TOTAL: ${-portafolio.valor_contable_total:,.2f}")
    print()
    
    print("2. Flujos futuros consolidados como flujos POSITIVOS:")
    flujos_cons = portafolio._consolidar_flujos_futuros()
    for fecha, monto in sorted(flujos_cons.items()):
        print(f"   {fecha}: ${monto:,.2f}")
    print()
    
    print("3. XIRR con estos flujos:")
    print(f"   TIR de compra portafolio = {portafolio.tir_compra_portafolio * 100:.4f}%")
    print()
    
    print("NOTA: NO se usa promedio ponderado de TIRs individuales.")
    print("      Los valores contables ya están homogeneizados a la fecha de reporte.")
    print()
    
    # ==========================================
    # PASO 7: RESUMEN CONSOLIDADO
    # ==========================================
    print("=" * 80)
    print("RESUMEN CONSOLIDADO")
    print("=" * 80)
    print()
    
    resumen = portafolio.resumen()
    
    print(f"Cantidad de bonos:       {resumen['cantidad_bonos']}")
    print(f"Fecha de reporte:        {resumen['fecha_reporte']}")
    print(f"Inversión total:         ${resumen['inversion_total']:,.2f}")
    print(f"Valor contable total:    ${resumen['valor_contable_total']:,.2f}")
    print(f"Precio mercado total:    ${resumen['precio_mercado_total']:,.2f}")
    print()
    
    print("TIRs:")
    print(f"  Compra:                {resumen['tir']['compra']:.4f}%")
    print(f"  Mercado:               {resumen['tir']['mercado']:.4f}%")
    print(f"  Rendimiento:           {resumen['tir']['rendimiento']:.4f}%")
    print()
    
    print(f"Ganancia/Pérdida:        ${resumen['ganancia_perdida_total']:,.2f}")
    print(f"Rendimiento (%):         {resumen['rendimiento_porcentaje']:.2f}%")
    print()
    
    print("=" * 80)
    print("ANÁLISIS COMPLETO")
    print("=" * 80)


if __name__ == '__main__':
    main()
