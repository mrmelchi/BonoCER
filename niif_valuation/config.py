"""
Configuración y constantes del paquete NIIF Valuation.
"""

import os
from pathlib import Path
from typing import Dict, Any
import json


class Config:
    """
    Gestión centralizada de configuración del paquete.
    """
    
    # Configuración por defecto
    DEFAULT_CONFIG = {
        'calendar': {
            'default_convention': 'business',
            'include_weekends': False
        },
        'market_data': {
            'forward_fill': True,
            'max_missing_days': 10,
            'default_lag_days': 10
        },
        'calculations': {
            'xirr_tolerance': 1e-6,
            'xirr_max_iterations': 100,
            'default_day_count': 'ACT/365'
        },
        'api': {
            'bcra_base_url': 'https://api.estadisticasbcra.com/v2.0',
            'yahoo_base_url': 'https://query1.finance.yahoo.com/v8/finance/chart',
            'connection_timeout': 10,
            'max_retries': 3
        },
        'reports': {
            'default_format': 'excel',
            'decimal_places': 2,
            'currency_symbol': '$',
            'date_format': '%Y-%m-%d'
        },
        'logging': {
            'level': 'INFO',
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'file': None  # None = no file logging, or path to log file
        }
    }
    
    def __init__(self, config_dict: Dict[str, Any] = None):
        """
        Inicializa configuración.
        
        Args:
            config_dict: Diccionario de configuración personalizada
        """
        self._config = self.DEFAULT_CONFIG.copy()
        
        if config_dict:
            self._merge_config(config_dict)
        
        # Intentar cargar desde archivo si existe
        self._load_from_file()
    
    def _merge_config(self, custom_config: Dict[str, Any]):
        """Combina configuración personalizada con la por defecto."""
        for section, values in custom_config.items():
            if section in self._config and isinstance(values, dict):
                self._config[section].update(values)
            else:
                self._config[section] = values
    
    def _load_from_file(self):
        """Carga configuración desde archivo si existe."""
        config_paths = [
            Path.cwd() / 'niif_config.json',
            Path.home() / '.niif_valuation' / 'config.json',
            Path(__file__).parent.parent / 'niif_config.json'
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        file_config = json.load(f)
                        self._merge_config(file_config)
                    break
                except Exception:
                    pass  # Silently ignore config file errors
    
    def get(self, section: str, key: str = None, default: Any = None) -> Any:
        """
        Obtiene valor de configuración.
        
        Args:
            section: Sección de configuración
            key: Clave dentro de la sección (opcional)
            default: Valor por defecto si no existe
            
        Returns:
            Valor configurado o default
        """
        if key is None:
            return self._config.get(section, default)
        
        section_config = self._config.get(section, {})
        return section_config.get(key, default)
    
    def set(self, section: str, key: str, value: Any):
        """Establece valor de configuración."""
        if section not in self._config:
            self._config[section] = {}
        self._config[section][key] = value
    
    def save_to_file(self, filepath: str):
        """
        Guarda configuración actual a archivo JSON.
        
        Args:
            filepath: Ruta del archivo de configuración
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
    
    def reset(self):
        """Restaura configuración por defecto."""
        self._config = self.DEFAULT_CONFIG.copy()
    
    @property
    def all(self) -> Dict[str, Any]:
        """Retorna toda la configuración."""
        return self._config.copy()


# Instancia global de configuración
_global_config = Config()


def get_config() -> Config:
    """Obtiene la instancia global de configuración."""
    return _global_config


def set_config(config: Config):
    """Establece una nueva instancia global de configuración."""
    global _global_config
    _global_config = config
