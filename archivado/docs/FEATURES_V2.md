# NIIF Valuation v0.2.0 - Nuevas Funcionalidades

## 📋 Resumen de Mejoras

La versión 0.2.0 introduce **4 mejoras importantes** para entornos de producción:

1. ✅ **Tests Mejorados**: Tests completos con indicadores "[OK]"
2. 🌐 **Automatización de Datos**: Conexión a APIs reales (BCRA, Yahoo Finance)
3. 📊 **Reportes Profesionales**: Generación de informes en Excel y PDF
4. 💰 **Bonos Amortizables**: Implementación de amortizaciones parciales de capital

---

## 1. Tests Completos

### Descripción
Suite de tests ampliada que verifica todas las funcionalidades del paquete, incluyendo los nuevos módulos.

### Uso
```bash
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

## 2. Automatización de Datos con APIs

### Módulo: `api_connectors.py`

Permite conectar automáticamente con APIs reales para obtener datos de mercado:

- **BCRA API**: Series de CER y USD Oficial
- **Yahoo Finance**: Precios de bonos y acciones

### Clases Principales

#### `BCRAConnector`
Conecta con la API del Banco Central de la República Argentina.

```python
from niif_valuation import BCRAConnector
from datetime import date

# Crear conector
bcra = BCRAConnector()

# Obtener serie de CER
cer_data = bcra.get_cer_series(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)

# Obtener USD Oficial
usd_data = bcra.get_usd_oficial_series(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)
```

#### `YahooFinanceConnector`
Descarga precios de bonos desde Yahoo Finance.

```python
from niif_valuation import YahooFinanceConnector
from datetime import date

yahoo = YahooFinanceConnector()

# Obtener histórico de un ticker
prices = yahoo.get_ticker_history(
    ticker='GGAL.BA',  # Acción de Galicia
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)
```

#### `APIMarketProvider`
Integra ambas APIs en un único proveedor de mercado.

```python
from niif_valuation import APIMarketProvider
from datetime import date

# Crear proveedor
api_provider = APIMarketProvider(use_real_api=True)

# Cargar datos automáticamente
api_provider.load_cer_from_bcra(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)

api_provider.load_usd_from_bcra(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)

# Cargar precio de un bono desde Yahoo
api_provider.load_bond_from_yahoo(
    ticker='AY24.BA',
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)

# Obtener último valor
ultimo_cer = api_provider.get_latest_value('CER')
ultimo_usd = api_provider.get_latest_value('USD_OFICIAL')
```

### Mecanismo de Fallback
Si la API no está disponible o falta la librería `requests`, el sistema genera automáticamente datos sintéticos:

```python
# Intenta conectar con API real
# Si falla, genera datos sintéticos automáticamente
api_provider = APIMarketProvider(use_real_api=True)
api_provider.load_cer_from_bcra(start_date, end_date)
# ✓ Siempre retorna datos (reales o sintéticos)
```

### Instalación de Dependencias
```bash
pip install requests
```

---

## 3. Generador de Reportes

### Módulo: `reports.py`

Genera informes profesionales de carteras de bonos en múltiples formatos.

### Clase Principal: `PortfolioReporter`

#### Crear y Agregar Posiciones

```python
from niif_valuation import (
    PortfolioReporter, 
    FixedRateBond,
    CalendarManager,
    MarketProvider
)
from datetime import date

# Crear calendario y datos de mercado
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

# Crear bono
bono = FixedRateBond(
    nominal=100_000.0,
    issue_date='2024-01-01',
    maturity_date='2025-12-01',
    coupon_rate=0.15,
    payment_frequency='semiannual',
    calendar_manager=calendar
)

# Crear reporte
reporter = PortfolioReporter()

