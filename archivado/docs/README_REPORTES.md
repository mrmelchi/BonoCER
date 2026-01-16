# 📊 Ejemplo de Uso: Generador de Reportes

## Archivos de Ejemplo

### 1. `ejemplo_reportes_rapido.py` ⚡ (Recomendado)
**Ejemplo rápido y directo** - Ejecuta en 5 segundos.

```bash
python ejemplo_reportes_rapido.py
```

**Genera:**
- ✅ `mi_cartera.xlsx` - Reporte Excel completo
- ✅ `mi_cartera.pdf` - Reporte PDF profesional (o .txt si falta reportlab)

**Salida:**
- Resumen de cartera con P&L y TIR
- Cronograma de flujos futuros
- 3 posiciones de ejemplo

---

### 2. `ejemplo_reportes.py` 📖 (Explicativo)
**Ejemplo detallado** con pausas interactivas para entender cada paso.

```bash
python ejemplo_reportes.py
```

**Genera:**
- ✅ `cartera_ejemplo.xlsx` - Reporte completo
- ✅ `cartera_ejemplo.pdf` - Reporte PDF
- ✅ `resumen_simple.xlsx` - Ejemplo de export manual

**Incluye:**
- 4 tipos de bonos (Fijo, CER, Dual, Amortizable)
- Explicaciones paso a paso
- Ejemplos adicionales

---

## Estructura del Reporte Excel

### 📄 Hoja 1: "Resumen Cartera"
Información consolidada de todas las posiciones:

| Columna | Descripción |
|---------|-------------|
| Bono | Nombre del instrumento |
| Cantidad (VN) | Valor nominal total invertido |
| Precio Compra | Precio de adquisición (% del nominal) |
| Inversión Total | Costo total de la posición |
| Precio Mercado | Precio actual de mercado |
| Valor Mercado | Valor de mercado actual |
| Ganancia/Pérdida | P&L de la posición |
| Retorno % | Rentabilidad porcentual |
| TIR | Tasa Interna de Retorno (Yield to Maturity) |
| Flujos Futuros | Total de flujos pendientes |

### 📄 Hoja 2: "Flujos de Caja"
Cronograma consolidado con columnas:
- `date` - Fecha de pago
- Una columna por cada bono con los flujos
- `Total` - Suma de flujos en esa fecha

### 📄 Hojas 3+: "Detalle [NombreBono]"
Detalle completo de flujos por cada bono individual:
- `date` - Fecha de pago
- `coupon` - Intereses
- `principal` - Amortización de capital (si aplica)
- `index_ratio` - Ratio de ajuste (CER/USD si aplica)
- `total` - Flujo total
- `amount_scaled` - Flujo ajustado por cantidad

---

## Estructura del Reporte PDF

1. **Portada**
   - Título del reporte
   - Fecha de generación
   - Totales de cartera

2. **Resumen de Cartera**
   - Tabla con todas las posiciones
   - Métricas por bono

3. **Cronograma de Flujos**
   - Tabla consolidada de pagos futuros
   - Total por fecha

4. **Detalle por Bono**
   - Sección individual para cada posición
   - Flujos detallados

---

## Código Mínimo

```python
from datetime import date
from niif_valuation import (
    CalendarManager, MarketProvider, PortfolioReporter, FixedRateBond
)

# 1. Configurar
calendar = CalendarManager()
market = MarketProvider(calendar_manager=calendar)

# 2. Crear bono
bono = FixedRateBond(
    nominal=100_000,
    issue_date='2024-01-01',
    maturity_date='2025-12-01',
    coupon_rate=0.15,
    payment_frequency='semiannual',
    calendar_manager=calendar
)

# 3. Crear reporte y agregar posición
reporter = PortfolioReporter()
reporter.add_position(
    bond_name='MI BONO 15%',
    bond=bono,
    quantity=100_000,              # VN total
    purchase_price=0.98,           # Comprado al 98%
    purchase_date=date(2024, 6, 1),
    market_provider=market,
    current_market_price=1.05      # Ahora cotiza al 105%
)

# 4. Ver resumen en pantalla
summary = reporter.generate_summary_df()
print(summary)

# 5. Exportar reportes
reporter.export_to_excel('reporte.xlsx')
reporter.export_to_pdf('reporte.pdf')
```

---

## Métodos Principales

### `PortfolioReporter.add_position()`
Agrega un bono a la cartera.

**Parámetros:**
- `bond_name` (str): Nombre descriptivo
- `bond` (Bond): Instancia del bono
- `quantity` (float): Valor nominal total invertido
- `purchase_price` (float): Precio de compra (% del nominal, ej: 0.98 = 98%)
- `purchase_date` (date): Fecha de adquisición
- `market_provider` (MarketProvider): Proveedor de datos
- `current_market_price` (float): Precio actual de mercado

**Calcula automáticamente:**
- Inversión total
- Valor de mercado actual
- P&L (Ganancia/Pérdida)
- Retorno porcentual
- TIR (Yield to Maturity)
- Flujos de caja futuros

