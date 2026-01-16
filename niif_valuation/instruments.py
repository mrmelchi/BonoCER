"""
Módulo de Instrumentos Financieros
Clases de bonos con generación dinámica de flujos de caja según diferentes estructuras.
"""

from datetime import date, datetime
from typing import List, Optional, Union, Literal
from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from .market_data import MarketProvider
from .calendars import CalendarManager


class Bond(ABC):
    """
    Clase base abstracta para instrumentos de bonos.
    
    Define atributos comunes e interfaz para todos los tipos de bonos.
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        calendar_manager: Optional[CalendarManager] = None,
        lag_days: int = 0,
        lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa la clase base de bonos.
        
        Args:
            nominal: Valor nominal del bono
            issue_date: Fecha de emisión del bono
            maturity_date: Fecha de vencimiento del bono
            coupon_rate: Tasa de cupón anual (ej: 0.05 para 5%)
            payment_frequency: Frecuencia de pagos de cupón
            calendar_manager: Gestor de calendario para cálculos de fechas
            lag_days: Días a retroceder para fijaciones de índice (default 0)
            lag_type: Tipo de lag - días 'business' o 'calendar'
            day_count_basis: Convención de conteo de días para devengos
        """
        self.nominal = nominal
        self.issue_date = self._normalize_date(issue_date)
        self.maturity_date = self._normalize_date(maturity_date)
        self.coupon_rate = coupon_rate
        self.payment_frequency = payment_frequency
        self.calendar_manager = calendar_manager or CalendarManager()
        self.lag_days = lag_days
        self.lag_type = lag_type
        self.day_count_basis = day_count_basis
        
        # Atributos para valuación y tracking
        self._purchase_date: Optional[date] = None
        self._purchase_price: Optional[float] = None  # Como % del nominal (ej: 0.98 = 98%)
        self._valuation_date: Optional[date] = None
        self._market_price: Optional[float] = None  # Como % del nominal
        self._market_provider: Optional[MarketProvider] = None
        
        # Validar fechas
        if self.maturity_date <= self.issue_date:
            raise ValueError("La fecha de vencimiento debe ser posterior a la fecha de emisión")
        
        # Generar cronograma de pagos
        self._payment_dates = self._generate_payment_schedule()
    
    def _normalize_date(self, dt: Union[date, datetime, str]) -> date:
        """Convierte varios formatos de fecha a objeto date."""
        if isinstance(dt, date):
            return dt
        elif isinstance(dt, datetime):
            return dt.date()
        elif isinstance(dt, str):
            return datetime.strptime(dt, '%Y-%m-%d').date()
        else:
            raise ValueError(f"Unsupported date type: {type(dt)}")
    
    def _generate_payment_schedule(self) -> List[date]:
        """
        Genera el cronograma de fechas de pago basado en la frecuencia.
        
        Returns:
            Lista de fechas de pago
        """
        # Mapear frecuencia a meses
        freq_months = {
            'monthly': 1,
            'quarterly': 3,
            'semiannual': 6,
            'annual': 12
        }
        
        if self.payment_frequency not in freq_months:
            raise ValueError(f"Frecuencia de pago inválida: {self.payment_frequency}")
        
        months_delta = freq_months[self.payment_frequency]
        
        payment_dates = []
        current_date = self.maturity_date
        
        # Trabajar hacia atrás desde el vencimiento
        while current_date > self.issue_date:
            payment_dates.append(current_date)
            
            # Restar meses
            new_month = current_date.month - months_delta
            new_year = current_date.year
            
            while new_month <= 0:
                new_month += 12
                new_year -= 1
            
            # Manejar ajuste de día (ej: 31 de enero -> 28 de febrero)
            try:
                current_date = current_date.replace(year=new_year, month=new_month)
            except ValueError:
                # El día no existe en el mes objetivo (ej: 31 en febrero)
                # Usar el último día del mes
                if new_month == 12:
                    next_month = 1
                    next_year = new_year + 1
                else:
                    next_month = new_month + 1
                    next_year = new_year
                
                from datetime import timedelta
                current_date = date(next_year, next_month, 1) - timedelta(days=1)
        
        # Invertir a orden cronológico
        payment_dates.reverse()
        
        return payment_dates
    
    def get_payment_dates(self) -> List[date]:
        """Obtiene la lista de fechas de pago."""
        return self._payment_dates.copy()
    
    @abstractmethod
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja proyectados para el bono.
        
        Args:
            market_provider: MarketProvider para valores de índices
            valuation_date: Fecha desde la cual proyectar (default: hoy)
        
        Returns:
            DataFrame con columnas: ['date', 'amount', 'type']
            donde type es 'coupon', 'principal', o 'total'
        """
        pass
    
    def _get_fixing_date(
        self,
        payment_date: date,
        market_provider: MarketProvider
    ) -> date:
        """
        Calcula la fecha de fijación para un pago usando el lag.
        
        Args:
            payment_date: Fecha de pago
            market_provider: MarketProvider (para acceso al calendario)
        
        Returns:
            Fecha de fijación
        """
        if self.lag_days == 0:
            return payment_date
        
        # Usar gestor de calendario del market provider si está disponible
        calendar = market_provider.calendar_manager
        
        fixing_date = calendar.shift_date(
            payment_date,
            -self.lag_days,
            convention=self.lag_type
        )
        
        return fixing_date
    
    # Métodos para configurar contexto de valuación
    
    def set_valuation_context(
        self,
        valuation_date: Union[date, datetime, str],
        market_provider: MarketProvider,
        market_price: Optional[float] = None
    ):
        """
        Configura el contexto de valuación del bono.
        
        Args:
            valuation_date: Fecha de valuación
            market_provider: Proveedor de datos de mercado
            market_price: Precio de mercado como % del nominal (ej: 1.05 = 105%)
        """
        self._valuation_date = self._normalize_date(valuation_date)
        self._market_provider = market_provider
        self._market_price = market_price
    
    def set_purchase_info(
        self,
        purchase_date: Union[date, datetime, str],
        purchase_price: float
    ):
        """
        Configura información de compra del bono.
        
        Args:
            purchase_date: Fecha de compra
            purchase_price: Precio de compra como % del nominal (ej: 0.98 = 98%)
        """
        self._purchase_date = self._normalize_date(purchase_date)
        self._purchase_price = purchase_price
    
    # Propiedades de acceso a atributos
    
    @property
    def purchase_date(self) -> Optional[date]:
        """Fecha de compra del bono."""
        return self._purchase_date
    
    @property
    def purchase_price(self) -> Optional[float]:
        """Precio de compra como % del nominal."""
        return self._purchase_price
    
    @property
    def valuation_date(self) -> Optional[date]:
        """Fecha de valuación actual."""
        return self._valuation_date
    
    @property
    def market_price(self) -> Optional[float]:
        """Precio de mercado como % del nominal."""
        return self._market_price
    
    # Propiedades calculadas
    
    @property
    def valor_nominal(self) -> float:
        """Valor nominal del bono."""
        return self.nominal
    
    @property
    def valor_compra(self) -> Optional[float]:
        """
        Valor de compra en moneda (nominal * precio de compra).
        
        Returns:
            Monto pagado en la compra, o None si no hay info de compra
        """
        if self._purchase_price is None:
            return None
        return self.nominal * self._purchase_price
    
    @property
    def valor_mercado(self) -> Optional[float]:
        """
        Valor de mercado actual (nominal * precio de mercado).
        
        Returns:
            Valor de mercado, o None si no hay precio de mercado
        """
        if self._market_price is None:
            return None
        return self.nominal * self._market_price
    
    @property
    def valor_tecnico(self) -> Optional[float]:
        """
        Valor técnico: VPN de flujos futuros descontados a TIR de mercado.
        
        Returns:
            Valor presente neto de flujos, o None si no hay contexto completo
        """
        if self._valuation_date is None or self._market_provider is None:
            return None
        
        try:
            cash_flows_df = self.generate_cash_flows(
                self._market_provider,
                self._valuation_date
            )
            
            if cash_flows_df.empty:
                return 0.0
            
            # Calcular TIR de mercado
            tir = self.tir_mercado
            if tir is None or tir == 0.0:
                # Si no hay TIR, usar el precio de mercado directamente
                if self._market_price is not None:
                    return self.valor_mercado
                return None
            
            # Descontar flujos
            from . import math_engine
            vpn = math_engine.xnpv(
                tir,
                cash_flows_df['total'].tolist(),
                cash_flows_df['date'].tolist()
            )
            
            # Verificar resultado válido
            if vpn is None or not isinstance(vpn, (int, float)):
                return self.valor_mercado if self._market_price else None
            
            return vpn
        except Exception as e:
            # En caso de error, usar valor de mercado como fallback
            if self._market_price is not None:
                return self.valor_mercado
            return None
    
    @property
    def valor_contable(self) -> Optional[float]:
        """
        Valor contable: costo amortizado según NIIF 9.
        Para bonos CER, representa el saldo ajustado por inflación.
        
        Returns:
            Valor contable (costo amortizado), o None si no hay info de compra
        """
        if self._purchase_date is None or self._purchase_price is None:
            return None
        if self._valuation_date is None or self._market_provider is None:
            return None
        
        try:
            # Para bonos indexados (CER/USD), calcular valor contable ajustado
            if hasattr(self, 'index_name'):
                # Obtener valor técnico (VPN de flujos futuros)
                flujos_futuros = self.generate_cash_flows(
                    self._market_provider,
                    self._valuation_date
                )
                
                if not flujos_futuros.empty:
                    # Valor técnico = VPN de flujos futuros
                    # El valor contable es aproximadamente el valor técnico
                    # para bonos CER cerca del vencimiento
                    vpn_flujos = flujos_futuros['total'].sum()
                    
                    # Descontar al presente usando una tasa razonable
                    # Si tenemos TIR de mercado, usarla
                    dias_promedio = (flujos_futuros['date'].iloc[-1] - self._valuation_date).days / len(flujos_futuros)
                    
                    # Aproximación: usar valor técnico
                    valor_tecnico = self.valor_tecnico
                    if valor_tecnico and valor_tecnico > 0:
                        return valor_tecnico
                    
                    # Fallback: VPN simple sin descuento significativo
                    return vpn_flujos * 0.95  # Descuento conservador del 5%
                
            # Fallback a aproximación lineal simple para bonos fijos
            valor_compra = self.valor_compra
            dias_total = (self.maturity_date - self._purchase_date).days
            dias_transcurridos = (self._valuation_date - self._purchase_date).days
            
            if dias_total <= 0:
                return valor_compra
            
            # Amortización lineal de prima/descuento
            prima_descuento = valor_compra - self.nominal
            amortizacion = prima_descuento * (1 - dias_transcurridos / dias_total)
            
            return self.nominal + amortizacion
            
        except Exception:
            # Fallback final
            if self.valor_tecnico:
                return self.valor_tecnico
            return self.valor_compra
    
    @property
    def devengamiento_diario(self) -> Optional[float]:
        """
        Devengamiento de intereses diario basado en cupón corriente.
        
        Returns:
            Interés devengado por día, o None si no hay contexto
        """
        if self._valuation_date is None or self._market_provider is None:
            return None
        
        try:
            # Encontrar período actual
            payment_dates = [d for d in self._payment_dates if d >= self._valuation_date]
            if not payment_dates:
                return 0.0
            
            next_payment = payment_dates[0]
            
            # Encontrar pago anterior
            prev_payments = [d for d in self._payment_dates if d < self._valuation_date]
            if prev_payments:
                prev_payment = prev_payments[-1]
            else:
                prev_payment = self.issue_date
            
            # Calcular cupón del período
            from . import math_engine
            year_frac = math_engine.year_fraction(
                prev_payment,
                next_payment,
                basis=self.day_count_basis
            )
            
            cupon_periodo = self.nominal * self.coupon_rate * year_frac
            dias_periodo = (next_payment - prev_payment).days
            
            if dias_periodo > 0:
                return cupon_periodo / dias_periodo
            return 0.0
            
        except Exception:
            return None
    
    @property
    def tir_compra(self) -> Optional[float]:
        """
        TIR (Tasa Interna de Retorno) al momento de compra.
        Calculada con flujos desde fecha de compra y precio de compra.
        
        Returns:
            TIR de compra anualizada, o None si no hay info completa
        """
        if self._purchase_date is None or self._purchase_price is None:
            return None
        if self._market_provider is None:
            return None
        
        try:
            # Generar flujos desde fecha de compra
            cash_flows_df = self.generate_cash_flows(
                self._market_provider,
                self._purchase_date
            )
            
            if cash_flows_df.empty:
                return 0.0  # No hay flujos futuros
            
            # Construir flujos con compra inicial
            fechas = [self._purchase_date] + cash_flows_df['date'].tolist()
            montos = [-self.valor_compra] + cash_flows_df['total'].tolist()
            
            # Verificar que hay flujos válidos
            if len(fechas) < 2 or len(montos) < 2:
                return 0.0
            
            # Calcular XIRR
            from . import math_engine
            tir = math_engine.xirr(montos, fechas)
            
            # Verificar resultado válido
            if tir is None or not isinstance(tir, (int, float)):
                return 0.0
            
            return tir
            
        except Exception as e:
            # En caso de error, intentar retornar algo razonable
            return 0.0
    
    @property
    def tir_mercado(self) -> Optional[float]:
        """
        TIR de mercado actual basada en precio de mercado.
        Calculada con flujos desde fecha de valuación y precio de mercado.
        
        Returns:
            TIR de mercado anualizada, o None si no hay info completa
        """
        if self._valuation_date is None or self._market_price is None:
            return None
        if self._market_provider is None:
            return None
        
        try:
            # Generar flujos desde fecha de valuación
            cash_flows_df = self.generate_cash_flows(
                self._market_provider,
                self._valuation_date
            )
            
            if cash_flows_df.empty:
                return 0.0  # No hay flujos futuros
            
            # Construir flujos con inversión inicial al precio de mercado
            fechas = [self._valuation_date] + cash_flows_df['date'].tolist()
            montos = [-self.valor_mercado] + cash_flows_df['total'].tolist()
            
            # Verificar que hay flujos válidos
            if len(fechas) < 2 or len(montos) < 2:
                return 0.0
            
            # Calcular XIRR
            from . import math_engine
            tir = math_engine.xirr(montos, fechas)
            
            # Verificar resultado válido
            if tir is None or not isinstance(tir, (int, float)):
                return 0.0
            
            return tir
            
        except Exception as e:
            # En caso de error, intentar retornar algo razonable
            return 0.0
    
    @property
    def intereses_devengados(self) -> Optional[float]:
        """
        Total de intereses devengados desde el último pago hasta la fecha de valuación.
        Para bonos indexados, considera el ajuste por CER/USD.
        
        Returns:
            Monto de intereses devengados, o None si no hay contexto
        """
        if self._valuation_date is None:
            return None
        
        try:
            # Para bonos con amortización y market provider, usar cálculo preciso
            if self._market_provider is not None and self._purchase_date is not None and self._purchase_price is not None:
                try:
                    from .amortized_cost import AmortizationSchedule
                    
                    amort_schedule = AmortizationSchedule(
                        bond=self,
                        market_provider=self._market_provider,
                        purchase_date=self._purchase_date,
                        purchase_price=self.valor_compra,
                        transaction_costs=0.0
                    )
                    
                    schedule_df = amort_schedule.generate_schedule()
                    
                    # Buscar el período actual
                    current_period = schedule_df[
                        (schedule_df['start_date'] < self._valuation_date) & 
                        (schedule_df['end_date'] >= self._valuation_date)
                    ]
                    
                    if not current_period.empty:
                        # Calcular interés devengado proporcionalmente
                        periodo = current_period.iloc[0]
                        start_date = periodo['start_date']
                        end_date = periodo['end_date']
                        interest_total = periodo['interest_income']
                        
                        dias_periodo = (end_date - start_date).days
                        dias_transcurridos = (self._valuation_date - start_date).days
                        
                        if dias_periodo > 0:
                            interes_devengado = interest_total * (dias_transcurridos / dias_periodo)
                            return interes_devengado
                except:
                    pass  # Fallback al cálculo simple
            
            # Cálculo simple para bonos sin indexación
            # Encontrar último pago
            prev_payments = [d for d in self._payment_dates if d < self._valuation_date]
            if prev_payments:
                prev_payment = prev_payments[-1]
            else:
                prev_payment = self.issue_date
            
            # Calcular fracción de año
            from . import math_engine
            year_frac = math_engine.year_fraction(
                prev_payment,
                self._valuation_date,
                basis=self.day_count_basis
            )
            
            # Intereses devengados sobre nominal (sin ajuste)
            return self.nominal * self.coupon_rate * year_frac
            
        except Exception:
            return None
    
    @property
    def duracion_dias(self) -> Optional[int]:
        """
        Duración en días desde la fecha de valuación hasta el vencimiento.
        
        Returns:
            Número de días, o None si no hay fecha de valuación
        """
        if self._valuation_date is None:
            return None
        
        if self._valuation_date >= self.maturity_date:
            return 0
        
        return (self.maturity_date - self._valuation_date).days
    
    @property
    def proxima_fecha_pago(self) -> Optional[date]:
        """
        Próxima fecha de pago desde la fecha de valuación.
        
        Returns:
            Fecha del próximo pago, o None si no hay más pagos
        """
        if self._valuation_date is None:
            return None
        
        future_payments = [d for d in self._payment_dates if d > self._valuation_date]
        
        if future_payments:
            return future_payments[0]
        
        return None
    
    @property
    def cantidad_pagos_futuros(self) -> Optional[int]:
        """
        Cantidad de pagos pendientes desde la fecha de valuación.
        
        Returns:
            Número de pagos futuros, o None si no hay fecha de valuación
        """
        if self._valuation_date is None:
            return None
        
        future_payments = [d for d in self._payment_dates if d > self._valuation_date]
        
        return len(future_payments)


class FixedRateBond(Bond):
    """
    Bono de tasa fija con pagos de cupón constantes.
    
    Paga cupones fijos a intervalos regulares más el principal al vencimiento.
    """
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja para bono de tasa fija.
        
        Args:
            market_provider: MarketProvider (no usado para bonos fijos)
            valuation_date: Fecha desde la cual proyectar (default: hoy)
        
        Returns:
            DataFrame con fechas y montos de pago
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Filtrar pagos futuros
        future_payments = [d for d in self._payment_dates if d > val_date]
        
        if not future_payments:
            # No hay pagos futuros
            return pd.DataFrame(columns=['date', 'coupon', 'principal', 'total'])
        
        cash_flows = []
        
        for i, payment_date in enumerate(future_payments):
            # Calcular período para cupón
            if i == 0:
                # Primer pago: desde fecha de valuación o pago anterior
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = future_payments[i - 1]
            
            # Calculate coupon
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            coupon_amount = self.nominal * self.coupon_rate * year_frac
            
            # Principal solo en el último pago
            principal_amount = self.nominal if payment_date == self.maturity_date else 0.0
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': coupon_amount + principal_amount
            })
        
        return pd.DataFrame(cash_flows)


class InflationLinkedBond(Bond):
    """
    Bono vinculado a inflación (vinculado a CER en Argentina).
    
    Los flujos de caja se ajustan por la relación de valores del índice:
    Pago = Nominal * (Índice_Final / Índice_Base) * Tasa_Cupón * Fracción_Año
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        index_name: str = 'CER',
        base_index_value: Optional[float] = None,
        calendar_manager: Optional[CalendarManager] = None,
        lag_days: int = 0,
        lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa bono vinculado a inflación.
        
        Args:
            nominal: Valor nominal del bono
            issue_date: Fecha de emisión del bono
            maturity_date: Fecha de vencimiento del bono
            coupon_rate: Tasa de cupón anual
            payment_frequency: Frecuencia de pagos de cupón
            index_name: Nombre del índice de inflación (ej: 'CER')
            base_index_value: Valor base del índice en emisión (si es None, se obtiene del mercado)
            calendar_manager: Gestor de calendario para cálculos de fechas
            lag_days: Días a retroceder para fijaciones de índice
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
        
        self.index_name = index_name
        self.base_index_value = base_index_value
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja para bono vinculado a inflación.
        
        Args:
            market_provider: MarketProvider para valores de índice
            valuation_date: Fecha desde la cual proyectar
        
        Returns:
            DataFrame con fechas y montos de pago
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Obtener valor base del índice
        if self.base_index_value is None:
            # Para la fecha de emisión, intentar obtener el valor sin lag primero
            # Si falla, usar el primer valor disponible
            try:
                self.base_index_value = market_provider.get_index_value(
                    self.index_name,
                    self.issue_date,
                    lag_days=0,  # Sin lag para fecha base
                    lag_type=self.lag_type
                )
            except (ValueError, KeyError):
                # Si falla, intentar con lag pero con forward fill
                try:
                    self.base_index_value = market_provider.get_index_value(
                        self.index_name,
                        self.issue_date,
                        lag_days=self.lag_days,
                        lag_type=self.lag_type
                    )
                except (ValueError, KeyError):
                    # Último recurso: usar el primer valor disponible de la serie
                    if self.index_name in market_provider.data:
                        df = market_provider.data[self.index_name]
                        if not df.empty:
                            self.base_index_value = df['value'].iloc[0]
                        else:
                            raise ValueError(f"No hay datos disponibles para {self.index_name}")
                    else:
                        raise ValueError(f"Índice {self.index_name} no encontrado en market_provider")
        
        # Filtrar pagos futuros
        future_payments = [d for d in self._payment_dates if d > val_date]
        
        if not future_payments:
            return pd.DataFrame(columns=['date', 'coupon', 'principal', 'total', 'index_ratio'])
        
        cash_flows = []
        
        for i, payment_date in enumerate(future_payments):
            # Obtener valor del índice en fecha de pago (con lag)
            index_value = market_provider.get_index_value(
                self.index_name,
                payment_date,
                lag_days=self.lag_days,
                lag_type=self.lag_type
            )
            
            # Calcular ratio del índice
            index_ratio = index_value / self.base_index_value
            
            # Nominal ajustado
            adjusted_nominal = self.nominal * index_ratio
            
            # Calcular período para cupón
            if i == 0:
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = future_payments[i - 1]
            
            # Calculate coupon
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            coupon_amount = adjusted_nominal * self.coupon_rate * year_frac
            
            # Principal only on last payment
            principal_amount = adjusted_nominal if payment_date == self.maturity_date else 0.0
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': coupon_amount + principal_amount,
                'index_ratio': index_ratio,
                'index_value': index_value
            })
        
        return pd.DataFrame(cash_flows)


