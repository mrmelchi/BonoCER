from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from datetime import datetime
import re
from typing import Any

import pandas as pd


def _style_ws_table(ws, *, widths: dict[str, float] | None = None) -> None:
    """Aplica formato tipo 'tabla' sin insertar filas (import-friendly)."""
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter

    max_row = ws.max_row
    max_col = ws.max_column
    if max_row < 1 or max_col < 1:
        return

    header_row = 1
    thin = Side(style="thin", color="9E9E9E")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(bold=True, color="FFFFFF")

    for c in range(1, max_col + 1):
        cell = ws.cell(row=header_row, column=c)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.freeze_panes = "A2"
    last_col_letter = get_column_letter(max_col)
    ws.auto_filter.ref = f"A1:{last_col_letter}{max_row}"

    for r in range(1, max_row + 1):
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            if r != header_row:
                cell.alignment = Alignment(horizontal="left" if c == 1 else "right", vertical="center")

    if widths:
        headers = [ws.cell(row=1, column=c).value for c in range(1, max_col + 1)]
        for idx, h in enumerate(headers, start=1):
            if isinstance(h, str) and h in widths:
                ws.column_dimensions[get_column_letter(idx)].width = float(widths[h])


def _style_config_workbook(writer) -> None:
    widths_by_sheet: dict[str, dict[str, float]] = {
        "bonos": {
            "ticker": 10,
            "fecha_emision": 14,
            "cer_emision": 14,
            "dia_pago_programado": 18,
            "tasa_interes_anual": 16,
            "metodo_calculo_renta": 18,
        },
        "flujos": {"ticker": 10, "fecha": 14, "monto": 14},
        "amortizaciones": {"ticker": 12, "fecha": 14, "amortizacion": 16},
        "lotes": {"id": 18, "ticker": 10, "fecha_compra": 14, "precio_compra": 14, "tenencia": 12},
        "ventas": {"lote_id": 18, "fecha": 14, "vn": 10, "precio_venta": 14},
        "meta": {"key": 18, "value": 18},
        "feriados": {"fecha": 14},
    }

    for sheet_name, ws in writer.sheets.items():
        _style_ws_table(ws, widths=widths_by_sheet.get(sheet_name))


def _norm_ticker(x: Any) -> str:
    if x is None:
        return ""
    return str(x).strip().upper()


def _to_date(x: Any) -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return ""
    # Tolerancia a un error común de carga manual: YYYY-DD-MM
    if isinstance(x, str):
        s = x.strip()
        parts = s.split("-")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            y, a, b = parts
            # Si el "mes" es >12 y el "día" <=12, asumimos que están invertidos.
            try:
                aa = int(a)
                bb = int(b)
            except ValueError:
                aa = bb = 0
            if aa > 12 and 1 <= bb <= 12:
                x = f"{y}-{bb:02d}-{aa:02d}"
    dt = pd.to_datetime(x, errors="coerce")
    if pd.isna(dt):
        return ""
    return dt.date().isoformat()


