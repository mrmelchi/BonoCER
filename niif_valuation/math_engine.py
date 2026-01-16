"""
Módulo de Motor Matemático
Cálculos financieros para TIR, VPN y convenciones de conteo de días.
"""

from datetime import datetime, date
from typing import List, Union, Tuple, Literal
import numpy as np
from scipy.optimize import newton, brentq
import warnings


def xnpv(
    rate: float,
    cash_flows: List[float],
    dates: List[Union[date, datetime, str]],
    basis: Literal['ACT/365', 'ACT/360', 'ACT/ACT', '30/360', '30E/360'] = 'ACT/365'
) -> float:
    """
    Calcula el Valor Presente Neto para flujos de caja irregulares.
    
    Fórmula: VPN = Σ(FC_i / (1 + tasa)^(fracción_año_i))
    donde fracción_año_i es la fracción de años desde la primera fecha hasta la fecha i
    
    Args:
        rate: Tasa de descuento (ej: 0.10 para tasa anual del 10%)
        cash_flows: Lista de montos de flujos de caja
        dates: Lista de fechas correspondientes a cada flujo de caja
    
    Returns:
        Valor Presente Neto
    
    Raises:
        ValueError: Si cash_flows y dates tienen diferentes longitudes o están vacíos
    
    Example:
        >>> dates = [date(2020, 1, 1), date(2020, 7, 1), date(2021, 1, 1)]
        >>> cash_flows = [-1000, 500, 600]
        >>> xnpv(0.10, cash_flows, dates)
        50.63
    """
    if len(cash_flows) != len(dates):
        raise ValueError(
            f"cash_flows and dates must have same length. "
            f"Got {len(cash_flows)} and {len(dates)}"
        )
    
    if len(cash_flows) == 0:
        raise ValueError("cash_flows and dates no pueden estar vacíos")
    
    # Normalizar fechas
    normalized_dates = [_normalize_date(d) for d in dates]
    
    # Usar primera fecha como referencia (t=0)
    base_date = normalized_dates[0]
    
    npv = 0.0
    for cf, dt in zip(cash_flows, normalized_dates):
        # Calcular fracción de año desde fecha base
        year_frac = year_fraction(base_date, dt, basis=basis)
        
        # Descontar el flujo de caja
        discount_factor = (1 + rate) ** year_frac
        npv += cf / discount_factor
    
    return npv


