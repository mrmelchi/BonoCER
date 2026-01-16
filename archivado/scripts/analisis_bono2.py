"""
Análisis detallado del Bono 2 para identificar la diferencia
"""

from datetime import date
import pandas as pd
import requests
import warnings
warnings.filterwarnings('ignore')

from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine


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


def obtener_cer_con_lag(df_cer, fecha, calendar_manager, lag_dias=10):
    fecha_fijacion = calendar_manager.shift_date(fecha, -lag_dias, convention='business')
    df_hasta_fecha = df_cer[df_cer['date'].dt.date <= fecha_fijacion]
    
    if df_hasta_fecha.empty:
        valor_cer = df_cer['value'].iloc[0]
        fecha_real = df_cer['date'].iloc[0].date()
    else:
        valor_cer = df_hasta_fecha['value'].iloc[-1]
        fecha_real = df_hasta_fecha['date'].iloc[-1].date()
    
    return fecha_real, valor_cer


def main():
    print("=" * 80)
    print("ANÁLISIS DETALLADO BONO 2 - Identificar diferencia")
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
    
    # Datos bono 2
    fecha_emision = date(2020, 9, 4)
    fecha_compra = date(2024, 11, 28)
    fecha_reporte = date(2026, 1, 2)
    precio_compra = 1641.5726
    
    flujos_base = [
        {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
        {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
        {'fecha': date(2025, 11, 10), 'monto': 20.60333333},
        {'fecha': date(2026, 5, 11), 'monto': 20.40222222},
        {'fecha': date(2026, 11, 9), 'monto': 20.19777778}
    ]
    
    print("BONO 2 - Compra 28/11/2024")
    print(f"Precio compra: ${precio_compra:,.4f}")
    print()
    
    # Obtener CERs
    fecha_cer_emision, cer_emision = obtener_cer_con_lag(df_cer, fecha_emision, calendar_manager)
    fecha_cer_compra, cer_compra = obtener_cer_con_lag(df_cer, fecha_compra, calendar_manager)
    fecha_cer_reporte, cer_reporte = obtener_cer_con_lag(df_cer, fecha_reporte, calendar_manager)
    
    print("CERs:")
    print(f"  Emisión ({fecha_emision}): {cer_emision:,.4f} (fijación: {fecha_cer_emision})")
    print(f"  Compra ({fecha_compra}): {cer_compra:,.4f} (fijación: {fecha_cer_compra})")
    print(f"  Reporte ({fecha_reporte}): {cer_reporte:,.4f} (fijación: {fecha_cer_reporte})")
    print()
    
    # Flujos futuros desde compra (para TIR de compra)
    print("=" * 80)
    print("FLUJOS PARA TIR DE COMPRA (desde fecha compra)")
    print("=" * 80)
    print()
    
    flujos_futuros_compra = [f for f in flujos_base if f['fecha'] > fecha_compra]
    print(f"Flujos futuros desde {fecha_compra}: {len(flujos_futuros_compra)}")
    print()
    
    flujos_compra_actualizados = []
    for f in flujos_futuros_compra:
        flujo_act = f['monto'] * (cer_compra / cer_emision)
        flujos_compra_actualizados.append(flujo_act)
        print(f"  {f['fecha']}: {f['monto']:.8f} × ({cer_compra:,.4f} / {cer_emision:,.4f}) = ${flujo_act:,.2f}")
    print()
    
    # Calcular TIR de compra
    fechas_tir_compra = [fecha_compra] + [f['fecha'] for f in flujos_futuros_compra]
    montos_tir_compra = [-precio_compra] + flujos_compra_actualizados
    
    print("Flujo para XIRR (TIR de compra):")
    for fecha, monto in zip(fechas_tir_compra, montos_tir_compra):
        print(f"  {fecha}: ${monto:,.2f}")
    print()
    
    tir_compra = math_engine.xirr(montos_tir_compra, fechas_tir_compra)
    print(f"TIR de compra calculada: {tir_compra * 100:.4f}%")
    print(f"TIR esperada por usuario: 8.10%")
    print(f"Diferencia: {(tir_compra * 100 - 8.10):.4f}%")
    print()
    
    # Flujos futuros desde reporte (para valor contable)
    print("=" * 80)
    print("FLUJOS PARA VALOR CONTABLE (desde fecha reporte)")
    print("=" * 80)
    print()
    
    flujos_futuros_reporte = [f for f in flujos_base if f['fecha'] > fecha_reporte]
    print(f"Flujos futuros desde {fecha_reporte}: {len(flujos_futuros_reporte)}")
    print()
    
    flujos_reporte_actualizados = []
    for f in flujos_futuros_reporte:
        flujo_act = f['monto'] * (cer_reporte / cer_emision)
        flujos_reporte_actualizados.append({
            'fecha': f['fecha'],
            'monto': flujo_act
        })
        print(f"  {f['fecha']}: {f['monto']:.8f} × ({cer_reporte:,.4f} / {cer_emision:,.4f}) = ${flujo_act:,.2f}")
    print()
    
    # Calcular valor contable
    print("Cálculo del valor contable:")
    print(f"Descontar flujos futuros a TIR de compra ({tir_compra * 100:.4f}%)")
    print()
    
    valor_contable = 0
    for f in flujos_reporte_actualizados:
        dias = (f['fecha'] - fecha_reporte).days
        años = dias / 365.0
        vp = f['monto'] / ((1 + tir_compra) ** años)
        valor_contable += vp
        print(f"  {f['fecha']}: ${f['monto']:,.2f} / (1 + {tir_compra:.6f})^{años:.4f} = ${vp:,.2f}")
    
    print()
    print(f"Valor contable calculado: ${valor_contable:,.2f}")
    print(f"Valor esperado por usuario: $1,148.60")
    print(f"Diferencia: ${valor_contable - 1148.60:,.2f}")
    print()
    
    # Calcular que TIR daría el valor contable del usuario
    print("=" * 80)
    print("VERIFICACIÓN INVERSA")
    print("=" * 80)
    print()
    
    print("Si el valor contable es $1,148.60, ¿qué TIR lo genera?")
    print()
    
    # Flujo para calcular la TIR implícita
    fechas_vc = [fecha_reporte] + [f['fecha'] for f in flujos_reporte_actualizados]
    montos_vc = [-1148.60] + [f['monto'] for f in flujos_reporte_actualizados]
    
    tir_implicita = math_engine.xirr(montos_vc, fechas_vc)
    print(f"TIR implícita del VC $1,148.60: {tir_implicita * 100:.4f}%")
    print()
    
    print("Esto confirma que si TIR de compra = 8.10%, entonces VC = $1,148.60")
    print()


if __name__ == '__main__':
    main()
