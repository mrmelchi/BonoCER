# check_tir_portafolio.py

Script utilitario para validar rápidamente, desde el Excel generado por el reporte diario, las TIR del **portafolio total** (fila **Totales**).

## ¿Qué hace?

- Abre un archivo Excel del reporte diario.
- Lee la hoja `Reporte Diario`.
- Busca la fila cuyo `Ticker` sea `Totales`.
- Imprime:
  - `TIR Mercado (Totales)`
  - `TIR de compra (Totales)`

Esto es útil para comparar dos reportes (por ejemplo “original” vs “recalibrado”) sin tener que abrir Excel.

## Requisitos

- Python con `pandas` + `openpyxl` instalados (ya están en el entorno típico de este repo).

## Uso

Desde la carpeta del proyecto:

- Usar el archivo por defecto:

  `python check_tir_portafolio.py`

- Pasar el Excel a analizar:

  `python check_tir_portafolio.py portfolio_BonCER_010126.xlsx`

- Comparar dos reportes (ejemplo en PowerShell):

  `python check_tir_portafolio.py portfolio_BonCER_010126.xlsx`

  `python check_tir_portafolio.py portfolio_BonCER_010126_recalibrado.xlsx`

## Supuestos sobre el Excel

El reporte generado por `reporte_diario.py` aplica estilo insertando 2 filas arriba (título + meta). Por eso el script lee con:

- `pd.read_excel(..., header=2)`

Que equivale a “usar la fila 3 (1-indexed) como encabezado”.

Si tu archivo no tiene ese formato:

1. Abrí el Excel.
2. Ubicá la fila donde están los encabezados (por ejemplo `Ticker`, `VN`, `TIR Mercado`, etc.).
3. Ajustá el valor de `header` en el script.

## Mensajes de error comunes

- `No encontré fila Totales`
  - El reporte no tiene la fila `Totales` (o la columna `Ticker` tiene otro nombre).
  - Verificá que estás leyendo la hoja `Reporte Diario` y que el encabezado se interpretó bien (ver sección anterior).

## Salida esperada

Ejemplo:

- `TIR Mercado (Totales): 0.07516`
- `TIR de compra (Totales): 0.05322`
