
"""Reporte diario de cartera de Bonos CER (config-driven).

Este script está pensado para el flujo que describiste:
- Datos inamovibles (una sola vez): definición del bono + datos de compra por instancia (lote)
- Datos diarios: fecha_reporte y precios de mercado
- Datos eventuales: ventas parciales o totales

Genera un Excel `portfolio_BonCER_DDMMYY.xlsx` con las mismas columnas que el template:
Ticker, VN, Vencimiento, Precio Mercado, Valor Técnico, Valor Contable, Paridad,
TIR Mercado, TIR de compra, DM, Devengamiento Mes en Curso

Notas:
- Por posición, los valores monetarios se reportan por VN=100 (excepto VN).
- La fila Totales reporta valores reales (escalados por VN) y calcula TIR/DM del portafolio.
- Devengamiento Mes en Curso (MTD) contempla ventas dentro del mes:
  - Devengo hasta día anterior a la venta con tenencia previa
  - + resultado de venta = (precio_venta - VC_en_fecha_venta) * (VN_vendida/100)
  - + devengo posterior con tenencia remanente (si aplica)

    Regla de período para Devengamiento Mes en Curso:
    - Si fecha_reporte NO es día 01: se calcula desde el 01 del mes en curso hasta fecha_reporte.
    - Si fecha_reporte ES día 01: se calcula desde el 01 del mes anterior hasta fecha_reporte
        (equivale al devengamiento total del mes anterior).

Requisitos de input:
- portfolio_config.json (o --config): define lotes y ventas (ver portfolio_config_example.json)
- precios_mercado.csv (o --precios): columnas: fecha,ticker,precio_mercado (por VN=100)

Uso:
  python reporte_diario.py --fecha-reporte 2026-01-02
  python reporte_diario.py --fecha-reporte 2026-01-02 --config portfolio_config.json --precios precios_mercado.csv
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Optional

import pandas as pd
import requests
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine

from bond_tx26 import BondCER, BondTX26, BondTXZ28, BondPortfolio
from feriados_argentina import FERIADOS_ARGENTINA, DAY_COUNT_BASIS_DEFAULT


def _parse_date(s: str) -> date:
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def _fmt_ddmmyy(d: date) -> str:
    return d.strftime("%d%m%y")


def _day_before(d: date) -> date:
    return d - timedelta(days=1)


def _first_day_of_month(d: date) -> date:
    return date(d.year, d.month, 1)


def _first_day_previous_month(d: date) -> date:
    if d.month == 1:
        return date(d.year - 1, 12, 1)
    return date(d.year, d.month - 1, 1)


def _inicio_devengamiento_en_curso(fecha_reporte: date) -> date:
    """Fecha base para "Devengamiento Mes en Curso".

    Regla:
    - Si el reporte es 01-mm-aaaa: tomar 01 del mes anterior (devengo total del mes anterior).
    - Caso general: tomar 01 del mes en curso.
    """
    if fecha_reporte.day == 1:
        return _first_day_previous_month(fecha_reporte)
    return _first_day_of_month(fecha_reporte)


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


def construir_calendario_argentina(feriados: Optional[list[str]] = None) -> CalendarManager:
    cal = CalendarManager()
    cal.load_holidays(feriados or FERIADOS_ARGENTINA)
    return cal


def vencimiento_desde_flujos(bond) -> Optional[date]:
    try:
        fechas = [f["fecha"] for f in bond.flujos_base]
        return max(fechas) if fechas else None
    except Exception:
        return None


def duration_modificada_portafolio(
    *,
    fecha_reporte: date,
    precio_total: float,
    tir_mercado_total: float,
    flujos_futuros_consolidados: dict[date, float],
    basis: str,
) -> Optional[float]:
    if tir_mercado_total is None or not flujos_futuros_consolidados or not precio_total:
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


def _estilizar_hoja(
    ws,
    *,
    fecha_reporte: date,
    title_prefix: str,
    meta_line: str | None = None,
    currency_cols: set[str],
    percent_cols: set[str],
    int_cols: set[str],
    date_cols: set[str],
    number_cols: set[str],
    widths: dict[str, float],
    totals_label: str | None = "Totales",
    key_col_name: str = "Ticker",
    empty_message: str | None = None,
) -> None:
    """Aplica un formato profesional a una hoja ya escrita con pandas.

    Asume que el DataFrame fue escrito empezando en A1 con encabezados en la fila 1.
    Inserta 2 filas arriba para título y separador.
    """
    ws.insert_rows(1, 2)
    header_row = 3
    first_data_row = header_row + 1

    max_col = ws.max_column
    max_row = ws.max_row
    last_col_letter = get_column_letter(max_col)

    # Título
    title = f"{title_prefix} ({fecha_reporte.isoformat()})"
    ws.merge_cells(f"A1:{last_col_letter}1")
    tcell = ws["A1"]
    tcell.value = title
    tcell.font = Font(bold=True, color="FFFFFF", size=14)
    tcell.fill = PatternFill("solid", fgColor="1F4E79")
    tcell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 24

    # Meta (fila 2)
    if meta_line:
        ws.merge_cells(f"A2:{last_col_letter}2")
        mcell = ws["A2"]
        mcell.value = meta_line
        mcell.font = Font(bold=False, color="1F4E79", size=10)
        mcell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.row_dimensions[2].height = 18

    # Encabezados
    header_fill = PatternFill("solid", fgColor="2F75B5")
    header_font = Font(bold=True, color="FFFFFF")
    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=header_row, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Filtros y panes
    ws.auto_filter.ref = f"A{header_row}:{last_col_letter}{max_row}"
    ws.freeze_panes = f"A{first_data_row}"

    # Si la tabla está vacía (solo encabezados), agregar mensaje
    if empty_message and max_row == header_row:
        ws.merge_cells(f"A{first_data_row}:{last_col_letter}{first_data_row}")
        mcell = ws.cell(row=first_data_row, column=1)
        mcell.value = empty_message
        mcell.font = Font(italic=True, color="666666")
        mcell.alignment = Alignment(horizontal="left", vertical="center")
        max_row = ws.max_row

    # Map de columnas por nombre
    col_by_name: dict[str, int] = {}
    for col_idx in range(1, max_col + 1):
        name = ws.cell(row=header_row, column=col_idx).value
        if isinstance(name, str) and name.strip():
            col_by_name[name.strip()] = col_idx

    fmt_currency = '"$"#,##0.00'
    fmt_percent = "0.00%"
    fmt_number = "0.00"
    fmt_int = "#,##0"
    fmt_date = "yyyy-mm-dd"

    for r in range(first_data_row, max_row + 1):
        for name, c in col_by_name.items():
            cell = ws.cell(row=r, column=c)
            if cell.value is None:
                continue

            if name in currency_cols:
                cell.number_format = fmt_currency
            elif name in percent_cols:
                cell.number_format = fmt_percent
            elif name in int_cols:
                cell.number_format = fmt_int
            elif name in date_cols:
                cell.number_format = fmt_date
            elif name in number_cols:
                cell.number_format = fmt_number

            if name == key_col_name:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")

    # Estilo fila Totales (si existe)
    key_col = col_by_name.get(key_col_name, 1)
    if totals_label:
        totals_fill = PatternFill("solid", fgColor="D9E1F2")
        totals_font = Font(bold=True)
        for r in range(first_data_row, max_row + 1):
            if ws.cell(row=r, column=key_col).value == totals_label:
                for c in range(1, max_col + 1):
                    cell = ws.cell(row=r, column=c)
                    cell.fill = totals_fill
                    cell.font = totals_font
                break

    # Bordes finos
    thin = Side(style="thin", color="A6A6A6")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r in range(header_row, max_row + 1):
        for c in range(1, max_col + 1):
            ws.cell(row=r, column=c).border = border

    # Anchos
    for name, idx in col_by_name.items():
        w = widths.get(name)
        if w:
            ws.column_dimensions[get_column_letter(idx)].width = w


def _detalle_ventas_y_devengo_mes(
    *,
    lotes: list[Lote],
    bond_defs: dict[str, dict[str, Any]],
    bond_class_cache: dict[str, type[BondCER]],
    df_cer: pd.DataFrame,
    calendar: CalendarManager,
    day_count_basis: str,
    fecha_reporte: date,
) -> list[dict[str, Any]]:
    """Descompone el MTD por lote en devengos por tramo + ventas.

    Cada lote produce filas tipo:
    - DEVENGO: tramo [desde, hasta] con una tenencia (VN Tramo)
    - VENTA: resultado contra VC a fecha de venta

    La suma por lote de (Devengo Tramo + Resultado Venta) = Devengamiento Mes en Curso del lote.
    """
    inicio_mes = _inicio_devengamiento_en_curso(fecha_reporte)
    rows: list[dict[str, Any]] = []

    def mk_bono(tenencia: float, fecha_ref: date, precio_mkt: float, lote: Lote):
        return _crear_bono(
            lote.ticker,
            bond_defs=bond_defs,
            _cache=bond_class_cache,
            tenencia=tenencia,
            fecha_compra=lote.fecha_compra,
            fecha_reporte=fecha_ref,
            precio_compra=lote.precio_compra,
            precio_mercado=precio_mkt,
            df_cer=df_cer,
            calendar_manager=calendar,
            day_count_basis=day_count_basis,
        )

    for lote in lotes:
        tenencia_actual = float(lote.tenencia_inicial)
        seg_ini = max(inicio_mes, lote.fecha_compra)

        # Solo ventas dentro del mes (y hasta fecha_reporte)
        ventas_mes = [v for v in lote.ventas if inicio_mes <= v.fecha <= fecha_reporte]
        ventas_mes = sorted(ventas_mes, key=lambda x: x.fecha)

        for venta in ventas_mes:
            seg_fin = _day_before(venta.fecha)

            # Devengo pre-venta
            if seg_ini <= seg_fin and tenencia_actual > 0:
                b = mk_bono(tenencia_actual, fecha_reporte, precio_mkt=0.0, lote=lote)
                dev = float(b.calcular_devengo_contable(seg_ini, seg_fin)["devengo_contable"])
                rows.append(
                    {
                        "Lote": lote.id,
                        "Ticker": lote.ticker,
                        "Evento": "DEVENGO",
                        "Desde": seg_ini,
                        "Hasta": seg_fin,
                        "Fecha": None,
                        "VN Tramo": tenencia_actual,
                        "VN Vendido": None,
                        "Precio Venta": None,
                        "VC Venta": None,
                        "Resultado Venta": None,
                        "Devengo Tramo": dev,
                        "Tenencia Antes": None,
                        "Tenencia Después": None,
                    }
                )

            # Venta
            if venta.vn and venta.vn > 0:
                b_sale = mk_bono(100.0, venta.fecha, float(venta.precio_venta), lote)
                vc_per100 = float(b_sale.valor_contable)
                resultado_real = (float(venta.precio_venta) - vc_per100) * (float(venta.vn) / 100.0)
                tenencia_post = max(0.0, tenencia_actual - float(venta.vn))
                rows.append(
                    {
                        "Lote": lote.id,
                        "Ticker": lote.ticker,
                        "Evento": "VENTA",
                        "Desde": None,
                        "Hasta": None,
                        "Fecha": venta.fecha,
                        "VN Tramo": None,
                        "VN Vendido": float(venta.vn),
                        "Precio Venta": float(venta.precio_venta),
                        "VC Venta": vc_per100,
                        "Resultado Venta": float(resultado_real),
                        "Devengo Tramo": None,
                        "Tenencia Antes": float(tenencia_actual),
                        "Tenencia Después": float(tenencia_post),
                    }
                )
                tenencia_actual = float(tenencia_post)

            seg_ini = venta.fecha

        # Devengo post-última venta (o sin ventas)
        if seg_ini <= fecha_reporte and tenencia_actual > 0:
            b = mk_bono(tenencia_actual, fecha_reporte, precio_mkt=0.0, lote=lote)
            dev = float(b.calcular_devengo_contable(seg_ini, fecha_reporte)["devengo_contable"])
            rows.append(
                {
                    "Lote": lote.id,
                    "Ticker": lote.ticker,
                    "Evento": "DEVENGO",
                    "Desde": seg_ini,
                    "Hasta": fecha_reporte,
                    "Fecha": None,
                    "VN Tramo": tenencia_actual,
                    "VN Vendido": None,
                    "Precio Venta": None,
                    "VC Venta": None,
                    "Resultado Venta": None,
                    "Devengo Tramo": dev,
                    "Tenencia Antes": None,
                    "Tenencia Después": None,
                }
            )

    # Totales generales para auditoría (si hay filas)
    if rows:
        total_vendido = sum(float(r["VN Vendido"]) for r in rows if r.get("VN Vendido") is not None)
        total_resultado = sum(float(r["Resultado Venta"]) for r in rows if r.get("Resultado Venta") is not None)
        total_devengo = sum(float(r["Devengo Tramo"]) for r in rows if r.get("Devengo Tramo") is not None)
        rows.append(
            {
                "Lote": "",
                "Ticker": "",
                "Evento": "TOTAL GENERAL",
                "Desde": None,
                "Hasta": None,
                "Fecha": None,
                "VN Tramo": None,
                "VN Vendido": float(total_vendido) if total_vendido else None,
                "Precio Venta": None,
                "VC Venta": None,
                "Resultado Venta": float(total_resultado) if total_resultado else None,
                "Devengo Tramo": float(total_devengo) if total_devengo else None,
                "Tenencia Antes": None,
                "Tenencia Después": None,
            }
        )

    return rows


@dataclass
class Venta:
    fecha: date
    vn: float
    precio_venta: float  # por VN=100


@dataclass
class Lote:
    id: str
    ticker: str
    fecha_compra: date
    precio_compra: float  # por VN=100
    tenencia_inicial: float
    ventas: list[Venta]


def _parse_bond_defs(cfg: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Parsea definiciones inamovibles de bonos.

    Formato esperado:
      "bonos": {
        "TX26": {
          "fecha_emision": "2020-09-04",
          "cer_emision": 22.544,
          "flujos": [{"fecha": "2024-11-11", "monto": 21.01111111}, ...],
          "amortizaciones": [{"fecha": "2024-11-11", "amortizacion": 20.0}, ...],
          "tasa_interes_anual": 0.02,
          "metodo_calculo_renta": "30/360"
        },
        "TZX28": { ... }
      }
    """
    raw = cfg.get("bonos") or {}
    if isinstance(raw, list):
        # Permitimos una variante: lista de objetos con 'ticker'
        out: dict[str, dict[str, Any]] = {}
        for b in raw:
            t = str(b.get("ticker", "")).strip().upper()
            if not t:
                continue
            out[t] = b
        raw = out

    if not isinstance(raw, dict):
        raise ValueError("'bonos' debe ser un dict (ticker -> definición) o una lista de definiciones")

    defs: dict[str, dict[str, Any]] = {}
    for ticker, d in raw.items():
        t = str(ticker).strip().upper()
        if not t:
            continue
        if not isinstance(d, dict):
            raise ValueError(f"Definición de bono inválida para {t}: se esperaba dict")
        defs[t] = d
    return defs


