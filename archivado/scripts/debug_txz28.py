"""
Script de diagnóstico para verificar cálculos del TXZ28.
Compara valores calculados vs valores esperados del usuario.
"""

from datetime import date, timedelta
import pandas as pd
from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine

# Cargar datos
df_cer = pd.read_excel("diar_cer.xls", skiprows=3)
df_cer.columns = ['date', 'value']
# El archivo del BCRA viene en formato dd/mm/yyyy; sin dayfirst=True se invierten
# fechas ambiguas como 01/03/2024 (puede interpretarse erróneamente como 03/01/2024).
df_cer['date'] = pd.to_datetime(df_cer['date'], errors='coerce', dayfirst=True)
df_cer = df_cer.dropna(subset=['date', 'value'])
df_cer = df_cer.sort_values('date').reset_index(drop=True)

# Configurar calendario
feriados_argentina = [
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
    '2025-08-18', '2025-10-12', '2025-10-13', '2025-11-06', '2025-11-21', '2025-11-24',
    '2025-12-08', '2025-12-24', '2025-12-25', '2025-12-31',
    '2026-01-01', '2026-02-16', '2026-02-17', '2026-03-24',
    '2026-04-02', '2026-04-03', '2026-05-01', '2026-05-25',
    '2026-06-15', '2026-06-20', '2026-07-09', '2026-08-17',
    '2026-10-12', '2026-11-06', '2026-11-20', '2026-11-23', '2026-12-08',
    '2026-12-25',
]

cm = CalendarManager()
cm.load_holidays(feriados_argentina)

def calcular_fecha_cer_con_lag(fecha_ref, dias_lag=10):
    """Calcula la fecha CER con lag de días hábiles."""
    dias_habiles = 0
    fecha_actual = fecha_ref - timedelta(days=1)
    while dias_habiles < dias_lag:
        if cm.is_business_day(fecha_actual):
            dias_habiles += 1
        if dias_habiles < dias_lag:
            fecha_actual -= timedelta(days=1)
    return fecha_actual

def obtener_cer(fecha):
    """Obtiene el valor CER para una fecha específica."""
    cer_row = df_cer[df_cer['date'] == pd.Timestamp(fecha)]
    if not cer_row.empty:
        return cer_row.iloc[0]['value']
    return None

print("=" * 80)
print("DIAGNÓSTICO TXZ28: COMPARACIÓN DE VALORES")
print("=" * 80)
print()

# Datos del bono
fecha_emision = date(2024, 2, 1)
fecha_compra = date(2024, 3, 15)
fecha_reporte = date(2026, 1, 2)
precio_compra = 98.2694459252107
precio_mercado = 274.80
tenencia = 100
flujo_fecha = date(2028, 6, 30)
flujo_monto = 100.0

# Valores esperados del usuario
cer_emision_esperado = 200.3880
cer_compra_esperado = 271.0476
cer_reporte_esperado = 668.2343
fecha_cer_emision_esperada = date(2024, 1, 18)
fecha_cer_compra_esperada = date(2024, 3, 1)
fecha_cer_reporte_esperada = date(2025, 12, 15)
tir_compra_esperada = 0.07721
tir_mercado_esperada = 0.080708
valor_contable_esperado = 277.03

print("FECHAS:")
print(f"  Emisión:  {fecha_emision}")
print(f"  Compra:   {fecha_compra}")
print(f"  Reporte:  {fecha_reporte}")
print()

# 1. CER de Emisión
print("1. CER DE EMISIÓN:")
fecha_cer_emision_calc = calcular_fecha_cer_con_lag(fecha_emision)
cer_emision_calc = obtener_cer(fecha_cer_emision_calc)
print(f"   Calculado: {fecha_cer_emision_calc} → {cer_emision_calc}")
print(f"   Esperado:  {fecha_cer_emision_esperada} → {cer_emision_esperado}")
print(f"   Match: {abs(cer_emision_calc - cer_emision_esperado) < 0.01}")
print()

# 2. CER de Compra
print("2. CER DE COMPRA:")
fecha_cer_compra_calc = calcular_fecha_cer_con_lag(fecha_compra)
cer_compra_calc = obtener_cer(fecha_cer_compra_calc)
print(f"   Calculado: {fecha_cer_compra_calc} → {cer_compra_calc}")
print(f"   Esperado:  {fecha_cer_compra_esperada} → {cer_compra_esperado}")
print(f"   Match: {abs(cer_compra_calc - cer_compra_esperado) < 0.01 if cer_compra_calc else False}")
print()
if fecha_cer_compra_calc != fecha_cer_compra_esperada:
    print(f"   ⚠️ DISCREPANCIA: La fecha calculada es {fecha_cer_compra_calc}, no {fecha_cer_compra_esperada}")
    print(f"      Días de diferencia: {(fecha_cer_compra_calc - fecha_cer_compra_esperada).days} días")
else:
    print("   OK: fecha CER de compra coincide con la esperada")
print()

# Verificar si existe el CER para la fecha esperada
cer_compra_usuario = obtener_cer(fecha_cer_compra_esperada)
print(f"   CER para fecha usuario ({fecha_cer_compra_esperada}): {cer_compra_usuario}")
print()