# Agregar posición
reporter.add_position(
    bond_name='BONO NACIONAL 15%',
    bond=bono,
    quantity=500_000,  # VN total
    purchase_price=0.98,  # Precio de compra (% del nominal)
    purchase_date=date(2024, 6, 15),
    market_provider=market,
    current_market_price=1.05  # Precio actual de mercado
)
```

#### Generar Resumen de Cartera

```python
# DataFrame con resumen de todas las posiciones
summary = reporter.generate_summary_df()
print(summary)
```

**Columnas del resumen:**
- Bono: Nombre del instrumento
- Cantidad (VN): Valor nominal total
- Precio Compra: Precio de adquisición
- Inversión Total: Costo total de la posición
- Precio Mercado: Precio actual
- Valor Mercado: Valor de mercado actual
- Ganancia/Pérdida: P&L de la posición
- Retorno %: Rentabilidad porcentual
- TIR: Tasa Interna de Retorno
- Flujos Futuros: Total de flujos pendientes

#### Cronograma de Flujos de Caja

```python
# DataFrame con flujos proyectados por fecha
cash_flow_schedule = reporter.generate_cash_flow_schedule()
print(cash_flow_schedule)
```

Muestra los flujos de caja futuros consolidados de toda la cartera, con columnas por cada bono.

#### Exportar a Excel

```python
# Genera archivo Excel con múltiples hojas
reporter.export_to_excel('mi_cartera.xlsx')
```

**Estructura del archivo:**
- **Hoja 1 - Resumen Cartera**: Resumen de todas las posiciones
- **Hoja 2 - Flujos de Caja**: Cronograma consolidado de flujos
- **Hoja 3 - Detalle [Bono]**: Flujos detallados de cada bono individual

#### Exportar a PDF

```python
# Genera reporte profesional en PDF
reporter.export_to_pdf('mi_cartera.pdf')
```

**Contenido del PDF:**
- Portada con fecha y totales
- Tabla de resumen de cartera
- Cronograma de flujos de caja
- Detalle de flujos por bono

### Dependencias Opcionales

Para generar PDFs:
```bash
pip install reportlab
```

Si `reportlab` no está instalado, el sistema genera un reporte de texto como fallback.

---

## 4. Bonos con Amortización Parcial

### Módulo: `amortizing_bonds.py`

Implementa bonos que devuelven el capital en cuotas (amortización parcial).

### Métodos de Amortización

#### 1. Sistema Alemán (Amortización Constante)

Capital devuelto en partes iguales. Los intereses disminuyen con cada pago.

```python
from niif_valuation import AmortizingBond, CalendarManager

calendar = CalendarManager()

bono = AmortizingBond(
    nominal=100_000.0,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,  # 10% anual
    payment_frequency='quarterly',
    amortization_method='constant',  # Sistema alemán
    calendar_manager=calendar
)

# Ver cronograma de amortización
schedule = bono.get_amortization_schedule()
print(schedule)
```

**Ejemplo de cronograma:**
```
payment_number        date  amortization_pct  amortization_amount
1           2024-04-01              25.0%           25,000.00
2           2024-07-01              25.0%           25,000.00
3           2024-10-01              25.0%           25,000.00
4           2025-01-01              25.0%           25,000.00
```

#### 2. Sistema Francés (Cuota Fija)

Pago total constante. La proporción entre interés y capital varía.

```python
bono_frances = AmortizingBond(
    nominal=100_000.0,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,
    payment_frequency='quarterly',
    amortization_method='french',  # Sistema francés
    calendar_manager=calendar
)

# Genera pagos totales más uniformes
cash_flows = bono_frances.generate_cash_flows(market, '2024-01-15')
print(cash_flows[['date', 'coupon', 'principal', 'total']])
```

#### 3. Cronograma Personalizado

Amortización definida por el usuario.

```python
# Definir % de amortización por período
# Deben sumar 100%
custom_schedule = [
    0.10,  # 10% en primer pago
    0.20,  # 20% en segundo pago
    0.30,  # 30% en tercer pago
    0.40   # 40% en último pago
]

bono_custom = AmortizingBond(
    nominal=100_000.0,
    issue_date='2024-01-01',
    maturity_date='2025-01-01',
    coupon_rate=0.10,
    payment_frequency='quarterly',
    amortization_method='custom',
    amortization_schedule=custom_schedule,
    calendar_manager=calendar
)
```

### Bonos Amortizables + CER

Combina amortización de capital con ajuste por inflación.

```python
from niif_valuation import InflationLinkedAmortizingBond

bono_cer_amort = InflationLinkedAmortizingBond(
    nominal=100_000.0,
    issue_date='2024-01-01',
    maturity_date='2024-12-01',
    coupon_rate=0.03,  # 3% + CER
    payment_frequency='quarterly',
    amortization_method='constant',
    index_name='CER',
    calendar_manager=calendar,
    lag_days=10,
    lag_type='business'
)

