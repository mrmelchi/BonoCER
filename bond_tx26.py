"""Bonos CER (TX26/TZX28) y portafolio.

Este módulo provee:
- `BondCER`: clase base para bonos CER-linked (flujos por VN=100), con cálculo de:
  - flujos actualizados por CER (a fecha compra / a fecha reporte)
  - TIR de compra / mercado (XIRR)
  - valor contable (PV de flujos futuros descontados a TIR de compra)
  - valor técnico e intereses corridos (para reporte)
- `BondTX26`, `BondTXZ28`: clases built-in (compatibilidad)
- `BondPortfolio`: consolidación de flujos y TIR del portafolio

Nota
- Los precios (`precio_compra`, `precio_mercado`) se interpretan como ARS por VN=100.
- La tenencia (`tenencia`) se interpreta como VN.
- CER se toma con lag 10 días hábiles (calendario provisto).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pandas as pd

from niif_valuation import math_engine
from niif_valuation.calendars import CalendarManager


def _as_date(d: Any) -> date:
    if isinstance(d, date):
        return d
    return pd.to_datetime(d, errors="raise").date()


def _safe_float(x: Any) -> float:
    return float(x) if x is not None else 0.0


class BondCER:
    """Bono CER-linked con flujos por VN=100.

    Las subclases deben definir como atributos de clase:
    - FECHA_EMISION: date
    - CER_EMISION: float (CER a fecha de emisión / fijación de emisión)
    - FLUJOS_BASE: list[{'fecha': date, 'monto': float}] (monto por VN=100)
    - AMORTIZACIONES_BASE: list[{'fecha': date, 'amortizacion': float}] (VN=100)

    Opcionales (para intereses corridos / devengo):
    - TASA_INTERES_ANUAL: float
    - METODO_CALCULO_RENTA: str (ej: '30/360')
    - DIA_PAGO_PROGRAMADO: int (ej: 9)
    """

    FECHA_EMISION: date = date(1970, 1, 1)
    CER_EMISION: Optional[float] = None
    FLUJOS_BASE: List[Dict[str, Any]] = []
    AMORTIZACIONES_BASE: List[Dict[str, Any]] = []

    TASA_INTERES_ANUAL: float = 0.0
    METODO_CALCULO_RENTA: Optional[str] = None
    DIA_PAGO_PROGRAMADO: Optional[int] = None

    def __init__(
        self,
        *,
        tenencia: float,
        fecha_compra: date,
        fecha_reporte: date,
        precio_compra: float,
        precio_mercado: float,
        df_cer: pd.DataFrame,
        calendar_manager: CalendarManager,
        day_count_basis: str = "ACT/365",
    ):
        self.tenencia = float(tenencia)
        self.fecha_compra = _as_date(fecha_compra)
        self.fecha_reporte = _as_date(fecha_reporte)
        self.precio_compra = float(precio_compra)
        self.precio_mercado = float(precio_mercado)
        self.df_cer = df_cer.copy()
        self.calendar_manager = calendar_manager
        self.day_count_basis = str(day_count_basis)

        # cache simple
        self._cache: Dict[str, Any] = {}

        # Normalizar columnas CER
        if "date" not in self.df_cer.columns or "value" not in self.df_cer.columns:
            raise ValueError("df_cer debe tener columnas: date, value")
        if not pd.api.types.is_datetime64_any_dtype(self.df_cer["date"]):
            self.df_cer["date"] = pd.to_datetime(self.df_cer["date"], errors="coerce")
        self.df_cer = self.df_cer.dropna(subset=["date", "value"]).sort_values("date").reset_index(drop=True)

    # -----------------
    # Helpers de flujos
    # -----------------

    @property
    def flujos_base(self) -> List[Dict[str, Any]]:
        return list(self.__class__.FLUJOS_BASE)

    @property
    def amortizaciones_base(self) -> List[Dict[str, Any]]:
        return list(getattr(self.__class__, "AMORTIZACIONES_BASE", []) or [])

    @property
    def factor_tenencia(self) -> float:
        # VN=100 -> factor=1
        return self.tenencia / 100.0

    def _actualizar_flujo_por_cer(self, monto_vn100: float, cer_ref: float, cer_emision: float) -> float:
        if cer_emision == 0:
            return float(monto_vn100)
        return float(monto_vn100) * (float(cer_ref) / float(cer_emision))

    def _obtener_cer_con_lag(self, fecha: date) -> Tuple[date, float]:
        """Devuelve (fecha_serie, valor) del CER fijado con lag T-10 hábiles."""
        key = ("cer_lag", fecha)
        if key in self._cache:
            return self._cache[key]

        fijacion = self.calendar_manager.shift_date(fecha, -10, convention="business")
        df_hasta = self.df_cer[self.df_cer["date"].dt.date <= fijacion]
        if df_hasta.empty:
            raise ValueError(f"No hay CER hasta {fijacion}")
        fecha_serie = df_hasta["date"].iloc[-1].date()
        valor = float(df_hasta["value"].iloc[-1])
        self._cache[key] = (fecha_serie, valor)
        return fecha_serie, valor

    # -----------------
    # CER (emisión/compra/reporte)
    # -----------------

    @property
    def cer_emision(self) -> Tuple[date, float]:
        if "cer_emision" in self._cache:
            return self._cache["cer_emision"]

        cer_val = getattr(self.__class__, "CER_EMISION", None)
        if cer_val is None:
            # Fallback: usar CER con lag a fecha_emision
            fecha_serie, val = self._obtener_cer_con_lag(self.fecha_emision)
        else:
            # No siempre se conoce la fecha de serie exacta del CER_EMISION
            fecha_serie, _ = self._obtener_cer_con_lag(self.fecha_emision)
            val = float(cer_val)

        self._cache["cer_emision"] = (fecha_serie, float(val))
        return self._cache["cer_emision"]

    @property
    def cer_compra(self) -> Tuple[date, float]:
        if "cer_compra" not in self._cache:
            self._cache["cer_compra"] = self._obtener_cer_con_lag(self.fecha_compra)
        return self._cache["cer_compra"]

    @property
    def cer_reporte(self) -> Tuple[date, float]:
        if "cer_reporte" not in self._cache:
            self._cache["cer_reporte"] = self._obtener_cer_con_lag(self.fecha_reporte)
        return self._cache["cer_reporte"]

    @property
    def fecha_emision(self) -> date:
        return _as_date(getattr(self.__class__, "FECHA_EMISION"))

    # -----------------
    # Precios / valores
    # -----------------

    @property
    def inversion_real(self) -> float:
        return float(self.precio_compra) * self.factor_tenencia

    @property
    def valor_mercado_real(self) -> float:
        return float(self.precio_mercado) * self.factor_tenencia

    # -----------------
    # Flujos actualizados
    # -----------------

    @property
    def flujos_actualizados_compra(self) -> List[Dict[str, Any]]:
        if "flujos_compra" in self._cache:
            return self._cache["flujos_compra"]

        _, cer_compra = self.cer_compra
        _, cer_emision = self.cer_emision

        out: List[Dict[str, Any]] = []
        for f in self.flujos_base:
            fecha_f = _as_date(f["fecha"])
            if fecha_f > self.fecha_compra:
                monto_vn100 = float(f["monto"])
                monto_upd_vn100 = self._actualizar_flujo_por_cer(monto_vn100, cer_compra, cer_emision)
                out.append(
                    {
                        "fecha": fecha_f,
                        "monto_base": monto_vn100,
                        "monto_actualizado": monto_upd_vn100 * self.factor_tenencia,
                        "cer": float(cer_compra),
                    }
                )

        self._cache["flujos_compra"] = out
        return out

    @property
    def flujos_actualizados_reporte(self) -> List[Dict[str, Any]]:
        if "flujos_reporte" in self._cache:
            return self._cache["flujos_reporte"]

        _, cer_rep = self.cer_reporte
        _, cer_emision = self.cer_emision

        out: List[Dict[str, Any]] = []
        for f in self.flujos_base:
            fecha_f = _as_date(f["fecha"])
            if fecha_f > self.fecha_reporte:
                monto_vn100 = float(f["monto"])
                monto_upd_vn100 = self._actualizar_flujo_por_cer(monto_vn100, cer_rep, cer_emision)
                out.append(
                    {
                        "fecha": fecha_f,
                        "monto_base": monto_vn100,
                        "monto_actualizado": monto_upd_vn100 * self.factor_tenencia,
                        "cer": float(cer_rep),
                    }
                )

        self._cache["flujos_reporte"] = out
        return out

    @property
    def flujos_cobrados_reporte(self) -> List[Dict[str, Any]]:
        if "flujos_cobrados" in self._cache:
            return self._cache["flujos_cobrados"]

        _, cer_emision = self.cer_emision
        out: List[Dict[str, Any]] = []
        for f in self.flujos_base:
            fecha_f = _as_date(f["fecha"])
            if self.fecha_compra < fecha_f <= self.fecha_reporte:
                _, cer_flujo = self._obtener_cer_con_lag(fecha_f)
                monto_vn100 = float(f["monto"])
                monto_upd_vn100 = self._actualizar_flujo_por_cer(monto_vn100, cer_flujo, cer_emision)
                out.append(
                    {
                        "fecha": fecha_f,
                        "monto_base": monto_vn100,
                        "monto_actualizado": monto_upd_vn100 * self.factor_tenencia,
                        "cer": float(cer_flujo),
                    }
                )

        self._cache["flujos_cobrados"] = out
        return out

    # -----------------
    # TIR
    # -----------------

    @property
    def tir_compra(self) -> float:
        if "tir_compra" not in self._cache:
            fechas = [self.fecha_compra] + [f["fecha"] for f in self.flujos_actualizados_compra]
            montos = [-self.inversion_real] + [float(f["monto_actualizado"]) for f in self.flujos_actualizados_compra]
            self._cache["tir_compra"] = math_engine.xirr(montos, fechas, basis=self.day_count_basis)
        return float(self._cache["tir_compra"])

    @property
    def tir_mercado(self) -> float:
        if "tir_mercado" not in self._cache:
            fechas = [self.fecha_reporte] + [f["fecha"] for f in self.flujos_actualizados_reporte]
            montos = [-self.valor_mercado_real] + [float(f["monto_actualizado"]) for f in self.flujos_actualizados_reporte]
            self._cache["tir_mercado"] = math_engine.xirr(montos, fechas, basis=self.day_count_basis)
        return float(self._cache["tir_mercado"])

    @property
    def tir_rendimiento(self) -> float:
        if "tir_rendimiento" not in self._cache:
            fechas = [self.fecha_compra]
            montos = [-self.inversion_real]
            for f in self.flujos_cobrados_reporte:
                fechas.append(f["fecha"])
                montos.append(float(f["monto_actualizado"]))
            fechas.append(self.fecha_reporte)
            montos.append(self.valor_mercado_real)
            self._cache["tir_rendimiento"] = math_engine.xirr(montos, fechas, basis=self.day_count_basis)
        return float(self._cache["tir_rendimiento"])

    # -----------------
    # Valor contable (PV a TIR compra)
    # -----------------

    @property
    def valor_contable(self) -> float:
        return float(self.calcular_valor_contable(self.fecha_reporte))

    def calcular_valor_contable(self, fecha_referencia: date) -> float:
        return float(self.calcular_valor_presente_con_tasa(self.tir_compra, fecha_referencia))

    def calcular_valor_presente_con_tasa(self, tasa_descuento: float, fecha_referencia: date) -> float:
        _, cer_ref = self._obtener_cer_con_lag(fecha_referencia)
        _, cer_emision = self.cer_emision

        pv_total = 0.0
        for f in self.flujos_base:
            fecha_f = _as_date(f["fecha"])
            if fecha_f > fecha_referencia:
                monto_vn100 = float(f["monto"])
                monto_upd_vn100 = self._actualizar_flujo_por_cer(monto_vn100, cer_ref, cer_emision)
                monto_real = monto_upd_vn100 * self.factor_tenencia
                t = math_engine.year_fraction(fecha_referencia, fecha_f, basis=self.day_count_basis)
                pv_total += monto_real / ((1.0 + float(tasa_descuento)) ** t)

        return pv_total

    # -----------------
    # Valor técnico / interés corrido
    # -----------------

    def _fechas_pago(self) -> List[date]:
        # Para devengo, usamos las fechas de flujos como fechas efectivas de pago.
        fechas = sorted({_as_date(f["fecha"]) for f in self.flujos_base})
        return fechas

    def _fecha_pago_programada_desde_efectiva(self, fecha_pago_efectiva: date) -> date:
        dia = getattr(self.__class__, "DIA_PAGO_PROGRAMADO", None)
        if not dia:
            return fecha_pago_efectiva
        try:
            programada = date(fecha_pago_efectiva.year, fecha_pago_efectiva.month, int(dia))
        except Exception:
            return fecha_pago_efectiva
        return programada if programada <= fecha_pago_efectiva else fecha_pago_efectiva

    def _outstanding_nominal_vn100(self, fecha_ref: date) -> float:
        # 100 - amortizaciones efectivas hasta fecha_ref
        amort = 0.0
        for a in self.amortizaciones_base:
            f = _as_date(a["fecha"])
            if f <= fecha_ref:
                amort += float(a["amortizacion"])
        return max(0.0, 100.0 - amort)

    def _capital_ajustado_reporte(self) -> float:
        # capital ajustado en ARS (real) a fecha_reporte
        if "capital_ajustado_reporte" in self._cache:
            return float(self._cache["capital_ajustado_reporte"])

        _, cer_rep = self.cer_reporte
        _, cer_emision = self.cer_emision
        outstanding_vn100 = self._outstanding_nominal_vn100(self.fecha_reporte)

        capital_vn100 = self._actualizar_flujo_por_cer(outstanding_vn100, cer_rep, cer_emision)
        capital_real = capital_vn100 * self.factor_tenencia
        self._cache["capital_ajustado_reporte"] = float(capital_real)
        return float(capital_real)

    @property
    def tasa_interes_anual(self) -> float:
        return float(getattr(self.__class__, "TASA_INTERES_ANUAL", 0.0) or 0.0)

    @property
    def metodo_calculo_renta(self) -> Optional[str]:
        v = getattr(self.__class__, "METODO_CALCULO_RENTA", None)
        return str(v) if v is not None else None

    @property
    def intereses_corridos(self) -> float:
        if "intereses_corridos" in self._cache:
            return float(self._cache["intereses_corridos"])

        metodo = self.metodo_calculo_renta
        tasa = self.tasa_interes_anual
        if not metodo or tasa == 0.0:
            self._cache["intereses_corridos"] = 0.0
            return 0.0

        fechas_pago = self._fechas_pago()
        pagos_previos = [d for d in fechas_pago if d <= self.fecha_reporte]
        fecha_pago_efectiva = pagos_previos[-1] if pagos_previos else self.fecha_emision
        fecha_inicio = self._fecha_pago_programada_desde_efectiva(fecha_pago_efectiva)

        if self.fecha_reporte <= fecha_inicio:
            self._cache["intereses_corridos"] = 0.0
            return 0.0

        # Interés sobre capital ajustado (en pesos) a fecha_reporte
        cap = self._capital_ajustado_reporte()
        yf = math_engine.year_fraction(fecha_inicio, self.fecha_reporte, basis=str(metodo))
        ic = float(cap) * float(tasa) * float(yf)
        self._cache["intereses_corridos"] = float(ic)
        return float(ic)

    @property
    def valor_tecnico(self) -> float:
        if "valor_tecnico" not in self._cache:
            self._cache["valor_tecnico"] = float(self._capital_ajustado_reporte()) + float(self.intereses_corridos)
        return float(self._cache["valor_tecnico"])

    @property
    def paridad(self) -> Optional[float]:
        vt = self.valor_tecnico
        if vt == 0:
            return None
        # per VN=100
        return float(self.precio_mercado) / float(vt / self.factor_tenencia)

    # -----------------
    # Devengo contable
    # -----------------

    def calcular_devengo_contable(self, fecha_inicio: date, fecha_fin: date) -> Dict[str, Any]:
        vc_ini = float(self.calcular_valor_contable(fecha_inicio))
        vc_fin = float(self.calcular_valor_contable(fecha_fin))

        flujos: list[dict[str, Any]] = []
        total = 0.0
        for f in self.flujos_base:
            fecha_f = _as_date(f["fecha"])
            if fecha_inicio < fecha_f <= fecha_fin:
                _, cer_flujo = self._obtener_cer_con_lag(fecha_f)
                _, cer_emision = self.cer_emision
                monto_vn100 = float(f["monto"])
                monto_upd_vn100 = self._actualizar_flujo_por_cer(monto_vn100, cer_flujo, cer_emision)
                monto_real = monto_upd_vn100 * self.factor_tenencia
                flujos.append({"fecha": fecha_f, "monto": float(monto_real), "cer": float(cer_flujo)})
                total += float(monto_real)

        devengo = vc_fin + total - vc_ini
        return {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "valor_contable_inicio": vc_ini,
            "valor_contable_fin": vc_fin,
            "flujos_cobrados": flujos,
            "total_flujos_cobrados": total,
            "devengo_contable": devengo,
        }


class BondTX26(BondCER):
    FECHA_EMISION = date(2020, 9, 4)
    CER_EMISION = 22.5440

    FLUJOS_BASE = [
        {"fecha": date(2024, 11, 11), "monto": 21.01111111},
        {"fecha": date(2025, 5, 9), "monto": 20.79111111},
        {"fecha": date(2025, 11, 10), "monto": 20.60333333},
        {"fecha": date(2026, 5, 11), "monto": 20.40222222},
        {"fecha": date(2026, 11, 9), "monto": 20.19777778},
    ]

    AMORTIZACIONES_BASE = [
        {"fecha": date(2024, 11, 11), "amortizacion": 20.0},
        {"fecha": date(2025, 5, 9), "amortizacion": 20.0},
        {"fecha": date(2025, 11, 10), "amortizacion": 20.0},
        {"fecha": date(2026, 5, 11), "amortizacion": 20.0},
        {"fecha": date(2026, 11, 9), "amortizacion": 20.0},
    ]

    TASA_INTERES_ANUAL = 0.02
    METODO_CALCULO_RENTA = "30/360"
    DIA_PAGO_PROGRAMADO = 9


class BondTXZ28(BondCER):
    # Nota: ticker usual en mercado: TZX28
    FECHA_EMISION = date(2024, 2, 1)
    CER_EMISION = 200.38801458911763

    FLUJOS_BASE = [
        {"fecha": date(2028, 6, 30), "monto": 100.0},
    ]

    AMORTIZACIONES_BASE = [
        {"fecha": date(2028, 6, 30), "amortizacion": 100.0},
    ]

    TASA_INTERES_ANUAL = 0.0
    METODO_CALCULO_RENTA = None


class BondPortfolio:
    """Portafolio de bonos CER-linked con consolidación de flujos."""

    def __init__(self, bonos: List[BondCER]):
        if not bonos:
            raise ValueError("El portafolio debe contener al menos un bono")
        self.bonos = bonos

        fecha_reporte = bonos[0].fecha_reporte
        if not all(b.fecha_reporte == fecha_reporte for b in bonos):
            raise ValueError("Todos los bonos deben tener la misma fecha de reporte")
        self.fecha_reporte = fecha_reporte

        basis = getattr(bonos[0], "day_count_basis", "ACT/365")
        if not all(getattr(b, "day_count_basis", "ACT/365") == basis for b in bonos):
            raise ValueError("Todos los bonos deben tener la misma day_count_basis")
        self.day_count_basis = basis

    def _consolidar_flujos_futuros(self) -> Dict[date, float]:
        flujos: Dict[date, float] = {}
        for b in self.bonos:
            for f in b.flujos_actualizados_reporte:
                d = f["fecha"]
                flujos[d] = float(flujos.get(d, 0.0)) + float(f["monto_actualizado"])
        return flujos

    @property
    def valor_contable_total(self) -> float:
        return float(sum(float(b.valor_contable) for b in self.bonos))

    @property
    def precio_mercado_total(self) -> float:
        return float(sum(float(b.valor_mercado_real) for b in self.bonos))

    @property
    def valor_tecnico_total(self) -> float:
        return float(sum(float(b.valor_tecnico) for b in self.bonos))

    @property
    def tir_compra_portafolio(self) -> float:
        fechas = [self.fecha_reporte]
        montos = [-self.valor_contable_total]
        for d, m in sorted(self._consolidar_flujos_futuros().items()):
            fechas.append(d)
            montos.append(float(m))
        return float(math_engine.xirr(montos, fechas, basis=self.day_count_basis))

    @property
    def tir_mercado_portafolio(self) -> float:
        fechas = [self.fecha_reporte]
        montos = [-self.precio_mercado_total]
        for d, m in sorted(self._consolidar_flujos_futuros().items()):
            fechas.append(d)
            montos.append(float(m))
        return float(math_engine.xirr(montos, fechas, basis=self.day_count_basis))

    @property
    def tir_rendimiento_portafolio(self) -> float:
        flujos: Dict[date, float] = {}
        for b in self.bonos:
            flujos[b.fecha_compra] = float(flujos.get(b.fecha_compra, 0.0)) - float(b.inversion_real)
            for f in b.flujos_cobrados_reporte:
                d = f["fecha"]
                flujos[d] = float(flujos.get(d, 0.0)) + float(f["monto_actualizado"])
            flujos[b.fecha_reporte] = float(flujos.get(b.fecha_reporte, 0.0)) + float(b.valor_mercado_real)

        fechas = sorted(flujos)
        montos = [float(flujos[d]) for d in fechas]
        return float(math_engine.xirr(montos, fechas, basis=self.day_count_basis))

