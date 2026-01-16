# 🚀 Mejoras de Robustez y Eficiencia - NIIF Valuation v0.2.1

## Nuevas Características Implementadas

### 1. ✅ **CLI (Command Line Interface) con argparse**

**Archivo:** `niif_cli.py`

Interfaz de línea de comandos profesional para todas las operaciones principales.

#### Comandos disponibles:

**a) valuar** - Valuar bonos desde terminal
```bash
python niif_cli.py valuar \
    --bond-type fixed \
    --nominal 100000 \
    --rate 0.15 \
    --issue-date 2024-01-01 \
    --maturity-date 2025-12-01
```

**b) api** - Descargar datos de mercado
```bash
python niif_cli.py api \
    --source bcra \
    --serie CER \
    --days 30 \
    --output cer_data.csv
```

**c) config** - Gestionar configuración
```bash
python niif_cli.py config --show
python niif_cli.py config --export config.json
python niif_cli.py config --reset
```

**d) reportar** - Generar reportes *(en desarrollo)*
```bash
python niif_cli.py reportar \
    --cartera cartera.json \
    --output reporte.xlsx
```

---

### 2. ✅ **Sistema de Excepciones Personalizadas**

**Archivo:** `niif_valuation/exceptions.py`

Jerarquía de excepciones específicas del dominio para mejor manejo de errores.

#### Excepciones disponibles:

```python
from niif_valuation import exceptions

# Excepción base
exceptions.NIIFValuationError

# Excepciones específicas
exceptions.DateValidationError
exceptions.CalendarError
exceptions.MarketDataError
exceptions.BondConfigurationError
exceptions.CalculationError
exceptions.AmortizationError
exceptions.APIConnectionError
exceptions.ReportGenerationError
exceptions.InvalidParameterError
```

**Ventajas:**
- Errores más descriptivos
- Mejor debugging
- Manejo granular de excepciones
- Documentación clara del error

---

### 3. ✅ **Sistema de Configuración Centralizado**

**Archivo:** `niif_valuation/config.py`

Gestión centralizada de toda la configuración del paquete.

#### Uso básico:

```python
from niif_valuation import get_config, Config

# Obtener configuración global
config = get_config()

# Leer valores
timeout = config.get('api', 'connection_timeout')  # 10
day_count = config.get('calculations', 'default_day_count')  # 'ACT/365'

# Modificar valores
config.set('api', 'connection_timeout', 15)

# Guardar configuración personalizada
config.save_to_file('mi_config.json')

# Restaurar defaults
config.reset()
```

#### Configuración desde archivo:

Crea `niif_config.json` en la raíz del proyecto:

```json
{
  "api": {
    "connection_timeout": 20,
    "max_retries": 5
  },
  "calculations": {
    "xirr_tolerance": 1e-8
  },
  "reports": {
    "decimal_places": 4
  }
}
```

El paquete lo cargará automáticamente.

**Ubicaciones buscadas:**
1. `./niif_config.json` (directorio actual)
2. `~/.niif_valuation/config.json` (home del usuario)
3. Directorio del paquete

---

### 4. ✅ **Sistema de Logging Profesional**

**Archivo:** `niif_valuation/logger.py`

Sistema de logging centralizado y configurable.

#### Uso básico:

```python
from niif_valuation import get_logger

# Obtener logger para tu módulo
logger = get_logger(__name__)

# Usar en tu código
logger.info("Iniciando cálculo de XIRR")
logger.warning("Dato de mercado faltante, usando forward-fill")
logger.error("No se pudo conectar con la API")
logger.debug(f"Iteración {i}: valor = {valor}")
```

#### Configuración avanzada:

```python
from niif_valuation import NIIFLogger

# Configurar nivel y archivo de log
NIIFLogger.configure(
    level='DEBUG',
    log_file='niif_valuation.log',
    format_string='%(asctime)s - %(levelname)s - %(message)s'
)

# Deshabilitar para tests
NIIFLogger.disable()

# Re-habilitar
NIIFLogger.enable()
```

**Características:**
- Logger jerárquico (`niif_valuation.module.submodule`)
- Output a consola (INFO+) y archivo (DEBUG+)
- Formato configurable
- Fácil deshabilitar para tests

---

## Beneficios de las Mejoras

### 🎯 **Robustez**
- ✅ Excepciones específicas facilitan debugging
- ✅ Validación de parámetros en CLI
- ✅ Configuración centralizada reduce errores
- ✅ Logging permite auditoría y troubleshooting

### ⚡ **Eficiencia**
- ✅ CLI permite automatización con scripts
- ✅ Configuración evita hardcoding
- ✅ Logging ayuda a identificar cuellos de botella
- ✅ Uso programático y por terminal

### 🔧 **Mantenibilidad**
- ✅ Código más organizado
- ✅ Separación de concerns
- ✅ Fácil de extender
- ✅ Mejor para trabajo en equipo

