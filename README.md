# NIIF Valuation Package

A comprehensive Python package for financial instrument valuation and accounting according to NIIF 9 (IFRS 9) standards, with specialized support for Argentine market instruments (CER-linked, USD-linked, and Dual bonds).

## Package Structure

```
niif_valuation/
├── __init__.py
├── calendars.py      # Business day calculations and holiday management
├── market_data.py    # Market data provider with lookback logic
├── math_engine.py    # Financial calculations (XIRR, XNPV, day count)
├── instruments.py    # Bond classes (Fixed, CER, USD, Dual)
├── amortized_cost.py # NIIF 9 amortization schedules
└── accounting.py     # (Future) Accounting entries and journal postings
```

## Features

### 1. Calendar Management (`calendars.py`)
- Business day calculations with holiday support
- Date shifting with calendar/business day conventions
- Customizable holiday calendars
- Weekend and holiday handling

### 2. Market Data Provider (`market_data.py`)
- Historical index data management (CER, USD, etc.)
- **Lookback logic**: T-n business/calendar days for fixing dates
- Forward-fill strategy for missing data
- Future value projection (last value or constant growth)
- Synthetic series generation for testing

### 3. Mathematical Engine (`math_engine.py`)
- **XIRR**: Internal Rate of Return for irregular cash flows
- **XNPV**: Net Present Value for irregular cash flows
- **Day count conventions**: ACT/365, ACT/360, ACT/ACT, 30/360, 30E/360
- Compound/discount factor calculations
- Effective/nominal rate conversions

### 4. Financial Instruments (`instruments.py`)

#### Base Bond Class
- Common attributes and interface
- Automatic payment schedule generation
- Configurable lag for index fixings

#### Specialized Bond Types

**FixedRateBond**
- Simple fixed coupon payments
- No index adjustments

**InflationLinkedBond (CER)**
- Adjusts by inflation index ratio
- Formula: `Nominal × (Index_Final / Index_Base) × Coupon_Rate × Year_Fraction`
- Configurable CER lag (e.g., 10 business days)

**DollarLinkedBond**
- Adjusts by FX rate ratio
- Formula: `Nominal × (FX_Final / FX_Base) × Coupon_Rate × Year_Fraction`
- Configurable USD lag

**DualBond**
- Pays maximum of CER or USD at each payment date
- Independent lag configuration for each index
- Tracks which option was selected at each payment

### 5. Amortized Cost (NIIF 9) (`amortized_cost.py`)

#### AmortizationSchedule Class
- **Automatic EIR calculation** at purchase using XIRR
- **Multi-currency tracking**: Original and functional currency
- **Segregated accounting**:
  - Interest income (calculated using EIR)
  - Principal adjustments (FX/inflation gains/losses)
  - Cash flows (coupon and principal payments)

#### Key NIIF 9 Features
- Effective Interest Rate method
- Amortization of discount/premium
- Separate FX/inflation adjustments from interest
- Accounting entry generation
- Excel export with multiple sheets

## Installation

### Requirements
```
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.10.0
openpyxl>=3.1.0  # For Excel export
```

### Install dependencies
```bash
pip install pandas numpy scipy openpyxl
```

## Quick Start Example

```python
from datetime import date
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    DualBond,
    AmortizationSchedule
)

# 1. Setup calendar with holidays
calendar = CalendarManager(holidays=['2024-01-01', '2024-12-25'])

# 2. Setup market data
market = MarketProvider(calendar_manager=calendar)

# Load CER and USD data
market.create_synthetic_series(
    index_name='CER',
    start_date='2024-01-01',
    end_date='2026-12-31',
    initial_value=1000.0,
    growth_rate=0.25  # 25% annual inflation
)

market.create_synthetic_series(
    index_name='USD_OFFICIAL',
    start_date='2024-01-01',
    end_date='2026-12-31',
    initial_value=350.0,
    growth_rate=0.50  # 50% annual devaluation
)

# 3. Create a Dual Bond
bond = DualBond(
    nominal=100_000.0,
    issue_date='2024-06-01',
    maturity_date='2025-12-01',
    coupon_rate=0.05,  # 5% annual
    payment_frequency='quarterly',
    cer_lag_days=10,   # 10 business days lag
    cer_lag_type='business',
    usd_lag_days=10,
    usd_lag_type='business',
    calendar_manager=calendar
)

# 4. Generate cash flows
cash_flows = bond.generate_cash_flows(
    market_provider=market,
    valuation_date='2024-06-15'
)
print(cash_flows)

# 5. Calculate amortization schedule (NIIF 9)
amortization = AmortizationSchedule(
    bond=bond,
    market_provider=market,
    purchase_date='2024-06-15',
    purchase_price=98_000.0,  # 98% of nominal
    transaction_costs=500.0
)

# Get Effective Interest Rate
eir = amortization.get_eir()
print(f"EIR: {eir:.4%}")

# Generate full amortization schedule
schedule = amortization.generate_schedule()
print(schedule.head())

# Get summary statistics
summary = amortization.get_summary()
print(summary)

# Generate accounting entries
entries = amortization.get_accounting_entries()
print(entries)

# Export to Excel
amortization.export_to_excel('amortization_schedule.xlsx')
```

## Key Concepts

### Lookback Logic (T-n days)
Many instruments fix their index values T-n business days before payment. The package handles this automatically:

```python
# Get CER value 10 business days before payment date
cer_value = market.get_index_value(
    index_name='CER',
    reference_date='2024-09-01',  # Payment date
    lag_days=10,                  # Look back 10 days
    lag_type='business'           # Business days
)
```

### NIIF 9 Amortization
The amortization schedule separates:
1. **Interest Income**: Calculated using EIR × Opening Balance × Year Fraction
2. **Principal Adjustment**: FX/inflation gains/losses on principal
3. **Cash Flows**: Actual coupon and principal receipts

This segregation ensures proper accounting treatment where:
- Interest income → P&L (recurring)
- FX/Inflation adjustments → P&L (non-recurring) or OCI depending on classification

### Dual Bond Mechanics
At each payment date:
1. Calculate CER-linked cash flow (with CER lag)
2. Calculate USD-linked cash flow (with USD lag)
3. Pay max(CER_flow, USD_flow)
4. Track which option was selected

## Testing

Run the example script:
```bash
python main.py
```

## Project scripts

- Daily CER bond report: see `reporte_diario.py` and `README_REPORTE_DIARIO.md`
- Cancellation IRR report: see `informe_tir_cancelaciones.py` and `README_INFORME_TIR_CANCELACIONES.md`

This demonstrates:
- Calendar setup with holidays
- Market data loading
- Dual bond creation with 10-day business lag
- Cash flow generation
- NIIF 9 amortization schedule
- Accounting entries

## Advanced Features

### Custom Day Count Conventions
```python
from niif_valuation import math_engine

year_frac = math_engine.year_fraction(
    start_date='2024-01-01',
    end_date='2024-07-01',
    basis='ACT/365'  # or 'ACT/360', '30/360', etc.
)
```

### Forward-Fill Missing Data
```python
# If market data is missing, use last available value
value = market.get_index_value(
    'CER',
    '2024-06-15',
    fill_method='ffill'  # or 'raise', 'none'
)
```

### Future Value Projection
```python
# Project future values using constant growth
market.set_projection_params(
    'CER',
    method='constant_growth',
    growth_rate=0.25
)
```

## License

This is a demonstration package created for educational purposes.

## Author

Created as part of a NIIF 9 financial valuation system architecture.

## Version

0.1.0 - Initial release with core functionality