def xirr(
    cash_flows: List[float],
    dates: List[Union[date, datetime, str]],
    guess: float = 0.1,
    max_iterations: int = 100,
    tolerance: float = 1e-6,
    basis: Literal['ACT/365', 'ACT/360', 'ACT/ACT', '30/360', '30E/360'] = 'ACT/365'
) -> float:
    """
    Calcula la Tasa Interna de Retorno (TIR) para flujos de caja irregulares.
    
    Encuentra la tasa r donde: XNPV(r, cash_flows, dates) = 0
    
    Usa el método de Newton con respaldo al método de Brent para robustez.
    
    Args:
        cash_flows: Lista de montos de flujos de caja (el primero típicamente debería ser negativo)
        dates: Lista de fechas correspondientes a cada flujo de caja
        guess: Estimación inicial para la tasa (default 0.1 = 10%)
        max_iterations: Máximo de iteraciones para el método de Newton
        tolerance: Tolerancia de convergencia
    
    Returns:
        Tasa Interna de Retorno (ej: 0.15 para retorno anual del 15%)
    
    Raises:
        ValueError: Si cash_flows y dates tienen diferentes longitudes, están vacíos,
                   o si la TIR no puede ser calculada
    
    Example:
        >>> dates = [date(2020, 1, 1), date(2020, 7, 1), date(2021, 1, 1)]
        >>> cash_flows = [-1000, 500, 600]
        >>> xirr(cash_flows, dates)
        0.1563
    """
    if len(cash_flows) != len(dates):
        raise ValueError(
            f"cash_flows and dates must have same length. "
            f"Got {len(cash_flows)} and {len(dates)}"
        )
    
    if len(cash_flows) == 0:
        raise ValueError("cash_flows y dates no pueden estar vacíos")
    
    # Validar flujos de caja
    if all(cf >= 0 for cf in cash_flows) or all(cf <= 0 for cf in cash_flows):
        raise ValueError(
            "cash_flows debe contener valores tanto positivos como negativos "
            "para calcular TIR"
        )
    
    # Normalizar fechas
    normalized_dates = [_normalize_date(d) for d in dates]
    
    # Definir la función objetivo (XNPV que debe ser igual a cero)
    def objective(rate):
        return xnpv(rate, cash_flows, normalized_dates, basis=basis)
    
    # Definir la derivada para el método de Newton
    def derivative(rate):
        base_date = normalized_dates[0]
        deriv = 0.0
        
        for cf, dt in zip(cash_flows, normalized_dates):
            year_frac = year_fraction(base_date, dt, basis=basis)
            
            if year_frac != 0:
                discount_factor = (1 + rate) ** year_frac
                deriv -= cf * year_frac / (discount_factor * (1 + rate))
        
        return deriv
    
    # Intentar método de Newton primero (convergencia más rápida)
    try:
        result = newton(
            objective,
            x0=guess,
            fprime=derivative,
            maxiter=max_iterations,
            tol=tolerance
        )

        # Si Newton convergió a una raíz, aceptarla aunque sea "extrema".
        # Esto evita falsos negativos cuando la TIR real es muy alta por inputs.
        try:
            obj_at_result = objective(result)
        except Exception:
            obj_at_result = None
        if obj_at_result is not None and abs(obj_at_result) <= max(tolerance, 1e-8):
            if not (-0.99 <= result <= 100):
                warnings.warn(
                    f"Newton converged to an extreme rate that satisfies the objective: {result:.2%}. "
                    f"Check price scaling if unexpected."
                )
            return float(result)
        
        # Validar que el resultado es razonable (retorno de -99% a 10,000%)
        if -0.99 <= result <= 100:
            return result
        else:
            warnings.warn(
                f"Newton's method found extreme rate: {result:.2%}. "
                f"Trying Brent's method..."
            )
            raise RuntimeError("Tasa extrema encontrada")
    
    except (RuntimeError, OverflowError):
        # Método de Newton falló, intentar método de Brent (más robusto)
        try:
            # Intentar encontrar límites razonables
            # Nota: el rango se amplía para cubrir casos donde la TIR real es muy alta.
            test_rates = [
                -0.99,
                -0.9,
                -0.75,
                -0.5,
                -0.25,
                -0.1,
                0.0,
                0.1,
                0.25,
                0.5,
                1.0,
                2.0,
                5.0,
                10.0,
                20.0,
                50.0,
                100.0,
                200.0,
            ]
            npvs = [objective(r) for r in test_rates]
            
            # Buscar cambios de signo
            bounds_found = []
            for i in range(len(test_rates) - 1):
                if npvs[i] * npvs[i + 1] < 0:  # Cambio de signo
                    bounds_found.append((test_rates[i], test_rates[i + 1]))
            
            if not bounds_found:
                # Mensaje más accionable: mostrar rango probado.
                raise ValueError(
                    "No se pudo encontrar TIR. No se detectó cambio de signo en la función objetivo "
                    f"en el rango probado [{test_rates[0]}, {test_rates[-1]}]. "
                    "Revisar que los precios estén en la escala esperada (precio *dirty* por VN=100) y "
                    "que haya al menos un flujo negativo y uno positivo."
                )
            
            # Usar el primer rango válido
            lower, upper = bounds_found[0]
            
            result = brentq(
                objective,
                lower,
                upper,
                xtol=tolerance,
                maxiter=max_iterations
            )
            
            return result
        
        except (ValueError, RuntimeError) as e:
            raise ValueError(
                f"No se pudo calcular TIR. El patrón de flujos de caja puede no tener una "
                f"solución o pueden existir múltiples soluciones. Detalles: {str(e)}"
            ) from e


