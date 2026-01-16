# 📊 Guía de Propiedades @property en Clases de Bonos

**Versión:** 0.2.2  
**Fecha:** 31 de Diciembre, 2025  
**Estado:** Implementado y Testeado ✅

---

## 🎯 Introducción

Todas las clases de bonos (`FixedRateBond`, `InflationLinkedBond`, `DualBond`) ahora incluyen propiedades calculadas mediante decoradores `@property` que permiten acceder fácilmente a métricas financieras importantes sin necesidad de llamar métodos explícitos.

**✅ Todas las propiedades han sido probadas y funcionan correctamente**

---

## 🔧 Configuración Inicial

Antes de usar las propiedades calculadas, debes configurar el contexto del bono:

### 1. Configurar Información de Compra

```python
bono.set_purchase_info(
    purchase_date='2024-06-15',  # Fecha de adquisición
    purchase_price=0.98           # Precio como % del nominal (98%)
)
```

### 2. Configurar Contexto de Valuación

```python
bono.set_valuation_context(
    valuation_date='2025-03-15',   # Fecha de valuación
    market_provider=market,         # Proveedor de datos
    market_price=1.05               # Precio de mercado (105%)
)
```

---

## 📋 Catálogo Completo de Propiedades

### Grupo 1: Propiedades de Acceso (Read-Only)

Acceso directo a atributos configurados previamente.

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| `purchase_date` | `Optional[date]` | Fecha de compra del bono |
| `purchase_price` | `Optional[float]` | Precio de compra como % del nominal |
| `valuation_date` | `Optional[date]` | Fecha de valuación actual |
| `market_price` | `Optional[float]` | Precio de mercado como % del nominal |
| `valor_nominal` | `float` | Valor nominal del bono |

**Ejemplo:**
```python
print(f"Comprado el {bono.purchase_date} a {bono.purchase_price:.2%}")
print(f"Valor nominal: ${bono.valor_nominal:,.2f}")
```

---

### Grupo 2: Valores Calculados

Valores monetarios derivados de precios y nominal.

#### `valor_compra` → `Optional[float]`

Monto total pagado en la compra (nominal × precio_compra).

```python
# Ejemplo: Bono de $100,000 comprado a 98%
print(f"Pagué: ${bono.valor_compra:,.2f}")  # $98,000.00
```

**Requisitos:** `purchase_price` debe estar configurado  
**Retorna:** `None` si falta información

---

#### `valor_mercado` → `Optional[float]`

Valor de mercado actual (nominal × precio_mercado).

```python
# Ejemplo: Bono cotiza a 105%
print(f"Vale hoy: ${bono.valor_mercado:,.2f}")  # $105,000.00
```

**Requisitos:** `market_price` debe estar configurado  
**Retorna:** `None` si falta información

---

#### `valor_contable` → `Optional[float]`

Valor contable aproximado según costo amortizado (NIIF 9 simplificado).

Usa amortización lineal de prima/descuento entre compra y vencimiento.

```python
print(f"Valor contable: ${bono.valor_contable:,.2f}")
```

**Requisitos:** 
- `purchase_date` y `purchase_price` configurados
- `valuation_date` configurado

**Nota:** Para cálculo preciso usar `AmortizationSchedule`

---

#### `valor_tecnico` → `Optional[float]`

Valor presente neto de flujos futuros descontados a TIR de mercado.

```python
print(f"Valor técnico: ${bono.valor_tecnico:,.2f}")
```

**Requisitos:**
- `valuation_date` y `market_provider` configurados
- Debe poder calcular `tir_mercado`

---

### Grupo 3: Tasas de Retorno

Tasas internas de retorno calculadas con XIRR.

#### `tir_compra` → `Optional[float]`

TIR al momento de compra. Tasa que hace que el VPN de flujos futuros desde la compra iguale el precio pagado.

```python
# Retorna valor anualizado (ej: 0.1523 = 15.23%)
if bono.tir_compra:
    print(f"TIR de compra: {bono.tir_compra:.2%}")
```

