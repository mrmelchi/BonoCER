"""
Paquete de Valuación NIIF
Valuación de instrumentos financieros y contabilidad según estándares NIIF 9.
"""

from .calendars import CalendarManager
from .market_data import MarketProvider
from . import math_engine
from .instruments import (
    Bond,
    FixedRateBond,
    InflationLinkedBond,
    DollarLinkedBond,
    DualBond
)
from .amortized_cost import AmortizationSchedule
from .amortizing_bonds import (
    AmortizingBond,
    InflationLinkedAmortizingBond
)
from .api_connectors import (
    BCRAConnector,
    YahooFinanceConnector,
    APIMarketProvider
)
from .reports import PortfolioReporter
from .config import Config, get_config, set_config
from .logger import get_logger, NIIFLogger
from . import exceptions

__version__ = "0.2.0"
__all__ = [
    "CalendarManager",
    "MarketProvider",
    "math_engine",
    "Bond",
    "FixedRateBond",
    "InflationLinkedBond",
    "DollarLinkedBond",
    "DualBond",
    "AmortizationSchedule",
    "AmortizingBond",
    "InflationLinkedAmortizingBond",
    "BCRAConnector",
    "YahooFinanceConnector",
    "APIMarketProvider",
    "PortfolioReporter",
    "Config",
    "get_config",
    "set_config",
    "get_logger",
    "NIIFLogger",
    "exceptions"
]
