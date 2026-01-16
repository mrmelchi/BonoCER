# CAMBIOS IMPLEMENTADOS: Tenencia y Arquitectura de Clases

## Fecha: 09/01/2026

## Resumen
Se refactorizó completamente la arquitectura de bonos CER para:
1. Agregar soporte para **tenencia** (valor nominal)
2. Definir **flujos como atributos de clase** (no como parámetros)
3. Crear **clase base BondCER** para reutilización

---

## 1. PROBLEMA IDENTIFICADO

### Tenencia (Valor Nominal)
- **Antes**: Todos los cálculos asumían VN=100
- **Problema**: En la realidad, un inversor puede comprar VN=250, VN=500, VN=1000, etc.
- **Impacto**: 
  - Inversión real = precio × (tenencia/100)
  - Flujos reales = flujos_base × (tenencia/100)

### Flujos como Parámetro
- **Antes**: Usuario debía pasar `flujos_base` en cada instanciación
- **Problema**: Los flujos de TX26 son siempre los mismos, repetir código
- **Riesgo**: Errores al copiar/pegar flujos incorrectos

---

## 2. SOLUCIÓN IMPLEMENTADA

### Arquitectura Nueva

```
BondCER (clase base abstracta)
├── Atributos de clase:
│   ├── FLUJOS_BASE = []        # Definir en subclase
│   ├── FECHA_EMISION = None    # Definir en subclase
│   └── CER_EMISION = None      # Opcional
│
├── Atributos de instancia:
│   ├── tenencia: float         # NUEVO! VN real del bono
│   ├── fecha_compra: date
│   ├── fecha_reporte: date
│   ├── precio_compra: float    # Por VN=100
│   ├── precio_mercado: float   # Por VN=100
│   ├── df_cer: DataFrame
│   └── calendar_manager: CalendarManager
│
└── Propiedades calculadas:
    ├── factor_tenencia → tenencia/100
    ├── inversion_real → precio_compra × factor_tenencia
    ├── valor_mercado_real → precio_mercado × factor_tenencia
    └── flujos_actualizados → flujos_base × factor_tenencia

BondTX26 (hereda de BondCER)
├── FECHA_EMISION = date(2020, 9, 4)
├── CER_EMISION = 22.5440
└── FLUJOS_BASE = [
    {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
    {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
    {'fecha': date(2025, 11, 10), 'monto': 20.60333333},
    {'fecha': date(2026, 5, 11), 'monto': 20.40222222},
    {'fecha': date(2026, 11, 9), 'monto': 20.19777778}
]
```

---

## 3. CAMBIOS EN LA API

### Antes (V2)
```python
flujos_base = [
    {'fecha': date(2024, 11, 11), 'monto': 21.01111111},
    {'fecha': date(2025, 5, 9), 'monto': 20.79111111},
    # ... más flujos
]

bond = BondTX26(
    fecha_emision=date(2020, 9, 4),
    fecha_compra=date(2024, 11, 1),
    fecha_reporte=date(2026, 1, 2),
    precio_compra=1970.01,        # ¿Por cuánto VN?
    precio_mercado=1153.50,       # ¿Por cuánto VN?
    flujos_base=flujos_base,      # Usuario debe proveer
    df_cer=df_cer,
    calendar_manager=calendar_manager,
    cer_emision_manual=22.5440    # Redundante
)

# ¿Cuánto invirtió realmente? ¿VN=100 o más?
# ¿Cuánto cobrará en flujos?
```

### Ahora (V3)
```python
bond = BondTX26(
    tenencia=500,                 # NUEVO! VN real del bono
    fecha_compra=date(2024, 11, 1),
    fecha_reporte=date(2026, 1, 2),
    precio_compra=1970.01,        # CLARAMENTE por VN=100
    precio_mercado=1153.50,       # CLARAMENTE por VN=100
    df_cer=df_cer,
    calendar_manager=calendar_manager
)

# Todo es explícito:
print(f"Inversión real: ${bond.inversion_real:,.2f}")  # = 1970.01 × 5 = $9,850.05
print(f"Primer flujo:   ${bond.flujos_actualizados_reporte[0]['monto_actualizado']:,.2f}")
# = flujo_base × 5
```

---

## 4. VENTAJAS DE LA NUEVA ARQUITECTURA

### ✅ Claridad
- **Precios**: Siempre por VN=100 (convención de mercado)
- **Tenencia**: Explícita como parámetro
- **Valores reales**: Propiedades `inversion_real`, `valor_mercado_real`

### ✅ Menos código
```python
# Antes: 15 líneas para definir flujos en cada script
flujos_base = [...]

# Ahora: 0 líneas, los flujos están en la clase
```

### ✅ Mantenibilidad
- Un solo lugar para corregir flujos de TX26
- Fácil agregar nuevas especies: `class BondTX28(BondCER)`

### ✅ Escalabilidad
```python
# VN=100
bond1 = BondTX26(tenencia=100, ...)  # Inversión = $1,970.01

# VN=500
bond2 = BondTX26(tenencia=500, ...)  # Inversión = $9,850.05

# Todo escala linealmente, TIRs son iguales
assert bond1.tir_compra == bond2.tir_compra  # ✓
```

### ✅ Corrección
- Los flujos ahora reflejan la tenencia real
- Las inversiones reflejan el VN real
- Los portafolios suman correctamente valores reales

---

## 5. IMPACTO EN CÁLCULOS

