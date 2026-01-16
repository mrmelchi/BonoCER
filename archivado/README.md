# Archivado

Esta carpeta contiene material que **no es necesario** para ejecutar el reporte diario.

Incluye:
- `scripts/`: ejemplos, scripts de debug/validación y utilidades previas.
- `docs/`: documentación histórica.
- `data/`: archivos generados (excels/csv/xls) y datasets usados en pruebas.
- `build/`: artefactos de build (egg-info).

Si ya validaste que el reporte diario funciona con:

```bash
python reporte_diario.py --fecha-reporte YYYY-MM-DD --config portfolio_config_example.json --precios precios_mercado_example.csv
```

podés borrar `archivado/` sin afectar la ejecución.
