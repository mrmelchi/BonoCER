"""
Verificación detallada del cálculo de TIR de compra del portafolio
"""

from datetime import date
import pandas as pd
import requests
import warnings
warnings.filterwarnings('ignore')

from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine
from bond_tx26 import BondTX26


def descargar_cer_bcra():
    url = "https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/diar_cer.xls"
    try:
        response = requests.get(url, verify=False, timeout=15)
        with open("diar_cer.xls", "wb") as f:
            f.write(response.content)
        return True
    except:
        return False


def leer_cer_bcra():
    df = pd.read_excel("diar_cer.xls", skiprows=3)
    df.columns = ['date', 'value']
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date', 'value'])
    df = df.sort_values('date').reset_index(drop=True)
    return df


def main():
    print("=" * 80)
    print("VERIFICACIÓN DETALLADA - TIR DE COMPRA DEL PORTAFOLIO")
    print("=" * 80)
    print()
    
    # Configurar
    descargar_cer_bcra()
    df_cer = leer_cer_bcra()
    
    feriados = [
        '2020-01-01', '2020-02-24', '2020-02-25', '2020-03-24',
        '2020-04-02', '2020-04-10', '2020-05-01', '2020-05-25',
        '2020-06-15', '2020-06-20', '2020-07-09', '2020-08-17',
        '2020-10-12', '2020-11-06', '2020-11-23', '2020-12-08', '2020-12-25',
        '2021-01-01', '2021-02-15', '2021-02-16', '2021-03-24',
        '2021-04-01', '2021-04-02', '2021-05-01', '2021-05-25',
        '2021-06-20', '2021-06-21', '2021-07-09', '2021-08-16',
        '2021-10-11', '2021-11-06', '2021-11-22', '2021-12-08', '2021-12-24',
        '2021-12-25', '2021-12-31',
        '2022-01-01', '2022-02-28', '2022-03-01', '2022-03-24',
        '2022-04-02', '2022-04-14', '2022-04-15', '2022-05-02',
        '2022-05-18', '2022-05-25', '2022-06-17', '2022-06-20',
        '2022-07-09', '2022-08-15', '2022-10-07', '2022-10-10',
        '2022-11-06', '2022-11-20', '2022-11-21', '2022-12-08', '2022-12-09',
        '2022-12-25',
        '2023-01-01', '2023-02-20', '2023-02-21', '2023-03-24',
        '2023-04-02', '2023-04-06', '2023-04-07', '2023-05-01',
        '2023-05-25', '2023-06-17', '2023-06-20', '2023-07-09',
        '2023-08-21', '2023-10-13', '2023-10-16', '2023-11-06', '2023-11-20',
        '2023-12-08', '2023-12-25',
        '2024-01-01', '2024-02-12', '2024-02-13', '2024-03-24',
        '2024-03-28', '2024-03-29', '2024-04-01', '2024-04-02',
        '2024-05-01', '2024-05-25', '2024-06-17', '2024-06-20',
        '2024-07-09', '2024-08-17', '2024-10-11', '2024-10-12',
        '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',
        '2025-01-01', '2025-03-03', '2025-03-04', '2025-03-24',
        '2025-04-02', '2025-04-17', '2025-04-18', '2025-05-01',
        '2025-05-25', '2025-06-16', '2025-06-20', '2025-07-09',
        '2025-08-18', '2025-10-12', '2025-10-13', '2025-11-06', '2025-11-20',
        '2025-11-24', '2025-12-08', '2025-12-25',
        '2026-01-01', '2026-02-16', '2026-02-17', '2026-03-24',
        '2026-04-02', '2026-04-03', '2026-05-01', '2026-05-25',
        '2026-06-15', '2026-06-20', '2026-07-09', '2026-08-17',
        '2026-10-12', '2026-11-06', '2026-11-20', '2026-11-23', '2026-12-08',
        '2026-12-25',
    ]
    
    calendar_manager = CalendarManager()
    calendar_manager.load_holidays(feriados)
    
    # Flujos TX26
    flujos_base = [
        {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
        {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
        {'fecha': date(2025, 11, 10), 'monto': 20.60333333},
        {'fecha': date(2026, 5, 11), 'monto': 20.40222222},
        {'fecha': date(2026, 11, 9), 'monto': 20.19777778}
    ]
    
    # Crear bonos
    bond1 = BondTX26(
        fecha_emision=date(2020, 9, 4),
        fecha_compra=date(2024, 11, 1),
        fecha_reporte=date(2026, 1, 2),
        precio_compra=1970.01,
        precio_mercado=1153.50,
        flujos_base=flujos_base,
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    bond2 = BondTX26(
        fecha_emision=date(2020, 9, 4),
        fecha_compra=date(2024, 11, 28),
        fecha_reporte=date(2026, 1, 2),
        precio_compra=1641.5726,
        precio_mercado=1153.50,
        flujos_base=flujos_base,
        df_cer=df_cer,
        calendar_manager=calendar_manager
    )
    
    print("BONO 1:")
    print(f"  Precio compra:      ${bond1.precio_compra:,.2f}")
    print(f"  TIR de compra:      {bond1.tir_compra * 100:.6f}%")
    print(f"  Valor contable:     ${bond1.valor_contable:,.2f}")
    print()
    
    print("BONO 2:")
    print(f"  Precio compra:      ${bond2.precio_compra:,.2f}")
    print(f"  TIR de compra:      {bond2.tir_compra * 100:.6f}%")
    print(f"  Valor contable:     ${bond2.valor_contable:,.2f}")
    print()
    
    print("=" * 80)
    print("DETALLE DEL CÁLCULO DE VALOR CONTABLE")
    print("=" * 80)
    print()
    
    # Verificar flujos futuros de cada bono
    print("FLUJOS FUTUROS BONO 1 (desde reporte):")
    for f in bond1.flujos_actualizados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    print()
    
    print("FLUJOS FUTUROS BONO 2 (desde reporte):")
    for f in bond2.flujos_actualizados_reporte:
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f}")
    print()
    
    # Calcular valor contable manualmente
    print("CÁLCULO MANUAL VALOR CONTABLE BONO 1:")
    vc1_manual = 0
    for f in bond1.flujos_actualizados_reporte:
        dias = (f['fecha'] - bond1.fecha_reporte).days
        años = dias / 365.0
        vp = f['monto_actualizado'] / ((1 + bond1.tir_compra) ** años)
        vc1_manual += vp
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f} / (1 + {bond1.tir_compra:.6f})^{años:.4f} = ${vp:,.2f}")
    print(f"  TOTAL: ${vc1_manual:,.2f}")
    print()
    
    print("CÁLCULO MANUAL VALOR CONTABLE BONO 2:")
    vc2_manual = 0
    for f in bond2.flujos_actualizados_reporte:
        dias = (f['fecha'] - bond2.fecha_reporte).days
        años = dias / 365.0
        vp = f['monto_actualizado'] / ((1 + bond2.tir_compra) ** años)
        vc2_manual += vp
        print(f"  {f['fecha']}: ${f['monto_actualizado']:,.2f} / (1 + {bond2.tir_compra:.6f})^{años:.4f} = ${vp:,.2f}")
    print(f"  TOTAL: ${vc2_manual:,.2f}")
    print()
    
    print("=" * 80)
    print("FLUJOS PARA CALCULAR TIR DE COMPRA PORTAFOLIO")
    print("=" * 80)
    print()
    
    # Crear portafolio
    portafolio = bond1 + bond2
    
    print("Método implementado en BondPortfolio:")
    print(f"  {bond1.fecha_reporte}: ${-bond1.valor_contable:,.2f} (VC bono 1)")
    print(f"  {bond2.fecha_reporte}: ${-bond2.valor_contable:,.2f} (VC bono 2)")
    print(f"  TOTAL NEGATIVO: ${-portafolio.valor_contable_total:,.2f}")
    print()
    
    flujos_cons = portafolio._consolidar_flujos_futuros()
    for fecha, monto in sorted(flujos_cons.items()):
        print(f"  {fecha}: ${monto:,.2f}")
    print()
    
    print(f"TIR calculada: {portafolio.tir_compra_portafolio * 100:.4f}%")
    print()
    
    print("=" * 80)
    print("COMPARACIÓN CON VALORES ESPERADOS")
    print("=" * 80)
    print()
    
    print("Valores esperados del usuario:")
    print("  02/01/2026: $-2,275.21")
    print("  11/05/2026: $1,209.50")
    print("  09/11/2026: $1,197.38")
    print("  TIR: 9.85%")
    print()
    
    print("Valores calculados:")
    print(f"  02/01/2026: ${-portafolio.valor_contable_total:,.2f}")
    for fecha, monto in sorted(flujos_cons.items()):
        print(f"  {fecha}: ${monto:,.2f}")
    print(f"  TIR: {portafolio.tir_compra_portafolio * 100:.2f}%")
    print()
    
    diferencia_vc = -2275.21 - (-portafolio.valor_contable_total)
    print(f"Diferencia en valor contable: ${diferencia_vc:,.2f}")
    print()
    
    # Calcular TIR con valores del usuario
    print("Calculando TIR con valores del usuario:")
    fechas_usuario = [date(2026, 1, 2), date(2026, 5, 11), date(2026, 11, 9)]
    montos_usuario = [-2275.21, 1209.50, 1197.38]
    tir_usuario = math_engine.xirr(montos_usuario, fechas_usuario)
    print(f"  TIR con valores usuario: {tir_usuario * 100:.4f}%")
    print()


if __name__ == '__main__':
    main()