### TIRs
**No cambian** porque son relativas:
```python
# VN=100: Inversión $1,970, Flujos $21.01, $20.79...
# TIR = 11.66%

# VN=500: Inversión $9,850, Flujos $105.05, $103.95...
# TIR = 11.66% (igual porque el ratio es el mismo)
```

### Valores Contables
**Escalan linealmente**:
```python
# VN=100: VC = $1,126.61
# VN=500: VC = $5,633.05 = $1,126.61 × 5
```

### Portafolios
**Consolidan correctamente**:
```python
bond1 = BondTX26(tenencia=100, ...)  # VC = $1,126.61
bond2 = BondTX26(tenencia=250, ...)  # VC = $2,816.53

portafolio = bond1 + bond2
# VC total = $3,943.14 ✓ (suma correcta)
```

---

## 6. RETROCOMPATIBILIDAD

⚠️ **BREAKING CHANGE**: La API cambió

### Migración necesaria:

```python
# ANTES (V2)
bond = BondTX26(
    fecha_emision=date(2020, 9, 4),
    flujos_base=flujos_base,
    cer_emision_manual=22.5440,
    ...
)

# AHORA (V3)
bond = BondTX26(
    tenencia=100,  # NUEVO parámetro requerido
    # fecha_emision → removido (está en clase)
    # flujos_base → removido (están en clase)
    # cer_emision_manual → removido (está en clase)
    ...
)
```

---

## 7. NUEVAS PROPIEDADES

### Clase BondCER (base)
- `factor_tenencia` → tenencia/100
- `inversion_real` → precio_compra × factor_tenencia
- `valor_mercado_real` → precio_mercado × factor_tenencia

### Actualización de propiedades existentes
Todas las propiedades ahora usan valores reales (con tenencia):
- `flujos_actualizados_compra` → flujos × factor_tenencia
- `flujos_actualizados_reporte` → flujos × factor_tenencia
- `flujos_cobrados_reporte` → flujos × factor_tenencia
- `valor_contable` → VP × factor_tenencia
- `ganancia_perdida` → con valores reales

---

## 8. ARCHIVOS MODIFICADOS

### Core
1. **bond_tx26.py** (~750 líneas)
   - Nueva clase `BondCER` (base abstracta)
   - `BondTX26` ahora hereda de `BondCER`
   - Atributos de clase: `FLUJOS_BASE`, `FECHA_EMISION`, `CER_EMISION`
   - Nuevo parámetro: `tenencia`
   - Nuevas propiedades: `factor_tenencia`, `inversion_real`, `valor_mercado_real`
   - Todos los cálculos actualizados para usar tenencia

### Ejemplos Actualizados
2. **ejemplo_portafolio_add.py**
   - Uso de nuevo API con `tenencia=100`
   - Muestra valores reales vs valores por VN=100

### Ejemplos Nuevos
3. **ejemplo_tenencias.py** (NUEVO)
   - Demuestra cómo usar diferentes tenencias
   - Compara VN=100, VN=250, VN=500, VN=1000
   - Muestra escalamiento lineal
   - Portafolio con tenencias mixtas

---

## 9. PRUEBAS REALIZADAS

### ✅ Ejemplo con VN=100
```
Bono 1 - VN=100
  Inversión real:     $1,970.01
  TIR de compra:      11.6620%
  Valor contable:     $1,126.61
  
Bono 2 - VN=100
  Inversión real:     $1,641.57
  TIR de compra:      8.0963%
  Valor contable:     $1,148.60

Portafolio:
  TIR de compra:      9.8546%  ✓ (EXACTO como antes)
```

### ✅ Escalamiento lineal verificado
```
VN      Inversión        VC              TIR
100     $1,970.01       $1,126.61       11.6620%
250     $4,925.03       $2,816.53       11.6620%
500     $9,850.05       $5,633.05       11.6620%
1000    $19,700.10      $11,266.10      11.6620%
```

---

## 10. PRÓXIMOS PASOS

### Pendiente para siguiente sesión:
1. ✅ Crear `BondTX28` con datos reales del usuario
2. ✅ Agregar TX28 al portafolio con TX26
3. ✅ Verificar consolidación de flujos multi-especies

### Futuras mejoras sugeridas:
- Agregar validación de tenencia > 0
- Agregar método `from_market_quote()` para crear desde cotización
- Agregar serialización a JSON/pickle
- Agregar comparación `__eq__` entre bonos

---

## 11. DOCUMENTACIÓN TÉCNICA

### Convenciones:
- **Precios**: SIEMPRE por VN=100 (estándar de mercado)
- **Tenencia**: Valor nominal real del bono
- **Flujos base**: Por VN=100 (en atributos de clase)
- **Flujos reales**: Escalados por factor_tenencia

### Fórmulas clave:
```
factor_tenencia = tenencia / 100

inversion_real = precio_compra × factor_tenencia

flujo_real = flujo_base × factor_tenencia

valor_contable_real = Σ VP(flujos_reales)

TIR: invariante a tenencia (es un ratio)
```

---

## CONCLUSIÓN

La refactorización logra:
1. ✅ Soporte completo para tenencias (VN) diferentes
2. ✅ Arquitectura más limpia con herencia
3. ✅ Flujos definidos como atributos de clase
4. ✅ API más simple y menos propensa a errores
5. ✅ Resultados exactos preservados (9.8546% vs esperado 9.85%)
6. ✅ Base sólida para agregar nuevas especies (TX28, TX30, etc.)

**Estado**: ✅ COMPLETADO Y VERIFICADO
**Próxima sesión**: Agregar BondTX28 con datos reales del usuario