---

### `PortfolioReporter.generate_summary_df()`
Retorna DataFrame con resumen de todas las posiciones.

```python
summary = reporter.generate_summary_df()
print(summary)

# También puedes exportarlo manualmente
summary.to_excel('solo_resumen.xlsx', index=False)
```

---

### `PortfolioReporter.generate_cash_flow_schedule()`
Retorna DataFrame con flujos consolidados por fecha.

```python
schedule = reporter.generate_cash_flow_schedule()
print(schedule.head(10))  # Próximos 10 flujos

# Total de flujos futuros
total = schedule['Total'].sum()
print(f"Total a cobrar: ${total:,.2f}")
```

---

### `PortfolioReporter.export_to_excel(filename)`
Genera archivo Excel multi-hoja.

```python
reporter.export_to_excel('mi_reporte.xlsx')
```

**Estructura:**
- Hoja 1: Resumen Cartera
- Hoja 2: Flujos de Caja
- Hojas 3+: Detalle por cada bono

---

### `PortfolioReporter.export_to_pdf(filename)`
Genera reporte PDF profesional.

```python
reporter.export_to_pdf('mi_reporte.pdf')
```

**Requiere:** `pip install reportlab`

**Si no está instalado:** Genera archivo .txt como alternativa

---

## Casos de Uso

### 💼 Caso 1: Cartera Personal
```python
# Agregar tus bonos reales
reporter.add_position('AY24', bono_ay24, 100_000, 0.95, ...)
reporter.add_position('AL30', bono_al30, 200_000, 0.88, ...)

# Ver P&L total
summary = reporter.generate_summary_df()
total_pnl = summary['Ganancia/Pérdida'].sum()
```

### 💰 Caso 2: Valuación de Cartera Institucional
```python
# Múltiples posiciones
for bono_info in lista_bonos:
    reporter.add_position(...)

# Export para reportes regulatorios
reporter.export_to_excel(f'cartera_{fecha_corte}.xlsx')
reporter.export_to_pdf(f'reporte_mensual_{mes}.pdf')
```

### 📈 Caso 3: Análisis de Rendimientos
```python
# Comparar TIR de diferentes bonos
summary = reporter.generate_summary_df()
mejor_bono = summary.loc[summary['TIR'].idxmax()]
print(f"Mejor rendimiento: {mejor_bono['Bono']} - TIR: {mejor_bono['TIR']:.2%}")
```

### 💸 Caso 4: Proyección de Flujos
```python
# Ver cuánto cobrarás próximamente
schedule = reporter.generate_cash_flow_schedule()

# Flujos del próximo trimestre
proximo_trimestre = schedule[schedule['date'] <= '2025-03-31']
total = proximo_trimestre['Total'].sum()
print(f"A cobrar en Q1: ${total:,.2f}")
```

---

## Solución de Problemas

### ⚠️ Error: "Invalid character / found in sheet title"
**Solucionado en v0.2.0** - Los nombres de hojas ahora limpian caracteres inválidos automáticamente.

### ⚠️ Aviso: "reportlab no está instalado"
**Solución:**
```bash
pip install reportlab
```

**Alternativa:** El sistema genera reporte de texto (.txt) automáticamente.

### ⚠️ Excel no muestra bien los números
**Solución:** Usa formato personalizado en Excel:
- Selecciona columnas de montos → Formato → Número → 2 decimales
- Selecciona columnas de % → Formato → Porcentaje → 2 decimales

---

## Archivos Generados en los Ejemplos

Después de ejecutar `ejemplo_reportes_rapido.py`:
- ✅ `mi_cartera.xlsx` (9-10 KB)
- ✅ `mi_cartera.pdf` o `mi_cartera.txt` (5-15 KB)

Después de ejecutar `ejemplo_reportes.py`:
- ✅ `cartera_ejemplo.xlsx`
- ✅ `cartera_ejemplo.pdf`
- ✅ `resumen_simple.xlsx`

---

## Próximos Pasos

1. **Ejecuta el ejemplo rápido:**
   ```bash
   python ejemplo_reportes_rapido.py
   ```

2. **Abre el Excel generado:**
   - Revisa las 3 hojas
   - Analiza los totales
   - Verifica los flujos

3. **Adapta a tus datos:**
   - Copia el código mínimo
   - Reemplaza con tus bonos
   - Ajusta precios y cantidades

4. **Integra en tu workflow:**
   - Genera reportes automáticamente
   - Programa exports periódicos
   - Comparte con tu equipo

---

## Documentación Adicional

- [FEATURES_V2.md](FEATURES_V2.md) - Documentación completa de v0.2.0
- [ejemplo_avanzado.py](ejemplo_avanzado.py) - Ejemplos de todas las funcionalidades
- [test_complete.py](test_complete.py) - Tests completos del paquete

---

**¿Preguntas?** Revisa la documentación o ejecuta los ejemplos incluidos.
