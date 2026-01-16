import sys
from pathlib import Path

import pandas as pd


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "portfolio_BonCER_010126_fix.xlsx")
    # El reporte estiliza la hoja insertando 2 filas arriba; los encabezados quedan en la fila 3.
    # En pandas eso equivale a header=2 (0-index).
    df = pd.read_excel(path, sheet_name="Reporte Diario", header=2)

    cols = [c for c in df.columns if isinstance(c, str)]
    dev_cols = [c for c in cols if "deveng" in c.lower()]
    if not dev_cols:
        # Fallback por si cambió el template
        df = pd.read_excel(path, sheet_name="Reporte Diario")
        cols = [c for c in df.columns if isinstance(c, str)]
        dev_cols = [c for c in cols if "deveng" in c.lower()]
    if not dev_cols:
        raise SystemExit(f"No encontré columna de devengamiento. Columnas: {cols}")

    dev_col = dev_cols[0]
    view_cols = [c for c in ["Ticker", "VN", "Valor Contable", dev_col] if c in df.columns]
    print(f"Archivo: {path}")
    print(f"Columna devengo: {dev_col}")
    print(df[view_cols].head(25).to_string(index=False))

    tot = df[df["Ticker"].astype(str).str.strip().str.upper().eq("TOTALES")]
    if not tot.empty:
        print("Totales:", float(tot.iloc[0][dev_col]))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
