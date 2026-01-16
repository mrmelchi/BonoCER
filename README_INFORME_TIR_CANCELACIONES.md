# Informe TIR por cancelaciones (Bonos CER)

Este script genera un Excel para **controlar la TIR contable del portafolio** a una fecha de reporte, bajo escenarios donde se asume la **cancelación (exclusión)** de ciertas especies.

Archivo: `informe_tir_cancelaciones.py`

## Qué calcula

Para cada escenario:

- Construye el portafolio con las posiciones vigentes a `fecha_reporte`.
- Excluye tickers cancelados (de forma acumulativa, según el orden provisto).
- Calcula:
  - **Valor Contable Total**: suma de valores contables (PV a TIR de compra) de las posiciones.
  - **TIR Contable Portafolio**: TIR de los flujos futuros consolidados descontados contra el VC total.

La definición de TIR es la misma que `bond_tx26.BondPortfolio.tir_compra_portafolio`:

- `fechas = [fecha_reporte] + fechas_flujos_futuros`
- `montos = [-valor_contable_total] + flujos_futuros_consolidados`

## Inputs

- `--config`: configuración del portfolio en `.xlsx` (o `.json`, si tu flujo lo soporta), con lotes y definiciones de bonos.
- `--precios`: precios de mercado en `.xlsx` (o `.csv`).
- `--cer-xls`: archivo BCRA `diar_cer.xls` (si no está, el script lo descarga igual que `reporte_diario.py`).

Notas:

- Los precios deben estar en **precio dirty por VN=100**.
- Los tickers se normalizan a mayúsculas, pero no se intenta corregir `O`/`0`.

## Uso

Ejemplo:

```bash
python informe_tir_cancelaciones.py \
  --fecha-reporte 2026-01-15 \
  --config portfolio_config_example.xlsx \
  --precios precios_mercado_example.xlsx \
  --cancelar TZXO6,TX26,TZXD6 \
  --out informe_tir_cancelaciones_150126.xlsx
```

## Salida

Genera un `.xlsx` con dos hojas:

- `Escenarios`: resumen por escenario (cancelados, VC total, TIR contable).
- `Flujos`: flujos futuros consolidados por escenario (para auditoría).
