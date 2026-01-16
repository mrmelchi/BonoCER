# 📖 RESUMEN COMPLETO DEL PROYECTO - NIIF Valuation Package

**Documento de Referencia Completa**  
**Fecha:** 31 de Diciembre, 2025  
**Versión:** 0.2.1  
**Estado:** Producción

---

## 🎯 Visión General del Proyecto

### ¿Qué es NIIF Valuation?

Un paquete completo en Python para la valuación de instrumentos financieros y contabilidad según estándares NIIF 9 (IFRS 9), con soporte especializado para instrumentos del mercado argentino.

### Propósito

Proporcionar herramientas profesionales para:
1. Valuar bonos de diferentes tipos (tasa fija, CER, USD, Dual, Amortizables)
2. Calcular cronogramas de amortización según NIIF 9
3. Gestionar datos de mercado con lookback T-n
4. Generar reportes profesionales de carteras
5. Automatizar descarga de datos desde APIs (BCRA, Yahoo Finance)

---

## 🏗️ Arquitectura del Sistema

### Estructura de Carpetas

```
c:\Users\Usuario\Python Folder\
│
├── niif_valuation/                 # Paquete principal
│   ├── __init__.py                 # Exportaciones del paquete
│   ├── calendars.py                # Gestión de calendarios (268 líneas)
│   ├── market_data.py              # Datos de mercado (348 líneas)
│   ├── math_engine.py              # Matemáticas financieras (365 líneas)
│   ├── instruments.py              # Clases de bonos (734 líneas)
│   ├── amortized_cost.py           # Amortización NIIF 9 (511 líneas)
│   ├── api_connectors.py           # APIs BCRA/Yahoo (316 líneas) ✨ v0.2.0
│   ├── amortizing_bonds.py         # Bonos amortizables (433 líneas) ✨ v0.2.0
│   ├── reports.py                  # Reportes Excel/PDF (315 líneas) ✨ v0.2.0
│   ├── exceptions.py               # Excepciones (50 líneas) ✨ v0.2.1
│   ├── config.py                   # Configuración (150 líneas) ✨ v0.2.1
│   └── logger.py                   # Logging (120 líneas) ✨ v0.2.1
│
├── niif_cli.py                     # CLI con argparse (340 líneas) ✨ v0.2.1
│
├── Ejemplos/
│   ├── main.py                     # Ejemplo básico completo (260 líneas)
│   ├── ejemplo_calendars.py        # 9 ejemplos de calendarios (339 líneas)
│   ├── ejemplo_avanzado.py         # 5 ejemplos avanzados (480 líneas)
│   ├── ejemplo_reportes.py         # Reportes interactivo (570 líneas)
│   └── ejemplo_reportes_rapido.py  # Reportes rápido (180 líneas)
│
├── Tests/
│   ├── test_package.py             # Tests básicos (112 líneas)
│   └── test_complete.py            # Tests completos (287 líneas)
│
├── Documentación/
│   ├── README.md                   # Documentación principal (inglés)
│   ├── FEATURES_V2.md              # Doc completa v0.2.0 (588 líneas)
│   ├── README_REPORTES.md          # Guía de reportes (400 líneas)
│   ├── INSTALL_V2.md               # Instalación (176 líneas)
│   ├── CHANGELOG_V2.md             # Resumen de cambios (350 líneas)
│   ├── MEJORAS_ROBUSTEZ.md         # Mejoras robustez (450 líneas)
│   ├── ejemplo_cli_usage.md        # Guía CLI (200 líneas)
│   └── INDICE_DOCUMENTACION.md     # Este índice maestro
│
├── Configuración/
│   ├── pyproject.toml              # Configuración moderna (PEP 621)
│   ├── setup.py                    # Setup tradicional
│   ├── MANIFEST.in                 # Archivos de distribución
│   └── LICENSE                     # Licencia MIT
│
└── .venv/                          # Entorno virtual Python
```

---

## 📦 Funcionalidades Implementadas

### Versión 0.1.0 - Funcionalidades Base (Noviembre 2025)