# Genera flujos ajustados por CER
cash_flows = bono_cer_amort.generate_cash_flows(market, '2024-01-15')
print(cash_flows[['date', 'coupon', 'principal', 'index_ratio', 'total']])
```

### Características de los Flujos

Todos los bonos amortizables generan flujos con:
- `outstanding_balance_start`: Saldo de capital al inicio del período
- `outstanding_balance_end`: Saldo de capital al final del período
- `principal`: Monto de capital amortizado en el período

```python
# Ver evolución del saldo de capital
cash_flows = bono.generate_cash_flows(market, '2024-01-15')
print(cash_flows[['date', 'outstanding_balance_start', 'principal', 'outstanding_balance_end']])
```

---

## Ejemplo Completo Integrado

```python
from datetime import date
from niif_valuation import (
    CalendarManager,
    APIMarketProvider,
    AmortizingBond,
    FixedRateBond,
    PortfolioReporter
)

# 1. Cargar datos desde APIs
print("Cargando datos de mercado...")
calendar = CalendarManager()
api_provider = APIMarketProvider(use_real_api=True)

api_provider.load_cer_from_bcra(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31)
)

# 2. Crear bonos amortizables
print("Creando bonos...")
bono1 = FixedRateBond(
    nominal=100_000.0,
    issue_date='2024-06-01',
    maturity_date='2025-12-01',
    coupon_rate=0.15,
    payment_frequency='semiannual',
    calendar_manager=calendar
)

bono2 = AmortizingBond(
    nominal=100_000.0,
    issue_date='2024-06-01',
    maturity_date='2025-12-01',
    coupon_rate=0.12,
    payment_frequency='quarterly',
    amortization_method='constant',
    calendar_manager=calendar
)

# 3. Construir cartera
print("Construyendo cartera...")
reporter = PortfolioReporter()

# Exportar API data a MarketProvider
market = api_provider.export_to_market_provider()

reporter.add_position(
    bond_name='BONO FIJO 15%',
    bond=bono1,
    quantity=500_000,
    purchase_price=0.98,
    purchase_date=date(2024, 6, 15),
    market_provider=market,
    current_market_price=1.05
)

reporter.add_position(
    bond_name='BONO AMORT 12%',
    bond=bono2,
    quantity=300_000,
    purchase_price=1.00,
    purchase_date=date(2024, 6, 15),
    market_provider=market,
    current_market_price=1.02
)

# 4. Generar reportes
print("Generando reportes...")
summary = reporter.generate_summary_df()
print(summary)

reporter.export_to_excel('cartera_completa.xlsx')
reporter.export_to_pdf('cartera_completa.pdf')

print("¡Proceso completo!")
```

---

## Ejecución de Ejemplos

### Tests Completos
```bash
python test_complete.py
```

### Ejemplos Avanzados
```bash
python ejemplo_avanzado.py
```

Este script interactivo muestra:
- Conexión a APIs con fallback
- Creación de bonos amortizables
- Bonos amortizables + CER
- Generación de reportes
- Comparación de métodos de amortización

---

## Instalación Completa

Para usar todas las funcionalidades:

```bash
# Dependencias básicas (obligatorias)
pip install pandas numpy scipy openpyxl

# Dependencias opcionales
pip install requests      # Para APIs (BCRA, Yahoo)
pip install reportlab     # Para PDFs

# O todas juntas
pip install pandas numpy scipy openpyxl requests reportlab
```

---

## Notas Importantes

### APIs Reales vs. Sintéticas

- Si `requests` no está instalado o la API falla, se generan datos sintéticos automáticamente
- Los datos sintéticos permiten probar el paquete sin conectividad
- En producción, instalar `requests` para datos reales

### Reportes PDF

- Si `reportlab` no está instalado, se genera un reporte de texto como alternativa
- Para reportes profesionales en PDF, instalar `reportlab`

### Windows Compatibility

- Todos los mensajes usan caracteres ASCII ([OK], [ERROR])
- Sin problemas de encoding en consolas de Windows

---

## Licencia

MIT License - Ver archivo LICENSE para más detalles
