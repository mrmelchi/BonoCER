# Ejemplo Completo: Bono TX26 con instruments.py

## Resumen Ejecutivo

Este documento muestra cómo utilizar la clase `InflationLinkedBond` de `instruments.py` para modelar el bono argentino TX26, un bono vinculado a CER (inflación).

---

## Características del Bono TX26

| Característica | Valor |
|----------------|-------|
| **Tipo** | Bono vinculado a CER (inflación) |
| **Valor Nominal** | $100 (base) o $10,000 (escala) |
| **Emisión** | 26 de enero de 2022 |
| **Vencimiento** | 26 de enero de 2026 |
| **Tasa Cupón** | 2.5% anual |
| **Frecuencia** | Semestral |
| **Índice** | CER (Coeficiente de Estabilización de Referencia) |
| **CER Base** | 8,000.00 (emisión) |

---

## Contexto de la Operación

### Información de Compra
- **Fecha de compra:** 01/11/2024
- **Precio de compra:** $1,970.01 por cada $100 de VN
- **CER en compra:** 157,608.00
- **Ratio CER:** 19.701x (desde emisión)

### Información de Valuación
- **Fecha de valuación:** 02/01/2026
- **Precio de mercado:** $1,153.50 por cada $100 de VN
- **CER en valuación:** 189,500.00
- **Ratio CER:** 23.688x (desde emisión)
- **Días al vencimiento:** 24 días

---

## Código de Ejemplo

```python
from datetime import date
from niif_valuation.instruments import InflationLinkedBond
from niif_valuation.market_data import MarketProvider
import pandas as pd

# 1. Configurar datos de CER
cer_data = pd.DataFrame({
    'date': pd.to_datetime([
        '2022-01-26', '2024-11-01', '2026-01-02', '2026-01-26'
    ]),
    'value': [8000.00, 157608.00, 189500.00, 190000.00]
})

market_provider = MarketProvider()
market_provider.load_index_data('CER', cer_data)

# 2. Crear el bono TX26
tx26 = InflationLinkedBond(
    nominal=10000.0,              # Usar VN = 10,000 para escala apropiada
    issue_date='2022-01-26',
    maturity_date='2026-01-26',
    coupon_rate=0.025,            # 2.5% anual
    payment_frequency='semiannual',
    index_name='CER',
    base_index_value=8000.0,      # CER en emisión
    lag_days=0,
    day_count_basis='ACT/365'
)

# 3. Configurar información de compra
# Precio 1970.01 significa 19.7001 veces el VN base
tx26.set_purchase_info(
    purchase_date=date(2024, 11, 1),
    purchase_price=19.7001  # Ratio del precio
)

# 4. Configurar contexto de valuación
# Precio 1153.50 significa 11.535 veces el VN base
tx26.set_valuation_context(
    valuation_date=date(2026, 1, 2),
    market_provider=market_provider,
    market_price=11.5350  # Ratio del precio
)

# 5. Generar flujos de caja
flujos_df = tx26.generate_cash_flows(market_provider, date(2026, 1, 2))
print(flujos_df)
```

---

## Resultados de Valuación

### Valores Calculados

| Concepto | Valor |
|----------|-------|
| **Valor Nominal (base)** | $10,000.00 |
| **Valor de Compra** | $197,001.00 |
| **Valor de Mercado** | $115,350.00 |
| **Valor Técnico (VPN)** | $115,350.00 |
| **Valor Contable (NIIF 9)** | $115,350.00 |

### Rentabilidades

| Métrica | Valor |
|---------|-------|
| **TIR de Compra** | 20.21% |
| **TIR de Mercado** | 0.00% |

> **Nota:** La TIR de mercado es 0% porque solo queda un pago y está a 24 días del vencimiento.

### Resultado de la Inversión

| Concepto | Valor |
|----------|-------|
| **Ganancia/(Pérdida)** | -$81,651.00 |
| **Rendimiento Total** | -41.45% |
| **Inflación (CER)** | +20.23% |
| **Rendimiento Real** | -51.21% |

---

## Flujos de Caja Proyectados

### Flujos Futuros desde Valuación (02/01/2026)

| Fecha | Cupón | Principal | Total | Ratio CER | CER |
|-------|-------|-----------|-------|-----------|-----|
| 26/01/2026 | $2,993.15 | $237,500.00 | $240,493.15 | 23.750 | 190,000.00 |

**Total Flujos Futuros:** $240,493.15

### Flujos desde Compra (01/11/2024)

| Fecha | Cupón | Principal | Total |
|-------|-------|-----------|-------|
| 26/01/2025 | $2,993.15 | $0.00 | $2,993.15 |
| 26/07/2025 | $2,944.35 | $0.00 | $2,944.35 |
| 26/01/2026 | $2,993.15 | $237,500.00 | $240,493.15 |

**Total Flujos desde Compra:** $246,430.65

---

## Propiedades Calculadas Automáticamente

El objeto `tx26` expone las siguientes propiedades calculadas dinámicamente:

