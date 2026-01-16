"""
Sistema de logging para el paquete NIIF Valuation.
"""

import logging
import sys
from typing import Optional
from pathlib import Path


class NIIFLogger:
    """
    Gestión centralizada de logging.
    """
    
    _loggers = {}
    _configured = False
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Obtiene logger configurado.
        
        Args:
            name: Nombre del logger (usualmente __name__)
            
        Returns:
            Logger configurado
        """
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(f"niif_valuation.{name}")
            
            if not cls._configured:
                cls._configure_logging()
        
        return cls._loggers[name]
    
    @classmethod
    def _configure_logging(cls, 
                          level: str = 'INFO',
                          log_file: Optional[str] = None,
                          format_string: Optional[str] = None):
        """
        Configura sistema de logging.
        
        Args:
            level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Ruta al archivo de log (opcional)
            format_string: Formato de mensajes de log
        """
        if cls._configured:
            return
        
        # Formato por defecto
        if format_string is None:
            format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        formatter = logging.Formatter(format_string)
        
        # Logger raíz para el paquete
        root_logger = logging.getLogger('niif_valuation')
        root_logger.setLevel(getattr(logging, level.upper()))
        
        # Handler para consola
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        
        # Handler para archivo (si se especifica)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)  # Archivo captura todo
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        
        cls._configured = True
    
    @classmethod
    def configure(cls, **kwargs):
        """
        Reconfigura el sistema de logging.
        
        Keyword Args:
            level: Nivel de logging
            log_file: Archivo de log
            format_string: Formato de mensajes
        """
        cls._configured = False
        cls._configure_logging(**kwargs)
    
    @classmethod
    def disable(cls):
        """Deshabilita logging (útil para tests)."""
        logging.disable(logging.CRITICAL)
    
    @classmethod
    def enable(cls):
        """Re-habilita logging."""
        logging.disable(logging.NOTSET)


def get_logger(name: str) -> logging.Logger:
    """
    Función de conveniencia para obtener logger.
    
    Args:
        name: Nombre del módulo (usualmente __name__)
        
    Returns:
        Logger configurado
    """
    return NIIFLogger.get_logger(name)