#### 1. Gestión de Calendarios (`calendars.py`)
```python
from niif_valuation import CalendarManager

calendar = CalendarManager(holidays=['2025-01-01', '2025-12-25'])

# Desplazar fechas
nueva_fecha = calendar.shift_date('2025-01-02', 5, convention='business')

# Verificar día hábil
es_habil = calendar.is_business_day('2025-01-15')

# Contar días
dias = calendar.count_business_days('2025-01-01', '2025-12-31')
```

**Características:**
- Gestión de feriados
- Convenciones: business, calendar, following, modified_following, preceding
- Conteo de días hábiles/calendario
- Generación de series de fechas

---

#### 2. Datos de Mercado (`market_data.py`)
```python
from niif_valuation import MarketProvider

market = MarketProvider(calendar_manager=calendar)

# Serie sintética
market.create_synthetic_series('CER', '2024-01-01', '2025-12-31', 1000.0, 0.30)

# Obtener valor con lookback T-n
valor = market.get_index_value('CER', '2025-01-15', lag_days=10, lag_type='business')
```

**Características:**
- Almacenamiento de series históricas
- Lookback T-n (business/calendar)
- Forward-fill para datos faltantes
- Proyección de valores futuros
- Generación de datos sintéticos para testing

---

#### 3. Motor Matemático (`math_engine.py`)
```python
from niif_valuation import math_engine

# XIRR - Tasa Interna de Retorno
tir = math_engine.xirr(cash_flows, dates)

# XNPV - Valor Presente Neto
vpn = math_engine.xnpv(rate, cash_flows, dates)

# Day count conventions
fraccion = math_engine.year_fraction('2025-01-01', '2025-07-01', 'ACT/365')
```

**Características:**
- XIRR con algoritmo de Newton-Raphson
- XNPV para flujos irregulares
- 5 day count conventions: ACT/365, ACT/360, ACT/ACT, 30/360, 30E/360
- Factores de descuento y capitalización
- Conversión de tasas nominal/efectiva

---

#### 4. Instrumentos Financieros (`instruments.py`)

##### FixedRateBond - Bono Tasa Fija
```python
from niif_valuation import FixedRateBond

bono = FixedRateBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-12-01',
    coupon_rate=0.15,  # 15%
    payment_frequency='semiannual',
    calendar_manager=calendar
)

flujos = bono.generate_cash_flows(market, '2025-01-15')
```

##### InflationLinkedBond - Bono CER
```python
from niif_valuation import InflationLinkedBond

bono_cer = InflationLinkedBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-12-01',
    coupon_rate=0.05,  # 5% + CER
    payment_frequency='quarterly',
    index_name='CER',
    calendar_manager=calendar,
    lag_days=10,
    lag_type='business'
)
```

##### DualBond - Bono con máx(CER, USD)
```python
from niif_valuation import DualBond

bono_dual = DualBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-12-01',
    coupon_rate=0.03,  # 3% + max(CER, USD)
    payment_frequency='quarterly',
    cer_index_name='CER',
    usd_index_name='USD_OFICIAL',
    calendar_manager=calendar,
    cer_lag_days=10,
    usd_lag_days=10
)
```

**Características:**
- 4 tipos de bonos (Fixed, CER, USD, Dual)
- Generación automática de fechas de pago
- Cálculo de flujos con ajustes por índices
- Lookback T-n configurable
- Segregación de componentes (interés, FX, inflación)

---

#### 5. Amortización NIIF 9 (`amortized_cost.py`)
```python
from niif_valuation import AmortizationSchedule

schedule = AmortizationSchedule(
    bond=bono,
    market_provider=market,
    acquisition_date='2024-06-15',
    acquisition_price=0.98,  # 98% del nominal
    valuation_date='2025-01-15'
)

# Cronograma completo
cronograma = schedule.generate_schedule()

# TIR efectiva
tir = schedule.get_eir()
```

**Características:**
- Cálculo de TIR efectiva (EIR)
- Cronograma completo de amortización
- Segregación por componente (FX, inflación, interés)
- Devengamiento de intereses
- Amortización de primas/descuentos
- Cumple con NIIF 9

---

### Versión 0.2.0 - Nuevas Funcionalidades (Diciembre 2025)

#### 6. Conexión a APIs (`api_connectors.py`)