def _load_config(path: Path) -> dict[str, Any]:
    # Soporta .json y .xlsx (ver config_excel_io.py)
    from config_excel_io import load_config

    return load_config(path)


def _load_precios(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xlsm", ".xls"}:
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

    # Normalizar nombres de columnas (tolerante a variantes)
    df.columns = [str(c).strip() for c in df.columns]
    colmap: dict[str, str] = {}
    for c in df.columns:
        k = str(c).strip().lower().replace(" ", "_")
        colmap[k] = c

    fecha_col = colmap.get("fecha") or colmap.get("date")
    ticker_col = colmap.get("ticker")
    precio_col = colmap.get("precio_mercado") or colmap.get("precio") or colmap.get("precio_mercado_dirty")

    missing = [
        name
        for name, col in [("fecha", fecha_col), ("ticker", ticker_col), ("precio_mercado", precio_col)]
        if col is None
    ]
    if missing:
        raise ValueError(
            f"Formato de precios inválido en {path}. Faltan columnas: {', '.join(missing)}. "
            "Esperado: fecha, ticker, precio_mercado"
        )

    df = df.rename(columns={fecha_col: "fecha", ticker_col: "ticker", precio_col: "precio_mercado"})
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
    df["ticker"] = df["ticker"].astype(str).str.strip().str.upper()
    df["precio_mercado"] = pd.to_numeric(df["precio_mercado"], errors="coerce")
    df = df.dropna(subset=["fecha", "ticker", "precio_mercado"]).reset_index(drop=True)
    return df


def _precio_mercado(df: pd.DataFrame, fecha: date, ticker: str) -> float:
    t = str(ticker).strip().upper()
    m = df[(df["fecha"] == fecha) & (df["ticker"] == t)]
    if not m.empty:
        return float(m.iloc[-1]["precio_mercado"])

    # Fallback: último precio disponible <= fecha (útil si el archivo de precios tiene huecos)
    m2 = df[(df["fecha"] <= fecha) & (df["ticker"] == t)].sort_values("fecha")
    if not m2.empty:
        last_row = m2.iloc[-1]
        last_fecha = last_row["fecha"]
        last_precio = float(last_row["precio_mercado"])
        print(f"[WARN] No hay precio_mercado para {t} en {fecha}; uso último disponible {last_fecha}: {last_precio}")
        return last_precio

    raise ValueError(f"No hay precio_mercado para {t} en {fecha} (ni anteriores) en el archivo de precios")


def _parse_lotes(cfg: dict[str, Any]) -> list[Lote]:
    lotes: list[Lote] = []
    for item in cfg.get("lotes", []):
        ventas = []
        for v in item.get("ventas", []):
            ventas.append(
                Venta(
                    fecha=_parse_date(v["fecha"]),
                    vn=float(v["vn"]),
                    precio_venta=float(v["precio_venta"]),
                )
            )
        lotes.append(
            Lote(
                id=str(item["id"]),
                ticker=str(item["ticker"]).strip().upper(),
                fecha_compra=_parse_date(item["fecha_compra"]),
                precio_compra=float(item["precio_compra"]),
                tenencia_inicial=float(item["tenencia"]),
                ventas=sorted(ventas, key=lambda x: x.fecha),
            )
        )
    return lotes


def _tenencia_al_dia(lote: Lote, fecha: date) -> float:
    vendida = sum(v.vn for v in lote.ventas if v.fecha <= fecha)
    return max(0.0, lote.tenencia_inicial - vendida)


def _make_dynamic_bond_class(ticker: str, defn: dict[str, Any]) -> type[BondCER]:
    t = ticker.strip().upper()
    fecha_emision = _parse_date(defn["fecha_emision"])

    flujos = defn.get("flujos") or defn.get("flujo_fondos") or defn.get("flujo")
    if not flujos or not isinstance(flujos, list):
        raise ValueError(f"Definición de {t}: falta 'flujos' (lista de {{fecha, monto}})")

    flujos_base = [
        {"fecha": _parse_date(x["fecha"]), "monto": float(x["monto"])}
        for x in flujos
    ]

    amort = defn.get("amortizaciones") or defn.get("amortizacion") or []
    amort_base = [
        {"fecha": _parse_date(x["fecha"]), "amortizacion": float(x["amortizacion"])}
        for x in amort
    ]

    tasa = float(defn.get("tasa_interes_anual", 0.0) or 0.0)
    metodo = defn.get("metodo_calculo_renta")
    cer_emision = defn.get("cer_emision")
    cer_emision_val = float(cer_emision) if cer_emision is not None else None

    attrs: dict[str, Any] = {
        "FECHA_EMISION": fecha_emision,
        "CER_EMISION": cer_emision_val,
        "FLUJOS_BASE": flujos_base,
        "AMORTIZACIONES_BASE": amort_base,
        "TASA_INTERES_ANUAL": tasa,
        "METODO_CALCULO_RENTA": metodo,
    }

    # Regla de devengo/pago programado (opcional)
    dia_prog = defn.get("dia_pago_programado")
    if dia_prog is None and t == "TX26":
        dia_prog = 9
    if dia_prog is not None:
        try:
            attrs["DIA_PAGO_PROGRAMADO"] = int(dia_prog)
        except Exception:
            pass

    return type(f"Bond{t}", (BondCER,), attrs)


def _crear_bono(ticker: str, bond_defs: dict[str, dict[str, Any]], _cache: dict[str, type[BondCER]], **kwargs):
    t = ticker.strip().upper()
    if t == "TXZ28":
        t = "TZX28"

    if t in bond_defs:
        if t not in _cache:
            _cache[t] = _make_dynamic_bond_class(t, bond_defs[t])
        return _cache[t](**kwargs)

    # Fallback a clases built-in (compatibilidad)
    if t == "TX26":
        return BondTX26(**kwargs)
    if t in {"TZX28"}:
        return BondTXZ28(**kwargs)
    raise ValueError(f"Ticker no soportado: {ticker}. Definilo en 'bonos' del config.")


def _devengo_mes_en_curso_lote(
    *,
    lote: Lote,
    bond_defs: dict[str, dict[str, Any]],
    bond_class_cache: dict[str, type[BondCER]],
    df_cer: pd.DataFrame,
    calendar: CalendarManager,
    day_count_basis: str,
    fecha_reporte: date,
    precio_mercado_al_reporte: float,
) -> float:
    """Devengo MTD del lote, incluyendo efecto ventas dentro del mes."""
    # Período de devengamiento (ver regla en _inicio_devengamiento_en_curso).
    inicio_mes = _inicio_devengamiento_en_curso(fecha_reporte)

    # Filtrar ventas dentro del mes y hasta fecha_reporte
    ventas_mes = [v for v in lote.ventas if inicio_mes <= v.fecha <= fecha_reporte]

    def mk_bono(tenencia: float, fecha_ref: date, precio_mkt: float):
        return _crear_bono(
            lote.ticker,
            bond_defs=bond_defs,
            _cache=bond_class_cache,
            tenencia=tenencia,
            fecha_compra=lote.fecha_compra,
            fecha_reporte=fecha_ref,
            precio_compra=lote.precio_compra,
            precio_mercado=precio_mkt,
            df_cer=df_cer,
            calendar_manager=calendar,
            day_count_basis=day_count_basis,
        )

    dev_total = 0.0

    tenencia_actual = lote.tenencia_inicial
    seg_ini = max(inicio_mes, lote.fecha_compra)

    for venta in ventas_mes:
        # Devengo hasta día anterior a la venta con tenencia previa
        seg_fin = _day_before(venta.fecha)
        if seg_ini <= seg_fin and tenencia_actual > 0:
            b = mk_bono(tenencia_actual, fecha_reporte, precio_mercado_al_reporte)
            dev_total += float(b.calcular_devengo_contable(seg_ini, seg_fin)["devengo_contable"])

        # Resultado de venta: (precio_venta - VC_en_fecha_venta) * VN_vendida/100
        if venta.vn > 0:
            b_sale = mk_bono(100.0, venta.fecha, venta.precio_venta)
            vc_per100 = float(b_sale.valor_contable)
            resultado = (float(venta.precio_venta) - vc_per100) * (float(venta.vn) / 100.0)
            dev_total += resultado

        tenencia_actual = max(0.0, tenencia_actual - venta.vn)
        seg_ini = venta.fecha

    # Devengo posterior con tenencia remanente
    if seg_ini <= fecha_reporte and tenencia_actual > 0:
        b = mk_bono(tenencia_actual, fecha_reporte, precio_mercado_al_reporte)
        dev_total += float(b.calcular_devengo_contable(seg_ini, fecha_reporte)["devengo_contable"])

    return dev_total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha-reporte", required=True, help="YYYY-MM-DD")
    ap.add_argument("--config", default="portfolio_config.json")
    ap.add_argument("--precios", default="precios_mercado.csv")
    ap.add_argument("--cer-xls", default="diar_cer.xls")
    ap.add_argument("--day-count", default=None, help="Base day count para TIR/DM (default: del config o ACT/365)")
    ap.add_argument("--out", default=None, help="Salida .xlsx. Si se omite usa portfolio_BonCER_DDMMYY.xlsx")
    ap.add_argument(
        "--list-lotes",
        action="store_true",
        help="Lista los lotes (id/ticker/fecha_compra/tenencia) del config y sale",
    )
    ap.add_argument(
        "--debug",
        action="store_true",
        help="Agrega hojas auxiliares para auditar TIR (Debug TIR / Debug Flujos Compra)",
    )
    ap.add_argument(
        "--debug-lote",
        action="append",
        default=[],
        help="ID de lote para detallar flujos de compra (se puede repetir)",
    )
    args = ap.parse_args()

    fecha_reporte = _parse_date(args.fecha_reporte)
    out_path = Path(args.out) if args.out else Path(f"portfolio_BonCER_{_fmt_ddmmyy(fecha_reporte)}.xlsx")
    if not str(out_path).lower().endswith(".xlsx"):
        out_path = out_path.with_suffix(".xlsx")

    cfg = _load_config(Path(args.config))
    bond_defs = _parse_bond_defs(cfg)
    lotes = _parse_lotes(cfg)
    bond_class_cache: dict[str, type[BondCER]] = {}

    if args.list_lotes:
        print(f"Lotes en {args.config}:")
        for l in lotes:
            print(f"- {l.id} | {l.ticker} | compra={l.fecha_compra} | vn={l.tenencia_inicial}")
        return

    precios = _load_precios(Path(args.precios))

    # CER
    try:
        df_cer = leer_cer_bcra(args.cer_xls)
    except FileNotFoundError:
        descargar_cer_bcra(args.cer_xls)
        df_cer = leer_cer_bcra(args.cer_xls)

    # Inputs inamovibles: feriados + base de conteo (pueden vivir en el config)
    feriados_cfg = cfg.get("feriados")
    feriados = feriados_cfg if isinstance(feriados_cfg, list) and feriados_cfg else None
    calendar = construir_calendario_argentina(feriados)

    # CLI tiene prioridad (permite comparar escenarios sin tocar config)
    args.day_count = str(args.day_count or cfg.get("day_count_basis") or DAY_COUNT_BASIS_DEFAULT)

    # CER usado al reporte (lag 10 días hábiles; se toma último dato <= fecha de fijación)
    fecha_fijacion_cer = calendar.shift_date(fecha_reporte, -10, convention="business")
    df_hasta = df_cer[df_cer["date"].dt.date <= fecha_fijacion_cer]
    if df_hasta.empty:
        raise ValueError(f"No hay datos de CER hasta {fecha_fijacion_cer}")
    cer_reporte_fecha = df_hasta["date"].iloc[-1].date()
    cer_reporte_val = float(df_hasta["value"].iloc[-1])
    cer_meta_line = (
        f"CER usado (lag 10 hábiles; fecha objetivo {fecha_fijacion_cer.isoformat()}): "
        f"fecha serie {cer_reporte_fecha.isoformat()} = {cer_reporte_val:.6f}"
    )

    rows = []
    bonos_vigentes = []
    debug_rows: list[dict[str, Any]] = []
    debug_flujos_compra_rows: list[dict[str, Any]] = []

    for lote in lotes:
        tenencia_hoy = _tenencia_al_dia(lote, fecha_reporte)
        if tenencia_hoy <= 0:
            # No aparece en valuación desde el día de venta (pero sí se considera en devengo MTD vía ventas)
            precio_mkt = _precio_mercado(precios, fecha_reporte, lote.ticker)
            dev = _devengo_mes_en_curso_lote(
                lote=lote,
                bond_defs=bond_defs,
                bond_class_cache=bond_class_cache,
                df_cer=df_cer,
                calendar=calendar,
                day_count_basis=args.day_count,
                fecha_reporte=fecha_reporte,
                precio_mercado_al_reporte=precio_mkt,
            )
            # No agregamos fila: el requerimiento dice que la instancia desaparece del reporte (excepto su efecto en devengo total)
            # Para trazabilidad podríamos agregar hoja auxiliar en el futuro.
            rows.append({"_devengo_only": dev})
            continue

        precio_mkt = _precio_mercado(precios, fecha_reporte, lote.ticker)

        bond = _crear_bono(
            lote.ticker,
            bond_defs=bond_defs,
            _cache=bond_class_cache,
            tenencia=tenencia_hoy,
            fecha_compra=lote.fecha_compra,
            fecha_reporte=fecha_reporte,
            precio_compra=lote.precio_compra,
            precio_mercado=precio_mkt,
            df_cer=df_cer,
            calendar_manager=calendar,
            day_count_basis=args.day_count,
        )

        escala = bond.factor_tenencia if bond.factor_tenencia != 0 else 1.0

        dev_real = _devengo_mes_en_curso_lote(
            lote=lote,
            bond_defs=bond_defs,
            bond_class_cache=bond_class_cache,
            df_cer=df_cer,
            calendar=calendar,
            day_count_basis=args.day_count,
            fecha_reporte=fecha_reporte,
            precio_mercado_al_reporte=precio_mkt,
        )

        flujos_futuros_bono = {f["fecha"]: float(f["monto_actualizado"]) for f in bond.flujos_actualizados_reporte}
        dm_bono = duration_modificada_portafolio(
            fecha_reporte=fecha_reporte,
            precio_total=float(bond.valor_mercado_real),
            tir_mercado_total=float(bond.tir_mercado),
            flujos_futuros_consolidados=flujos_futuros_bono,
            basis=args.day_count,
        )

        rows.append(
            {
                "Ticker": lote.ticker,
                "VN": tenencia_hoy,
                "Vencimiento": vencimiento_desde_flujos(bond),
                "Precio Mercado": float(precio_mkt),
                "Valor Técnico": float(bond.valor_tecnico / escala),
                "Valor Contable": float(bond.valor_contable / escala),
                "Paridad": float(bond.paridad) if bond.paridad is not None else None,
                "TIR Mercado": float(bond.tir_mercado),
                "TIR de compra": float(bond.tir_compra),
                "DM": dm_bono,
                "Devengamiento Mes en Curso": float(dev_real / escala),
            }
        )

        if args.debug:
            factor = float(bond.factor_tenencia) if getattr(bond, "factor_tenencia", 0) else 0.0
            sum_flujos_compra_real = float(sum(f["monto_actualizado"] for f in bond.flujos_actualizados_compra))
            sum_flujos_compra_vn100 = (sum_flujos_compra_real / factor) if factor else None
            cer_compra_fecha, cer_compra_val = bond.cer_compra
            cer_emision_fecha, cer_emision_val = bond.cer_emision

            outstanding_reporte_vn100 = bond._outstanding_nominal_vn100(fecha_reporte)
            capital_ajustado_reporte_vn100 = (float(bond._capital_ajustado_reporte()) / factor) if factor else None
            intereses_corridos_vn100 = (float(bond.intereses_corridos) / factor) if factor else None
            valor_tecnico_vn100 = (float(bond.valor_tecnico) / factor) if factor else None

            fecha_inicio_devengo = None
            year_frac_renta = None
            metodo_renta = getattr(bond, "metodo_calculo_renta", None)
            tasa_renta = getattr(bond, "tasa_interes_anual", None)
            if metodo_renta and tasa_renta and float(tasa_renta) != 0.0:
                fechas_pago = bond._fechas_pago()
                pagos_previos = [d for d in fechas_pago if d <= bond.fecha_reporte]
                fecha_pago_efectiva = pagos_previos[-1] if pagos_previos else bond.fecha_emision
                fecha_inicio_devengo = bond._fecha_pago_programada_desde_efectiva(fecha_pago_efectiva)
                if bond.fecha_reporte > fecha_inicio_devengo:
                    year_frac_renta = math_engine.year_fraction(
                        fecha_inicio_devengo,
                        bond.fecha_reporte,
                        basis=str(metodo_renta),
                    )

            motivo = ""
            if sum_flujos_compra_vn100 is not None and float(lote.precio_compra) > float(sum_flujos_compra_vn100):
                motivo = "Precio compra > suma flujos (VN=100) => TIR compra negativa"

            debug_rows.append(
                {
                    "Lote": lote.id,
                    "Ticker": lote.ticker,
                    "Fecha Compra": lote.fecha_compra,
                    "Precio Compra (VN=100)": float(lote.precio_compra),
                    "Tenencia (VN)": float(tenencia_hoy),
                    "Inversión Real": float(bond.inversion_real),
                    "CER Reporte (Fecha Objetivo)": fecha_fijacion_cer,
                    "CER Reporte (Fecha Serie)": cer_reporte_fecha,
                    "CER Reporte": cer_reporte_val,
                    "CER Emisión Fecha": cer_emision_fecha,
                    "CER Emisión": float(cer_emision_val),
                    "CER Compra Fecha": cer_compra_fecha,
                    "CER Compra": float(cer_compra_val),
                    "Outstanding (VN=100)": float(outstanding_reporte_vn100),
                    "Capital Ajustado (VN=100)": capital_ajustado_reporte_vn100,
                    "Interés Corrido (VN=100)": intereses_corridos_vn100,
                    "Valor Técnico (VN=100)": valor_tecnico_vn100,
                    "Método Renta": str(metodo_renta) if metodo_renta else None,
                    "Tasa Interés": float(tasa_renta) if tasa_renta is not None else None,
                    "Fecha Inicio Devengo": fecha_inicio_devengo,
                    "YearFrac Renta": float(year_frac_renta) if year_frac_renta is not None else None,
                    "Suma Flujos Compra (VN=100)": float(sum_flujos_compra_vn100) if sum_flujos_compra_vn100 is not None else None,
                    "TIR de compra": float(bond.tir_compra),
                    "Motivo": motivo,
                }
            )

            # Detalle de flujos para lotes seleccionados
            wanted = {str(x).strip() for x in (args.debug_lote or []) if str(x).strip()}
            if wanted and lote.id in wanted:
                for f in bond.flujos_actualizados_compra:
                    monto_vn100 = (float(f["monto_actualizado"]) / factor) if factor else None
                    debug_flujos_compra_rows.append(
                        {
                            "Lote": lote.id,
                            "Ticker": lote.ticker,
                            "Fecha Flujo": f.get("fecha"),
                            "Monto Base (VN=100)": float(f.get("monto_base")) if f.get("monto_base") is not None else None,
                            "Monto Actualizado Compra (VN=100)": monto_vn100,
                            "Fecha CER": f.get("fecha_cer"),
                            "CER": float(f.get("cer")) if f.get("cer") is not None else None,
                        }
                    )

        bonos_vigentes.append(bond)

    # Totales (sobre vigentes)
    if bonos_vigentes:
        port = BondPortfolio(bonos_vigentes)
        precio_total = float(port.precio_mercado_total)
        vt_total = float(port.valor_tecnico_total)
        vc_total = float(port.valor_contable_total)
        par_total = (precio_total / vt_total) if vt_total else None
        tir_mkt_total = float(port.tir_mercado_portafolio)
        tir_compra_total = float(port.tir_compra_portafolio)
        dm_total = duration_modificada_portafolio(
            fecha_reporte=fecha_reporte,
            precio_total=precio_total,
            tir_mercado_total=tir_mkt_total,
            flujos_futuros_consolidados=port._consolidar_flujos_futuros(),
            basis=args.day_count,
        )

        # Devengo total: suma de devengos reales de lotes (incluye efecto ventas) dentro del mes
        devengo_total_real = 0.0
        for r in rows:
            if "_devengo_only" in r:
                devengo_total_real += float(r["_devengo_only"])
            elif "Ticker" in r:
                # Convertir desde por-100 a real usando VN
                devengo_total_real += float(r["Devengamiento Mes en Curso"]) * (float(r["VN"]) / 100.0)

        rows = [r for r in rows if "Ticker" in r]  # limpiar filas internas
        rows.append(
            {
                "Ticker": "Totales",
                "VN": float(sum(b.tenencia for b in bonos_vigentes)),
                "Vencimiento": None,
                "Precio Mercado": precio_total,
                "Valor Técnico": vt_total,
                "Valor Contable": vc_total,
                "Paridad": par_total,
                "TIR Mercado": tir_mkt_total,
                "TIR de compra": tir_compra_total,
                "DM": dm_total,
                "Devengamiento Mes en Curso": devengo_total_real,
            }
        )

    df_out = pd.DataFrame(rows)

    # Escribir Excel con fallback de nombres si está abierto
    candidates = [out_path]
    candidates.append(out_path.with_name(f"{out_path.stem}_nuevo{out_path.suffix}"))
    for i in range(2, 50):
        candidates.append(out_path.with_name(f"{out_path.stem}_nuevo{i}{out_path.suffix}"))

    writer_ctx = None
    last_err: Exception | None = None
    for candidate in candidates:
        try:
            writer_ctx = pd.ExcelWriter(candidate, engine="openpyxl", datetime_format="yyyy-mm-dd")
            out_path = candidate
            last_err = None
            break
        except PermissionError as e:
            last_err = e

    if writer_ctx is None:
        raise last_err if last_err else RuntimeError("No pude abrir un ExcelWriter para el archivo de salida")

    ventas_detalle_rows = _detalle_ventas_y_devengo_mes(
        lotes=lotes,
        bond_defs=bond_defs,
        bond_class_cache=bond_class_cache,
        df_cer=df_cer,
        calendar=calendar,
        day_count_basis=args.day_count,
        fecha_reporte=fecha_reporte,
    )
    df_ventas = pd.DataFrame(ventas_detalle_rows)

    with writer_ctx as writer:
        # Hoja principal
        df_out.to_excel(writer, index=False, sheet_name="Reporte Diario")
        ws1 = writer.book["Reporte Diario"]
        _estilizar_hoja(
            ws1,
            fecha_reporte=fecha_reporte,
            title_prefix="Reporte Diario - Cartera Bonos CER",
            meta_line=cer_meta_line,
            currency_cols={
                "Precio Mercado",
                "Valor Técnico",
                "Valor Contable",
                "Devengamiento Mes en Curso",
            },
            percent_cols={"Paridad", "TIR Mercado", "TIR de compra"},
            int_cols={"VN"},
            date_cols={"Vencimiento"},
            number_cols={"DM"},
            widths={
                "Ticker": 10,
                "VN": 10,
                "Vencimiento": 12,
                "Precio Mercado": 16,
                "Valor Técnico": 16,
                "Valor Contable": 16,
                "Paridad": 12,
                "TIR Mercado": 12,
                "TIR de compra": 12,
                "DM": 10,
                "Devengamiento Mes en Curso": 22,
            },
            totals_label="Totales",
            key_col_name="Ticker",
        )

        # Hoja detalle ventas
        df_ventas.to_excel(writer, index=False, sheet_name="Detalle Ventas")
        ws2 = writer.book["Detalle Ventas"]
        _estilizar_hoja(
            ws2,
            fecha_reporte=fecha_reporte,
            title_prefix="Detalle Ventas y Devengo (Mes en Curso)",
            meta_line=cer_meta_line,
            currency_cols={"Precio Venta", "VC Venta", "Resultado Venta", "Devengo Tramo"},
            percent_cols=set(),
            int_cols={"VN Vendido", "VN Tramo", "Tenencia Antes", "Tenencia Después"},
            date_cols={"Fecha", "Desde", "Hasta"},
            number_cols=set(),
            widths={
                "Lote": 18,
                "Ticker": 10,
                "Evento": 12,
                "Desde": 12,
                "Hasta": 12,
                "Fecha": 12,
                "VN Tramo": 12,
                "VN Vendido": 12,
                "Precio Venta": 14,
                "VC Venta": 14,
                "Resultado Venta": 16,
                "Devengo Tramo": 16,
                "Tenencia Antes": 14,
                "Tenencia Después": 14,
            },
            totals_label="TOTAL GENERAL" if not df_ventas.empty else None,
            key_col_name="Evento",
            empty_message="Sin ventas en el mes hasta la fecha de reporte.",
        )

        if args.debug:
            df_debug = pd.DataFrame(debug_rows)
            df_debug.to_excel(writer, index=False, sheet_name="Debug TIR")
            ws3 = writer.book["Debug TIR"]
            _estilizar_hoja(
                ws3,
                fecha_reporte=fecha_reporte,
                title_prefix="Debug TIR (auditoría)",
                meta_line=cer_meta_line,
                currency_cols={
                    "Precio Compra (VN=100)",
                    "Inversión Real",
                    "Capital Ajustado (VN=100)",
                    "Interés Corrido (VN=100)",
                    "Valor Técnico (VN=100)",
                },
                percent_cols={"TIR de compra", "Tasa Interés"},
                int_cols={"Tenencia (VN)"},
                date_cols={
                    "Fecha Compra",
                    "CER Reporte (Fecha Objetivo)",
                    "CER Reporte (Fecha Serie)",
                    "CER Emisión Fecha",
                    "CER Compra Fecha",
                    "Fecha Inicio Devengo",
                },
                number_cols={
                    "CER Reporte",
                    "CER Emisión",
                    "CER Compra",
                    "Outstanding (VN=100)",
                    "YearFrac Renta",
                    "Suma Flujos Compra (VN=100)",
                },
                widths={
                    "Lote": 20,
                    "Ticker": 10,
                    "Fecha Compra": 12,
                    "Precio Compra (VN=100)": 18,
                    "Tenencia (VN)": 14,
                    "Inversión Real": 16,
                    "CER Reporte (Fecha Objetivo)": 18,
                    "CER Reporte (Fecha Serie)": 18,
                    "CER Reporte": 12,
                    "CER Emisión Fecha": 14,
                    "CER Emisión": 12,
                    "CER Compra Fecha": 14,
                    "CER Compra": 12,
                    "Outstanding (VN=100)": 18,
                    "Capital Ajustado (VN=100)": 22,
                    "Interés Corrido (VN=100)": 22,
                    "Valor Técnico (VN=100)": 20,
                    "Método Renta": 14,
                    "Tasa Interés": 12,
                    "Fecha Inicio Devengo": 16,
                    "YearFrac Renta": 14,
                    "Suma Flujos Compra (VN=100)": 22,
                    "TIR de compra": 12,
                    "Motivo": 44,
                },
                totals_label=None,
                key_col_name="Lote",
            )

            # Flujos consolidados del portafolio (vector que alimenta las TIRs del portafolio)
            if bonos_vigentes:
                port_dbg = BondPortfolio(bonos_vigentes)
                flujos_consol = port_dbg._consolidar_flujos_futuros()

                rows_pf: list[dict[str, Any]] = []
                rows_pf.append(
                    {
                        "Fecha": port_dbg.fecha_reporte,
                        "Flujo Consolidado": None,
                        "Flujo TIR Mercado": -float(port_dbg.precio_mercado_total),
                        "Flujo TIR Compra": -float(port_dbg.valor_contable_total),
                    }
                )
                for d in sorted(flujos_consol):
                    cf = float(flujos_consol[d])
                    rows_pf.append(
                        {
                            "Fecha": d,
                            "Flujo Consolidado": cf,
                            "Flujo TIR Mercado": cf,
                            "Flujo TIR Compra": cf,
                        }
                    )

                df_pf = pd.DataFrame(rows_pf)
                df_pf.to_excel(writer, index=False, sheet_name="Debug Flujos Portafolio")
                ws5 = writer.book["Debug Flujos Portafolio"]
                _estilizar_hoja(
                    ws5,
                    fecha_reporte=fecha_reporte,
                    title_prefix="Debug Flujos Portafolio (auditoría)",
                    meta_line=cer_meta_line,
                    currency_cols={"Flujo Consolidado", "Flujo TIR Mercado", "Flujo TIR Compra"},
                    percent_cols=set(),
                    int_cols=set(),
                    date_cols={"Fecha"},
                    number_cols=set(),
                    widths={
                        "Fecha": 12,
                        "Flujo Consolidado": 22,
                        "Flujo TIR Mercado": 22,
                        "Flujo TIR Compra": 22,
                    },
                    totals_label=None,
                    key_col_name="Fecha",
                )

            if debug_flujos_compra_rows:
                df_f = pd.DataFrame(debug_flujos_compra_rows)
                df_f.to_excel(writer, index=False, sheet_name="Debug Flujos Compra")
                ws4 = writer.book["Debug Flujos Compra"]
                _estilizar_hoja(
                    ws4,
                    fecha_reporte=fecha_reporte,
                    title_prefix="Debug Flujos Compra (auditoría)",
                    meta_line=cer_meta_line,
                    currency_cols=set(),
                    percent_cols=set(),
                    int_cols=set(),
                    date_cols={"Fecha Flujo", "Fecha CER"},
                    number_cols={"Monto Base (VN=100)", "Monto Actualizado Compra (VN=100)", "CER"},
                    widths={
                        "Lote": 20,
                        "Ticker": 10,
                        "Fecha Flujo": 12,
                        "Monto Base (VN=100)": 18,
                        "Monto Actualizado Compra (VN=100)": 26,
                        "Fecha CER": 12,
                        "CER": 12,
                    },
                    totals_label=None,
                    key_col_name="Lote",
                )

    print(f"OK: generado {out_path.resolve()}")


if __name__ == "__main__":
    main()
