"""
Excepciones personalizadas para el paquete NIIF Valuation.
"""


class NIIFValuationError(Exception):
    """Excepción base para todos los errores del paquete."""
    pass


class DateValidationError(NIIFValuationError):
    """Error en validación de fechas."""
    pass


class CalendarError(NIIFValuationError):
    """Error en operaciones de calendario."""
    pass


class MarketDataError(NIIFValuationError):
    """Error al obtener o procesar datos de mercado."""
    pass


class BondConfigurationError(NIIFValuationError):
    """Error en la configuración de un bono."""
    pass


class CalculationError(NIIFValuationError):
    """Error en cálculos financieros (XIRR, XNPV, etc)."""
    pass


class AmortizationError(NIIFValuationError):
    """Error en cronogramas de amortización."""
    pass


class APIConnectionError(NIIFValuationError):
    """Error al conectar con APIs externas."""
    pass


class ReportGenerationError(NIIFValuationError):
    """Error al generar reportes."""
    pass


class InvalidParameterError(NIIFValuationError):
    """Parámetro inválido pasado a una función."""
    pass