def year_fraction(
    start_date: Union[date, datetime, str],
    end_date: Union[date, datetime, str],
    basis: Literal['ACT/365', 'ACT/360', 'ACT/ACT', '30/360', '30E/360'] = 'ACT/365'
) -> float:
    """
    Calcula la fracción de un año entre dos fechas usando varias convenciones.
    
    Args:
        start_date: Fecha inicial
        end_date: Fecha final
        basis: Convención de conteo de días:
              'ACT/365' - Días reales / 365
              'ACT/360' - Días reales / 360 (mercado monetario)
              'ACT/ACT' - Días reales / Días reales en el año (ISDA)
              '30/360'  - 30 días por mes, 360 días por año (Base de bonos)
              '30E/360' - 30/360 Europeo
    
    Returns:
        Fracción de año como float
    
    Raises:
        ValueError: Si la base es inválida
    
    Example:
        >>> year_fraction(date(2020, 1, 1), date(2020, 7, 1), 'ACT/365')
        0.4959
    """
    dt_start = _normalize_date(start_date)
    dt_end = _normalize_date(end_date)
    
    if dt_end < dt_start:
        # Intercambiar fechas y retornar negativo
        return -year_fraction(dt_end, dt_start, basis)
    
    if basis == 'ACT/365':
        days = (dt_end - dt_start).days
        return days / 365.0
    
    elif basis == 'ACT/360':
        days = (dt_end - dt_start).days
        return days / 360.0
    
    elif basis == 'ACT/ACT':
        # Convención ISDA: días reales divididos por días reales en el año
        days = (dt_end - dt_start).days
        
        # Por simplicidad, usar el promedio de días en cada año
        # Una implementación más precisa dividiría períodos entre límites de años
        years_spanned = dt_end.year - dt_start.year + 1
        total_year_days = 0
        
        for year in range(dt_start.year, dt_end.year + 1):
            # Verificar si es año bisiesto
            if _is_leap_year(year):
                total_year_days += 366
            else:
                total_year_days += 365
        
        avg_year_days = total_year_days / years_spanned
        return days / avg_year_days
    
    elif basis == '30/360':
        # Base de bonos (US)
        y1, m1, d1 = dt_start.year, dt_start.month, dt_start.day
        y2, m2, d2 = dt_end.year, dt_end.month, dt_end.day
        
        # Ajustar días según reglas 30/360
        if d1 == 31:
            d1 = 30
        
        if d2 == 31 and d1 >= 30:
            d2 = 30
        
        days = (y2 - y1) * 360 + (m2 - m1) * 30 + (d2 - d1)
        return days / 360.0
    
    elif basis == '30E/360':
        # 30/360 Europeo
        y1, m1, d1 = dt_start.year, dt_start.month, dt_start.day
        y2, m2, d2 = dt_end.year, dt_end.month, dt_end.day
        
        # Ajustar días: cualquier día 31 se convierte en 30
        if d1 == 31:
            d1 = 30
        if d2 == 31:
            d2 = 30
        
        days = (y2 - y1) * 360 + (m2 - m1) * 30 + (d2 - d1)
        return days / 360.0
    
    else:
        raise ValueError(
            f"Invalid basis '{basis}'. Valid options: "
            f"'ACT/365', 'ACT/360', 'ACT/ACT', '30/360', '30E/360'"
        )