**Requisitos:**
- `purchase_date`, `purchase_price` configurados
- `market_provider` configurado

**Algoritmo:** Usa `math_engine.xirr()` con flujos desde compra

---

#### `tir_mercado` → `Optional[float]`

TIR actual de mercado. Tasa implícita en el precio de mercado actual.

```python
if bono.tir_mercado:
    print(f"Rendimiento de mercado: {bono.tir_mercado:.2%}")
```

**Requisitos:**
- `valuation_date`, `market_price` configurados
- `market_provider` configurado

---

### Grupo 4: Devengamiento

Cálculo de intereses acumulados.

#### `intereses_devengados` → `Optional[float]`

Intereses acumulados desde el último pago hasta la fecha de valuación.

```python
print(f"Intereses corridos: ${bono.intereses_devengados:,.2f}")
```

**Cálculo:**
```python
# Fracción del cupón actual devengada
intereses = nominal × tasa × year_fraction(ultimo_pago, fecha_valuacion)
```

**Requisitos:** `valuation_date` configurado

---

#### `devengamiento_diario` → `Optional[float]`

Interés que se acumula por cada día calendario en el período actual.

```python
diario = bono.devengamiento_diario
print(f"Devenga ${diario:,.2f} por día")
```

**Cálculo:**
```python
cupon_periodo = nominal × tasa × year_fraction(periodo)
devengamiento_diario = cupon_periodo / dias_del_periodo
```

**Requisitos:** `valuation_date` y `market_provider` configurados

---

### Grupo 5: Información Temporal

Métricas relacionadas con el tiempo.

#### `duracion_dias` → `Optional[int]`

Días calendario desde la valuación hasta el vencimiento.

```python
dias = bono.duracion_dias
print(f"Vence en {dias:,} días")
```

**Retorna:** `0` si ya venció, `None` si no hay `valuation_date`

---

#### `proxima_fecha_pago` → `Optional[date]`

Primera fecha de pago posterior a la fecha de valuación.

```python
proxima = bono.proxima_fecha_pago
print(f"Próximo cupón: {proxima}")
```

**Retorna:** `None` si no hay más pagos

---

#### `cantidad_pagos_futuros` → `Optional[int]`

Número total de pagos pendientes.

```python
n = bono.cantidad_pagos_futuros
print(f"Quedan {n} pagos")
```

---

## 💡 Casos de Uso Comunes

### Caso 1: Análisis de P&L (Profit & Loss)

```python
# Configurar bono
bono.set_purchase_info(date(2024, 6, 1), 0.96)
bono.set_valuation_context(date(2025, 3, 15), market, 1.08)

# Calcular resultados
ganancia_capital = bono.valor_mercado - bono.valor_compra
intereses = bono.intereses_devengados
ganancia_total = ganancia_capital + intereses
retorno = ganancia_total / bono.valor_compra

print(f"P&L Resumen:")
print(f"  Ganancia Capital:  ${ganancia_capital:>12,.2f}")
print(f"  Intereses:         ${intereses:>12,.2f}")
print(f"  Total:             ${ganancia_total:>12,.2f}")
print(f"  Retorno:           {retorno:>12.2%}")
```

---

### Caso 2: Comparación de Rendimientos

```python
# Múltiples bonos
bonos = [bono1, bono2, bono3]

print(f"{'Bono':<20} {'TIR Compra':>12} {'TIR Mercado':>12} {'Spread':>12}")
print("-" * 60)

for nombre, bono in bonos:
    tir_c = bono.tir_compra or 0
    tir_m = bono.tir_mercado or 0
    spread = tir_c - tir_m
    
    print(f"{nombre:<20} {tir_c:>11.2%} {tir_m:>11.2%} {spread:>11.2%}")
```

---

### Caso 3: Tracking de Valor Contable

