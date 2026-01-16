# 📚 ÍNDICE DE DOCUMENTACIÓN - NIIF Valuation Package

## 🎯 Punto de Entrada Principal

**Este archivo es tu guía maestra para navegar toda la documentación del paquete.**

Fecha de última actualización: 31 de Diciembre, 2025

---

## 📖 Documentación por Categoría

### 1. **Introducción y Visión General**

| Archivo | Descripción | Líneas |
|---------|-------------|--------|
| [README.md](README.md) | Documentación general del paquete (inglés) | 275 |
| [PACKAGE_SUMMARY.md](PACKAGE_SUMMARY.md) | Resumen ejecutivo del paquete | Variable |
| [LICENSE](LICENSE) | Licencia MIT | 21 |

---

### 2. **Instalación y Configuración**

| Archivo | Descripción |
|---------|-------------|
| [INSTALL.md](INSTALL.md) | Guía de instalación básica v0.1.0 |
| [INSTALL_V2.md](INSTALL_V2.md) | Guía de instalación completa v0.2.0+ |
| [pyproject.toml](pyproject.toml) | Configuración del proyecto (PEP 621) |
| [setup.py](setup.py) | Setup script (compatibilidad) |
| [MANIFEST.in](MANIFEST.in) | Archivos incluidos en distribución |

**Dependencias:**
- **Obligatorias:** pandas, numpy, scipy, openpyxl
- **Opcionales:** requests (APIs), reportlab (PDFs)

---

### 3. **Características y Funcionalidades**

#### v0.1.0 - Funcionalidades Base
- [README.md](README.md) - Secciones: Calendars, Market Data, Math Engine, Instruments, Amortization

#### v0.2.0 - Nuevas Funcionalidades
| Archivo | Funcionalidad |
|---------|---------------|
| [FEATURES_V2.md](FEATURES_V2.md) | **Documentación completa de v0.2.0** (588 líneas) |
| [CHANGELOG_V2.md](CHANGELOG_V2.md) | Resumen ejecutivo de mejoras |
| [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) | Mejoras de robustez (CLI, config, logging, excepciones) |

**Funcionalidades v0.2.0:**
1. ✅ Conexión a APIs (BCRA, Yahoo Finance)
2. ✅ Bonos con amortización de capital
3. ✅ Generador de reportes (Excel/PDF)
4. ✅ Sistema de configuración
5. ✅ CLI con argparse
6. ✅ Logging profesional
7. ✅ Excepciones personalizadas

---

### 4. **Ejemplos de Uso**

#### Ejemplos Básicos
| Archivo | Descripción | Complejidad |
|---------|-------------|-------------|
| [main.py](main.py) | Ejemplo completo de workflow básico | ⭐⭐ |
| [test_package.py](test_package.py) | Tests básicos de verificación | ⭐ |

#### Ejemplos por Módulo
| Archivo | Módulo | Complejidad |
|---------|--------|-------------|
| [ejemplo_calendars.py](ejemplo_calendars.py) | Calendarios (9 ejemplos) | ⭐⭐ |
| [ejemplo_reportes.py](ejemplo_reportes.py) | Reportes (interactivo) | ⭐⭐⭐ |
| [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py) | Reportes (rápido) | ⭐⭐ |

#### Ejemplos Avanzados
| Archivo | Descripción | Complejidad |
|---------|-------------|-------------|
| [ejemplo_avanzado.py](ejemplo_avanzado.py) | Todas las funcionalidades v0.2.0 (5 ejemplos) | ⭐⭐⭐⭐ |
| [test_complete.py](test_complete.py) | Suite completa de tests | ⭐⭐⭐ |

#### Documentación de Ejemplos
| Archivo | Contenido |
|---------|-----------|
| [README_REPORTES.md](README_REPORTES.md) | Guía completa del generador de reportes |
| [ejemplo_cli_usage.md](ejemplo_cli_usage.md) | Guía del CLI (Command Line Interface) |