##### BCRAConnector - Banco Central
```python
from niif_valuation import BCRAConnector

bcra = BCRAConnector()

# Serie de CER
cer_data = bcra.get_cer_series(start_date, end_date)

# Serie de USD Oficial
usd_data = bcra.get_usd_oficial_series(start_date, end_date)
```

##### APIMarketProvider - Integración Completa
```python
from niif_valuation import APIMarketProvider

api = APIMarketProvider(use_real_api=True)

# Cargar CER desde BCRA
api.load_cer_from_bcra(start_date, end_date)

# Cargar USD desde BCRA
api.load_usd_from_bcra(start_date, end_date)

# Exportar a MarketProvider
market = api.export_to_market_provider()
```

**Características:**
- Conexión real a BCRA API
- Conexión a Yahoo Finance
- Fallback automático a datos sintéticos
- Caché de datos
- Manejo de errores robusto

---

#### 7. Bonos Amortizables (`amortizing_bonds.py`)

##### Sistema Alemán (Amortización Constante)
```python
from niif_valuation import AmortizingBond

bono_aleman = AmortizingBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,
    payment_frequency='quarterly',
    amortization_method='constant',  # Sistema alemán
    calendar_manager=calendar
)
```

##### Sistema Francés (Cuota Fija)
```python
bono_frances = AmortizingBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,
    payment_frequency='quarterly',
    amortization_method='french',  # Sistema francés
    calendar_manager=calendar
)
```

##### Personalizado
```python
bono_custom = AmortizingBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,
    payment_frequency='quarterly',
    amortization_method='custom',
    amortization_schedule=[0.10, 0.20, 0.30, 0.40],  # Debe sumar 100%
    calendar_manager=calendar
)
```

##### Amortizable + CER
```python
from niif_valuation import InflationLinkedAmortizingBond

bono_cer_amort = InflationLinkedAmortizingBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.03,  # 3% + CER
    payment_frequency='quarterly',
    amortization_method='constant',
    index_name='CER',
    calendar_manager=calendar,
    lag_days=10
)
```

**Características:**
- 3 métodos de amortización (Alemán, Francés, Personalizado)
- Compatible con ajuste por inflación (CER)
- Tracking de saldo de capital (outstanding_balance)
- Validación de cronogramas personalizados
- Cronograma detallado con % y montos

---

#### 8. Generador de Reportes (`reports.py`)

##### PortfolioReporter - Gestión de Cartera
```python
from niif_valuation import PortfolioReporter

reporter = PortfolioReporter()
reporter.valuation_date = date(2025, 1, 15)

# Agregar posiciones
reporter.add_position(
    bond_name='BONO NACIONAL 15%',
    bond=bono,
    quantity=500_000,              # VN total
    purchase_price=0.98,           # Precio de compra
    purchase_date=date(2024, 7, 1),
    market_provider=market,
    current_market_price=1.05      # Precio actual
)

# Resumen
summary = reporter.generate_summary_df()

# Flujos consolidados
schedule = reporter.generate_cash_flow_schedule()

# Exportar
reporter.export_to_excel('reporte.xlsx')
reporter.export_to_pdf('reporte.pdf')
```

**Características:**
- Multi-posición (múltiples bonos)
- Cálculo automático de P&L
- Cálculo de TIR por posición
- Reportes en Excel (multi-hoja)
- Reportes en PDF profesionales
- Fallback a texto si falta reportlab
- Cronograma consolidado de flujos

---

### Versión 0.2.1 - Mejoras de Robustez (Diciembre 2025)

#### 9. Excepciones Personalizadas (`exceptions.py`)
```python
from niif_valuation import exceptions

try:
    result = calculate_something()
except exceptions.CalculationError as e:
    logger.error(f"Error de cálculo: {e}")
except exceptions.MarketDataError as e:
    logger.warning(f"Error de datos: {e}")
```

**Excepciones disponibles:**
- `NIIFValuationError` (base)
- `DateValidationError`
- `CalendarError`
- `MarketDataError`
- `BondConfigurationError`
- `CalculationError`
- `AmortizationError`
- `APIConnectionError`
- `ReportGenerationError`
- `InvalidParameterError`

---

