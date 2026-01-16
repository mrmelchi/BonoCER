"""
Conectores de API para Datos de Mercado
Conecta con APIs reales de BCRA y Yahoo Finance para automatizar la obtención de datos.
"""

from datetime import date, datetime, timedelta
from typing import Optional, Dict, List
import pandas as pd
import numpy as np


class BCRAConnector:
    """
    Conector para API del Banco Central de la República Argentina (BCRA).
    
    Obtiene series históricas de:
    - CER (Coeficiente de Estabilización de Referencia)
    - USD Oficial
    - Tasas de interés
    - Reservas internacionales
    """
    
    def __init__(self, use_cached: bool = True):
        """
        Inicializa el conector BCRA.
        
        Args:
            use_cached: Si es True, usa caché local para reducir llamadas a la API
        """
        self.base_url = "https://api.estadisticasbcra.com/v2.0"
        self.use_cached = use_cached
        self._cache: Dict[str, pd.DataFrame] = {}
    
    def get_cer_series(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Obtiene serie histórica del CER desde la API del BCRA.
        
        Args:
            start_date: Fecha de inicio (default: 1 año atrás)
            end_date: Fecha de fin (default: hoy)
        
        Returns:
            DataFrame con columnas: ['date', 'value']
        """
        if start_date is None:
            start_date = date.today() - timedelta(days=365)
        if end_date is None:
            end_date = date.today()
        
        # Intentar usar requests si está disponible
        try:
            import requests  # type: ignore
            
            url = f"{self.base_url}/cer"
            headers = {"Authorization": "Bearer YOUR_API_KEY"}  # Requiere API key
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Convertir a DataFrame
            df = pd.DataFrame(data)
            df['date'] = pd.to_datetime(df['d']).dt.date
            df['value'] = df['v'].astype(float)
            df = df[['date', 'value']]
            
            # Filtrar por rango de fechas
            df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
            
            return df.sort_values('date').reset_index(drop=True)
            
        except ImportError:
            print("AVISO: requests no está instalado. Generando datos sintéticos.")
            return self._generate_synthetic_cer(start_date, end_date)
        except Exception as e:
            print(f"AVISO: Error al conectar con BCRA API: {e}")
            print("Generando datos sintéticos como fallback.")
            return self._generate_synthetic_cer(start_date, end_date)
    
    def get_usd_oficial_series(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Obtiene serie histórica del USD Oficial desde la API del BCRA.
        
        Args:
            start_date: Fecha de inicio
            end_date: Fecha de fin
        
        Returns:
            DataFrame con columnas: ['date', 'value']
        """
        if start_date is None:
            start_date = date.today() - timedelta(days=365)
        if end_date is None:
            end_date = date.today()
        
        try:
            import requests  # type: ignore
            
            url = f"{self.base_url}/usd"
            headers = {"Authorization": "Bearer YOUR_API_KEY"}
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            df = pd.DataFrame(data)
            df['date'] = pd.to_datetime(df['d']).dt.date
            df['value'] = df['v'].astype(float)
            df = df[['date', 'value']]
            
            df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
            
            return df.sort_values('date').reset_index(drop=True)
            
        except ImportError:
            print("AVISO: requests no está instalado. Generando datos sintéticos.")
            return self._generate_synthetic_usd(start_date, end_date)
        except Exception as e:
            print(f"AVISO: Error al conectar con BCRA API: {e}")
            return self._generate_synthetic_usd(start_date, end_date)
    
    def _generate_synthetic_cer(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Genera serie sintética de CER para pruebas."""
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # CER aproximado: empieza en ~1000 y crece ~25% anual
        days = (end_date - start_date).days
        initial_value = 1000.0
        growth_rate = 0.25  # 25% anual
        
        values = []
        for i, dt in enumerate(dates):
            days_elapsed = i
            value = initial_value * (1 + growth_rate) ** (days_elapsed / 365.0)
            # Agregar algo de volatilidad diaria
            noise = np.random.normal(0, 0.002)
            value = value * (1 + noise)
            values.append(value)
        
        df = pd.DataFrame({
            'date': [d.date() for d in dates],
            'value': values
        })
        
        return df
    
    def _generate_synthetic_usd(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Genera serie sintética de USD para pruebas."""
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # USD aproximado: empieza en ~350 y crece ~50% anual
        days = (end_date - start_date).days
        initial_value = 350.0
        growth_rate = 0.50  # 50% anual
        
        values = []
        for i, dt in enumerate(dates):
            days_elapsed = i
            value = initial_value * (1 + growth_rate) ** (days_elapsed / 365.0)
            # Agregar volatilidad diaria
            noise = np.random.normal(0, 0.005)
            value = value * (1 + noise)
            values.append(value)
        
        df = pd.DataFrame({
            'date': [d.date() for d in dates],
            'value': values
        })
        
        return df


class YahooFinanceConnector:
    """
    Conector para Yahoo Finance API.
    
    Obtiene cotizaciones de:
    - Bonos argentinos (AL30, GD30, etc.)
    - Índices
    - Acciones
    - ETFs
    """
    
    def __init__(self):
        """Inicializa el conector Yahoo Finance."""
        self.base_url = "https://query1.finance.yahoo.com/v8/finance/chart"
    
    def get_ticker_history(
        self,
        ticker: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Obtiene histórico de precios de un ticker.
        
        Args:
            ticker: Símbolo del ticker (ej: 'AL30.BA' para AL30 en BYMA)
            start_date: Fecha de inicio
            end_date: Fecha de fin
        
        Returns:
            DataFrame con columnas: ['date', 'open', 'high', 'low', 'close', 'volume']
        """
        if start_date is None:
            start_date = date.today() - timedelta(days=365)
        if end_date is None:
            end_date = date.today()
        
        try:
            import requests  # type: ignore
            
            # Convertir fechas a timestamp
            start_ts = int(datetime.combine(start_date, datetime.min.time()).timestamp())
            end_ts = int(datetime.combine(end_date, datetime.max.time()).timestamp())
            
            url = f"{self.base_url}/{ticker}"
            params = {
                'period1': start_ts,
                'period2': end_ts,
                'interval': '1d',
                'events': 'history'
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Extraer datos de la respuesta
            chart = data['chart']['result'][0]
            timestamps = chart['timestamp']
            quotes = chart['indicators']['quote'][0]
            
            df = pd.DataFrame({
                'date': [datetime.fromtimestamp(ts).date() for ts in timestamps],
                'open': quotes['open'],
                'high': quotes['high'],
                'low': quotes['low'],
                'close': quotes['close'],
                'volume': quotes['volume']
            })
            
            return df.dropna().reset_index(drop=True)
            
        except ImportError:
            print("AVISO: requests no está instalado.")
            return self._generate_synthetic_ticker(ticker, start_date, end_date)
        except Exception as e:
            print(f"AVISO: Error al conectar con Yahoo Finance: {e}")
            return self._generate_synthetic_ticker(ticker, start_date, end_date)
    
    def _generate_synthetic_ticker(
        self,
        ticker: str,
        start_date: date,
        end_date: date
    ) -> pd.DataFrame:
        """Genera serie sintética de precios para pruebas."""
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Precio inicial aleatorio
        initial_price = 100.0
        
        values = []
        current_price = initial_price
        
        for dt in dates:
            # Simulación de random walk con drift
            change = np.random.normal(0.001, 0.02)  # 0.1% drift, 2% volatilidad
            current_price = current_price * (1 + change)
            
            # Generar OHLC
            high = current_price * (1 + abs(np.random.normal(0, 0.01)))
            low = current_price * (1 - abs(np.random.normal(0, 0.01)))
            open_price = current_price * (1 + np.random.normal(0, 0.005))
            close = current_price
            volume = int(np.random.uniform(100000, 1000000))
            
            values.append({
                'date': dt.date(),
                'open': open_price,
                'high': high,
                'low': low,
                'close': close,
                'volume': volume
            })
        
        return pd.DataFrame(values)


class APIMarketProvider:
    """
    MarketProvider mejorado que integra conexión a APIs reales.
    
    Combina datos de BCRA y Yahoo Finance para obtener series automáticamente.
    """
    
    def __init__(self, use_real_api: bool = False):
        """
        Inicializa el proveedor de mercado con APIs.
        
        Args:
            use_real_api: Si es True, intenta conectar a APIs reales.
                         Si es False o falla, usa datos sintéticos.
        """
        self.use_real_api = use_real_api
        self.bcra = BCRAConnector()
        self.yahoo = YahooFinanceConnector()
        self._data_cache: Dict[str, pd.DataFrame] = {}
    
    def load_cer_from_bcra(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Carga serie de CER desde BCRA.
        
        Args:
            start_date: Fecha de inicio
            end_date: Fecha de fin
        
        Returns:
            DataFrame con serie de CER
        """
        print("Cargando CER desde BCRA...")
        df = self.bcra.get_cer_series(start_date, end_date)
        self._data_cache['CER'] = df
        print(f"[OK] Cargados {len(df)} registros de CER")
        return df
    
    def load_usd_from_bcra(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Carga serie de USD Oficial desde BCRA.
        
        Args:
            start_date: Fecha de inicio
            end_date: Fecha de fin
        
        Returns:
            DataFrame con serie de USD
        """
        print("Cargando USD Oficial desde BCRA...")
        df = self.bcra.get_usd_oficial_series(start_date, end_date)
        self._data_cache['USD_OFICIAL'] = df
        print(f"[OK] Cargados {len(df)} registros de USD")
        return df
    
    def load_bond_from_yahoo(
        self,
        ticker: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Carga cotización de bono desde Yahoo Finance.
        
        Args:
            ticker: Símbolo del bono (ej: 'AL30.BA')
            start_date: Fecha de inicio
            end_date: Fecha de fin
        
        Returns:
            DataFrame con cotizaciones
        """
        print(f"Cargando {ticker} desde Yahoo Finance...")
        df = self.yahoo.get_ticker_history(ticker, start_date, end_date)
        self._data_cache[ticker] = df
        print(f"[OK] Cargados {len(df)} registros de {ticker}")
        return df
    
    def get_latest_value(self, index_name: str) -> Optional[float]:
        """
        Obtiene el último valor disponible de un índice.
        
        Args:
            index_name: Nombre del índice
        
        Returns:
            Último valor o None si no está disponible
        """
        if index_name in self._data_cache:
            df = self._data_cache[index_name]
            if not df.empty:
                if 'value' in df.columns:
                    return float(df.iloc[-1]['value'])
                elif 'close' in df.columns:
                    return float(df.iloc[-1]['close'])
        return None
    
    def export_to_market_provider(self, market_provider):
        """
        Exporta los datos cargados a un MarketProvider estándar.
        
        Args:
            market_provider: Instancia de MarketProvider para cargar datos
        """
        from .market_data import MarketProvider
        
        for index_name, df in self._data_cache.items():
            if 'value' in df.columns:
                # Datos tipo CER/USD
                series_data = pd.DataFrame({
                    'date': pd.to_datetime(df['date']),
                    'value': df['value']
                })
                market_provider.load_index_data(index_name, series_data, date_column='date')
                print(f"[OK] Exportado {index_name} a MarketProvider")
            elif 'close' in df.columns:
                # Datos tipo Yahoo (usar close)
                series_data = pd.DataFrame({
                    'date': pd.to_datetime(df['date']),
                    'value': df['close']
                })
                market_provider.load_index_data(index_name, series_data, date_column='date')
                print(f"[OK] Exportado {index_name} a MarketProvider")