### 📦 **Profesionalismo**
- ✅ CLI estándar de la industria
- ✅ Logging estructurado
- ✅ Excepciones documentadas
- ✅ Configuración flexible

---

## Ejemplos de Uso Integrado

### Ejemplo 1: Script automatizado con logging

```python
from niif_valuation import (
    get_logger, get_config, APIMarketProvider,
    FixedRateBond, CalendarManager, MarketProvider
)
from niif_valuation.exceptions import APIConnectionError

# Configurar logging
logger = get_logger(__name__)
config = get_config()

try:
    logger.info("Iniciando actualización de datos")
    
    # Descargar datos
    api = APIMarketProvider(use_real_api=True)
    api.load_cer_from_bcra(start_date, end_date)
    
    logger.info("Datos descargados exitosamente")
    
    # Procesar
    calendar = CalendarManager()
    market = api.export_to_market_provider()
    
    # Valuar bonos
    logger.info("Valuando cartera de 10 bonos")
    for bono in cartera:
        cash_flows = bono.generate_cash_flows(market, valuation_date)
        logger.debug(f"Bono {bono.name}: VPN = {cash_flows['total'].sum()}")
    
    logger.info("Proceso completado exitosamente")
    
except APIConnectionError as e:
    logger.error(f"Error de conexión: {e}")
    # Usar datos cached o sintéticos
    logger.warning("Usando datos sintéticos como fallback")

except Exception as e:
    logger.critical(f"Error inesperado: {e}", exc_info=True)
    raise
```

### Ejemplo 2: Pipeline automatizado con CLI

```bash
#!/bin/bash
# actualizar_datos.sh

# Descargar datos diarios
python niif_cli.py api --source bcra --serie CER --days 1 --output data/cer.csv
python niif_cli.py api --source bcra --serie USD --days 1 --output data/usd.csv

# Procesar con script Python
python procesar_cartera.py

# Generar reportes
python generar_reportes.py

# Enviar por email
python enviar_email.py reporte.pdf
```

### Ejemplo 3: Configuración por ambiente

```python
# config_produccion.py
from niif_valuation import get_config

config = get_config()

# Configuración para producción
config.set('api', 'connection_timeout', 30)
config.set('api', 'max_retries', 10)
config.set('logging', 'level', 'WARNING')
config.set('logging', 'file', '/var/log/niif_valuation.log')

# Guardar
config.save_to_file('config_prod.json')
```

---

## Migración de Código Existente

### Antes:
```python
# Código antiguo
print("Calculando XIRR...")
try:
    result = xirr(cash_flows, dates)
except:
    print("Error en cálculo")
```

### Después:
```python
# Código mejorado
from niif_valuation import get_logger
from niif_valuation.exceptions import CalculationError

logger = get_logger(__name__)

logger.info("Calculando XIRR...")
try:
    result = xirr(cash_flows, dates)
    logger.debug(f"XIRR calculado: {result:.4f}")
except CalculationError as e:
    logger.error(f"Error en cálculo de XIRR: {e}")
    raise
```

---

## Testing

```python
# test_with_logging.py
from niif_valuation import NIIFLogger

# Deshabilitar logging para tests
NIIFLogger.disable()

def test_mi_funcion():
    # Tests aquí
    pass

# Re-habilitar después
NIIFLogger.enable()
```

---

## Próximos Pasos

1. **Usar el CLI para operaciones rutinarias**
   ```bash
   python niif_cli.py --help
   ```

2. **Agregar logging a tu código**
   ```python
   from niif_valuation import get_logger
   logger = get_logger(__name__)
   ```

3. **Personalizar configuración**
   ```bash
   python niif_cli.py config --export mi_config.json
   # Editar mi_config.json
   ```

4. **Manejar excepciones específicas**
   ```python
   from niif_valuation import exceptions
   try:
       # código
   except exceptions.MarketDataError:
       # manejo específico
   ```

---

## Resumen de Archivos

| Archivo | Propósito | Líneas |
|---------|-----------|--------|
| `niif_cli.py` | CLI con argparse | 340 |
| `niif_valuation/exceptions.py` | Excepciones personalizadas | 50 |
| `niif_valuation/config.py` | Sistema de configuración | 150 |
| `niif_valuation/logger.py` | Sistema de logging | 120 |
| `ejemplo_cli_usage.md` | Documentación del CLI | 200 |

**Total agregado:** ~860 líneas de código robusto y bien documentado

---

## Documentación

- **[ejemplo_cli_usage.md](ejemplo_cli_usage.md)** - Guía completa del CLI
- Ver ejemplos de uso en cada módulo
- Tests incluidos en `test_complete.py`

---

**¡El paquete ahora es más profesional, robusto y fácil de usar!** 🎉