#### 10. Sistema de Configuración (`config.py`)
```python
from niif_valuation import get_config, Config

# Obtener configuración global
config = get_config()

# Leer valores
timeout = config.get('api', 'connection_timeout')
day_count = config.get('calculations', 'default_day_count')

# Modificar
config.set('api', 'max_retries', 5)

# Guardar
config.save_to_file('mi_config.json')

# Restaurar
config.reset()
```

**Secciones de configuración:**
- `calendar`: Convenciones por defecto
- `market_data`: Forward-fill, lag days
- `calculations`: Tolerancias, convenciones
- `api`: URLs, timeouts, reintentos
- `reports`: Formatos, decimales, moneda
- `logging`: Nivel, formato, archivo

---

#### 11. Sistema de Logging (`logger.py`)
```python
from niif_valuation import get_logger

logger = get_logger(__name__)

logger.info("Proceso iniciado")
logger.warning("Dato faltante, usando fallback")
logger.error("Error al conectar con API")
logger.debug(f"Iteración {i}: valor = {valor}")
```

**Configuración:**
```python
from niif_valuation import NIIFLogger

NIIFLogger.configure(
    level='DEBUG',
    log_file='niif_valuation.log',
    format_string='%(asctime)s - %(levelname)s - %(message)s'
)

# Para tests
NIIFLogger.disable()
NIIFLogger.enable()
```

---

#### 12. CLI con argparse (`niif_cli.py`)

##### Comando: valuar
```bash
python niif_cli.py valuar \
    --bond-type fixed \
    --nominal 100000 \
    --rate 0.15 \
    --issue-date 2024-01-01 \
    --maturity-date 2025-12-01 \
    --frequency semiannual
```

##### Comando: api
```bash
python niif_cli.py api \
    --source bcra \
    --serie CER \
    --days 30 \
    --output cer_data.csv
```

##### Comando: config
```bash
python niif_cli.py config --show
python niif_cli.py config --export config.json
python niif_cli.py config --reset
```

##### Comando: reportar *(en desarrollo)*
```bash
python niif_cli.py reportar \
    --cartera cartera.json \
    --output reporte.xlsx
```

---

## 📚 Documentación Completa

### Archivos de Documentación

| Archivo | Propósito | Líneas | Idioma |
|---------|-----------|--------|--------|
| README.md | Documentación principal | 275 | Inglés |
| FEATURES_V2.md | Documentación completa v0.2.0 | 588 | Español |
| README_REPORTES.md | Guía del generador de reportes | 400 | Español |
| INSTALL_V2.md | Guía de instalación | 176 | Español |
| CHANGELOG_V2.md | Resumen de cambios v0.2.0 | 350 | Español |
| MEJORAS_ROBUSTEZ.md | Mejoras v0.2.1 | 450 | Español |
| ejemplo_cli_usage.md | Guía del CLI | 200 | Español |
| INDICE_DOCUMENTACION.md | Índice maestro | Variable | Español |
| **RESUMEN_PROYECTO.md** | **Este documento** | Variable | Español |

---

## 🧪 Testing y Calidad

### Tests Disponibles

1. **test_package.py** - Tests básicos v0.1.0
   - Importaciones
   - Funcionalidad básica
   
2. **test_complete.py** - Tests completos v0.2.0
   - Importaciones (incluyendo nuevos módulos)
   - Funcionalidad básica
   - Bonos amortizables
   - Conectores de API
   - Generador de reportes

### Ejecutar Tests

```bash
# Tests básicos
python test_package.py

# Tests completos
python test_complete.py
```

### Resultado Esperado

```
============================================================
NIIF Valuation Package v0.2.0 - Tests Completos
============================================================

[OK] CalendarManager importado
[OK] MarketProvider importado
[OK] math_engine importado
[OK] Clases de bonos importadas
[OK] AmortizationSchedule importado
[OK] Bonos amortizables importados
[OK] Conectores de API importados
[OK] PortfolioReporter importado

¡TODOS LOS TESTS PASARON! Paquete v0.2.0 listo para usar.
```

---

## 📋 Casos de Uso Completos

### Caso 1: Valuar una cartera de bonos mixtos