def _read_sheet(path: Path, sheet_name: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(path, sheet_name=sheet_name)
    except ValueError:
        return pd.DataFrame()
    df.columns = [str(c).strip() for c in df.columns]
    return df


def load_config(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xlsm", ".xls"}:
        return load_config_excel(path)
    if suffix in {".json"}:
        return json.loads(path.read_text(encoding="utf-8"))
    raise ValueError(f"Formato de config no soportado: {path}. Usá .json o .xlsx")


def load_config_excel(path: Path) -> dict[str, Any]:
    bonos_df = _read_sheet(path, "bonos")
    flujos_df = _read_sheet(path, "flujos")
    amort_df = _read_sheet(path, "amortizaciones")
    lotes_df = _read_sheet(path, "lotes")
    ventas_df = _read_sheet(path, "ventas")
    meta_df = _read_sheet(path, "meta")
    feriados_df = _read_sheet(path, "feriados")

    bonos: dict[str, dict[str, Any]] = {}

    if not bonos_df.empty:
        for _, r in bonos_df.iterrows():
            t = _norm_ticker(r.get("ticker"))
            if not t:
                continue
            bonos[t] = {
                "fecha_emision": _to_date(r.get("fecha_emision")),
                "cer_emision": None if pd.isna(r.get("cer_emision")) else float(r.get("cer_emision")),
                "dia_pago_programado": None
                if pd.isna(r.get("dia_pago_programado"))
                else int(float(r.get("dia_pago_programado"))),
                "tasa_interes_anual": None if pd.isna(r.get("tasa_interes_anual")) else float(r.get("tasa_interes_anual")),
                "metodo_calculo_renta": None if pd.isna(r.get("metodo_calculo_renta")) else str(r.get("metodo_calculo_renta")),
                "flujos": [],
                "amortizaciones": [],
            }

    if not flujos_df.empty:
        for _, r in flujos_df.iterrows():
            t = _norm_ticker(r.get("ticker"))
            if not t:
                continue
            if t not in bonos:
                bonos[t] = {"fecha_emision": "", "cer_emision": None, "tasa_interes_anual": 0.0, "metodo_calculo_renta": None, "flujos": [], "amortizaciones": []}
            fecha = _to_date(r.get("fecha"))
            if not fecha:
                continue
            monto = r.get("monto")
            if monto is None or (isinstance(monto, float) and pd.isna(monto)):
                continue
            bonos[t]["flujos"].append({"fecha": fecha, "monto": float(monto)})

    if not amort_df.empty:
        for _, r in amort_df.iterrows():
            t = _norm_ticker(r.get("ticker"))
            if not t:
                continue
            if t not in bonos:
                bonos[t] = {"fecha_emision": "", "cer_emision": None, "tasa_interes_anual": 0.0, "metodo_calculo_renta": None, "flujos": [], "amortizaciones": []}
            fecha = _to_date(r.get("fecha"))
            if not fecha:
                continue
            a = r.get("amortizacion")
            if a is None or (isinstance(a, float) and pd.isna(a)):
                continue
            bonos[t]["amortizaciones"].append({"fecha": fecha, "amortizacion": float(a)})

    # Si la hoja 'bonos' fue armada a nivel lote (p.ej. TX26_20241101),
    # pero 'flujos/amortizaciones' usan el ticker base (TX26), completamos
    # los campos estáticos que quedaron vacíos en el ticker base.
    lot_key_re = re.compile(r"^(?P<base>[A-Z0-9]+)_\d{8}$")
    static_fields = (
        "fecha_emision",
        "cer_emision",
        "dia_pago_programado",
        "tasa_interes_anual",
        "metodo_calculo_renta",
    )
    for k, d in list(bonos.items()):
        m = lot_key_re.match(str(k))
        if not m:
            continue
        base = m.group("base")
        if base not in bonos:
            continue
        base_d = bonos[base]
        for f in static_fields:
            base_v = base_d.get(f)
            cand_v = d.get(f)
            if cand_v is None or cand_v == "":
                continue

            # Considerar "vacío" algunos defaults usados al crear el ticker base desde flujos.
            is_empty = base_v is None or base_v == ""
            if f == "tasa_interes_anual":
                try:
                    is_empty = is_empty or float(base_v) == 0.0
                except Exception:
                    is_empty = True

            if is_empty:
                base_d[f] = cand_v

    lotes: list[dict[str, Any]] = []
    ventas_by_lote: dict[str, list[dict[str, Any]]] = {}

    if not ventas_df.empty:
        for _, r in ventas_df.iterrows():
            lote_id = str(r.get("lote_id", "")).strip()
            if not lote_id:
                continue
            fecha = _to_date(r.get("fecha"))
            vn = r.get("vn")
            pv = r.get("precio_venta")
            if not fecha or vn is None or pv is None or (isinstance(vn, float) and pd.isna(vn)) or (isinstance(pv, float) and pd.isna(pv)):
                continue
            ventas_by_lote.setdefault(lote_id, []).append(
                {"fecha": fecha, "vn": float(vn), "precio_venta": float(pv)}
            )

    if not lotes_df.empty:
        for _, r in lotes_df.iterrows():
            lote_id = str(r.get("id", "")).strip()
            t = _norm_ticker(r.get("ticker"))
            if not lote_id or not t:
                continue
            lotes.append(
                {
                    "id": lote_id,
                    "ticker": t,
                    "fecha_compra": _to_date(r.get("fecha_compra")),
                    "precio_compra": float(r.get("precio_compra")) if not pd.isna(r.get("precio_compra")) else None,
                    "tenencia": float(r.get("tenencia")) if not pd.isna(r.get("tenencia")) else None,
                    "ventas": sorted(ventas_by_lote.get(lote_id, []), key=lambda x: x["fecha"]),
                }
            )

    cfg: dict[str, Any] = {"bonos": bonos, "lotes": lotes}

    if not meta_df.empty and {"key", "value"}.issubset(set(c.lower() for c in meta_df.columns)):
        cols = {c.lower(): c for c in meta_df.columns}
        for _, r in meta_df.iterrows():
            k = str(r.get(cols.get("key"), "")).strip()
            v = r.get(cols.get("value"))
            if not k:
                continue
            if isinstance(v, float) and pd.isna(v):
                continue
            cfg[k] = v

    if not feriados_df.empty:
        col = "fecha" if "fecha" in feriados_df.columns else feriados_df.columns[0]
        feriados = [_to_date(x) for x in feriados_df[col].tolist()]
        feriados = [f for f in feriados if f]
        if feriados:
            cfg["feriados"] = feriados

    return cfg


def export_config_excel(cfg: dict[str, Any], out_path: Path) -> None:
    bonos = cfg.get("bonos") or {}
    lotes = cfg.get("lotes") or []

    bonos_rows = []
    flujos_rows = []
    amort_rows = []

    for ticker, d in (bonos.items() if isinstance(bonos, dict) else []):
        t = _norm_ticker(ticker)
        if not t:
            continue
        bonos_rows.append(
            {
                "ticker": t,
                "fecha_emision": d.get("fecha_emision"),
                "cer_emision": d.get("cer_emision"),
                "dia_pago_programado": d.get("dia_pago_programado"),
                "tasa_interes_anual": d.get("tasa_interes_anual"),
                "metodo_calculo_renta": d.get("metodo_calculo_renta"),
            }
        )
        for f in d.get("flujos", []) or []:
            flujos_rows.append({"ticker": t, "fecha": f.get("fecha"), "monto": f.get("monto")})
        for a in d.get("amortizaciones", []) or []:
            amort_rows.append({"ticker": t, "fecha": a.get("fecha"), "amortizacion": a.get("amortizacion")})

    lotes_rows = []
    ventas_rows = []
    for l in (lotes if isinstance(lotes, list) else []):
        lote_id = str(l.get("id", "")).strip()
        t = _norm_ticker(l.get("ticker"))
        if not lote_id or not t:
            continue
        lotes_rows.append(
            {
                "id": lote_id,
                "ticker": t,
                "fecha_compra": l.get("fecha_compra"),
                "precio_compra": l.get("precio_compra"),
                "tenencia": l.get("tenencia"),
            }
        )
        for v in l.get("ventas", []) or []:
            ventas_rows.append(
                {
                    "lote_id": lote_id,
                    "fecha": v.get("fecha"),
                    "vn": v.get("vn"),
                    "precio_venta": v.get("precio_venta"),
                }
            )

    meta_rows = []
    if cfg.get("day_count_basis") is not None:
        meta_rows.append({"key": "day_count_basis", "value": cfg.get("day_count_basis")})

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        pd.DataFrame(bonos_rows).to_excel(writer, index=False, sheet_name="bonos")
        pd.DataFrame(flujos_rows).to_excel(writer, index=False, sheet_name="flujos")
        pd.DataFrame(amort_rows).to_excel(writer, index=False, sheet_name="amortizaciones")
        pd.DataFrame(lotes_rows).to_excel(writer, index=False, sheet_name="lotes")
        pd.DataFrame(ventas_rows).to_excel(writer, index=False, sheet_name="ventas")
        pd.DataFrame(meta_rows).to_excel(writer, index=False, sheet_name="meta")

        feriados = cfg.get("feriados")
        if isinstance(feriados, list) and feriados:
            pd.DataFrame({"fecha": feriados}).to_excel(writer, index=False, sheet_name="feriados")

        _style_config_workbook(writer)


def _backup_if_exists(path: Path) -> Path | None:
    if not path.exists():
        return None
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = path.with_name(f"{path.stem}.backup_{ts}{path.suffix}")
    shutil.copy2(path, backup_path)
    return backup_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Import/Export de portfolio config entre JSON y Excel.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ap_exp = sub.add_parser("export", help="Exporta JSON -> Excel")
    ap_exp.add_argument("--in", dest="in_path", required=True)
    ap_exp.add_argument("--out", dest="out_path", required=True)
    ap_exp.add_argument("--no-backup", action="store_true", help="No crear backup si el archivo de salida ya existe")

    ap_imp = sub.add_parser("import", help="Importa Excel -> JSON")
    ap_imp.add_argument("--in", dest="in_path", required=True)
    ap_imp.add_argument("--out", dest="out_path", required=True)
    ap_imp.add_argument("--no-backup", action="store_true", help="No crear backup si el archivo de salida ya existe")

    args = ap.parse_args()

    in_path = Path(args.in_path)
    out_path = Path(args.out_path)

    if args.cmd == "export":
        cfg = load_config(in_path)
        if not args.no_backup:
            _backup_if_exists(out_path)
        export_config_excel(cfg, out_path)
        print(f"OK: exportado a {out_path}")
        return

    if args.cmd == "import":
        cfg = load_config(in_path)
        if not args.no_backup:
            _backup_if_exists(out_path)
        out_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"OK: importado a {out_path}")
        return


if __name__ == "__main__":
    main()