```python
# Evolución del valor contable vs mercado
fechas = pd.date_range('2024-06-01', '2025-12-31', freq='MS')

data = []
for fecha in fechas:
    bono.set_valuation_context(fecha, market, precio_de_mercado[fecha])
    
    data.append({
        'fecha': fecha,
        'contable': bono.valor_contable,
        'mercado': bono.valor_mercado,
        'diferencia': bono.valor_mercado - bono.valor_contable
    })

df = pd.DataFrame(data)
print(df)
```

---

### Caso 4: Proyección de Devengamiento

```python
# Calcular intereses a devengar en próximos N días
dias_proyeccion = 30
devengamiento_total = bono.devengamiento_diario * dias_proyeccion

print(f"Devengamiento proyectado ({dias_proyeccion} días):")
print(f"  Diario:  ${bono.devengamiento_diario:,.2f}")
print(f"  Total:   ${devengamiento_total:,.2f}")
```

---

### Caso 5: Dashboard de Cartera

```python
def mostrar_dashboard(cartera_bonos):
    """
    Muestra dashboard con métricas de toda la cartera.
    
    Args:
        cartera_bonos: Lista de tuplas (nombre, bono, cantidad)
    """
    print("=" * 100)
    print(f"{'DASHBOARD DE CARTERA':^100}")
    print("=" * 100)
    
    # Encabezados
    print(f"{'Bono':<20} {'Nominal':>12} {'Compra':>12} {'Mercado':>12} "
          f"{'P&L':>12} {'TIR':>8} {'Dias':>6}")
    print("-" * 100)
    
    # Totales
    total_compra = 0
    total_mercado = 0
    total_devengado = 0
    
    # Por bono
    for nombre, bono, cantidad in cartera_bonos:
        compra = bono.valor_compra * cantidad / bono.nominal
        mercado = bono.valor_mercado * cantidad / bono.nominal
        ganancia = mercado - compra if compra and mercado else 0
        tir = bono.tir_mercado or 0
        dias = bono.duracion_dias or 0
        
        print(f"{nombre:<20} ${cantidad:>10,.0f} ${compra:>10,.0f} "
              f"${mercado:>10,.0f} ${ganancia:>10,.0f} {tir:>7.2%} {dias:>5,}")
        
        total_compra += compra
        total_mercado += mercado
        total_devengado += bono.intereses_devengados * cantidad / bono.nominal
    
    # Totales
    print("-" * 100)
    ganancia_total = total_mercado - total_compra
    retorno = ganancia_total / total_compra if total_compra else 0
    
    print(f"{'TOTAL':<20} {'':<12} ${total_compra:>10,.0f} "
          f"${total_mercado:>10,.0f} ${ganancia_total:>10,.0f} {retorno:>7.2%}")
    
    print()
    print(f"Intereses devengados totales: ${total_devengado:,.2f}")
    print("=" * 100)


# Uso
cartera = [
    ('BONO FIJO 15%', bono1, 500_000),
    ('BONO CER + 5%', bono2, 300_000),
    ('BONO DUAL 3%', bono3, 200_000)
]

mostrar_dashboard(cartera)
```

---

## ⚠️ Consideraciones Importantes

### 1. Manejo de `None`

Todas las propiedades calculadas pueden retornar `None` si falta información:

```python
# ✅ CORRECTO - Verificar None
if bono.tir_mercado is not None:
    print(f"TIR: {bono.tir_mercado:.2%}")
else:
    print("TIR no disponible")

# ❌ INCORRECTO - Puede causar TypeError
print(f"TIR: {bono.tir_mercado:.2%}")  # Error si es None
```

### 2. Dependencias entre Propiedades

Algunas propiedades dependen de otras:

```python
# valor_tecnico requiere tir_mercado
# tir_mercado requiere market_price y valuation_date
# Por lo tanto, valor_tecnico requiere configuración completa

# Orden recomendado:
bono.set_purchase_info(...)      # Primero
bono.set_valuation_context(...)  # Segundo
# Ahora todas las propiedades están disponibles
```

