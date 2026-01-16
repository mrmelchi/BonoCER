"""
Debug para encontrar la diferencia exacta en los cálculos
"""

from datetime import date
import pandas as pd
from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine

# Cargar CER
df = pd.read_excel("diar_cer.xls", skiprows=3)
df.columns = ['date', 'value']
df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date', 'value'])
df = df.sort_values('date').reset_index(drop=True)

# Feriados
feriados = [
    '2024-01-01', '2024-02-12', '2024-02-13', '2024-03-24',
    '2024-03-28', '2024-03-29', '2024-04-01', '2024-04-02',
    '2024-05-01', '2024-05-25', '2024-06-17', '2024-06-20',
    '2024-07-09', '2024-08-17', '2024-10-11', '2024-10-12',
    '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',
]

calendar_manager = CalendarManager()
calendar_manager.load_holidays(feriados)

# Datos
fecha_emision = date(2020, 9, 4)
fecha_reporte = date(2026, 1, 2)

print("=" * 80)
print("VERIFICACIÓN DE CERs")
print("=" * 80)
print()

# CER esperado del usuario para bono 2
print("Bono 2 - Compra 28/11/2024")
print("CER esperado por usuario: 494.7569 (13/11/2024)")
print()

# Calcular con nuestro método
fecha_compra_2 = date(2024, 11, 28)
fecha_fijacion_2 = calendar_manager.shift_date(fecha_compra_2, -10, convention='business')
print(f"Fecha de compra: {fecha_compra_2}")
print(f"10 días hábiles atrás: {fecha_fijacion_2}")
print()

# Buscar CER en esa fecha
cer_13nov = df[df['date'].dt.date == date(2024, 11, 13)]
cer_14nov = df[df['date'].dt.date == date(2024, 11, 14)]

print(f"CER 13/11/2024: {cer_13nov.iloc[0]['value'] if not cer_13nov.empty else 'No hay'}")
print(f"CER 14/11/2024: {cer_14nov.iloc[0]['value'] if not cer_14nov.empty else 'No hay'}")
print()

# CER que usa mi código
df_hasta = df[df['date'].dt.date <= fecha_fijacion_2]
cer_usado = df_hasta['value'].iloc[-1]
fecha_cer_usado = df_hasta['date'].iloc[-1].date()

print(f"CER que usa mi código: {cer_usado:.4f} ({fecha_cer_usado})")
print()

# Verificar flujos
cer_emision = 22.5440
flujo_base = 20.40222222

print("=" * 80)
print("VERIFICACIÓN DE FLUJOS")
print("=" * 80)
print()

# Con CER del usuario
flujo_usuario = flujo_base * (494.7569 / cer_emision)
print(f"Flujo con CER usuario (494.7569): ${flujo_usuario:.2f}")

# Con CER de mi código
flujo_mi_codigo = flujo_base * (cer_usado / cer_emision)
print(f"Flujo con mi CER ({cer_usado:.4f}): ${flujo_mi_codigo:.2f}")
print()

# Valor esperado
print("Valor esperado: $604.75")
print()

# Calcular que CER daría exactamente 604.75
cer_necesario = (604.75 * cer_emision) / flujo_base
print(f"CER necesario para dar $604.75: {cer_necesario:.4f}")
print()

print("=" * 80)
print("VERIFICACIÓN TIR BONO 2")
print("=" * 80)
print()

# Flujo esperado por usuario
fechas_usuario = [date(2026, 1, 2), date(2026, 5, 11), date(2026, 11, 9)]
montos_usuario = [-1148.60, 604.75, 598.69]

tir_usuario = math_engine.xirr(montos_usuario, fechas_usuario)
print("Con valores del usuario:")
print(f"  02/01/2026: ${montos_usuario[0]:.2f}")
print(f"  11/05/2026: ${montos_usuario[1]:.2f}")
print(f"  09/11/2026: ${montos_usuario[2]:.2f}")
print(f"  TIR: {tir_usuario * 100:.4f}%")
print(f"  TIR esperada: 8.10%")
print()

# Probar con valor contable $1,126.61 para bono 1
print("=" * 80)
print("VERIFICACIÓN TIR BONO 1")
print("=" * 80)
print()

montos_bono1 = [-1126.61, 604.75, 598.69]
tir_bono1 = math_engine.xirr(montos_bono1, fechas_usuario)
print("Con valores del usuario:")
print(f"  02/01/2026: ${montos_bono1[0]:.2f}")
print(f"  11/05/2026: ${montos_bono1[1]:.2f}")
print(f"  09/11/2026: ${montos_bono1[2]:.2f}")
print(f"  TIR: {tir_bono1 * 100:.4f}%")
print(f"  TIR esperada: 11.66%")
print()
