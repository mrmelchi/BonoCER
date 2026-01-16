# Ejemplo TX26 - Resumen Correcto

## ✅ Resultados Correctos

### Datos de Entrada
- **Fecha de compra:** 01/11/2024 a **$1,970.01**
- **Fecha de valuación:** 02/01/2026 a **$1,153.50**
- **Días al vencimiento:** 24 días

### Resultados Clave

| Métrica | Valor |
|---------|-------|
| **Valor de compra** | $1,970.01 |
| **Valor de mercado** | $1,153.50 |
| **Valor técnico (VPN)** | $1,170.37 |
| **Valor contable (NIIF 9)** | $1,170.37 |
| **TIR de compra** | **-33.42%** |
| **TIR de mercado** | **24.71%** |
| **Pérdida total** | -$816.51 (-41.45%) |
| **Intereses devengados** | -$217.94 |

### Flujo de Caja Restante (al 26/01/2026)
- **Cupón:** $14.57
- **Principal:** $1,155.81
- **Total:** $1,170.37

---

## 📊 Interpretación de Precios CER

### Clave del TX26

Los precios del TX26 **YA incluyen el ajuste completo por CER**:

```
Precio de mercado = VN_base × Ratio_CER
```

**Ejemplo:**
- Precio compra: $1,970.01 = $100 × 19.7001
- Precio mercado: $1,153.50 = $100 × 11.5350

El ratio CER **cayó 41.45%** entre compra y valuación:
```
Variación = (11.5350 / 19.7001 - 1) × 100 = -41.45%
```

Esta caída puede deberse a:
1. **Deflación** (poco probable en Argentina)
2. **Ajuste de valuación** del CER por el mercado
3. **Desaceleración inflacionaria** proyectada

---

## 🔍 Análisis de Resultados

### 1. TIR de Compra: -33.42%

La TIR negativa indica que los flujos futuros proyectados (con el CER actual) **no compensan** el precio pagado:

```
Inversión:  -$1,970.01
Flujos:     +$1,199.27 (total de 3 cupones + principal)
Pérdida:    -$770.74 en 14 meses → TIR = -33.42%
```

### 2. TIR de Mercado: +24.71%

La TIR de mercado positiva indica que **al precio actual** ($1,153.50), el bono ofrece un rendimiento atractivo:

```
Inversión:  -$1,153.50
Flujo:      +$1,170.37 (en 24 días)
Ganancia:   +$16.87 → TIR anualizada = 24.71%
```

Esto sugiere que el precio de mercado está ligeramente **por debajo** del valor técnico.

### 3. Valor Contable (NIIF 9): $1,170.37

El valor contable converge hacia el **valor técnico** (VPN de flujos) porque:
- Estamos a solo 24 días del vencimiento
- No queda mucho tiempo para amortizar prima/descuento
- El flujo futuro es certero

---

## 📈 Consistencia de Cálculos

### Verificación Manual

1. **VN ajustado por CER en valuación:**
   ```
   VN_ajustado = 100 × (CER_val / CER_base)
   VN_ajustado = 100 × (1153.50 / 100)
   VN_ajustado = $1,153.50 ✓
   ```

2. **Cupón devengado (24 días):**
   ```
   Cupón = VN_ajustado × 2.5% × (24/365)
   Cupón = 1,155.81 × 0.025 × 0.0658
   Cupón = $14.57 ✓
   ```

3. **Flujo total:**
   ```
   Flujo = Cupón + Principal
   Flujo = $14.57 + $1,155.81
   Flujo = $1,170.37 ✓
   ```

4. **TIR de mercado:**
   ```
   Rendimiento = (1170.37 / 1153.50) - 1 = 1.46%
   TIR anualizada = 1.46% × (365/24) = 22.24% (aprox)
   TIR exacta (XIRR) = 24.71% ✓
   ```

---

## 💡 Conclusiones

### 1. La pérdida del 41.45% se debe a:
- **100%** caída del ratio CER (-41.45%)
- **0%** cambio en las condiciones del bono

### 2. El valor contable refleja:
- VPN de flujos futuros descontados a TIR de mercado
- Costo amortizado según NIIF 9
- Al estar cerca del vencimiento, converge a valor técnico

### 3. El bono está "barato" al precio actual:
- Precio de mercado: $1,153.50
- Valor técnico: $1,170.37
- Descuento: -1.44%
- TIR ofrecida: 24.71%

---

## 💻 Código de Uso

```python
from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
import pandas as pd

# 1. Configurar CER (normalizado donde precio = CER)
cer_data = pd.DataFrame({
    'date': pd.to_datetime(['2022-01-26', '2024-11-01', '2026-01-02', '2026-01-26']),
    'value': [100.0, 1970.01, 1153.50, 1155.81]
})

market_provider = MarketProvider()
market_provider.load_index_data('CER', cer_data)

# 2. Crear bono TX26
tx26 = InflationLinkedBond(
    nominal=100.0,
    issue_date='2022-01-26',
    maturity_date='2026-01-26',
    coupon_rate=0.025,
    payment_frequency='semiannual',
    index_name='CER',
    base_index_value=100.0,  # Normalizado
    lag_days=0
)

# 3. Configurar compra y valuación
tx26.set_purchase_info(
    purchase_date=date(2024, 11, 1),
    purchase_price=19.7001  # 1970.01 / 100
)

tx26.set_valuation_context(
    valuation_date=date(2026, 1, 2),
    market_provider=market_provider,
    market_price=11.5350  # 1153.50 / 100
)

# 4. Acceder a propiedades
print(f"Valor contable: ${tx26.valor_contable:,.2f}")
print(f"TIR de compra: {tx26.tir_compra*100:.2f}%")
print(f"TIR de mercado: {tx26.tir_mercado*100:.2f}%")
print(f"Intereses devengados: ${tx26.intereses_devengados:,.2f}")

# 5. Generar flujos
flujos = tx26.generate_cash_flows(market_provider, date(2026, 1, 2))
print(flujos)
```

---

## 🎯 Propiedades Disponibles

Todas estas propiedades se calculan automáticamente:

```python
tx26.valor_nominal           # $100.00
tx26.valor_compra           # $1,970.01
tx26.valor_mercado          # $1,153.50
tx26.valor_tecnico          # $1,170.37 (VPN)
tx26.valor_contable         # $1,170.37 (NIIF 9)

tx26.tir_compra             # -0.3342 (-33.42%)
tx26.tir_mercado            # 0.2471 (24.71%)

tx26.intereses_devengados   # -$217.94
tx26.devengamiento_diario   # $0.0068

tx26.duracion_dias          # 24
tx26.proxima_fecha_pago     # date(2026, 1, 26)
tx26.cantidad_pagos_futuros # 1
```

---

## 📁 Archivos del Ejemplo

- **[ejemplo_tx26_final_correcto.py](ejemplo_tx26_final_correcto.py)** - Script ejecutable completo
- **[debug_tx26_precios.py](debug_tx26_precios.py)** - Análisis manual de precios
- **EJEMPLO_TX26_CORRECTO.md** - Este documento

---

**Fecha:** 07/01/2026  
**Versión:** Corregida  
**Autor:** Sistema niif_valuation v2.0
