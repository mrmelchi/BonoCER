"""
Módulo de Gestión de Calendarios
Maneja días hábiles, feriados y operaciones de desplazamiento de fechas.
"""

from datetime import datetime, date, timedelta
from typing import List, Union, Optional
import numpy as np
import pandas as pd
from pathlib import Path


class CalendarManager:
    """
    Gestiona cálculos de días hábiles, feriados y convenciones de fechas.
    
    Esta clase proporciona funcionalidad para:
    - Cargar y gestionar calendarios de feriados
    - Desplazar fechas por días calendario o hábiles
    - Manejar ajustes de fechas según convenciones de días hábiles
    """
    
    def __init__(self, holidays: Optional[List[str]] = None):
        """
        Inicializa el CalendarManager.
        
        Args:
            holidays: Lista de fechas de feriados en formato 'YYYY-MM-DD'
        """
        self._holidays = []
        self._holidays_dt64 = np.array([], dtype='datetime64[D]')
        
        if holidays:
            self.load_holidays(holidays)
    
    def load_holidays(self, holidays: Union[List[str], str, Path]) -> None:
        """
        Carga feriados desde una lista o archivo.
        
        Args:
            holidays: Una lista de strings de fechas ('YYYY-MM-DD') o 
                     una ruta a un archivo conteniendo una fecha por línea
        
        Raises:
            ValueError: Si el formato de fecha es inválido
            FileNotFoundError: Si la ruta del archivo no existe
        """
        if isinstance(holidays, (str, Path)):
            # Cargar desde archivo
            file_path = Path(holidays)
            if not file_path.exists():
                raise FileNotFoundError(f"Holiday file not found: {file_path}")
            
            with open(file_path, 'r') as f:
                holiday_list = [line.strip() for line in f if line.strip()]
        else:
            holiday_list = holidays
        
        # Validar y convertir a objetos datetime
        validated_holidays = []
        for holiday_str in holiday_list:
            try:
                # Validar formato de fecha
                dt = datetime.strptime(holiday_str, '%Y-%m-%d').date()
                validated_holidays.append(dt)
            except ValueError as e:
                raise ValueError(f"Invalid date format '{holiday_str}'. Expected 'YYYY-MM-DD'") from e
        
        self._holidays = sorted(validated_holidays)
        # Convertir a numpy datetime64 para operaciones eficientes
        self._holidays_dt64 = np.array([np.datetime64(h) for h in self._holidays])
    
    def get_holidays(self) -> List[date]:
        """
        Obtiene la lista de feriados cargados.
        
        Returns:
            Lista de fechas de feriados
        """
        return self._holidays.copy()
    
    def is_holiday(self, check_date: Union[date, datetime, str]) -> bool:
        """
        Verifica si una fecha es feriado.
        
        Args:
            check_date: Fecha a verificar (objeto date, datetime, o string 'YYYY-MM-DD')
        
        Returns:
            True si la fecha es feriado, False en caso contrario
        """
        dt = self._normalize_date(check_date)
        return dt in self._holidays
    
    def is_business_day(self, check_date: Union[date, datetime, str]) -> bool:
        """
        Verifica si una fecha es día hábil (no fin de semana ni feriado).
        
        Args:
            check_date: Fecha a verificar
        
        Returns:
            True si la fecha es día hábil, False en caso contrario
        """
        dt = self._normalize_date(check_date)
        
        # Verificar si es fin de semana (Sábado=5, Domingo=6)
        if dt.weekday() >= 5:
            return False
        
        # Verificar si es feriado
        if dt in self._holidays:
            return False
        
        return True
    
    def shift_date(
        self, 
        start_date: Union[date, datetime, str], 
        days: int, 
        convention: str = 'calendar'
    ) -> date:
        """
        Desplaza una fecha por un número específico de días usando la convención dada.
        
        Args:
            start_date: Fecha inicial (objeto date, datetime, o string 'YYYY-MM-DD')
            days: Número de días a desplazar (positivo o negativo)
            convention: 'calendar' para días naturales, 'business' para días hábiles
        
        Returns:
            La fecha desplazada
        
        Raises:
            ValueError: Si la convención es inválida o el cálculo de fecha falla
        """
        dt = self._normalize_date(start_date)
        
        if convention == 'calendar':
            # Desplazamiento simple de días calendario
            result = dt + timedelta(days=days)
            return result
        
        elif convention == 'business':
            # Desplazamiento de días hábiles usando busday_offset de numpy
            try:
                dt64 = np.datetime64(dt)
                
                # Usar offset de días hábiles de numpy con feriados personalizados
                result_dt64 = np.busday_offset(
                    dt64, 
                    days, 
                    roll='preceding',  # Si inicia en día no hábil, retroceder
                    holidays=self._holidays_dt64
                )
                
                # Convertir de vuelta a date de Python
                result = pd.Timestamp(result_dt64).date()
                
                # Aplicar convención 'preceding': asegurar que el resultado es día hábil
                result = self._adjust_to_business_day(result, convention='preceding')
                
                return result
                
            except ValueError as e:
                raise ValueError(
                    f"Could not calculate business day offset. "
                    f"Start date: {dt}, Days: {days}, Error: {str(e)}"
                ) from e
        
        else:
            raise ValueError(
                f"Invalid convention '{convention}'. "
                f"Valid options are 'calendar' or 'business'"
            )
    
    def _adjust_to_business_day(
        self, 
        dt: date, 
        convention: str = 'preceding'
    ) -> date:
        """
        Ajusta una fecha al día hábil más cercano según la convención.
        
        Args:
            dt: Fecha a ajustar
            convention: Convención de ajuste ('preceding', 'following', 'modified_following')
        
        Returns:
            Día hábil ajustado
        """
        if self.is_business_day(dt):
            return dt
        
        if convention == 'preceding':
            # Retroceder al día hábil anterior
            current = dt
            while not self.is_business_day(current):
                current -= timedelta(days=1)
            return current
        
        elif convention == 'following':
            # Avanzar al siguiente día hábil
            current = dt
            while not self.is_business_day(current):
                current += timedelta(days=1)
            return current
        
        elif convention == 'modified_following':
            # Following, pero si cruza el límite del mes, usar preceding
            following_date = self._adjust_to_business_day(dt, 'following')
            if following_date.month != dt.month:
                return self._adjust_to_business_day(dt, 'preceding')
            return following_date
        
        else:
            raise ValueError(f"Invalid adjustment convention: {convention}")
    
    def _normalize_date(self, dt: Union[date, datetime, str]) -> date:
        """
        Convierte varios formatos de fecha a objeto date.
        
        Args:
            dt: Fecha en varios formatos
        
        Returns:
            Objeto date de Python
        
        Raises:
            ValueError: Si el formato de fecha es inválido
        """
        if isinstance(dt, date):
            return dt
        elif isinstance(dt, datetime):
            return dt.date()
        elif isinstance(dt, str):
            try:
                return datetime.strptime(dt, '%Y-%m-%d').date()
            except ValueError as e:
                raise ValueError(f"Invalid date string '{dt}'. Expected 'YYYY-MM-DD'") from e
        else:
            raise ValueError(f"Unsupported date type: {type(dt)}")
    
    def count_business_days(
        self, 
        start_date: Union[date, datetime, str],
        end_date: Union[date, datetime, str],
        include_end: bool = False
    ) -> int:
        """
        Cuenta los días hábiles entre dos fechas.
        
        Args:
            start_date: Fecha inicial
            end_date: Fecha final
            include_end: Si se debe incluir la fecha final en el conteo
        
        Returns:
            Número de días hábiles
        """
        dt_start = self._normalize_date(start_date)
        dt_end = self._normalize_date(end_date)
        
        dt64_start = np.datetime64(dt_start)
        dt64_end = np.datetime64(dt_end)
        
        # Usar busday_count de numpy
        count = np.busday_count(
            dt64_start,
            dt64_end,
            holidays=self._holidays_dt64
        )
        
        if include_end and self.is_business_day(dt_end):
            count += 1
        
        return int(count)
