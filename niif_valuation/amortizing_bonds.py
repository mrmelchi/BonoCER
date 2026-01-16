"""
Bonos con Amortización de Capital
Implementa bonos que devuelven capital en cuotas (amortización parcial).
"""

from datetime import date, datetime
from typing import Union, Optional, List, Literal
import pandas as pd
from .instruments import Bond
from .market_data import MarketProvider
from .calendars import CalendarManager


class AmortizingBond(Bond):
    """
    Bono con amortización de capital en cuotas.
    
    A diferencia de los bonos bullet (que pagan todo el capital al vencimiento),
    estos bonos devuelven el capital en cuotas según un cronograma definido.
    
    Métodos de amortización soportados:
    - 'constant': Amortización de capital constante (sistema alemán)
    - 'french': Cuota constante (sistema francés)
    - 'custom': Cronograma de amortización personalizado
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        amortization_method: Literal['constant', 'french', 'custom'] = 'constant',
        amortization_schedule: Optional[List[float]] = None,
        calendar_manager: Optional[CalendarManager] = None,
        lag_days: int = 0,
        lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa bono con amortización.
        
        Args:
            nominal: Valor nominal del bono
            issue_date: Fecha de emisión
            maturity_date: Fecha de vencimiento
            coupon_rate: Tasa de cupón anual
            payment_frequency: Frecuencia de pagos
            amortization_method: Método de amortización ('constant', 'french', 'custom')
            amortization_schedule: Para método 'custom', lista con % de amortización por período
            calendar_manager: Gestor de calendario
            lag_days: Días de lag para fijaciones
            lag_type: Tipo de lag
            day_count_basis: Convención de conteo de días
        """
        super().__init__(
            nominal=nominal,
            issue_date=issue_date,
            maturity_date=maturity_date,
            coupon_rate=coupon_rate,
            payment_frequency=payment_frequency,
            calendar_manager=calendar_manager,
            lag_days=lag_days,
            lag_type=lag_type,
            day_count_basis=day_count_basis
        )
        
        self.amortization_method = amortization_method
        self.amortization_schedule_custom = amortization_schedule
        
        # Validar cronograma personalizado
        if amortization_method == 'custom':
            if amortization_schedule is None:
                raise ValueError(
                    "Se requiere amortization_schedule para método 'custom'"
                )
            if len(amortization_schedule) != len(self._payment_dates):
                raise ValueError(
                    f"El cronograma de amortización debe tener {len(self._payment_dates)} valores"
                )
            if abs(sum(amortization_schedule) - 1.0) > 0.0001:
                raise ValueError(
                    f"El cronograma de amortización debe sumar 100% (suma actual: {sum(amortization_schedule):.2%})"
                )
        
        # Generar cronograma de amortización
        self._amortization_percentages = self._calculate_amortization_schedule()
    
    def _calculate_amortization_schedule(self) -> List[float]:
        """
        Calcula el cronograma de amortización según el método.
        
        Returns:
            Lista con el % del nominal a amortizar en cada pago
        """
        num_payments = len(self._payment_dates)
        
        if self.amortization_method == 'constant':
            # Amortización constante: mismo capital en cada cuota
            return [1.0 / num_payments] * num_payments
        
        elif self.amortization_method == 'french':
            # Sistema francés: cuota constante
            # Calcular cuota constante usando fórmula de anualidad
            from . import math_engine
            
            # Calcular tasa por período
            freq_map = {
                'monthly': 12,
                'quarterly': 4,
                'semiannual': 2,
                'annual': 1
            }
            periods_per_year = freq_map[self.payment_frequency]
            rate_per_period = self.coupon_rate / periods_per_year
            
            # Fórmula de cuota francesa
            if rate_per_period > 0:
                cuota_constante = rate_per_period / (1 - (1 + rate_per_period) ** -num_payments)
            else:
                cuota_constante = 1.0 / num_payments
            
            # Calcular amortización por período
            amortizations = []
            saldo = 1.0  # Trabajamos con % del nominal
            
            for i in range(num_payments):
                interes = saldo * rate_per_period
                amortizacion = cuota_constante - interes
                amortizations.append(amortizacion)
                saldo -= amortizacion
            
            # Ajustar último pago por redondeo
            amortizations[-1] += saldo
            
            return amortizations
        
        elif self.amortization_method == 'custom':
            # Usar cronograma personalizado
            return self.amortization_schedule_custom.copy()
        
        else:
            raise ValueError(f"Método de amortización no soportado: {self.amortization_method}")
    
    def get_amortization_schedule(self) -> pd.DataFrame:
        """
        Obtiene el cronograma de amortización.
        
        Returns:
            DataFrame con columnas: ['payment_number', 'date', 'amortization_pct', 'amortization_amount']
        """
        schedule = []
        for i, (pmt_date, amort_pct) in enumerate(zip(self._payment_dates, self._amortization_percentages)):
            schedule.append({
                'payment_number': i + 1,
                'date': pmt_date,
                'amortization_pct': amort_pct,
                'amortization_amount': self.nominal * amort_pct
            })
        
        return pd.DataFrame(schedule)
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja para bono amortizable.
        
        Los intereses se calculan sobre el saldo de capital pendiente.
        
        Args:
            market_provider: MarketProvider (no usado para bonos fijos amortizables)
            valuation_date: Fecha desde la cual proyectar
        
        Returns:
            DataFrame con fechas y montos de pago
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Filtrar pagos futuros
        future_payment_indices = [
            i for i, d in enumerate(self._payment_dates) if d > val_date
        ]
        
        if not future_payment_indices:
            return pd.DataFrame(columns=[
                'date', 'coupon', 'principal', 'total',
                'outstanding_balance_start', 'outstanding_balance_end',
                'amortization_pct'
            ])
        
        cash_flows = []
        
        # Calcular saldo pendiente al inicio
        amortized_before = sum(
            self._amortization_percentages[i]
            for i in range(len(self._payment_dates))
            if i not in future_payment_indices
        )
        outstanding_balance = self.nominal * (1.0 - amortized_before)
        
        for idx, payment_idx in enumerate(future_payment_indices):
            payment_date = self._payment_dates[payment_idx]
            amort_pct = self._amortization_percentages[payment_idx]
            
            # Calcular período para cupón
            if idx == 0:
                # Primer pago futuro
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = self._payment_dates[future_payment_indices[idx - 1]]
            
            # Calcular cupón sobre saldo pendiente
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            coupon_amount = outstanding_balance * self.coupon_rate * year_frac
            
            # Amortización de capital
            principal_amount = self.nominal * amort_pct
            
            # Actualizar saldo pendiente
            outstanding_balance_end = outstanding_balance - principal_amount
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': coupon_amount + principal_amount,
                'outstanding_balance_start': outstanding_balance,
                'outstanding_balance_end': outstanding_balance_end,
                'amortization_pct': amort_pct
            })
            
            outstanding_balance = outstanding_balance_end
        
        return pd.DataFrame(cash_flows)


