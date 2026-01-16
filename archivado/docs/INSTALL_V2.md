# Guía de Instalación - NIIF Valuation v0.2.0

## Instalación Rápida

### Instalación Básica

Instala el paquete con las dependencias mínimas:

```bash
pip install -e .
```

Esto instala:
- pandas
- numpy
- scipy
- openpyxl

### Instalación Completa (Recomendada)

Para usar todas las funcionalidades (APIs + PDFs):

```bash
pip install -e ".[full]"
```

### Instalaciones Parciales

Solo para conexión a APIs:
```bash
pip install -e ".[api]"
```

Solo para generación de PDFs:
```bash
pip install -e ".[pdf]"
```

Para desarrollo:
```bash
pip install -e ".[dev,full]"
```

## Verificación de Instalación

Ejecuta los tests completos:

```bash
python test_complete.py
```

Salida esperada:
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

## Ejemplos de Uso

### Ejemplos Básicos
```bash
python main.py
```

### Ejemplos de Calendario
```bash
python ejemplo_calendars.py
```

### Ejemplos Avanzados (APIs, Reportes, Amortización)
```bash
python ejemplo_avanzado.py
```

## Dependencias Opcionales

### requests (Para APIs)
**¿Qué habilita?**
- Conexión a BCRA API (CER, USD Oficial)
- Conexión a Yahoo Finance (precios de bonos)
- Actualización automática de datos de mercado

**Si no está instalado:**
- Se generan datos sintéticos automáticamente
- El paquete funciona completamente, pero sin datos reales

**Instalación:**
```bash
pip install requests
```

### reportlab (Para PDFs)
**¿Qué habilita?**
- Generación de reportes en PDF profesionales
- Formato con tablas y estilos

**Si no está instalado:**
- Se genera reporte de texto como alternativa
- Los reportes en Excel funcionan normalmente

**Instalación:**
```bash
pip install reportlab
```

## Funcionalidades por Versión

### v0.1.0 (Funcionalidades Básicas)
✅ Gestión de calendarios (días hábiles, feriados)
✅ Proveedor de datos de mercado con lookback
✅ Motor matemático (XIRR, XNPV, convenciones)
✅ Bonos: Tasa fija, CER, USD, Dual
✅ Cronogramas de amortización NIIF 9

### v0.2.0 (Nuevas Funcionalidades)
✅ **Tests completos** con indicadores [OK]
✅ **Conexión a APIs** (BCRA, Yahoo Finance)
✅ **Bonos amortizables** (alemán, francés, personalizado)
✅ **Reportes** (Excel multi-hoja, PDF profesional)
✅ **Cartera** (multi-posición con P&L y TIR)

## Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'niif_valuation'"

Solución:
```bash
cd "c:\Users\Usuario\Python Folder"
pip install -e .
```

### Aviso: "AVISO: Error al conectar con BCRA API"

**Causa:** 
- No tienes `requests` instalado
- O la API no está disponible

**Solución:**
```bash
pip install requests
```

El paquete funciona igual, generando datos sintéticos automáticamente.

### Aviso: "No se pudo generar PDF (requiere reportlab)"

**Causa:** 
- No tienes `reportlab` instalado

**Solución:**
```bash
pip install reportlab
```

Se genera un reporte de texto como alternativa.

## Verificar Versión Instalada

```bash
python -c "import niif_valuation; print(niif_valuation.__version__)"
```

Debe mostrar: `0.2.0`

## Desinstalación

```bash
pip uninstall niif-valuation
```

## Soporte

Para más información sobre las nuevas funcionalidades, consulta:
- `FEATURES_V2.md` - Documentación detallada de v0.2.0
- `README.md` - Documentación general del paquete
- `ejemplo_avanzado.py` - Ejemplos completos de uso