```python
from datetime import date
from niif_valuation import (
    CalendarManager, MarketProvider, PortfolioReporter,
    FixedRateBond, InflationLinkedBond, DualBond
)

# Setup
calendar = CalendarManager(holidays=['2025-01-01'])
market = MarketProvider(calendar_manager=calendar)
market.create_synthetic_series('CER', '2024-01-01', '2026-12-31', 1000.0, 0.30)
market.create_synthetic_series('USD_OFICIAL', '2024-01-01', '2026-12-31', 350.0, 0.50)

# Crear bonos
bono1 = FixedRateBond(100_000, '2024-06-01', '2026-06-01', 0.20, 'semiannual', calendar)
bono2 = InflationLinkedBond(150_000, '2024-06-01', '2026-06-01', 0.05, 'quarterly', 
                            'CER', calendar, 10, 'business')
bono3 = DualBond(200_000, '2024-06-01', '2026-06-01', 0.03, 'quarterly',
                 'CER', 'USD_OFICIAL', calendar, 10, 'business', 10, 'business')

# Crear reporte
reporter = PortfolioReporter()
reporter.valuation_date = date(2025, 1, 15)

reporter.add_position('BONO FIJO 20%', bono1, 500_000, 0.95, date(2024,7,1), market, 1.08)
reporter.add_position('BONO CER + 5%', bono2, 300_000, 0.98, date(2024,7,1), market, 1.12)
reporter.add_position('BONO DUAL', bono3, 400_000, 0.92, date(2024,7,1), market, 1.25)

# Ver resumen
summary = reporter.generate_summary_df()
print(summary)

# Exportar
reporter.export_to_excel('mi_cartera.xlsx')
reporter.export_to_pdf('mi_cartera.pdf')
```

---

### Caso 2: Automatizar descarga diaria de datos

```bash
#!/bin/bash
# actualizar_datos_diarios.sh

# Descargar CER
python niif_cli.py api --source bcra --serie CER --days 1 --output data/cer_$(date +%Y%m%d).csv

# Descargar USD
python niif_cli.py api --source bcra --serie USD --days 1 --output data/usd_$(date +%Y%m%d).csv

# Procesar con script Python
python procesar_cartera.py

# Generar reporte (Excel portfolio_BonCER_DDMMYY.xlsx)
python reporte_diario.py --fecha-reporte 2026-01-02 --config portfolio_config_example.json --precios precios_mercado_example.csv
```

---

### Caso 3: Usar configuración por ambiente

```python
# config_produccion.py
from niif_valuation import get_config

config = get_config()

# Configuración para producción
config.set('api', 'connection_timeout', 30)
config.set('api', 'max_retries', 10)
config.set('logging', 'level', 'WARNING')
config.set('logging', 'file', '/var/log/niif_valuation.log')
config.set('reports', 'decimal_places', 4)

# Guardar
config.save_to_file('config_prod.json')
```

```python
# En tu aplicación
from niif_valuation import set_config, Config

# Cargar configuración de producción
prod_config = Config()
# El archivo se cargará automáticamente si existe
set_config(prod_config)
```

---

## 🔧 Instalación y Dependencias

### Requisitos

- Python 3.8 o superior
- pip (incluido con Python)

### Dependencias Obligatorias

```bash
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.10.0
openpyxl>=3.1.0
```

### Dependencias Opcionales

```bash
# Para APIs (BCRA, Yahoo Finance)
requests>=2.28.0

# Para PDFs profesionales
reportlab>=4.0.0
```

### Instalación

```bash
# Básica
pip install -e .

# Con APIs
pip install -e ".[api]"

# Con PDFs
pip install -e ".[pdf]"

# Completa (recomendada)
pip install -e ".[full]"
```

---

## 📊 Estadísticas del Proyecto

### Código Fuente

- **Total líneas de código:** ~4,500
- **Módulos principales:** 11
- **Clases implementadas:** 25+
- **Funciones:** 150+
- **Tipos de bonos:** 6
- **APIs integradas:** 2
- **Formatos de reporte:** 3

### Documentación

- **Archivos de documentación:** 15+
- **Líneas de documentación:** 3,000+
- **Ejemplos de código:** 10
- **Tests automatizados:** 2 suites

### Tiempo de Desarrollo

