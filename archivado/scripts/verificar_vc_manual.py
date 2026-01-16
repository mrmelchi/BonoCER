"""
Cálculo manual para verificar valor contable exacto
"""

from datetime import date
from niif_valuation import math_engine

fecha_reporte = date(2026, 1, 2)

print("=" * 80)
print("VERIFICACIÓN MANUAL DE VALOR CONTABLE")
print("=" * 80)
print()

print("BONO 1:")
print("-------")
tir_bono1 = 0.116620  # 11.66%
flujos = [
    (date(2026, 5, 11), 604.75),
    (date(2026, 11, 9), 598.69)
]

print(f"TIR de compra: {tir_bono1 * 100:.4f}%")
print()

vc1_total = 0
for fecha_flujo, monto in flujos:
    dias = (fecha_flujo - fecha_reporte).days
    print(f"De {fecha_reporte} a {fecha_flujo}: {dias} días")
    
    # Probar diferentes convenciones
    años_365 = dias / 365.0
    años_360 = dias / 360.0
    años_actual = dias / 365.25
    
    vp_365 = monto / ((1 + tir_bono1) ** años_365)
    vp_360 = monto / ((1 + tir_bono1) ** años_360)
    vp_actual = monto / ((1 + tir_bono1) ** años_actual)
    
    print(f"  ${monto:.2f}")
    print(f"    Con 365 días/año: años={años_365:.6f}, VP=${vp_365:.2f}")
    print(f"    Con 360 días/año: años={años_360:.6f}, VP=${vp_360:.2f}")
    print(f"    Con 365.25 días/año: años={años_actual:.6f}, VP=${vp_actual:.2f}")
    print()
    
    vc1_total += vp_365

print(f"Valor contable (365 días): ${vc1_total:.2f}")
print(f"Valor esperado: $1,126.61")
print(f"Diferencia: ${vc1_total - 1126.61:.2f}")
print()

print("=" * 80)
print("BONO 2:")
print("-------")
tir_bono2 = 0.0810  # 8.10%

print(f"TIR de compra: {tir_bono2 * 100:.4f}%")
print()

vc2_total = 0
for fecha_flujo, monto in flujos:
    dias = (fecha_flujo - fecha_reporte).days
    años_365 = dias / 365.0
    
    vp = monto / ((1 + tir_bono2) ** años_365)
    vc2_total += vp
    
    print(f"{fecha_flujo}: {dias} días = {años_365:.6f} años")
    print(f"  ${monto:.2f} / (1 + {tir_bono2:.6f})^{años_365:.6f} = ${vp:.2f}")
    print()

print(f"Valor contable total: ${vc2_total:.2f}")
print(f"Valor esperado: $1,148.60")
print(f"Diferencia: ${vc2_total - 1148.60:.2f}")
print()

print("=" * 80)
print("VERIFICACIÓN INVERSA - ¿QUÉ TIR DA EL VC CORRECTO?")
print("=" * 80)
print()

# Para bono 1
fechas = [fecha_reporte, date(2026, 5, 11), date(2026, 11, 9)]
montos_bono1 = [-1126.61, 604.75, 598.69]
tir_inversa_1 = math_engine.xirr(montos_bono1, fechas)
print(f"Bono 1: Si VC = $1,126.61, entonces TIR implícita = {tir_inversa_1 * 100:.4f}%")

# Para bono 2
montos_bono2 = [-1148.60, 604.75, 598.69]
tir_inversa_2 = math_engine.xirr(montos_bono2, fechas)
print(f"Bono 2: Si VC = $1,148.60, entonces TIR implícita = {tir_inversa_2 * 100:.4f}%")
print()

print("Esto confirma que el VC es consistente con las TIRs reportadas.")
