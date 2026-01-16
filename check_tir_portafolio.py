"""Chequeo rápido de TIR del portafolio desde el Excel del reporte diario.

Lee la hoja "Reporte Diario" generada por `reporte_diario.py`, busca la fila "Totales"
y muestra las dos métricas clave:

- "TIR Mercado" (de la fila Totales)
- "TIR de compra" (de la fila Totales)

Uso
    python check_tir_portafolio.py
    python check_tir_portafolio.py portfolio_BonCER_010126.xlsx

Notas de formato
- El Excel del reporte inserta 2 filas arriba (título + meta). Por eso se usa `header=2`
    (fila 3 en Excel) al leer con pandas.
- Si tu Excel no tiene ese formato, ajustá el `header` o abrí el archivo y verificá
    en qué fila están los encabezados.
"""

import sys
from pathlib import Path

import pandas as pd


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "portfolio_BonCER_010126_recalibrado.xlsx")
    df = pd.read_excel(path, sheet_name="Reporte Diario", header=2)

    tot = df[df["Ticker"].astype(str).str.strip().str.upper().eq("TOTALES")]
    if tot.empty:
        raise SystemExit("No encontré fila Totales")

    row = tot.iloc[0]
    print(f"Archivo: {path}")
    print("TIR Mercado (Totales):", float(row["TIR Mercado"]))
    print("TIR de compra (Totales):", float(row["TIR de compra"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