---

### 5. **Arquitectura del Código**

#### Módulos Principales (v0.1.0)
| Archivo | Propósito | Líneas |
|---------|-----------|--------|
| `niif_valuation/calendars.py` | Gestión de días hábiles y feriados | 268 |
| `niif_valuation/market_data.py` | Proveedor de datos de mercado | 348 |
| `niif_valuation/math_engine.py` | Cálculos financieros (XIRR, XNPV) | 365 |
| `niif_valuation/instruments.py` | Clases de bonos | 734 |
| `niif_valuation/amortized_cost.py` | Cronogramas NIIF 9 | 511 |

#### Módulos Nuevos (v0.2.0)
| Archivo | Propósito | Líneas |
|---------|-----------|--------|
| `niif_valuation/api_connectors.py` | Conexión a APIs (BCRA, Yahoo) | 316 |
| `niif_valuation/amortizing_bonds.py` | Bonos amortizables | 433 |
| `niif_valuation/reports.py` | Generador de reportes | 315 |

#### Infraestructura (v0.2.1+)
| Archivo | Propósito | Líneas |
|---------|-----------|--------|
| `niif_valuation/exceptions.py` | Excepciones personalizadas | 50 |
| `niif_valuation/config.py` | Sistema de configuración | 150 |
| `niif_valuation/logger.py` | Sistema de logging | 120 |
| `niif_cli.py` | CLI con argparse | 340 |

#### Exportaciones
| Archivo | Propósito |
|---------|-----------|
| `niif_valuation/__init__.py` | Punto de entrada del paquete |

---

### 6. **Testing y Verificación**

| Archivo | Propósito | Estado |
|---------|-----------|--------|
| [test_package.py](test_package.py) | Tests básicos v0.1.0 | ✅ Pasa |
| [test_complete.py](test_complete.py) | Tests completos v0.2.0 | ✅ Pasa |

**Ejecutar tests:**
```bash
python test_package.py      # Tests básicos
python test_complete.py     # Tests completos
```

---

### 7. **Command Line Interface (CLI)**

| Archivo | Descripción |
|---------|-------------|
| [niif_cli.py](niif_cli.py) | CLI principal con argparse |
| [ejemplo_cli_usage.md](ejemplo_cli_usage.md) | Documentación completa del CLI |

**Comandos disponibles:**
```bash
python niif_cli.py valuar      # Valuar bonos
python niif_cli.py api         # Descargar datos
python niif_cli.py config      # Gestionar configuración
python niif_cli.py reportar    # Generar reportes (en desarrollo)
```

---

### 8. **Historial de Versiones**

| Versión | Fecha | Documentación | Estado |
|---------|-------|---------------|--------|
| 0.1.0 | Nov 2025 | [README.md](README.md) | ✅ Estable |
| 0.2.0 | Dic 2025 | [FEATURES_V2.md](FEATURES_V2.md) | ✅ Estable |
| 0.2.1 | Dic 2025 | [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) | ✅ Actual |

---

## 🚀 Inicio Rápido

### Para Nuevos Usuarios

1. **Instalación:**
   ```bash
   pip install -e .
   ```
   Ver: [INSTALL_V2.md](INSTALL_V2.md)

2. **Primer ejemplo:**
   ```bash
   python ejemplo_reportes_rapido.py
   ```

3. **Tests de verificación:**
   ```bash
   python test_complete.py
   ```

4. **Leer documentación:**
   - [FEATURES_V2.md](FEATURES_V2.md) - Todas las funcionalidades
   - [README_REPORTES.md](README_REPORTES.md) - Reportes
   - [ejemplo_cli_usage.md](ejemplo_cli_usage.md) - CLI

---

### Para Usuarios Existentes (Migración a v0.2.0)

1. **Revisar cambios:**
   - [CHANGELOG_V2.md](CHANGELOG_V2.md)

