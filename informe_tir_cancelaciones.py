"""Informe de TIR (a fecha de reporte) por escenarios de cancelación.

Objetivo
- Calcular la TIR del portafolio a una fecha de reporte usando VALORES CONTABLES
  (valor presente descontado a TIR de compra) y los FLUJOS futuros desde esa fecha.
- Repetir el cálculo por escenarios donde se asume que ciertas especies ya fueron
  canceladas (se excluyen del portafolio), de forma acumulativa:
  ejemplo: después de cancelar TZXO6, luego después de cancelar TX26, etc.

Qué TIR se calcula
- Se usa la misma definición implementada en `bond_tx26.BondPortfolio.tir_compra_portafolio`:
  fechas = [fecha_reporte] + fechas_flujos_futuros
  montos = [-valor_contable_total] + flujos_futuros_consolidados

Uso
  python informe_tir_cancelaciones.py \
    --fecha-reporte 2026-01-12 \
    --config portfolio_config_example.xlsx \
    --precios precios_mercado_example.xlsx \
    --cancelar TZXO6,TX26,TZX26

Salida
- Excel con una hoja `Escenarios` y otra `Flujos`.

Notas
- Normaliza algunos alias de compatibilidad (ej: `TXZ28` -> `TZX28`).
- Si falta `diar_cer.xls`, lo descarga desde BCRA (mismo mecanismo que `reporte_diario.py`).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

import reporte_diario as rd
from bond_tx26 import BondCER, BondPortfolio
from feriados_argentina import DAY_COUNT_BASIS_DEFAULT


_TICKER_ALIAS = {
    "TXZ28": "TZX28",  # compatibilidad
}


def _norm_ticker(t: str) -> str:
    t = str(t).strip().upper()
    return _TICKER_ALIAS.get(t, t)


def _split_cancel_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    parts = [p.strip() for p in str(raw).replace(";", ",").split(",")]
    return [_norm_ticker(p) for p in parts if p.strip()]


@dataclass(frozen=True)
class ScenarioResult:
    step: int
    excluded: list[str]
    n_positions: int
    valor_contable_total: float | None
    tir_contable_portafolio: float | None


def _load_cer_df(cer_xls: str) -> pd.DataFrame:
    try:
        return rd.leer_cer_bcra(cer_xls)
    except FileNotFoundError:
        rd.descargar_cer_bcra(cer_xls)
        return rd.leer_cer_bcra(cer_xls)


def _precio_mercado_safe(precios_df: pd.DataFrame, fecha: date, ticker: str, fallback: float) -> float:
    """Obtiene precio de mercado para instanciar el bono.

    Para este informe (TIR contable) el precio de mercado NO afecta el cálculo,
    pero `BondCER` lo requiere en el constructor.

    Estrategia:
    - Usar precio exacto en fecha si existe
    - Si no, usar el último precio disponible <= fecha
    - Si no hay ninguno, usar fallback (precio de compra)
    """
    t = _norm_ticker(ticker)
    df_t = precios_df[precios_df["ticker"] == t]
    if df_t.empty:
        return float(fallback)
    df_t = df_t[df_t["fecha"] <= fecha]
    if df_t.empty:
        return float(fallback)
    return float(df_t.sort_values("fecha").iloc[-1]["precio_mercado"])


def _build_portfolio(
    *,
    fecha_reporte: date,
    cfg: dict[str, Any],
    precios_df: pd.DataFrame,
    df_cer: pd.DataFrame,
    excluded_tickers: set[str],
    day_count_basis: str,
) -> list[BondCER]:
    bond_defs = rd._parse_bond_defs(cfg)
    lotes = rd._parse_lotes(cfg)

    feriados_cfg = cfg.get("feriados")
    feriados = feriados_cfg if isinstance(feriados_cfg, list) and feriados_cfg else None
    calendar = rd.construir_calendario_argentina(feriados)

    bond_class_cache: dict[str, type[BondCER]] = {}

    bonos: list[BondCER] = []
    for lote in lotes:
        lote_ticker = _norm_ticker(lote.ticker)
        if lote_ticker in excluded_tickers:
            continue

        tenencia_hoy = rd._tenencia_al_dia(lote, fecha_reporte)
        if tenencia_hoy <= 0:
            continue

        precio_mkt = _precio_mercado_safe(precios_df, fecha_reporte, lote_ticker, fallback=lote.precio_compra)

        bond = rd._crear_bono(
            lote_ticker,
            bond_defs=bond_defs,
            _cache=bond_class_cache,
            tenencia=tenencia_hoy,
            fecha_compra=lote.fecha_compra,
            fecha_reporte=fecha_reporte,
            precio_compra=lote.precio_compra,
            precio_mercado=precio_mkt,
            df_cer=df_cer,
            calendar_manager=calendar,
            day_count_basis=day_count_basis,
        )
        bonos.append(bond)

    return bonos


def _scenario_steps(cancel_order: list[str]) -> list[list[str]]:
    # step 0: sin cancelaciones
    steps: list[list[str]] = [[]]
    current: list[str] = []
    for t in cancel_order:
        current = current + [t]
        steps.append(current)
    return steps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fecha-reporte", required=True, help="YYYY-MM-DD")
    ap.add_argument("--config", default="portfolio_config_example.xlsx")
    ap.add_argument("--precios", default="precios_mercado_example.xlsx")
    ap.add_argument("--cer-xls", default="diar_cer.xls")
    ap.add_argument(
        "--day-count",
        default=None,
        help="Base day count para TIR (default: del config o ACT/365)",
    )
    ap.add_argument(
        "--cancelar",
        default="",
        help="Lista de tickers a cancelar en orden, separada por coma. Ej: TZXO6,TX26,TZX26",
    )
    ap.add_argument(
        "--out",
        default=None,
        help="Salida .xlsx (default: informe_tir_cancelaciones_DDMMYY.xlsx)",
    )
    args = ap.parse_args()

    fecha_reporte = rd._parse_date(args.fecha_reporte)

    cfg = rd._load_config(Path(args.config))

    # Para warnings y trazabilidad: tickers presentes (normalizados) en el config
    try:
        present = {_norm_ticker(l.ticker) for l in rd._parse_lotes(cfg)}
    except Exception:
        present = set()

    day_count_basis = str(args.day_count or cfg.get("day_count_basis") or DAY_COUNT_BASIS_DEFAULT)

    precios_df = rd._load_precios(Path(args.precios))
    df_cer = _load_cer_df(args.cer_xls)

    cancel_order = _split_cancel_list(args.cancelar)

    out_path = Path(args.out) if args.out else Path(f"informe_tir_cancelaciones_{rd._fmt_ddmmyy(fecha_reporte)}.xlsx")
    if out_path.suffix.lower() != ".xlsx":
        out_path = out_path.with_suffix(".xlsx")

    scenario_rows: list[dict[str, Any]] = []
    flow_rows: list[dict[str, Any]] = []

    for step_idx, excluded_list in enumerate(_scenario_steps(cancel_order)):
        excluded = set(excluded_list)
        missing_excluded = [t for t in excluded_list if present and t not in present]

        bonos = _build_portfolio(
            fecha_reporte=fecha_reporte,
            cfg=cfg,
            precios_df=precios_df,
            df_cer=df_cer,
            excluded_tickers=excluded,
            day_count_basis=day_count_basis,
        )

        if bonos:
            port = BondPortfolio(bonos)
            vc_total = float(port.valor_contable_total)
            try:
                tir = float(port.tir_compra_portafolio)
            except Exception:
                tir = None

            # Flujos futuros consolidados (para auditoría)
            flujos = port._consolidar_flujos_futuros()
            for f_date, amt in sorted(flujos.items()):
                flow_rows.append(
                    {
                        "Escenario": step_idx,
                        "Cancelados": ",".join(excluded_list) if excluded_list else "(ninguno)",
                        "Fecha": f_date,
                        "Monto": float(amt),
                    }
                )
        else:
            vc_total = None
            tir = None

        scenario_rows.append(
            {
                "Escenario": step_idx,
                "Cancelados (acumulado)": ",".join(excluded_list) if excluded_list else "(ninguno)",
                "Cancelados no encontrados": ",".join(missing_excluded) if missing_excluded else "",
                "Cantidad Posiciones": int(len(bonos)),
                "Fecha Reporte": fecha_reporte,
                "Day Count": day_count_basis,
                "Valor Contable Total": vc_total,
                "TIR Contable Portafolio": tir,
            }
        )

    df_scen = pd.DataFrame(scenario_rows)
    df_flow = pd.DataFrame(flow_rows)

    with pd.ExcelWriter(out_path, engine="openpyxl", datetime_format="yyyy-mm-dd") as writer:
        df_scen.to_excel(writer, sheet_name="Escenarios", index=False)
        df_flow.to_excel(writer, sheet_name="Flujos", index=False)

        # Formato profesional (mismo look&feel que reporte_diario)
        meta = (
            f"Config: {Path(args.config).name} | Precios: {Path(args.precios).name} | "
            f"Day count: {day_count_basis}"
        )

        ws_s = writer.sheets.get("Escenarios")
        if ws_s is not None:
            rd._estilizar_hoja(
                ws_s,
                fecha_reporte=fecha_reporte,
                title_prefix="Informe TIR contable - Escenarios de cancelación",
                meta_line=meta,
                currency_cols={"Valor Contable Total"},
                percent_cols={"TIR Contable Portafolio"},
                int_cols={"Escenario", "Cantidad Posiciones"},
                date_cols={"Fecha Reporte"},
                number_cols=set(),
                widths={
                    "Escenario": 10,
                    "Cancelados (acumulado)": 30,
                    "Cancelados no encontrados": 26,
                    "Cantidad Posiciones": 18,
                    "Fecha Reporte": 14,
                    "Day Count": 12,
                    "Valor Contable Total": 22,
                    "TIR Contable Portafolio": 20,
                },
                totals_label=None,
                key_col_name="Escenario",
                empty_message="(sin resultados)",
            )

        ws_f = writer.sheets.get("Flujos")
        if ws_f is not None:
            rd._estilizar_hoja(
                ws_f,
                fecha_reporte=fecha_reporte,
                title_prefix="Informe TIR contable - Flujos futuros",
                meta_line=meta,
                currency_cols={"Monto"},
                percent_cols=set(),
                int_cols={"Escenario"},
                date_cols={"Fecha"},
                number_cols=set(),
                widths={
                    "Escenario": 10,
                    "Cancelados": 35,
                    "Fecha": 14,
                    "Monto": 18,
                },
                totals_label=None,
                key_col_name="Escenario",
                empty_message="(sin flujos futuros)",
            )

    print(f"[OK] Informe generado: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