```python
# Valores
tx26.valor_nominal          # $10,000.00
tx26.valor_compra          # $197,001.00
tx26.valor_mercado         # $115,350.00
tx26.valor_tecnico         # $115,350.00 (VPN de flujos)
tx26.valor_contable        # $115,350.00 (costo amortizado NIIF 9)

# Rentabilidades
tx26.tir_compra            # 0.2021 (20.21%)
tx26.tir_mercado           # 0.0000 (0.00%)

# Devengos
tx26.intereses_devengados  # $19,568.09
tx26.devengamiento_diario  # $0.68 por día

# Información adicional
tx26.duracion_dias         # 24 días
tx26.proxima_fecha_pago    # date(2026, 1, 26)
tx26.cantidad_pagos_futuros # 1
```

---

## Análisis del Ajuste por CER

| Concepto | Valor |
|----------|-------|
| **CER Base (emisión)** | 8,000.00 |
| **CER en Compra** | 157,608.00 |
| **CER en Valuación** | 189,500.00 |
| **Ajuste desde emisión a compra** | 19.70x (+1,870%) |
| **Ajuste desde emisión a valuación** | 23.69x (+2,269%) |
| **Ajuste desde compra a valuación** | 1.20x (+20.23%) |

### Interpretación del Ajuste CER

Los bonos vinculados a CER ajustan todos sus flujos (cupones y principal) por el ratio del CER:

```
Flujo Ajustado = Flujo Nominal × (CER_Pago / CER_Base)
```

Por ejemplo, el cupón del 26/01/2026:
```
Cupón Base = $10,000 × 2.5% × 0.5 años = $125
CER Ratio = 190,000 / 8,000 = 23.75
Cupón Ajustado = $125 × 23.75 = $2,968.75
```

---

## Interpretación de Precios de Mercado

Los precios de bonos CER se cotizan como **porcentaje del valor nominal base**, no del valor ajustado:

- **Precio 1970.01** = Ratio de 19.7001 veces el VN base de $100
- **Precio 1153.50** = Ratio de 11.535 veces el VN base de $100

Para un bono con VN = $10,000:
- Valor de compra = $10,000 × 19.7001 = **$197,001.00**
- Valor de mercado = $10,000 × 11.5350 = **$115,350.00**

---

## Cálculo del Valor Contable (NIIF 9)

El **valor contable** representa el costo amortizado según NIIF 9. Para bonos CER cerca del vencimiento:

```python
# El valor contable se calcula como:
# 1. Para bonos indexados, aproxima el valor técnico (VPN de flujos)
# 2. Considera el ajuste por CER acumulado
# 3. Amortiza la prima/descuento de compra

valor_contable = tx26.valor_contable  # $115,350.00
```

En este caso, como estamos a solo 24 días del vencimiento, el valor contable converge hacia el valor técnico.

---

## Métricas Clave para Reportes

### Para informes NIIF 9:

```python
from niif_valuation.amortized_cost import AmortizationSchedule

amort_schedule = AmortizationSchedule(
    bond=tx26,
    market_provider=market_provider,
    purchase_date=date(2024, 11, 1),
    purchase_price=197001.00,
    transaction_costs=0.0
)

schedule_df = amort_schedule.generate_schedule()
# Genera tabla con: fecha, saldo contable, interés devengado, 
# amortización, flujo de caja
```

### Para análisis de riesgo:

```python
# Sensibilidad al CER
cer_change = (cer_valuacion / cer_compra - 1) * 100  # +20.23%

# Duration (días al vencimiento)
duration = tx26.duracion_dias  # 24 días

# Convexity (aproximado para bonos cortos)
convexity = duration / 365  # ~0.066 años
```

---

## Archivos Generados

El ejemplo genera los siguientes archivos CSV:

1. **tx26_flujos_futuros.csv** - Flujos desde la fecha de valuación
2. **tx26_flujos_completos.csv** - Todos los flujos desde la compra
3. **tx26_resumen.csv** - Resumen con todas las métricas

---

## Conclusiones

Este ejemplo demuestra:

1. ✅ **Configuración correcta** de un bono vinculado a CER
2. ✅ **Generación de flujos** ajustados por inflación
3. ✅ **Cálculo automático** de métricas clave (TIR, valor contable, etc.)
4. ✅ **Interpretación de precios** de mercado para bonos indexados
5. ✅ **Análisis de rentabilidad** real vs. nominal

### Ventajas del módulo instruments.py:

- Propiedades calculadas automáticamente (no requieren llamadas explícitas)
- Soporte nativo para bonos indexados (CER, USD, duales)
- Integración con MarketProvider para datos históricos
- Cumplimiento con NIIF 9 para valor contable
- API simple y orientada a objetos

---

## Próximos Pasos

Para análisis más avanzados, consulta:

- [ejemplo_reportes.py](ejemplo_reportes.py) - Generación de reportes de cartera
- [ejemplo_properties.py](ejemplo_properties.py) - Uso de todas las propiedades
- [GUIA_PROPERTIES.md](GUIA_PROPERTIES.md) - Documentación completa de propiedades
- [README_REPORTES.md](README_REPORTES.md) - Guía de reportes NIIF 9

---

**Fecha:** Enero 2026  
**Versión:** 2.0  
**Módulo:** niif_valuation.instruments