# 3. CER de Reporte
print("3. CER DE REPORTE (LIQUIDACIÓN):")
fecha_cer_reporte_calc = calcular_fecha_cer_con_lag(fecha_reporte)
cer_reporte_calc = obtener_cer(fecha_cer_reporte_calc)
print(f"   Calculado: {fecha_cer_reporte_calc} → {cer_reporte_calc}")
print(f"   Esperado:  {fecha_cer_reporte_esperada} → {cer_reporte_esperado}")
print(f"   Match: {abs(cer_reporte_calc - cer_reporte_esperado) < 0.01}")
print()

# 4. Cálculo de TIR y Valor Contable con CER CALCULADO
print("=" * 80)
print("CÁLCULO CON CER CALCULADO (ACTUAL):")
print("=" * 80)
print()

# Actualizar flujo de compra
flujo_compra_actualizado = flujo_monto * (cer_compra_calc / cer_emision_calc)
inversion_real = precio_compra * (tenencia / 100)

# TIR de compra
fechas_compra = [fecha_compra, flujo_fecha]
montos_compra = [-inversion_real, flujo_compra_actualizado]
tir_compra_calc = math_engine.xirr(montos_compra, fechas_compra)

print(f"CER compra usado: {cer_compra_calc} (fecha: {fecha_cer_compra_calc})")
print(f"Flujo actualizado a compra: ${flujo_compra_actualizado:.2f}")
print(f"TIR de compra: {tir_compra_calc * 100:.4f}%")
print()

# Valor contable
flujo_reporte_actualizado = flujo_monto * (cer_reporte_calc / cer_emision_calc)
años_hasta_flujo = (flujo_fecha - fecha_reporte).days / 365.0
valor_contable_calc = flujo_reporte_actualizado / ((1 + tir_compra_calc) ** años_hasta_flujo)

print(f"CER reporte usado: {cer_reporte_calc} (fecha: {fecha_cer_reporte_calc})")
print(f"Flujo actualizado a reporte: ${flujo_reporte_actualizado:.2f}")
print(f"Valor contable: ${valor_contable_calc:.2f}")
print()

# 5. Cálculo con CER ESPERADO (USUARIO)
print("=" * 80)
print("CÁLCULO CON CER ESPERADO (USUARIO):")
print("=" * 80)
print()

# Actualizar flujo de compra con CER usuario
flujo_compra_actualizado_usr = flujo_monto * (cer_compra_esperado / cer_emision_esperado)

# TIR de compra
montos_compra_usr = [-inversion_real, flujo_compra_actualizado_usr]
tir_compra_usr = math_engine.xirr(montos_compra_usr, fechas_compra)

print(f"CER compra usado: {cer_compra_esperado} (fecha: {fecha_cer_compra_esperada})")
print(f"Flujo actualizado a compra: ${flujo_compra_actualizado_usr:.2f}")
print(f"TIR de compra: {tir_compra_usr * 100:.4f}%")
print(f"TIR esperada: {tir_compra_esperada * 100:.4f}%")
print(f"Match TIR: {abs(tir_compra_usr - tir_compra_esperada) < 0.0001}")
print()

# Valor contable con CER usuario
flujo_reporte_actualizado_usr = flujo_monto * (cer_reporte_esperado / cer_emision_esperado)
valor_contable_usr = flujo_reporte_actualizado_usr / ((1 + tir_compra_usr) ** años_hasta_flujo)

print(f"CER reporte usado: {cer_reporte_esperado} (fecha: {fecha_cer_reporte_esperada})")
print(f"Flujo actualizado a reporte: ${flujo_reporte_actualizado_usr:.2f}")
print(f"Valor contable: ${valor_contable_usr:.2f}")
print(f"Valor esperado: ${valor_contable_esperado:.2f}")
print(f"Match VC: {abs(valor_contable_usr - valor_contable_esperado) < 0.01}")
print()

# TIR de mercado
valor_mercado_real = precio_mercado * (tenencia / 100)
montos_mercado = [-valor_mercado_real, flujo_reporte_actualizado_usr]
fechas_mercado = [fecha_reporte, flujo_fecha]
tir_mercado_usr = math_engine.xirr(montos_mercado, fechas_mercado)

print(f"TIR de mercado: {tir_mercado_usr * 100:.4f}%")
print(f"TIR mercado esperada: {tir_mercado_esperada * 100:.4f}%")
print(f"Match TIR mercado: {abs(tir_mercado_usr - tir_mercado_esperada) < 0.0001}")
print()

# 6. Resumen de discrepancias
print("=" * 80)
print("RESUMEN:")
print("=" * 80)
print()

if fecha_cer_compra_calc != fecha_cer_compra_esperada:
    print("PROBLEMA IDENTIFICADO:")
    print("  La fecha de CER de compra calculada automáticamente no coincide con la esperada.")
    print(f"  Calculado: {fecha_cer_compra_calc} (10 días hábiles antes de {fecha_compra})")
    print(f"  Esperado:  {fecha_cer_compra_esperada}")
    print()
    print("POSIBLES CAUSAS:")
    print("  1. La fecha de compra ingresada no es correcta")
    print("  2. Se está parseando mal el XLS (dd/mm vs mm/dd)")
    print("  3. Hay días feriados faltantes o incorrectos en el calendario")
    print()
    print("SOLUCIÓN:")
    print("  Verificar fecha de compra y que el CER se lea como dd/mm.")
    print()
else:
    print("OK:")
    print("  La fecha de CER de compra coincide con la esperada.")
    print("  Cálculos consistentes con ACT/365 (365 días/año) y parsing dd/mm (dayfirst=True).")
    print()
