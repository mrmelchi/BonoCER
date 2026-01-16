"""
Módulo de Datos de Mercado
Maneja datos históricos de mercado, valores de índices y lógica de lookback (T-n días).
"""

from datetime import datetime, date
from typing import Union, Optional, Dict, Literal
import pandas as pd
import numpy as np
from .calendars import CalendarManager


class MarketProvider:
    """
    Proporciona datos de mercado con lógica de lookback y manejo de datos faltantes.
    
    Esta clase gestiona datos de series de tiempo históricas para índices (CER, FX, etc.)
    e implementa lógica sofisticada de lookback requerida para instrumentos financieros
    que fijan sus valores T-n días hábiles antes.
    """
    
    def __init__(self, calendar_manager: Optional[CalendarManager] = None):
        """
        Inicializa el MarketProvider.
        
        Args:
            calendar_manager: Instancia de CalendarManager para cálculos de días hábiles.
                            Si es None, crea uno por defecto sin feriados.
        """
        self.calendar_manager = calendar_manager or CalendarManager()
        
        # Almacenar datos de mercado como diccionario de DataFrames
        # Key: index_name (ej: 'CER', 'USD_OFFICIAL')
        # Value: DataFrame con DatetimeIndex y columna 'value'
        self._data: Dict[str, pd.DataFrame] = {}
        
        # Parámetros de proyección para forward-filling de fechas futuras
        self._projection_params: Dict[str, Dict] = {}
    
    def load_index_data(
        self, 
        index_name: str, 
        data: Union[pd.DataFrame, Dict[str, float], pd.Series],
        date_column: Optional[str] = None,
        value_column: Optional[str] = 'value'
    ) -> None:
        """
        Carga datos históricos para un índice.
        
        Args:
            index_name: Nombre del índice (ej: 'CER', 'USD_OFFICIAL')
            data: Datos históricos como DataFrame, dict {date_str: value}, o Series
            date_column: Nombre de la columna de fecha si data es DataFrame (None si es índice)
            value_column: Nombre de la columna de valor si data es DataFrame
        
        Raises:
            ValueError: Si el formato de datos es inválido
        """
        if isinstance(data, pd.DataFrame):
            df = data.copy()
            
            # Establecer fecha como índice si es necesario
            if date_column and date_column in df.columns:
                df[date_column] = pd.to_datetime(df[date_column])
                df = df.set_index(date_column)
            
            # Asegurar que el índice es datetime
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index)
            
            # Extraer columna de valor
            if value_column not in df.columns:
                raise ValueError(f"Column '{value_column}' not found in DataFrame")
            
            df = df[[value_column]].copy()
            df.columns = ['value']
            
        elif isinstance(data, dict):
            # Convertir dict a DataFrame
            dates = [pd.to_datetime(d) for d in data.keys()]
            values = list(data.values())
            df = pd.DataFrame({'value': values}, index=pd.DatetimeIndex(dates))
            
        elif isinstance(data, pd.Series):
            df = pd.DataFrame({'value': data.values}, 
                            index=pd.to_datetime(data.index))
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
        
        # Ordenar por fecha y remover duplicados (mantener el último)
        df = df.sort_index()
        df = df[~df.index.duplicated(keep='last')]
        
        # Almacenar los datos
        self._data[index_name] = df
    
    def set_projection_params(
        self, 
        index_name: str,
        method: Literal['last_value', 'constant_growth'] = 'last_value',
        growth_rate: Optional[float] = None
    ) -> None:
        """
        Establece parámetros de proyección para fechas futuras.
        
        Args:
            index_name: Nombre del índice
            method: Método de proyección ('last_value' o 'constant_growth')
            growth_rate: Tasa de crecimiento anual para método 'constant_growth' (ej: 0.05 para 5%)
        """
        params = {'method': method}
        
        if method == 'constant_growth':
            if growth_rate is None:
                raise ValueError("growth_rate must be provided for 'constant_growth' method")
            params['growth_rate'] = growth_rate
        
        self._projection_params[index_name] = params
    
    def get_index_value(
        self,
        index_name: str,
        reference_date: Union[date, datetime, str],
        lag_days: int = 0,
        lag_type: Literal['calendar', 'business'] = 'business',
        fill_method: Literal['ffill', 'none', 'raise'] = 'ffill'
    ) -> float:
        """
        Obtiene el valor del índice con lógica de lookback.
        
        Lógica Crítica:
        1. Calcular fecha de fijación: reference_date - lag_days (usando lag_type)
        2. Buscar el valor en la fecha de fijación
        3. Si falta, aplicar estrategia fill_method
        4. Si es fecha futura, aplicar estrategia de proyección
        
        Args:
            index_name: Nombre del índice (ej: 'CER', 'USD_OFFICIAL')
            reference_date: Fecha de referencia (T)
            lag_days: Número de días a retroceder (default 0 = mismo día)
            lag_type: Tipo de lag - días 'business' o 'calendar'
            fill_method: Cómo manejar datos faltantes:
                        'ffill' - forward fill (usar último valor disponible)
                        'none' - retornar None si falta
                        'raise' - lanzar excepción si falta
        
        Returns:
            Valor del índice en la fecha de fijación
        
        Raises:
            KeyError: Si index_name no está cargado
            ValueError: Si los datos faltan y fill_method='raise'
        """
        if index_name not in self._data:
            raise KeyError(
                f"Index '{index_name}' not loaded. "
                f"Available indices: {list(self._data.keys())}"
            )
        
        # Paso 1: Calcular fecha de fijación usando CalendarManager
        ref_dt = self._normalize_date(reference_date)
        
        if lag_days > 0:
            # Desplazar hacia atrás (días negativos)
            fixing_date = self.calendar_manager.shift_date(
                ref_dt, 
                -lag_days, 
                convention=lag_type
            )
        else:
            fixing_date = ref_dt
        
        # Paso 2: Buscar valor en la fecha de fijación
        value = self._lookup_value(index_name, fixing_date, fill_method)
        
        return value
    
    def _lookup_value(
        self,
        index_name: str,
        fixing_date: date,
        fill_method: str = 'ffill'
    ) -> float:
        """
        Busca valor en datos históricos con manejo de datos faltantes.
        
        Args:
            index_name: Nombre del índice
            fixing_date: Fecha a buscar
            fill_method: Método para manejar datos faltantes
        
        Returns:
            Valor del índice
        
        Raises:
            ValueError: Si los datos faltan y fill_method='raise'
        """
        df = self._data[index_name]
        fixing_dt = pd.Timestamp(fixing_date)
        
        # Verificar si tenemos datos para esta fecha
        if fixing_dt in df.index:
            value = df.loc[fixing_dt, 'value']
            
            # Manejar valores NaN
            if pd.isna(value):
                return self._handle_missing_value(
                    index_name, fixing_dt, df, fill_method
                )
            
            return float(value)
        
        # Fecha no en el índice - verificar si es fecha futura o dato histórico faltante
        last_date = df.index.max()
        
        if fixing_dt > last_date:
            # Fecha futura - usar proyección
            return self._project_value(index_name, fixing_dt, df)
        else:
            # Dato histórico faltante - aplicar estrategia de llenado
            return self._handle_missing_value(
                index_name, fixing_dt, df, fill_method
            )
    
    def _handle_missing_value(
        self,
        index_name: str,
        fixing_dt: pd.Timestamp,
        df: pd.DataFrame,
        fill_method: str
    ) -> float:
        """
        Maneja punto de datos históricos faltante.
        
        Args:
            index_name: Nombre del índice
            fixing_dt: Fecha con datos faltantes
            df: DataFrame conteniendo los datos
            fill_method: Estrategia de llenado
        
        Returns:
            Valor llenado
        
        Raises:
            ValueError: Si fill_method='raise'
        """
        if fill_method == 'raise':
            raise ValueError(
                f"No data available for index '{index_name}' on date {fixing_dt.date()}"
            )
        
        elif fill_method == 'none':
            return None
        
        elif fill_method == 'ffill':
            # Forward fill: usar último valor disponible antes de esta fecha
            prior_data = df[df.index < fixing_dt]
            
            if prior_data.empty:
                raise ValueError(
                    f"No historical data available before {fixing_dt.date()} "
                    f"for index '{index_name}'"
                )
            
            # Obtener último valor válido
            last_valid_idx = prior_data['value'].last_valid_index()
            if last_valid_idx is None:
                raise ValueError(
                    f"No valid data available before {fixing_dt.date()} "
                    f"for index '{index_name}'"
                )
            
            value = prior_data.loc[last_valid_idx, 'value']
            return float(value)
        
        else:
            raise ValueError(f"Invalid fill_method: {fill_method}")
    
    def _project_value(
        self,
        index_name: str,
        future_date: pd.Timestamp,
        df: pd.DataFrame
    ) -> float:
        """
        Proyecta valor para una fecha futura.
        
        Args:
            index_name: Nombre del índice
            future_date: Fecha futura a proyectar
            df: DataFrame con datos históricos
        
        Returns:
            Valor proyectado
        """
        # Obtener parámetros de proyección
        params = self._projection_params.get(
            index_name, 
            {'method': 'last_value'}
        )
        
        method = params['method']
        last_value = df['value'].iloc[-1]
        last_date = df.index[-1]
        
        if method == 'last_value':
            # Simplemente usar el último valor conocido
            return float(last_value)
        
        elif method == 'constant_growth':
            # Proyectar usando tasa de crecimiento constante
            growth_rate = params['growth_rate']
            
            # Calcular días entre última fecha y fecha futura
            days_diff = (future_date - last_date).days
            years_diff = days_diff / 365.0
            
            # Aplicar crecimiento compuesto
            projected_value = last_value * ((1 + growth_rate) ** years_diff)
            return float(projected_value)
        
        else:
            raise ValueError(f"Unknown projection method: {method}")
    
    def get_available_indices(self) -> list:
        """
        Obtiene lista de índices cargados.
        
        Returns:
            Lista de nombres de índices
        """
        return list(self._data.keys())
    
    def get_index_date_range(self, index_name: str) -> tuple:
        """
        Obtiene el rango de fechas de datos disponibles para un índice.
        
        Args:
            index_name: Nombre del índice
        
        Returns:
            Tupla de (primera_fecha, última_fecha)
        
        Raises:
            KeyError: Si el índice no está cargado
        """
        if index_name not in self._data:
            raise KeyError(f"Index '{index_name}' not loaded")
        
        df = self._data[index_name]
        return (df.index.min().date(), df.index.max().date())
    
    def get_index_dataframe(self, index_name: str) -> pd.DataFrame:
        """
        Obtiene el DataFrame completo para un índice.
        
        Args:
            index_name: Nombre del índice
        
        Returns:
            DataFrame con datos históricos
        
        Raises:
            KeyError: Si el índice no está cargado
        """
        if index_name not in self._data:
            raise KeyError(f"Index '{index_name}' not loaded")
        
        return self._data[index_name].copy()
    
    def _normalize_date(self, dt: Union[date, datetime, str]) -> date:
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
    
    def create_synthetic_series(
        self,
        index_name: str,
        start_date: Union[date, datetime, str],
        end_date: Union[date, datetime, str],
        initial_value: float,
        growth_rate: float = 0.0,
        frequency: str = 'D'
    ) -> None:
        """
        Crea una serie de tiempo sintética para pruebas o proyección.
        
        Args:
            index_name: Nombre para el nuevo índice
            start_date: Fecha inicial de la serie
            end_date: Fecha final de la serie
            initial_value: Valor inicial
            growth_rate: Tasa de crecimiento anual (ej: 0.05 para 5% por año)
            frequency: Frecuencia de puntos de datos ('D' para diario, 'B' para días hábiles)
        """
        start_dt = pd.Timestamp(self._normalize_date(start_date))
        end_dt = pd.Timestamp(self._normalize_date(end_date))
        
        # Crear rango de fechas
        date_range = pd.date_range(start=start_dt, end=end_dt, freq=frequency)
        
        # Calcular valores con crecimiento compuesto
        days_from_start = (date_range - start_dt).days
        years_from_start = days_from_start / 365.0
        values = initial_value * ((1 + growth_rate) ** years_from_start)
        
        # Crear DataFrame
        df = pd.DataFrame({'value': values}, index=date_range)
        
        self._data[index_name] = df
