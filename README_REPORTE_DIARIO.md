# Reporte diario (Bonos CER)

Este flujo genera el Excel `portfolio_BonCER_DDMMYY.xlsx` a partir de:

- Definiciones *inamovibles* de bonos (cronograma de flujos) en un Excel (`.xlsx`).
- Lotes (tenencias, compras y ventas) en el mismo Excel (`.xlsx`).
- Precios de mercado diarios en un Excel (`.xlsx`).
- CER (se obtiene desde BCRA dentro del script) + calendario de feriados.

## Ejecutar con los ejemplos

Instalar dependencias (una sola vez):

```bash
pip install -r requirements.txt
```

Nota: la carpeta `archivado/` contiene ejemplos y scripts viejos (no requeridos para ejecutar el reporte diario).

1) Config: `portfolio_config_example.xlsx`
2) Precios: `precios_mercado_example_010126.xlsx`

Comando:

```bash
python reporte_diario.py --fecha-reporte 2026-01-01 --config portfolio_config_example.xlsx --precios precios_mercado_example_010126.xlsx
```

Salida esperada:

- `portfolio_BonCER_010126.xlsx`

Nota: si cambiás `--fecha-reporte`, asegurate de usar un archivo de precios que tenga esa fecha (o anteriores; el script usa el último precio disponible <= fecha).

## Formato del Excel de precios

Archivo: `precios_mercado_example_010126.xlsx`

Columnas requeridas (en la primera hoja del workbook):

- `fecha`: `YYYY-MM-DD`
- `ticker`: especie (se normaliza a mayúsculas)
- `precio_mercado`: precio *dirty* por VN=100

El loader es tolerante a variantes comunes de nombres de columnas (por ejemplo `date` en lugar de `fecha`, o `precio` en lugar de `precio_mercado`).

## Formato del Excel de configuración

Archivo: `portfolio_config_example.xlsx`

Este formato se administra con el módulo `config_excel_io.py` (import/export y validaciones básicas).

Estructura por hojas (sheets):

- `bonos`: definición estática por ticker.
	- Columnas típicas: `ticker`, `fecha_emision`, `cer_emision`, `dia_pago_programado`, `tasa_interes_anual`, `metodo_calculo_renta`.
- `flujos`: flujos por ticker (por VN=100).
	- Columnas: `ticker`, `fecha`, `monto`.
- `amortizaciones`: amortizaciones por ticker (por VN=100).
	- Columnas: `ticker`, `fecha`, `amortizacion`.
- `lotes`: posiciones (compras) por ID.
	- Columnas: `id`, `ticker`, `fecha_compra`, `precio_compra`, `tenencia`.
- `ventas` (opcional): ventas por lote.
	- Columnas: `lote_id`, `fecha`, `vn`, `precio_venta`.
- `meta` (opcional): claves generales.
	- Ejemplo: `day_count_basis`.
- `feriados` (opcional): feriados (una columna `fecha`).

Requisitos mínimos:

- Para que un ticker sea valorizable, debe estar definido por:
	- `bonos` (campos estáticos), y
	- `flujos` (cronograma de flujos).
- Para que un lote aparezca, debe existir en `lotes` y su `ticker` debe tener definición en las hojas del bono.

## Nota sobre CER / flujos futuros

Para valuación a `fecha_reporte`, los flujos futuros se actualizan con el CER fijado a la fecha de reporte (lag T-10 hábiles), de forma consistente con el Excel de referencia.

## Tratamiento de ventas (devengamiento MTD)

El campo **Devengamiento Mes en Curso** (MTD) contempla ventas parciales o totales dentro del mes calendario del reporte.

Definición de ventana MTD:

- El cálculo se realiza **desde el 1° día del mes calendario de `fecha_reporte`** (inclusive)
	**hasta `fecha_reporte`**.

Regla general (por lote):

- Se parte el mes en segmentos por cada venta.
- Para cada segmento, se calcula devengo contable con la **tenencia vigente** en ese tramo.
- En la fecha de venta se suma el **resultado de la venta** contra el valor contable.

Formalmente, para una venta con VN vendido $VN_v$ y precio de venta $P_v$ (por VN=100):

$$\text{Resultado venta} = (P_v - VC_{\text{venta}}) \cdot (VN_v/100)$$

Donde $VC_{\text{venta}}$ es el valor contable por VN=100 calculado a la fecha de la venta.

### Venta total

- Desde la fecha de venta en adelante, el lote **no aparece** en el reporte (tenencia 0).
- Aun así, su efecto MTD queda incorporado vía:
	- devengo hasta el día anterior a la venta (con la tenencia previa)
	- + resultado de la venta

### Venta parcial

- La tenencia se reduce desde la fecha de venta.
- El MTD queda como:
	- devengo desde inicio de mes hasta el día anterior a la venta (tenencia previa)
	- + resultado de la venta por el VN vendido
	- + devengo desde la fecha de venta hasta `fecha_reporte` (tenencia remanente)

### Ventas fuera del mes

- Ventas anteriores al inicio del mes ya están reflejadas en la tenencia inicial del mes.
- Ventas posteriores a `fecha_reporte` se ignoran (todavía no ocurrieron).

## Notas de consistencia de datos

- **Precios por VN=100**: `precio_compra`, `precio_mercado` y `precio_venta` se cargan como precio *dirty* por VN=100.
	Si se cargan por VN=1, las TIR pueden quedar extremas o no converger.
- **Tickers**: se normalizan a mayúsculas, pero **no** se convierten letras a números (por ejemplo, `TZXO6` es un ticker válido).
