"""
Calcular CER de reporte correcto
"""

import pandas as pd
from datetime import date

# CER necesario para dar $604.75
cer_emision = 22.5440
flujo_base = 20.40222222
flujo_actualizado = 604.75

cer_reporte_necesario = (flujo_actualizado * cer_emision) / flujo_base

print(f"CER de reporte necesario para dar $604.75: {cer_reporte_necesario:.4f}")
print()

# Cargar CER
df = pd.read_excel("diar_cer.xls", skiprows=3)
df.columns = ['date', 'value']
df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date', 'value'])

# Verificar CER del 15/12/2025
cer_15dic = df[df['date'].dt.date == date(2025, 12, 15)]
if not cer_15dic.empty:
    print(f"CER 15/12/2025: {cer_15dic.iloc[0]['value']:.4f}")
else:
    print("CER 15/12/2025: No disponible")

# Buscar qué fecha tiene ese CER
df_cerca = df[(df['value'] >= cer_reporte_necesario - 0.5) & (df['value'] <= cer_reporte_necesario + 0.5)]
print()
print("Fechas con CER cercano a", cer_reporte_necesario)
for _, row in df_cerca.head(10).iterrows():
    print(f"  {row['date'].date()}: {row['value']:.4f}")