2. **Actualizar código:**
   - [FEATURES_V2.md](FEATURES_V2.md) - Nuevas características

3. **Explorar mejoras:**
   - [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md)

---

## 📋 Referencia Rápida por Tarea

### "Quiero valuar un bono"
1. Ver ejemplos en [main.py](main.py)
2. O usar CLI: `python niif_cli.py valuar --help`
3. Documentación: [README.md](README.md) - Sección Instruments

### "Quiero generar reportes de cartera"
1. Ejemplo rápido: [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py)
2. Documentación: [README_REPORTES.md](README_REPORTES.md)
3. Ver [FEATURES_V2.md](FEATURES_V2.md) - Sección 3

### "Quiero descargar datos de BCRA"
1. Usar CLI: `python niif_cli.py api --source bcra --serie CER --days 30`
2. O código: Ver [ejemplo_avanzado.py](ejemplo_avanzado.py) - Ejemplo 1
3. Documentación: [FEATURES_V2.md](FEATURES_V2.md) - Sección 2

### "Quiero crear un bono amortizable"
1. Ver [ejemplo_avanzado.py](ejemplo_avanzado.py) - Ejemplos 2, 3, 5
2. Documentación: [FEATURES_V2.md](FEATURES_V2.md) - Sección 4

### "Quiero automatizar con scripts"
1. Ver [ejemplo_cli_usage.md](ejemplo_cli_usage.md)
2. Usar CLI: [niif_cli.py](niif_cli.py)
3. Ver [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección CLI

### "Quiero configurar el paquete"
1. Ver [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección 3
2. Usar CLI: `python niif_cli.py config --show`
3. Crear `niif_config.json`

### "Necesito debugging/logs"
1. Ver [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección 4
2. Usar: `from niif_valuation import get_logger`

---

## 🔍 Búsqueda por Concepto

### Conceptos Financieros

| Concepto | Documentación | Módulo |
|----------|---------------|--------|
| XIRR / TIR | [README.md](README.md) | `math_engine.py` |
| XNPV / VPN | [README.md](README.md) | `math_engine.py` |
| Day Count Conventions | [README.md](README.md) | `math_engine.py` |
| Amortización NIIF 9 | [README.md](README.md) | `amortized_cost.py` |
| Bonos CER | [README.md](README.md), [FEATURES_V2.md](FEATURES_V2.md) | `instruments.py` |
| Bonos Dual | [README.md](README.md) | `instruments.py` |
| Bonos Amortizables | [FEATURES_V2.md](FEATURES_V2.md) - Sección 4 | `amortizing_bonds.py` |
| Lookback T-n | [README.md](README.md) | `market_data.py` |

### Conceptos Técnicos

| Concepto | Documentación | Archivo |
|----------|---------------|---------|
| CLI / argparse | [ejemplo_cli_usage.md](ejemplo_cli_usage.md), [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) | `niif_cli.py` |
| Configuración | [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección 3 | `config.py` |
| Logging | [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección 4 | `logger.py` |
| Excepciones | [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) - Sección 2 | `exceptions.py` |
| APIs | [FEATURES_V2.md](FEATURES_V2.md) - Sección 2 | `api_connectors.py` |
| Reportes Excel | [README_REPORTES.md](README_REPORTES.md) | `reports.py` |
| Reportes PDF | [README_REPORTES.md](README_REPORTES.md) | `reports.py` |

---

## 📊 Estadísticas del Proyecto

### Código
- **Total líneas de código:** ~4,500+
- **Módulos principales:** 11
- **Funciones:** 150+
- **Clases:** 25+

### Documentación
- **Archivos de documentación:** 15+
- **Ejemplos de código:** 10
- **Tests:** 2 suites completas
- **Total líneas de documentación:** 3,000+

### Funcionalidades
- **Tipos de bonos:** 6 (Fixed, CER, USD, Dual, Amortizable, CER+Amortizable)
- **APIs integradas:** 2 (BCRA, Yahoo Finance)
- **Formatos de reporte:** 3 (Excel, PDF, TXT)
- **Métodos de amortización:** 3 (Constante, Francés, Personalizado)
- **Day count conventions:** 5 (ACT/365, ACT/360, ACT/ACT, 30/360, 30E/360)

---

## 🛠️ Herramientas y Utilidades

### Scripts Ejecutables
| Archivo | Propósito | Uso |
|---------|-----------|-----|
| [niif_cli.py](niif_cli.py) | CLI principal | `python niif_cli.py --help` |
| [test_complete.py](test_complete.py) | Tests completos | `python test_complete.py` |
| [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py) | Demo reportes | `python ejemplo_reportes_rapido.py` |

### Archivos de Configuración
| Archivo | Propósito |
|---------|-----------|
| `niif_config.json` | Configuración personalizada (crear manualmente) |
| `.venv/` | Entorno virtual de Python |

---

## 📞 Soporte y Contacto

### Documentación Adicional
- Issues reportados: Ver logs del sistema
- Preguntas frecuentes: Ver ejemplos en carpeta raíz
- Contribuciones: Ver LICENSE

### Recursos
- Python Version: 3.8+
- Licencia: MIT
- Estado: Producción (v0.2.1)

---

## 🎯 Próximos Pasos Sugeridos

1. **Primera vez usando el paquete:**
   - Lee [INSTALL_V2.md](INSTALL_V2.md)
   - Ejecuta `python test_complete.py`
   - Prueba `python ejemplo_reportes_rapido.py`

2. **Quiero aprender todas las funcionalidades:**
   - Lee [FEATURES_V2.md](FEATURES_V2.md)
   - Ejecuta `python ejemplo_avanzado.py`
   - Experimenta con [niif_cli.py](niif_cli.py)

3. **Quiero usar en producción:**
   - Lee [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md)
   - Configura logging y excepciones
   - Crea `niif_config.json` para tu ambiente

4. **Necesito generar reportes:**
   - Lee [README_REPORTES.md](README_REPORTES.md)
   - Ejecuta [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py)
   - Adapta el código a tu cartera

---

## 📝 Notas Importantes

### Dependencias Opcionales
- **requests:** Requerido para APIs (BCRA, Yahoo Finance)
  - Sin instalar: Usa datos sintéticos automáticamente
  - Instalar: `pip install requests`

- **reportlab:** Requerido para PDFs profesionales
  - Sin instalar: Genera reportes de texto (.txt)
  - Instalar: `pip install reportlab`

### Compatibilidad
- Windows: ✅ 100% compatible (caracteres ASCII)
- Linux: ✅ Compatible
- macOS: ✅ Compatible
- Python: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13

---

## 🔖 Marcadores Útiles

**Documentación Principal:**
- [FEATURES_V2.md](FEATURES_V2.md) ⭐ - Tu mejor amigo
- [README_REPORTES.md](README_REPORTES.md) ⭐ - Para reportes
- [MEJORAS_ROBUSTEZ.md](MEJORAS_ROBUSTEZ.md) ⭐ - Para producción

**Ejemplos Prácticos:**
- [ejemplo_reportes_rapido.py](ejemplo_reportes_rapido.py) ⭐ - Rápido y efectivo
- [ejemplo_avanzado.py](ejemplo_avanzado.py) ⭐ - Completo
- [ejemplo_cli_usage.md](ejemplo_cli_usage.md) ⭐ - Automatización

**Para Referencia:**
- [README.md](README.md) - Documentación base (inglés)
- [CHANGELOG_V2.md](CHANGELOG_V2.md) - Resumen de cambios

---

**Última actualización:** 31/12/2025  
**Versión del paquete:** 0.2.1  
**Estado:** Estable y listo para producción ✅

---

*Este índice te permite acceder rápidamente a cualquier parte de la documentación. Guárdalo como referencia principal.*