- **v0.1.0:** Noviembre 2025
- **v0.2.0:** Diciembre 2025 (APIs, bonos amortizables, reportes)
- **v0.2.1:** Diciembre 2025 (CLI, config, logging, excepciones)

---

## 🎓 Conceptos Clave Implementados

### Financieros

1. **XIRR (TIR):** Tasa Interna de Retorno para flujos irregulares
2. **XNPV (VPN):** Valor Presente Neto para flujos irregulares
3. **Day Count Conventions:** 5 convenciones estándar de mercado
4. **Amortización NIIF 9:** Costo amortizado con TIR efectiva
5. **Lookback T-n:** Rezago de T días para fijación de índices
6. **CER:** Ajuste por inflación argentina
7. **Dual Bond:** Máximo entre CER y USD
8. **Amortización de Capital:** 3 sistemas (Alemán, Francés, Custom)

### Técnicos

1. **CLI con argparse:** Interfaz de línea de comandos profesional
2. **Logging estructurado:** Sistema de logs jerárquico
3. **Excepciones personalizadas:** Manejo de errores específico
4. **Configuración centralizada:** Gestión por ambiente
5. **API integration:** Conexión con fuentes externas
6. **Fallback mechanisms:** Datos sintéticos cuando falla API
7. **Type hints:** Código con anotaciones de tipo
8. **Documentación inline:** Docstrings en español

---

## 🚀 Roadmap Futuro

### Próximas Funcionalidades Potenciales

1. **Más tipos de instrumentos:**
   - Bonos cupón cero
   - Bonos flotantes (badlar, tasa variable)
   - FCI (Fondos Comunes de Inversión)
   - Acciones con dividendos

2. **Análisis avanzado:**
   - Duration y convexidad
   - VaR (Value at Risk)
   - Stress testing
   - Sensibilidad a tasas

3. **Reportes:**
   - Reportes regulatorios (CNV, BCRA)
   - Dashboards interactivos
   - Gráficos de evolución
   - Comparación con benchmarks

4. **Integraciones:**
   - Más APIs (Rava, IOL, etc)
   - Bases de datos (PostgreSQL, MongoDB)
   - Excel addin
   - REST API server

5. **Mejoras técnicas:**
   - Paralelización de cálculos
   - Cache persistente
   - Async API calls
   - Web interface

---

## 📞 Soporte y Recursos

### Documentación

- **Principal:** [FEATURES_V2.md](FEATURES_V2.md)
- **Reportes:** [README_REPORTES.md](README_REPORTES.md)
- **CLI:** [ejemplo_cli_usage.md](ejemplo_cli_usage.md)
- **Instalación:** [INSTALL_V2.md](INSTALL_V2.md)
- **Índice:** [INDICE_DOCUMENTACION.md](INDICE_DOCUMENTACION.md)

### Ejemplos

- **Básico:** [main.py](main.py)
- **Avanzado:** [ejemplo_avanzado.py](ejemplo_avanzado.py)
- **Reportes:** [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py)
- **Calendarios:** [ejemplo_calendars.py](ejemplo_calendars.py)

### Tests

```bash
python test_complete.py
```

### Ayuda Rápida

```bash
python niif_cli.py --help
python niif_cli.py valuar --help
python niif_cli.py api --help
```

---

## 📝 Notas Finales

### Compatibilidad

- ✅ Windows (100% compatible, caracteres ASCII)
- ✅ Linux
- ✅ macOS
- ✅ Python 3.8, 3.9, 3.10, 3.11, 3.12, 3.13

### Licencia

MIT License - Ver archivo [LICENSE](LICENSE)

### Estado del Proyecto

**Estable y listo para producción** ✅

### Mantenimiento

- Tests automatizados
- Documentación completa
- Ejemplos funcionales
- Código limpio y comentado

---

## ✨ Agradecimientos

Este paquete fue desarrollado para proporcionar herramientas profesionales de valuación de instrumentos financieros bajo estándares NIIF 9, con especial énfasis en instrumentos del mercado argentino.

---

**Fecha de este documento:** 31 de Diciembre, 2025  
**Versión del paquete:** 0.2.1  
**Estado:** Producción

---

*Este documento resume completamente el proyecto. Guárdalo como referencia principal para volver cuando sea necesario.*