def compound_factor(
    rate: float,
    year_frac: float,
    compounding: Literal['simple', 'compound', 'continuous'] = 'compound'
) -> float:
    """
    Calcula el factor de capitalización para una tasa y período de tiempo dados.
    
    Args:
        rate: Tasa de interés (ej: 0.05 para 5%)
        year_frac: Fracción de año
        compounding: Método de capitalización:
                    'simple' - (1 + tasa * year_frac)
                    'compound' - (1 + tasa)^year_frac
                    'continuous' - e^(tasa * year_frac)
    
    Returns:
        Factor de capitalización
    
    Example:
        >>> compound_factor(0.05, 0.5, 'compound')
        1.0247
    """
    if compounding == 'simple':
        return 1 + rate * year_frac
    
    elif compounding == 'compound':
        return (1 + rate) ** year_frac
    
    elif compounding == 'continuous':
        return np.exp(rate * year_frac)
    
    else:
        raise ValueError(
            f"Invalid compounding '{compounding}'. "
            f"Valid options: 'simple', 'compound', 'continuous'"
        )


def discount_factor(
    rate: float,
    year_frac: float,
    compounding: Literal['simple', 'compound', 'continuous'] = 'compound'
) -> float:
    """
    Calcula el factor de descuento (valor presente de 1 unidad).
    
    Args:
        rate: Tasa de descuento (ej: 0.05 para 5%)
        year_frac: Fracción de año
        compounding: Método de capitalización (ver compound_factor)
    
    Returns:
        Factor de descuento (1 / compound_factor)
    
    Example:
        >>> discount_factor(0.05, 0.5, 'compound')
        0.9756
    """
    return 1.0 / compound_factor(rate, year_frac, compounding)


def _normalize_date(dt: Union[date, datetime, str]) -> date:
    """
    Convierte varios formatos de fecha a objeto date.
    
    Args:
        dt: Fecha en varios formatos
    
    Returns:
        Objeto date de Python
    """
    if isinstance(dt, date):
        return dt
    elif isinstance(dt, datetime):
        return dt.date()
    elif isinstance(dt, str):
        return datetime.strptime(dt, '%Y-%m-%d').date()
    else:
        raise ValueError(f"Unsupported date type: {type(dt)}")


def _is_leap_year(year: int) -> bool:
    """
    Verifica si un año es bisiesto.
    
    Args:
        year: Año a verificar
    
    Returns:
        True si es año bisiesto, False en caso contrario
    """
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def present_value(
    future_value: float,
    rate: float,
    periods: float,
    compounding: Literal['simple', 'compound', 'continuous'] = 'compound'
) -> float:
    """
    Calcula el valor presente de un monto futuro.
    
    Args:
        future_value: Monto futuro
        rate: Tasa de descuento por período
        periods: Número de períodos (o fracción de año)
        compounding: Método de capitalización
    
    Returns:
        Valor presente
    """
    return future_value * discount_factor(rate, periods, compounding)


def future_value(
    present_value: float,
    rate: float,
    periods: float,
    compounding: Literal['simple', 'compound', 'continuous'] = 'compound'
) -> float:
    """
    Calcula el valor futuro de un monto presente.
    
    Args:
        present_value: Monto presente
        rate: Tasa de interés por período
        periods: Número de períodos (o fracción de año)
        compounding: Método de capitalización
    
    Returns:
        Valor futuro
    """
    return present_value * compound_factor(rate, periods, compounding)


def effective_rate(
    nominal_rate: float,
    compounding_freq: int
) -> float:
    """
    Convierte tasa nominal a tasa efectiva anual.
    
    Args:
        nominal_rate: Tasa nominal anual (ej: 0.12 para 12%)
        compounding_freq: Número de períodos de capitalización por año
    
    Returns:
        Tasa efectiva anual
    
    Example:
        >>> effective_rate(0.12, 12)  # 12% capitalizado mensualmente
        0.1268  # 12.68% efectivo
    """
    return (1 + nominal_rate / compounding_freq) ** compounding_freq - 1


def nominal_rate(
    effective_rate: float,
    compounding_freq: int
) -> float:
    """
    Convierte tasa efectiva anual a tasa nominal.
    
    Args:
        effective_rate: Tasa efectiva anual
        compounding_freq: Número de períodos de capitalización por año
    
    Returns:
        Tasa nominal anual
    """
    return compounding_freq * ((1 + effective_rate) ** (1 / compounding_freq) - 1)