class InflationLinkedAmortizingBond(AmortizingBond):
    """
    Bono amortizable vinculado a inflación (CER).
    
    Combina amortización de capital con ajuste por CER.
    El saldo de capital pendiente se ajusta por inflación.
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        amortization_method: Literal['constant', 'french', 'custom'] = 'constant',
        amortization_schedule: Optional[List[float]] = None,
        index_name: str = 'CER',
        calendar_manager: Optional[CalendarManager] = None,
        lag_days: int = 10,
        lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa bono amortizable vinculado a inflación.
        
        Args:
            nominal: Valor nominal del bono
            issue_date: Fecha de emisión
            maturity_date: Fecha de vencimiento
            coupon_rate: Tasa de cupón anual
            payment_frequency: Frecuencia de pagos
            amortization_method: Método de amortización
            amortization_schedule: Cronograma personalizado (si aplica)
            index_name: Nombre del índice de inflación
            calendar_manager: Gestor de calendario
            lag_days: Días de lag para fijaciones
            lag_type: Tipo de lag
            day_count_basis: Convención de conteo de días
        """
        super().__init__(
            nominal=nominal,
            issue_date=issue_date,
            maturity_date=maturity_date,
            coupon_rate=coupon_rate,
            payment_frequency=payment_frequency,
            amortization_method=amortization_method,
            amortization_schedule=amortization_schedule,
            calendar_manager=calendar_manager,
            lag_days=lag_days,
            lag_type=lag_type,
            day_count_basis=day_count_basis
        )
        
        self.index_name = index_name
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja ajustados por inflación.
        
        Args:
            market_provider: MarketProvider para valores de índice
            valuation_date: Fecha desde la cual proyectar
        
        Returns:
            DataFrame con fechas y montos ajustados
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Obtener índice base
        base_fixing_date = self._get_fixing_date(self.issue_date, market_provider)
        base_index = market_provider.get_index_value(
            self.index_name,
            base_fixing_date,
            lag_days=self.lag_days,
            lag_type=self.lag_type
        )
        
        # Filtrar pagos futuros
        future_payment_indices = [
            i for i, d in enumerate(self._payment_dates) if d > val_date
        ]
        
        if not future_payment_indices:
            return pd.DataFrame(columns=[
                'date', 'coupon', 'principal', 'total',
                'outstanding_balance_start', 'outstanding_balance_end',
                'index_ratio', 'index_value'
            ])
        
        cash_flows = []
        
        # Calcular saldo pendiente nominal (sin ajustar)
        amortized_before = sum(
            self._amortization_percentages[i]
            for i in range(len(self._payment_dates))
            if i not in future_payment_indices
        )
        outstanding_balance_nominal = self.nominal * (1.0 - amortized_before)
        
        for idx, payment_idx in enumerate(future_payment_indices):
            payment_date = self._payment_dates[payment_idx]
            amort_pct = self._amortization_percentages[payment_idx]
            
            # Obtener índice para esta fecha
            fixing_date = self._get_fixing_date(payment_date, market_provider)
            current_index = market_provider.get_index_value(
                self.index_name,
                fixing_date,
                lag_days=self.lag_days,
                lag_type=self.lag_type
            )
            
            index_ratio = current_index / base_index
            
            # Ajustar saldo por índice
            outstanding_balance_adjusted = outstanding_balance_nominal * index_ratio
            
            # Calcular período
            if idx == 0:
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = self._payment_dates[future_payment_indices[idx - 1]]
            
            # Cupón sobre saldo ajustado
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            coupon_amount = outstanding_balance_adjusted * self.coupon_rate * year_frac
            
            # Amortización ajustada
            principal_amount = self.nominal * amort_pct * index_ratio
            
            # Actualizar saldo nominal
            outstanding_balance_end_nominal = outstanding_balance_nominal - (self.nominal * amort_pct)
            outstanding_balance_end_adjusted = outstanding_balance_end_nominal * index_ratio
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': coupon_amount + principal_amount,
                'outstanding_balance_start': outstanding_balance_adjusted,
                'outstanding_balance_end': outstanding_balance_end_adjusted,
                'index_ratio': index_ratio,
                'index_value': current_index
            })
            
            outstanding_balance_nominal = outstanding_balance_end_nominal
        
        return pd.DataFrame(cash_flows)
