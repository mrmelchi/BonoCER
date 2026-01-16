"""Recalibra precios de compra por lote manteniendo constante el VC total del portafolio.

Objetivo
- Ajustar `precio_compra` (por ID/lote) para que las TIR de compra queden más alineadas con la curva
  de TIR de mercado a `fecha_reporte`.
- Mantener constante el valor contable total a `fecha_reporte` (equivalente a no cambiar la
  `TIR de compra` del portafolio, dado que los flujos futuros quedan fijos).

Método
- Para cada lote se calcula `tir_mercado` (curva) a la fecha de reporte.
- Se define la nueva TIR de compra como: `tir_compra_nueva = tir_mercado + spread`.
- Se resuelve un único `spread` tal que el VC total (sumatoria de PV de flujos futuros a fecha_reporte)
  sea igual al VC total original.
- Dado `tir_compra_nueva`, se obtiene el `precio_compra` implícito en la fecha de compra como el
  PV (a esa tasa) de los flujos del bono valorizados con CER a fecha de compra.

Salidas
- Un Excel de configuración recalibrada (mismo esquema que el config original).
- Un Excel de reporte con el detalle por lote.

Ejemplo
  python recalibrar_precios_compra.py --fecha-reporte 2026-01-01 \
    --config portfolio_config_example.xlsx --precios precios_mercado_example_010126.xlsx \
    --cer-xls diar_cer.xls
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Optional

import pandas as pd

from bond_tx26 import BondCER, BondTX26, BondTXZ28, BondPortfolio
from config_excel_io import load_config, export_config_excel
from feriados_argentina import FERIADOS_ARGENTINA, DAY_COUNT_BASIS_DEFAULT
from niif_valuation.calendars import CalendarManager
from niif_valuation import math_engine


def _parse_date(s: str) -> date:
    """Parsea una fecha en formato YYYY-MM-DD a `datetime.date`.

    Se usa para:
    - `--fecha-reporte`
    - fechas dentro del config Excel
    - fechas dentro de definiciones de bonos
    """
    y, m, d = (int(x) for x in str(s).split("-")[:3])
    return date(y, m, d)


def _read_cer_bcra_xls(path: Path) -> pd.DataFrame:
    """Lee el CER descargado del BCRA (archivo `diar_cer.xls`).

    Devuelve un DataFrame con columnas:
    - date: datetime64
    - value: float

    Nota: el archivo del BCRA trae un header con filas extra; por eso se usa `skiprows=3`.
    """
    df = pd.read_excel(path, skiprows=3)
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["date", "value"]).sort_values("date").reset_index(drop=True)
    return df


def _construir_calendario_argentina(feriados: Optional[list[str]] = None) -> CalendarManager:
    """Crea un calendario de Argentina y carga feriados (para lag T-10 hábiles del CER)."""
    cal = CalendarManager()
    cal.load_holidays(feriados or FERIADOS_ARGENTINA)
    return cal


def _load_precios(path: Path) -> pd.DataFrame:
    """Carga precios de mercado desde Excel o CSV.

    Normaliza a columnas:
    - fecha (date)
    - ticker (str, upper)
    - precio_mercado (float)

    Es tolerante a nombres de columna comunes:
    - fecha/date
    - precio_mercado/precio/precio_mercado_dirty
    """
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xlsm", ".xls"}:
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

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
    """Obtiene el precio de mercado para un ticker a una fecha.

    Regla:
    - Si existe exactamente en la fecha, usa ese.
    - Si no, hace fallback al último precio disponible <= fecha.
    """
    t = str(ticker).strip().upper()
    m = df[(df["fecha"] == fecha) & (df["ticker"] == t)]
    if not m.empty:
        return float(m.iloc[-1]["precio_mercado"])

    m2 = df[(df["fecha"] <= fecha) & (df["ticker"] == t)].sort_values("fecha")
    if not m2.empty:
        last_row = m2.iloc[-1]
        return float(last_row["precio_mercado"])

    raise ValueError(f"No hay precio_mercado para {t} en {fecha} (ni anteriores) en el archivo de precios")


def _make_dynamic_bond_class(ticker: str, defn: dict[str, Any]) -> type[BondCER]:
    """Construye dinámicamente una subclase de `BondCER` a partir de la definición del config.

    Esto permite agregar tickers sin tocar Python, siempre que el config provea:
    - fecha_emision
    - flujos
    - (opcional) amortizaciones, cer_emision, tasa/metodo, dia_pago_programado
    """
    t = str(ticker).strip().upper()
    fecha_emision = _parse_date(defn.get("fecha_emision")) if defn.get("fecha_emision") else None
    if not fecha_emision:
        raise ValueError(f"Definición de {t}: falta 'fecha_emision'")

    flujos = defn.get("flujos") or []
    if not isinstance(flujos, list) or not flujos:
        raise ValueError(f"Definición de {t}: falta 'flujos' (lista de {{fecha, monto}})")

    flujos_base = [{"fecha": _parse_date(x["fecha"]), "monto": float(x["monto"])} for x in flujos]

    amort = defn.get("amortizaciones") or defn.get("amortizacion") or []
    amort_base = [{"fecha": _parse_date(x["fecha"]), "amortizacion": float(x["amortizacion"])} for x in amort]

    tasa = float(defn.get("tasa_interes_anual", 0.0) or 0.0)
    metodo = defn.get("metodo_calculo_renta")
    cer_emision = defn.get("cer_emision")
    cer_emision_val = float(cer_emision) if cer_emision is not None else None

    dia_prog = defn.get("dia_pago_programado")
    dia_prog_val = int(dia_prog) if dia_prog is not None and str(dia_prog).strip() != "" else None

    attrs: dict[str, Any] = {
        "FECHA_EMISION": fecha_emision,
        "CER_EMISION": cer_emision_val,
        "FLUJOS_BASE": flujos_base,
        "AMORTIZACIONES_BASE": amort_base,
        "TASA_INTERES_ANUAL": tasa,
        "METODO_CALCULO_RENTA": metodo,
    }
    if dia_prog_val is not None:
        attrs["DIA_PAGO_PROGRAMADO"] = dia_prog_val

    return type(f"Bond{t}", (BondCER,), attrs)


def _crear_bono(
    ticker: str,
    bond_defs: dict[str, dict[str, Any]],
    bond_class_cache: dict[str, type[BondCER]],
    **kwargs,
) -> BondCER:
    """Factory de bonos.

    Prioriza definiciones del config (dinámicas). Si no existe, usa fallbacks built-in
    para compatibilidad.
    """
    t = str(ticker).strip().upper()
    if t == "TXZ28":
        t = "TZX28"

    if t in bond_defs:
        if t not in bond_class_cache:
            bond_class_cache[t] = _make_dynamic_bond_class(t, bond_defs[t])
        return bond_class_cache[t](**kwargs)

    if t == "TX26":
        return BondTX26(**kwargs)
    if t in {"TZX28", "TZXO6", "TZXD6", "TZXD7", "TZXD8"}:
        # En este repo hay varios TZX* definidos por config; si no están, se requiere config.
        return BondTXZ28(**kwargs)

    raise ValueError(f"Ticker no soportado: {ticker}. Definilo en 'bonos' del config.")


def _pv_per_100_at_purchase(bond: BondCER, tasa: float) -> float:
    """Calcula el precio de compra implícito (por VN=100) consistente con una tasa objetivo.

    Idea:
    - En la fecha de compra, los flujos futuros se ajustan con CER "a compra".
    - Para una tasa `tasa` (TIR compra objetivo), el precio es el PV de esos flujos.

    Implementación:
    - Reusa `bond.flujos_actualizados_compra` que ya devuelve montos *reales* escalados por tenencia.
    - Se divide por `factor_tenencia` para volver a "por VN=100".
    """
    factor = float(bond.factor_tenencia)
    if factor == 0:
        return 0.0

    pv_per100 = 0.0
    for f in bond.flujos_actualizados_compra:
        fecha_f = f["fecha"]
        cf_per100 = float(f["monto_actualizado"]) / factor
        t = math_engine.year_fraction(bond.fecha_compra, fecha_f, basis=bond.day_count_basis)
        pv_per100 += cf_per100 / ((1.0 + float(tasa)) ** float(t))

    return float(pv_per100)


@dataclass
class LoteRow:
    id: str
    ticker: str
    fecha_compra: date
    tenencia: float
    precio_compra_old: float
    precio_mercado: float
    tir_compra_old: float
    tir_mercado: float
    vc_old: float


def _solve_spread_constant_vc(
    *,
    lotes: list[LoteRow],
    bonos_for_pv: list[BondCER],
    fecha_reporte: date,
    baseline_vc_total: float,
    tol_vc: float = 1e-6,
) -> float:
    """Resuelve el spread único que mantiene constante el VC total del portafolio.

    Se busca `spread` tal que:

    $$\sum_i PV_i(y_i) = VC_{total\_baseline}$$

    donde $y_i = tir_mercado_i + spread$.

    Método numérico:
    - Bracketing (expansión) + bisección sobre f(spread).
    - f(spread) es monótona decreciente en condiciones normales (PV baja si sube tasa).
    """
    # f(spread) = VC_total(spread) - baseline
    def f(spread: float) -> float:
        total = 0.0
        for b, row in zip(bonos_for_pv, lotes, strict=True):
            y = float(row.tir_mercado) + float(spread)
            if y <= -0.95:
                y = -0.95
            total += float(b.calcular_valor_presente_con_tasa(y, fecha_reporte))
        return float(total - baseline_vc_total)

    # Buscar bracket
    a = -0.50
    b = 0.50
    fa = f(a)
    fb = f(b)

    # Expandir si no hay cambio de signo
    step = 0
    while fa * fb > 0 and step < 25:
        a *= 1.5
        b *= 1.5
        fa = f(a)
        fb = f(b)
        step += 1

    if fa * fb > 0:
        raise ValueError(
            "No pude encontrar un spread que mantenga VC constante (no hay bracket). "
            f"f({a})={fa}, f({b})={fb}."
        )

    # Bisección
    for _ in range(80):
        m = (a + b) / 2.0
        fm = f(m)
        if abs(fm) <= max(1.0, abs(baseline_vc_total)) * tol_vc:
            return float(m)
        if fa * fm <= 0:
            b = m
            fb = fm
        else:
            a = m
            fa = fm

    return float((a + b) / 2.0)


def main() -> None:
    """CLI principal.

    Genera:
    - un config recalibrado (Excel) con `precio_compra` por lote ajustado
    - un reporte de auditoría (Excel) con comparaciones old/new
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha-reporte", required=True, help="YYYY-MM-DD")
    ap.add_argument("--config", required=True, help="Config .xlsx")
    ap.add_argument("--precios", required=True, help="Precios .xlsx/.csv")
    ap.add_argument("--cer-xls", default="diar_cer.xls")
    ap.add_argument("--out-config", default=None, help="Salida config recalibrado (.xlsx)")
    ap.add_argument("--out", default=None, help="Salida reporte recalibración (.xlsx)")
    args = ap.parse_args()

    fecha_reporte = _parse_date(args.fecha_reporte)
    cfg_path = Path(args.config)
    precios_path = Path(args.precios)
    cer_path = Path(args.cer_xls)

    cfg = load_config(cfg_path)
    bond_defs = cfg.get("bonos") or {}
    if not isinstance(bond_defs, dict) or not bond_defs:
        raise ValueError("El config no tiene 'bonos' (dict ticker -> definición)")

    day_count_basis = str(cfg.get("day_count_basis") or DAY_COUNT_BASIS_DEFAULT)

    feriados_cfg = cfg.get("feriados")
    feriados = feriados_cfg if isinstance(feriados_cfg, list) and feriados_cfg else None
    calendar = _construir_calendario_argentina(feriados)

    precios = _load_precios(precios_path)
    df_cer = _read_cer_bcra_xls(cer_path)

    lotes_cfg = cfg.get("lotes") or []
    if not isinstance(lotes_cfg, list) or not lotes_cfg:
        raise ValueError("El config no tiene 'lotes' (lista)")

    bond_class_cache: dict[str, type[BondCER]] = {}
    lotes: list[LoteRow] = []
    bonos: list[BondCER] = []

    # 1) Construir bonos "old" (con precio_compra actual) para medir baseline.
    for l in lotes_cfg:
        lote_id = str(l.get("id", "")).strip()
        ticker = str(l.get("ticker", "")).strip().upper()
        if not lote_id or not ticker:
            continue

        fecha_compra = _parse_date(l.get("fecha_compra"))
        tenencia = float(l.get("tenencia"))
        precio_compra = float(l.get("precio_compra"))

        precio_mkt = _precio_mercado(precios, fecha_reporte, ticker)

        b = _crear_bono(
            ticker,
            bond_defs=bond_defs,
            bond_class_cache=bond_class_cache,
            tenencia=tenencia,
            fecha_compra=fecha_compra,
            fecha_reporte=fecha_reporte,
            precio_compra=precio_compra,
            precio_mercado=precio_mkt,
            df_cer=df_cer,
            calendar_manager=calendar,
            day_count_basis=day_count_basis,
        )

        row = LoteRow(
            id=lote_id,
            ticker=ticker,
            fecha_compra=fecha_compra,
            tenencia=tenencia,
            precio_compra_old=precio_compra,
            precio_mercado=precio_mkt,
            tir_compra_old=float(b.tir_compra),
            tir_mercado=float(b.tir_mercado),
            vc_old=float(b.valor_contable),
        )

        lotes.append(row)
        bonos.append(b)

    if not lotes:
        raise ValueError("No se encontraron lotes válidos en el config")

    baseline_vc_total = float(sum(r.vc_old for r in lotes))
    baseline_tir_compra_pf = float(BondPortfolio(bonos).tir_compra_portafolio)

    # 2) Resolver el spread único para alinear tasas a mercado, manteniendo VC total constante.
    spread = _solve_spread_constant_vc(
        lotes=lotes,
        bonos_for_pv=bonos,
        fecha_reporte=fecha_reporte,
        baseline_vc_total=baseline_vc_total,
    )

    # 3) Con spread resuelto, calcular por lote:
    # - tir_compra_new
    # - precio_compra_new implícito en fecha_compra
    # - VC nuevo por PV a tasa target
    out_rows: list[dict[str, Any]] = []
    new_prices_by_id: dict[str, float] = {}
    vc_new_total = 0.0

    for r, b in zip(lotes, bonos, strict=True):
        tir_new = float(r.tir_mercado) + float(spread)
        if tir_new <= -0.95:
            tir_new = -0.95

        precio_compra_new = _pv_per_100_at_purchase(b, tir_new)
        vc_new = float(b.calcular_valor_presente_con_tasa(tir_new, fecha_reporte))
        vc_new_total += vc_new

        new_prices_by_id[r.id] = float(precio_compra_new)

        out_rows.append(
            {
                "Lote": r.id,
                "Ticker": r.ticker,
                "Fecha Compra": r.fecha_compra,
                "VN": float(r.tenencia),
                "Precio Compra (old)": float(r.precio_compra_old),
                "Precio Compra (new)": float(precio_compra_new),
                "Δ Precio Compra": float(precio_compra_new) - float(r.precio_compra_old),
                "TIR Compra (old)": float(r.tir_compra_old),
                "TIR Mercado": float(r.tir_mercado),
                "TIR Compra (new)": float(tir_new),
                "Δ (Compra-Mercado) old": float(r.tir_compra_old) - float(r.tir_mercado),
                "Δ (Compra-Mercado) new": float(tir_new) - float(r.tir_mercado),
                "VC (old)": float(r.vc_old),
                "VC (new)": float(vc_new),
            }
        )

    # 4) Armar un config recalibrado (sin tocar el original).
    new_cfg = dict(cfg)
    new_lotes: list[dict[str, Any]] = []
    for l in lotes_cfg:
        lote_id = str(l.get("id", "")).strip()
        if lote_id and lote_id in new_prices_by_id:
            l2 = dict(l)
            l2["precio_compra"] = float(new_prices_by_id[lote_id])
            new_lotes.append(l2)
        else:
            new_lotes.append(l)
    new_cfg["lotes"] = new_lotes

    out_config_path = Path(args.out_config) if args.out_config else cfg_path.with_name(f"{cfg_path.stem}_recalibrado.xlsx")
    export_config_excel(new_cfg, out_config_path)

    # 5) Reporte de auditoría.
    out_report_path = Path(args.out) if args.out else cfg_path.with_name(f"recalibracion_precios_compra_{fecha_reporte.strftime('%Y%m%d')}.xlsx")

    df_det = pd.DataFrame(out_rows)

    # 6) Chequeo: recalcular portafolio con los precios nuevos (debería conservar TIR compra total).
    bonos_new: list[BondCER] = []
    for r in lotes:
        precio_mkt = _precio_mercado(precios, fecha_reporte, r.ticker)
        precio_new = float(new_prices_by_id[r.id])
        bonos_new.append(
            _crear_bono(
                r.ticker,
                bond_defs=bond_defs,
                bond_class_cache=bond_class_cache,
                tenencia=r.tenencia,
                fecha_compra=r.fecha_compra,
                fecha_reporte=fecha_reporte,
                precio_compra=precio_new,
                precio_mercado=precio_mkt,
                df_cer=df_cer,
                calendar_manager=calendar,
                day_count_basis=day_count_basis,
            )
        )

    new_vc_total_check = float(sum(float(b.valor_contable) for b in bonos_new))
    new_tir_compra_pf = float(BondPortfolio(bonos_new).tir_compra_portafolio)

    df_summary = pd.DataFrame(
        [
            {"Métrica": "Fecha Reporte", "Valor": fecha_reporte.isoformat()},
            {"Métrica": "Day Count Basis", "Valor": day_count_basis},
            {"Métrica": "Spread aplicado (tir_compra_new = tir_mercado + spread)", "Valor": float(spread)},
            {"Métrica": "VC total (old)", "Valor": float(baseline_vc_total)},
            {"Métrica": "VC total (new por PV a tasa target)", "Valor": float(vc_new_total)},
            {"Métrica": "VC total (new recalculado desde precios compra nuevos)", "Valor": float(new_vc_total_check)},
            {"Métrica": "TIR compra portafolio (old)", "Valor": float(baseline_tir_compra_pf)},
            {"Métrica": "TIR compra portafolio (new)", "Valor": float(new_tir_compra_pf)},
            {"Métrica": "Config salida", "Valor": str(out_config_path)},
        ]
    )

    with pd.ExcelWriter(out_report_path, engine="openpyxl") as writer:
        df_summary.to_excel(writer, index=False, sheet_name="Resumen")
        df_det.to_excel(writer, index=False, sheet_name="Por Lote")

    print(f"OK: config recalibrado: {out_config_path}")
    print(f"OK: reporte recalibración: {out_report_path}")


if __name__ == "__main__":
    main()
