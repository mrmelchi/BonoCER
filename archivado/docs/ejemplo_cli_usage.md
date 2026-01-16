# Ejemplos de Uso del CLI

## Instalación

El CLI está disponible como `niif_cli.py` en la raíz del paquete.

```bash
cd "c:\Users\Usuario\Python Folder"
python niif_cli.py --help
```

---

## Comandos Disponibles

### 1. **valuar** - Valuar un bono

Valúa un bono y muestra sus flujos de caja proyectados.

```bash
# Bono de tasa fija
python niif_cli.py valuar \
    --bond-type fixed \
    --nominal 100000 \
    --rate 0.15 \
    --issue-date 2024-01-01 \
    --maturity-date 2025-12-01 \
    --frequency semiannual
```

**Salida:**
```
============================================================
VALUACIÓN DE BONO - FIXED
============================================================

Bono: FIXED
Nominal: $100,000
Tasa: 15.00%
Emisión: 2024-01-01
Vencimiento: 2025-12-01
Frecuencia: semiannual

Flujos de caja desde 2025-12-31:
------------------------------------------------------------
        date   coupon  principal      total
2025-12-01  7500.00   100000.0  107500.00
------------------------------------------------------------
Total: $107,500.00
```

**Parámetros:**
- `--bond-type`: Tipo de bono (fixed, cer, dual)
- `--nominal`: Valor nominal del bono
- `--rate`: Tasa de cupón (decimal, ej: 0.15 = 15%)
- `--issue-date`: Fecha de emisión (YYYY-MM-DD)
- `--maturity-date`: Fecha de vencimiento (YYYY-MM-DD)
- `--frequency`: Frecuencia de pago (monthly, quarterly, semiannual, annual)
- `--valuation-date`: Fecha de valuación (opcional, default: hoy)

---

### 2. **api** - Descargar datos desde APIs

Descarga series históricas desde BCRA o Yahoo Finance.

```bash
# Descargar CER de los últimos 30 días
python niif_cli.py api \
    --source bcra \
    --serie CER \
    --days 30

# Descargar USD Oficial del último año
python niif_cli.py api \
    --source bcra \
    --serie USD \
    --days 365 \
    --output usd_historico.csv
```

**Salida:**
```
============================================================
DESCARGA DE DATOS - BCRA
============================================================

Descargando CER (últimos 30 días)...

Últimos valores:
        date      value
2025-12-22  1521.45
2025-12-23  1523.12
2025-12-26  1524.89
2025-12-27  1526.55
2025-12-30  1528.22
2025-12-31  1530.01

[OK] Datos guardados en: usd_historico.csv
```

**Parámetros:**
- `--source`: Fuente de datos (bcra, yahoo)
- `--serie`: Serie a descargar (CER, USD para BCRA)
- `--ticker`: Ticker para Yahoo Finance
- `--days`: Días de histórico (default: 365)
- `--output`: Archivo CSV de salida (opcional)

---

### 3. **config** - Gestionar configuración

Muestra, exporta o restaura la configuración del paquete.

```bash
# Mostrar configuración actual
python niif_cli.py config --show

# Exportar a archivo
python niif_cli.py config --export mi_config.json

# Restaurar configuración por defecto
python niif_cli.py config --reset
```

**Salida de `--show`:**
```
============================================================
CONFIGURACIÓN ACTUAL
============================================================

{
  "calendar": {
    "default_convention": "business",
    "include_weekends": false
  },
  "market_data": {
    "forward_fill": true,
    "max_missing_days": 10,
    "default_lag_days": 10
  },
  "calculations": {
    "xirr_tolerance": 1e-06,
    "xirr_max_iterations": 100,
    "default_day_count": "ACT/365"
  },
  ...
}
```

---

### 4. **reportar** - Generar reporte de cartera

*(En desarrollo)*

```bash
python niif_cli.py reportar \
    --cartera mi_cartera.json \
    --output reporte_mensual.xlsx \
    --format excel
```

---

## Casos de Uso Avanzados

### Automatización con Scripts

```bash
#!/bin/bash
# Script para actualizar datos diariamente

# Descargar CER
python niif_cli.py api --source bcra --serie CER --days 1 --output cer_hoy.csv

# Descargar USD
python niif_cli.py api --source bcra --serie USD --days 1 --output usd_hoy.csv

# Procesar con otro script
python procesar_datos.py
```

### Integración en Pipelines

```bash
# En un pipeline de CI/CD o tarea programada
python niif_cli.py api --source bcra --serie CER --days 30 --output data/cer.csv
python niif_cli.py api --source bcra --serie USD --days 30 --output data/usd.csv

# Procesar y generar reportes
python mi_script_custom.py
```

---

## Archivo de Configuración

Puedes crear un archivo `niif_config.json` en la raíz del proyecto:

```json
{
  "calendar": {
    "default_convention": "business"
  },
  "api": {
    "connection_timeout": 15,
    "max_retries": 5
  },
  "reports": {
    "default_format": "excel",
    "decimal_places": 4
  }
}
```

El paquete lo cargará automáticamente.

---

## Ayuda

Para obtener ayuda sobre cualquier comando:

```bash
# Ayuda general
python niif_cli.py --help

# Ayuda específica de un comando
python niif_cli.py valuar --help
python niif_cli.py api --help
python niif_cli.py config --help
```
