"""Comparar cartera Excel/GoogleSheet vs cálculos del motor.

Este script lee `sheet.xlsx` (descargado desde Google Sheets) y compara, por ticker:
- Valor Técnico (a fecha de reporte)
- Paridad (a fecha de reporte)
- TIR Mercado (desde precio de mercado y flujos futuros)
- Valor Contable (recalculado usando la 'TIR de compra' provista por el Excel)

Notas:
- El Excel no incluye fecha/precio de compra, por eso NO recalculamos TIR de compra.
- Para Valor Contable, usamos la tasa 'TIR de compra' del Excel como tasa de descuento.
- Soportamos: TX26 y TZX28/TXZ28 (mapeado a BondTXZ28).

Uso:
  python comparar_sheet_excel.py --fecha-reporte 2026-01-10
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

import argparse
import pandas as pd
import requests

from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine

from bond_tx26 import BondTX26, BondTXZ28


def _parse_date(s: str) -> date:
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def descargar_cer_bcra(out_path: str = "diar_cer.xls") -> None:
    url = "https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/diar_cer.xls"
    r = requests.get(url, verify=False, timeout=20)
    r.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(r.content)


def leer_cer_bcra(path: str = "diar_cer.xls") -> pd.DataFrame:
    df = pd.read_excel(path, skiprows=3)
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["date", "value"]).sort_values("date").reset_index(drop=True)
    return df


def construir_calendario_argentina() -> CalendarManager:
    # Reutiliza el set de feriados usado en ejemplos (137)
    from ejemplo_portafolio_multiespecies import main as _  # noqa: F401
    # Importar la lista sin duplicarla: está embebida en el ejemplo.
    # Si en el futuro se centraliza, reemplazar esto.
    # Como workaround, instanciamos CalendarManager vacío y cargamos feriados desde el ejemplo leyendo el archivo.

    # Fallback: leer feriados desde el mismo archivo (regex simple) para no duplicar.
    import re
    from pathlib import Path

    src = Path(__file__).with_name("ejemplo_portafolio_multiespecies.py").read_text(encoding="utf-8")
    m = re.search(r"feriados_argentina\s*=\s*\[(.*?)\]\s*\n\s*calendar_manager", src, re.S)
    if not m:
        raise RuntimeError("No pude localizar feriados_argentina en ejemplo_portafolio_multiespecies.py")

    body = m.group(1)
    feriados = re.findall(r"'\d{4}-\d{2}-\d{2}'", body)

    cal = CalendarManager()
    cal.load_holidays([f.strip("'") for f in feriados])
    return cal


def _col(df: pd.DataFrame, wanted: str) -> str:
    # Maneja 'Valor T�cnico' (encoding) y variantes
    for c in df.columns:
        if str(c).strip().lower() == wanted.lower():
            return c
    # buscar por prefijo
    for c in df.columns:
        if wanted.lower() in str(c).strip().lower():
            return c
    raise KeyError(f"No encontré columna '{wanted}'. Columnas: {list(df.columns)}")


@dataclass
class Resultado:
    ticker: str
    vn: float
    vt_xls: Optional[float]
    vt_calc: Optional[float]
    par_xls: Optional[float]
    par_calc: Optional[float]
    tir_mkt_xls: Optional[float]
    tir_mkt_calc: Optional[float]
    vc_xls: Optional[float]
    vc_calc: Optional[float]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default="sheet.xlsx")
    ap.add_argument("--cer-xls", default="diar_cer.xls")
    ap.add_argument("--fecha-reporte", default="2026-01-10")
    ap.add_argument("--day-count", default="ACT/365")
    args = ap.parse_args()

    fecha_reporte = _parse_date(args.fecha_reporte)

    # CER
    try:
        df_cer = leer_cer_bcra(args.cer_xls)
    except FileNotFoundError:
        descargar_cer_bcra(args.cer_xls)
        df_cer = leer_cer_bcra(args.cer_xls)

    calendar = construir_calendario_argentina()

    df = pd.read_excel(args.xlsx)

    c_ticker = _col(df, "Ticker")
    c_vn = _col(df, "VN")
    c_p_mkt = _col(df, "Precio Mercado")
    c_vt = _col(df, "Valor")  # captura Valor T�cnico
    c_vc = _col(df, "Valor Contable")
    c_par = _col(df, "Paridad")
    c_tirm = _col(df, "TIR Mercado")
    c_tirc = _col(df, "TIR de compra")

    resultados: list[Resultado] = []
    totales_row = None

    for _, row in df.iterrows():
        ticker = str(row[c_ticker]).strip()
        if ticker.lower() == "nan":
            continue
        if ticker.lower() == "totales":
            totales_row = row
            continue

        vn = float(row[c_vn])
        precio_mkt = float(row[c_p_mkt])

        vt_xls = float(row[c_vt]) if pd.notna(row[c_vt]) else None
        vc_xls = float(row[c_vc]) if pd.notna(row[c_vc]) else None
        par_xls = float(row[c_par]) if pd.notna(row[c_par]) else None
        tir_mkt_xls = float(row[c_tirm]) if pd.notna(row[c_tirm]) else None
        tir_compra_xls = float(row[c_tirc]) if pd.notna(row[c_tirc]) else None

        bond = None
        if ticker.upper() == "TX26":
            bond = BondTX26(
                tenencia=vn,
                fecha_compra=fecha_reporte,  # no se usa para estas métricas
                fecha_reporte=fecha_reporte,
                precio_compra=precio_mkt,
                precio_mercado=precio_mkt,
                df_cer=df_cer,
                calendar_manager=calendar,
                day_count_basis=args.day_count,
            )
        elif ticker.upper() in {"TZX28", "TXZ28"}:
            bond = BondTXZ28(
                tenencia=vn,
                fecha_compra=fecha_reporte,
                fecha_reporte=fecha_reporte,
                precio_compra=precio_mkt,
                precio_mercado=precio_mkt,
                df_cer=df_cer,
                calendar_manager=calendar,
                day_count_basis=args.day_count,
            )
        else:
            # No implementado en este módulo
            continue

        # El Excel reporta por VN=100 en las filas de posición.
        escala = bond.factor_tenencia if bond.factor_tenencia != 0 else 1.0

        vt_calc = bond.valor_tecnico / escala
        par_calc = bond.paridad

        # TIR de mercado recalculada
        fechas = [fecha_reporte] + [f["fecha"] for f in bond.flujos_actualizados_reporte]
        montos = [-bond.valor_mercado_real] + [f["monto_actualizado"] for f in bond.flujos_actualizados_reporte]
        tir_mkt_calc = math_engine.xirr(montos, fechas, basis=bond.day_count_basis) if len(montos) >= 2 else None

        # Valor contable recalculado con la TIR de compra del Excel
        vc_calc = None
        if tir_compra_xls is not None:
            vc_calc = bond.calcular_valor_presente_con_tasa(tir_compra_xls, fecha_reporte) / escala

        resultados.append(
            Resultado(
                ticker=ticker,
                vn=vn,
                vt_xls=vt_xls,
                vt_calc=vt_calc,
                par_xls=par_xls,
                par_calc=par_calc,
                tir_mkt_xls=tir_mkt_xls,
                tir_mkt_calc=tir_mkt_calc,
                vc_xls=vc_xls,
                vc_calc=vc_calc,
            )
        )

    if not resultados:
        print("No se encontraron tickers soportados (TX26, TZX28/TXZ28).")
        return

    out_rows = []
    for r in resultados:
        out_rows.append(
            {
                "Ticker": r.ticker,
                "VN": r.vn,
                "VT_xls": r.vt_xls,
                "VT_calc": r.vt_calc,
                "VT_diff": (r.vt_calc - r.vt_xls) if (r.vt_calc is not None and r.vt_xls is not None) else None,
                "Par_xls": r.par_xls,
                "Par_calc": r.par_calc,
                "Par_diff": (r.par_calc - r.par_xls) if (r.par_calc is not None and r.par_xls is not None) else None,
                "TIRm_xls": r.tir_mkt_xls,
                "TIRm_calc": r.tir_mkt_calc,
                "TIRm_diff": (r.tir_mkt_calc - r.tir_mkt_xls) if (r.tir_mkt_calc is not None and r.tir_mkt_xls is not None) else None,
                "VC_xls": r.vc_xls,
                "VC_calc": r.vc_calc,
                "VC_diff": (r.vc_calc - r.vc_xls) if (r.vc_calc is not None and r.vc_xls is not None) else None,
            }
        )

    out = pd.DataFrame(out_rows)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 180)
    print("Fecha reporte:", fecha_reporte, "DayCount:", args.day_count)
    print(out.to_string(index=False))

    # Comparación de la fila Totales (si existe) en valores monetarios totales
    if totales_row is not None:
        try:
            precio_mkt_total_xls = float(totales_row[c_p_mkt])
            vt_total_xls = float(totales_row[c_vt])
            vc_total_xls = float(totales_row[c_vc])
            par_total_xls = float(totales_row[c_par])
            tir_mkt_total_xls = float(totales_row[c_tirm]) if pd.notna(totales_row[c_tirm]) else None

            # Recalcular totales solo para tickers soportados (TX26, TZX28/TXZ28)
            precio_mkt_total_calc = 0.0
            vt_total_calc = 0.0
            vc_total_calc = 0.0
            for r in resultados:
                # Reconvertir a total: por-100 * (VN/100)
                escala = r.vn / 100.0
                if r.vt_calc is not None:
                    vt_total_calc += r.vt_calc * escala
                if r.vc_calc is not None:
                    vc_total_calc += r.vc_calc * escala
                # precio mercado por-100 viene del sheet, pero lo recomponemos con paridad/VT?
                # Mejor: usar el propio sheet en totales; acá solo recalculamos VT/VC.
            par_total_calc = (precio_mkt_total_xls / vt_total_calc) if vt_total_calc else None

            print("\n--- Totales (del sheet) vs cálculo (solo tickers soportados) ---")
            print(f"Precio Mercado total (xls): {precio_mkt_total_xls:,.2f}")
            print(f"Valor Técnico total (xls): {vt_total_xls:,.2f} | calc: {vt_total_calc:,.2f} | diff: {vt_total_calc - vt_total_xls:,.2f}")
            print(f"Valor Contable total (xls): {vc_total_xls:,.2f} | calc: {vc_total_calc:,.2f} | diff: {vc_total_calc - vc_total_xls:,.2f}")
            print(f"Paridad total (xls): {par_total_xls:.4f} | calc: {par_total_calc:.4f}" if par_total_calc is not None else f"Paridad total (xls): {par_total_xls:.4f} | calc: N/A")
            if tir_mkt_total_xls is not None:
                print(f"TIR Mercado total (xls): {tir_mkt_total_xls:.4%} (no recalculada a nivel total en este script)")
        except Exception as e:
            print("\nNo pude comparar fila Totales:", e)


if __name__ == "__main__":
    main()