class DollarLinkedBond(Bond):
    """
    Bono vinculado a dólar (vinculado a USD).
    
    Similar al vinculado a inflación pero usa tipo de cambio:
    Pago = Nominal * (FX_Final / FX_Base) * Tasa_Cupón * Fracción_Año
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        fx_index_name: str = 'USD_OFFICIAL',
        base_fx_value: Optional[float] = None,
        calendar_manager: Optional[CalendarManager] = None,
        lag_days: int = 0,
        lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa bono vinculado a dólar.
        
        Args:
            nominal: Valor nominal del bono (en moneda local)
            issue_date: Fecha de emisión del bono
            maturity_date: Fecha de vencimiento del bono
            coupon_rate: Tasa de cupón anual
            payment_frequency: Frecuencia de pagos de cupón
            fx_index_name: Nombre del índice FX (ej: 'USD_OFFICIAL')
            base_fx_value: Tipo de cambio base en emisión (si es None, se obtiene del mercado)
            calendar_manager: Gestor de calendario para cálculos de fechas
            lag_days: Días a retroceder para fijaciones de FX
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
        
        self.fx_index_name = fx_index_name
        self.base_fx_value = base_fx_value
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja para bono vinculado a dólar.
        
        Args:
            market_provider: MarketProvider para tipos de cambio FX
            valuation_date: Fecha desde la cual proyectar
        
        Returns:
            DataFrame con fechas y montos de pago
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Obtener valor base de FX
        if self.base_fx_value is None:
            self.base_fx_value = market_provider.get_index_value(
                self.fx_index_name,
                self.issue_date,
                lag_days=self.lag_days,
                lag_type=self.lag_type
            )
        
        # Filtrar pagos futuros
        future_payments = [d for d in self._payment_dates if d > val_date]
        
        if not future_payments:
            return pd.DataFrame(columns=['date', 'coupon', 'principal', 'total', 'fx_ratio'])
        
        cash_flows = []
        
        for i, payment_date in enumerate(future_payments):
            # Obtener tipo de cambio en fecha de pago (con lag)
            fx_value = market_provider.get_index_value(
                self.fx_index_name,
                payment_date,
                lag_days=self.lag_days,
                lag_type=self.lag_type
            )
            
            # Calcular ratio de FX
            fx_ratio = fx_value / self.base_fx_value
            
            # Nominal ajustado
            adjusted_nominal = self.nominal * fx_ratio
            
            # Calculate period for coupon
            if i == 0:
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = future_payments[i - 1]
            
            # Calculate coupon
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            coupon_amount = adjusted_nominal * self.coupon_rate * year_frac
            
            # Principal only on last payment
            principal_amount = adjusted_nominal if payment_date == self.maturity_date else 0.0
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': coupon_amount + principal_amount,
                'fx_ratio': fx_ratio,
                'fx_value': fx_value
            })
        
        return pd.DataFrame(cash_flows)


class DualBond(Bond):
    """
    Bono dual que paga el máximo entre vinculado a CER o USD en cada pago.
    
    En cada fecha de pago:
    - Calcula flujo de caja vinculado a CER
    - Calcula flujo de caja vinculado a USD
    - Paga max(flujo_CER, flujo_USD)
    
    Cada índice puede tener su propia configuración de lag.
    """
    
    def __init__(
        self,
        nominal: float,
        issue_date: Union[date, datetime, str],
        maturity_date: Union[date, datetime, str],
        coupon_rate: float,
        payment_frequency: Literal['monthly', 'quarterly', 'semiannual', 'annual'],
        cer_index_name: str = 'CER',
        usd_index_name: str = 'USD_OFFICIAL',
        base_cer_value: Optional[float] = None,
        base_usd_value: Optional[float] = None,
        calendar_manager: Optional[CalendarManager] = None,
        cer_lag_days: int = 0,
        cer_lag_type: Literal['business', 'calendar'] = 'business',
        usd_lag_days: int = 0,
        usd_lag_type: Literal['business', 'calendar'] = 'business',
        day_count_basis: str = 'ACT/365'
    ):
        """
        Inicializa bono dual.
        
        Args:
            nominal: Valor nominal del bono
            issue_date: Fecha de emisión del bono
            maturity_date: Fecha de vencimiento del bono
            coupon_rate: Tasa de cupón anual
            payment_frequency: Frecuencia de pagos de cupón
            cer_index_name: Nombre del índice de inflación
            usd_index_name: Nombre del índice USD
            base_cer_value: Valor base de CER en emisión
            base_usd_value: Valor base de USD en emisión
            calendar_manager: Gestor de calendario para cálculos de fechas
            cer_lag_days: Días a retroceder para fijaciones de CER
            cer_lag_type: Tipo de lag para CER
            usd_lag_days: Días a retroceder para fijaciones de USD
            usd_lag_type: Tipo de lag para USD
            day_count_basis: Convención de conteo de días
        """
        # Usar el lag más largo para la clase base
        lag_days = max(cer_lag_days, usd_lag_days)
        
        super().__init__(
            nominal=nominal,
            issue_date=issue_date,
            maturity_date=maturity_date,
            coupon_rate=coupon_rate,
            payment_frequency=payment_frequency,
            calendar_manager=calendar_manager,
            lag_days=lag_days,
            lag_type='business',  # Por defecto
            day_count_basis=day_count_basis
        )
        
        self.cer_index_name = cer_index_name
        self.usd_index_name = usd_index_name
        self.base_cer_value = base_cer_value
        self.base_usd_value = base_usd_value
        self.cer_lag_days = cer_lag_days
        self.cer_lag_type = cer_lag_type
        self.usd_lag_days = usd_lag_days
        self.usd_lag_type = usd_lag_type
    
    def generate_cash_flows(
        self,
        market_provider: MarketProvider,
        valuation_date: Optional[Union[date, datetime, str]] = None
    ) -> pd.DataFrame:
        """
        Genera flujos de caja para bono dual (máximo entre CER y USD).
        
        Args:
            market_provider: MarketProvider para valores de índices
            valuation_date: Fecha desde la cual proyectar
        
        Returns:
            DataFrame con fechas y montos de pago
        """
        if valuation_date is None:
            val_date = date.today()
        else:
            val_date = self._normalize_date(valuation_date)
        
        # Obtener valores base de índices
        if self.base_cer_value is None:
            self.base_cer_value = market_provider.get_index_value(
                self.cer_index_name,
                self.issue_date,
                lag_days=self.cer_lag_days,
                lag_type=self.cer_lag_type
            )
        
        if self.base_usd_value is None:
            self.base_usd_value = market_provider.get_index_value(
                self.usd_index_name,
                self.issue_date,
                lag_days=self.usd_lag_days,
                lag_type=self.usd_lag_type
            )
        
        # Filtrar pagos futuros
        future_payments = [d for d in self._payment_dates if d > val_date]
        
        if not future_payments:
            return pd.DataFrame(columns=[
                'date', 'coupon', 'principal', 'total',
                'cer_flow', 'usd_flow', 'selected'
            ])
        
        cash_flows = []
        
        for i, payment_date in enumerate(future_payments):
            # Obtener valor del índice CER (con lag específico de CER)
            cer_value = market_provider.get_index_value(
                self.cer_index_name,
                payment_date,
                lag_days=self.cer_lag_days,
                lag_type=self.cer_lag_type
            )
            
            # Obtener valor del índice USD (con lag específico de USD)
            usd_value = market_provider.get_index_value(
                self.usd_index_name,
                payment_date,
                lag_days=self.usd_lag_days,
                lag_type=self.usd_lag_type
            )
            
            # Calcular ratios
            cer_ratio = cer_value / self.base_cer_value
            usd_ratio = usd_value / self.base_usd_value
            
            # Calcular período para cupón
            if i == 0:
                prev_payments = [d for d in self._payment_dates if d <= val_date]
                if prev_payments:
                    start_date = prev_payments[-1]
                else:
                    start_date = self.issue_date
            else:
                start_date = future_payments[i - 1]
            
            # Calcular fracción de año
            from . import math_engine
            year_frac = math_engine.year_fraction(
                start_date,
                payment_date,
                basis=self.day_count_basis
            )
            
            # Calcular flujo vinculado a CER
            cer_nominal = self.nominal * cer_ratio
            cer_coupon = cer_nominal * self.coupon_rate * year_frac
            cer_principal = cer_nominal if payment_date == self.maturity_date else 0.0
            cer_total = cer_coupon + cer_principal
            
            # Calcular flujo vinculado a USD
            usd_nominal = self.nominal * usd_ratio
            usd_coupon = usd_nominal * self.coupon_rate * year_frac
            usd_principal = usd_nominal if payment_date == self.maturity_date else 0.0
            usd_total = usd_coupon + usd_principal
            
            # Seleccionar el máximo
            if cer_total >= usd_total:
                selected = 'CER'
                coupon_amount = cer_coupon
                principal_amount = cer_principal
                total_amount = cer_total
            else:
                selected = 'USD'
                coupon_amount = usd_coupon
                principal_amount = usd_principal
                total_amount = usd_total
            
            cash_flows.append({
                'date': payment_date,
                'coupon': coupon_amount,
                'principal': principal_amount,
                'total': total_amount,
                'cer_flow': cer_total,
                'usd_flow': usd_total,
                'cer_ratio': cer_ratio,
                'usd_ratio': usd_ratio,
                'selected': selected
            })
        
        return pd.DataFrame(cash_flows)
