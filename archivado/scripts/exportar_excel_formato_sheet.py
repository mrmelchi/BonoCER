"""Exporta un Excel con el mismo formato/columnas que `sheet.xlsx`,
pero usando los bonos definidos en `ejemplo_portafolio_multiespecies.py`.

Genera un archivo .xlsx con columnas:
- Ticker, VN, Vencimiento, Precio Mercado, Valor Técnico, Valor Contable, Paridad,
    TIR Mercado, TIR de compra, DM, Devengamiento Mes en Curso

Convenciones (alineadas a cómo está armado el sheet de referencia):
- Filas por posición: métricas monetarias "por VN=100" (excepto VN).
- Fila "Totales": métricas monetarias en valores reales (escaladas por VN).
- DM: duration modificada (años) calculada a la TIR de mercado.
- Devengamiento Mes en Curso:
    - Por posición: devengo contable MTD (desde 1° del mes de la fecha de reporte hasta la fecha de reporte), por VN=100.
    - Totales: suma de devengos reales del portafolio (mismo período).

Uso:
  python exportar_excel_formato_sheet.py --out portafolio_formato.xlsx
  python exportar_excel_formato_sheet.py --fecha-reporte 2026-01-10
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine

from bond_tx26 import BondTX26, BondTXZ28, BondPortfolio
from ejemplo_portafolio_multiespecies import (
    FERIADOS_ARGENTINA,
    DEFAULT_FECHA_REPORTE,
    DAY_COUNT_BASIS_DEFAULT,
    crear_bonos_multiespecies,
)


def _parse_date(s: str) -> date:
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def _last_day_of_month(d: date) -> date:
    # next month first day minus 1
    if d.month == 12:
        next_month = date(d.year + 1, 1, 1)
    else:
        next_month = date(d.year, d.month + 1, 1)
    return next_month - timedelta(days=1)


def descargar_cer_bcra(out_path: str = "diar_cer.xls") -> None:
    url = "https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/diar_cer.xls"
    r = requests.get(url, verify=False, timeout=20)
    r.raise_for_status()
    Path(out_path).write_bytes(r.content)


def leer_cer_bcra(path: str = "diar_cer.xls") -> pd.DataFrame:
    df = pd.read_excel(path, skiprows=3)
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["date", "value"]).sort_values("date").reset_index(drop=True)
    return df


def construir_calendario_argentina() -> CalendarManager:
    cal = CalendarManager()
    cal.load_holidays(FERIADOS_ARGENTINA)
    return cal


def vencimiento_desde_flujos(bond) -> Optional[date]:
    try:
        fechas = [f["fecha"] for f in bond.flujos_base]
        return max(fechas) if fechas else None
    except Exception:
        return None


def duration_modificada(
    fecha_reporte: date,
    precio_por_100: float,
    tir_mercado: float,
    flujos_por_100: list[dict],
    basis: str,
) -> Optional[float]:
    if tir_mercado is None:
        return None
    if not flujos_por_100:
        return None

    y = float(tir_mercado)
    pv_total = 0.0
    weighted = 0.0

    for f in flujos_por_100:
        t = math_engine.year_fraction(fecha_reporte, f["fecha"], basis=basis)
        cf = float(f["monto_actualizado"])  # ya por 100
        pv = cf / ((1.0 + y) ** t)
        pv_total += pv
        weighted += t * pv

    if pv_total == 0:
        return None

    macaulay = weighted / pv_total
    mod = macaulay / (1.0 + y)

    # Redondeo tipo sheet
    return round(mod, 2)


def duration_modificada_portafolio(
    *,
    fecha_reporte: date,
    precio_total: float,
    tir_mercado_total: float,
    flujos_futuros_consolidados: dict[date, float],
    basis: str,
) -> Optional[float]:
    if tir_mercado_total is None:
        return None
    if not flujos_futuros_consolidados:
        return None
    if not precio_total:
        return None

    y = float(tir_mercado_total)
    pv_total = 0.0
    weighted = 0.0

    for d in sorted(flujos_futuros_consolidados):
        cf = float(flujos_futuros_consolidados[d])
        t = math_engine.year_fraction(fecha_reporte, d, basis=basis)
        pv = cf / ((1.0 + y) ** t)
        pv_total += pv
        weighted += t * pv

    if pv_total == 0:
        return None

    macaulay = weighted / pv_total
    mod = macaulay / (1.0 + y)
    return round(mod, 2)


@dataclass
class Row:
    ticker: str
    vn: float
    vencimiento: Optional[date]
    precio_mercado: float
    valor_tecnico: float
    valor_contable: float
    paridad: Optional[float]
    tir_mercado: Optional[float]
    tir_compra: Optional[float]
    dm: Optional[float]
    devengo_enero: Optional[float]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        default=None,
        help="Ruta/nombre del .xlsx a generar. Si se omite, usa portfolio_BonCER_DDMMYY.xlsx",
    )
    ap.add_argument("--fecha-reporte", default=DEFAULT_FECHA_REPORTE.isoformat())
    ap.add_argument("--day-count", default=DAY_COUNT_BASIS_DEFAULT)
    ap.add_argument("--cer-xls", default="diar_cer.xls")
    args = ap.parse_args()

    fecha_reporte = _parse_date(args.fecha_reporte)

    ddmmyy = fecha_reporte.strftime("%d%m%y")
    out_arg = args.out
    if not out_arg:
        out_arg = f"portfolio_BonCER_{ddmmyy}.xlsx"
    elif not str(out_arg).lower().endswith(".xlsx"):
        out_arg = f"{out_arg}.xlsx"

    # CER
    try:
        df_cer = leer_cer_bcra(args.cer_xls)
    except FileNotFoundError:
        descargar_cer_bcra(args.cer_xls)
        df_cer = leer_cer_bcra(args.cer_xls)

    cal = construir_calendario_argentina()

    # Bonos (mismos parámetros del ejemplo; única fuente de verdad)
    bonos = crear_bonos_multiespecies(
        df_cer=df_cer,
        calendar_manager=cal,
        fecha_reporte=fecha_reporte,
        day_count_basis=args.day_count,
    )

    # Devengo mes en curso: MTD (inicio del mes de fecha_reporte -> fecha_reporte)
    inicio_mes = date(fecha_reporte.year, fecha_reporte.month, 1)
    fin_mes = fecha_reporte

    rows: list[Row] = []

    for b in bonos:
        escala = b.factor_tenencia if b.factor_tenencia != 0 else 1.0
        flujos_por_100 = [
            {"fecha": f["fecha"], "monto_actualizado": f["monto_actualizado"] / escala}
            for f in b.flujos_actualizados_reporte
        ]

        dev = b.calcular_devengo_contable(inicio_mes, fin_mes)["devengo_contable"]

        dm = duration_modificada(
            fecha_reporte=fecha_reporte,
            precio_por_100=float(b.precio_mercado),
            tir_mercado=float(b.tir_mercado),
            flujos_por_100=flujos_por_100,
            basis=b.day_count_basis,
        )

        ticker = "TX26" if isinstance(b, BondTX26) else ("TZX28" if isinstance(b, BondTXZ28) else b.__class__.__name__)

        rows.append(
            Row(
                ticker=ticker,
                vn=float(b.tenencia),
                vencimiento=vencimiento_desde_flujos(b),
                precio_mercado=float(b.precio_mercado),
                valor_tecnico=float(b.valor_tecnico / escala),
                valor_contable=float(b.valor_contable / escala),
                paridad=float(b.paridad) if b.paridad is not None else None,
                tir_mercado=float(b.tir_mercado),
                tir_compra=float(b.tir_compra),
                dm=dm,
                devengo_enero=float(dev / escala),
            )
        )

    # Totales
    port = BondPortfolio(bonos)

    precio_total = float(port.precio_mercado_total)
    vt_total = float(port.valor_tecnico_total)
    vc_total = float(port.valor_contable_total)
    par_total = (precio_total / vt_total) if vt_total else None

    # TIRs del portafolio
    tir_mkt_total = float(port.tir_mercado_portafolio)
    tir_compra_total = float(port.tir_compra_portafolio)

    # DM total: calculada sobre flujos futuros consolidados (portafolio) a la TIR de mercado del portafolio
    flujos_consolidados = port._consolidar_flujos_futuros()
    dm_total = duration_modificada_portafolio(
        fecha_reporte=fecha_reporte,
        precio_total=precio_total,
        tir_mercado_total=tir_mkt_total,
        flujos_futuros_consolidados=flujos_consolidados,
        basis=args.day_count,
    )

    # Devengo total: suma de devengos reales
    devengo_total = sum(float(b.calcular_devengo_contable(inicio_mes, fin_mes)["devengo_contable"]) for b in bonos)

    rows.append(
        Row(
            ticker="Totales",
            vn=float(sum(b.tenencia for b in bonos)),
            vencimiento=None,
            precio_mercado=precio_total,
            valor_tecnico=vt_total,
            valor_contable=vc_total,
            paridad=par_total,
            tir_mercado=tir_mkt_total,
            tir_compra=tir_compra_total,
            dm=dm_total,
            devengo_enero=devengo_total,
        )
    )

    df = pd.DataFrame(
        [
            {
                "Ticker": r.ticker,
                "VN": r.vn,
                "Vencimiento": r.vencimiento,
                "Precio Mercado": r.precio_mercado,
                "Valor Técnico": r.valor_tecnico,
                "Valor Contable": r.valor_contable,
                "Paridad": r.paridad,
                "TIR Mercado": r.tir_mercado,
                "TIR de compra": r.tir_compra,
                "DM": r.dm,
                "Devengamiento Mes en Curso": r.devengo_enero,
            }
            for r in rows
        ]
    )

    out_path = Path(out_arg)

    writer_ctx = None
    candidates = [out_path]
    candidates.append(out_path.with_name(f"{out_path.stem}_nuevo{out_path.suffix}"))
    for i in range(2, 50):
        candidates.append(out_path.with_name(f"{out_path.stem}_nuevo{i}{out_path.suffix}"))

    last_err: Exception | None = None
    for candidate in candidates:
        try:
            writer_ctx = pd.ExcelWriter(candidate, engine="openpyxl", datetime_format="yyyy-mm-dd")
            out_path = candidate
            last_err = None
            break
        except PermissionError as e:
            last_err = e
            continue

    if writer_ctx is None:
        raise last_err if last_err else RuntimeError("No pude abrir un ExcelWriter para el archivo de salida")

    with writer_ctx as writer:
        df.to_excel(writer, index=False, sheet_name="Sheet1")
        ws = writer.book["Sheet1"]

        # Estilo básico similar a un template
        header_font = Font(bold=True)
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        ws.freeze_panes = "A2"

        # Anchos
        widths = {
            "A": 10,
            "B": 14,
            "C": 14,
            "D": 16,
            "E": 16,
            "F": 16,
            "G": 10,
            "H": 12,
            "I": 12,
            "J": 8,
            "K": 22,
        }
        for col, w in widths.items():
            ws.column_dimensions[col].width = w

        # Formatos numéricos
        # Nota: aplicamos formato por columna (desde fila 2)
        formats = {
            "B": "#,##0",
            "D": "#,##0.00",
            "E": "#,##0.00",
            "F": "#,##0.00",
            "G": "0.0000",
            "H": "0.0000",
            "I": "0.0000",
            "J": "0.00",
            "K": "#,##0.00",
        }

        for col_letter, fmt in formats.items():
            col_idx = ord(col_letter) - ord("A") + 1
            for row_idx in range(2, ws.max_row + 1):
                ws.cell(row=row_idx, column=col_idx).number_format = fmt

        # Centrar vencimiento
        for row_idx in range(2, ws.max_row + 1):
            ws.cell(row=row_idx, column=3).number_format = "yyyy-mm-dd"
            ws.cell(row=row_idx, column=3).alignment = Alignment(horizontal="center")

    print(f"OK: generado {out_path.resolve()}")


if __name__ == "__main__":
    main()