### 3. Precisión de `valor_contable`

La propiedad `valor_contable` usa **amortización lineal** como aproximación:

```python
# Para valuación contable precisa (NIIF 9):
from niif_valuation import AmortizationSchedule

schedule = AmortizationSchedule(
    bond=bono,
    market_provider=market,
    acquisition_date=bono.purchase_date,
    acquisition_price=bono.purchase_price,
    valuation_date=bono.valuation_date
)

valor_contable_preciso = schedule.get_amortized_cost()
```

### 4. Costo Computacional

Algunas propiedades recalculan valores en cada acceso:

```python
# ❌ Ineficiente - Calcula TIR 3 veces
for i in range(1000):
    tir = bono.tir_mercado

# ✅ Eficiente - Calcula TIR 1 vez
tir = bono.tir_mercado
for i in range(1000):
    usar(tir)
```

### 5. Bonos con Ajuste por Índices

Para bonos CER/USD, las propiedades consideran el ajuste:

```python
# InflationLinkedBond - Los flujos ya incluyen CER
bono_cer = InflationLinkedBond(...)
bono_cer.set_valuation_context(...)

# tir_mercado refleja rendimiento REAL (por encima de inflación)
print(f"TIR real: {bono_cer.tir_mercado:.2%}")
```

---

## 🔍 Debugging y Troubleshooting

### Problema: Propiedad retorna `None`

```python
# Verificar configuración
print(f"Purchase date: {bono.purchase_date}")
print(f"Purchase price: {bono.purchase_price}")
print(f"Valuation date: {bono.valuation_date}")
print(f"Market price: {bono.market_price}")
print(f"Market provider: {bono._market_provider}")

# Identificar qué falta
if bono.tir_mercado is None:
    if bono.valuation_date is None:
        print("Falta: valuation_date")
    if bono.market_price is None:
        print("Falta: market_price")
    if bono._market_provider is None:
        print("Falta: market_provider")
```

### Problema: TIR no converge

```python
# El cálculo de XIRR puede fallar si:
# 1. Precio muy alejado del valor razonable
# 2. Pocos flujos futuros
# 3. Todos los flujos tienen el mismo signo

try:
    tir = bono.tir_mercado
    if tir is None:
        print("TIR no pudo calcularse")
except Exception as e:
    print(f"Error calculando TIR: {e}")
```

---

## 📚 Ejemplos Completos

Ver archivo: [`ejemplo_properties.py`](ejemplo_properties.py)

Contiene 5 ejemplos completos:
1. Bono tasa fija con todas las propiedades
2. Bono CER con ajuste por inflación
3. Comparación de múltiples bonos
4. Tracking temporal de evolución
5. Lista completa de todos los @property

---

## 🎓 Resumen de Beneficios

### Antes (sin @property)

```python
# Código verbose y repetitivo
valor_compra = bono.nominal * precio_compra
valor_mercado = bono.nominal * precio_mercado
ganancia = valor_mercado - valor_compra

# Calcular TIR manualmente
flujos_df = bono.generate_cash_flows(market, fecha)
fechas = [fecha] + flujos_df['date'].tolist()
montos = [-valor_mercado] + flujos_df['total'].tolist()
tir = math_engine.xirr(montos, fechas)
```

### Ahora (con @property)

```python
# Código limpio y expresivo
ganancia = bono.valor_mercado - bono.valor_compra
tir = bono.tir_mercado

# ¡Mucho más legible!
```

### Ventajas

✅ **Claridad:** Código más legible y pythónico  
✅ **Menos errores:** Lógica encapsulada y testeada  
✅ **Mantenibilidad:** Cambios centralizados  
✅ **Consistencia:** Mismo cálculo en todo el código  
✅ **Productividad:** Menos líneas de código

---

**Última actualización:** 31/12/2025  
**Versión:** 0.2.2  
**Archivo de ejemplo:** [ejemplo_properties.py](ejemplo_properties.py)
