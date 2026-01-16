# Installation Guide

## Quick Install

The package can now be installed using pip in editable/development mode:

```bash
pip install -e .
```

Or for a regular installation:

```bash
pip install .
```

## Installation Options

### Development Installation (Editable Mode)

Recommended for development - changes to source files are immediately available:

```bash
# From the package root directory
pip install -e .

# With development dependencies
pip install -e ".[dev]"
```

### Regular Installation

For production use:

```bash
pip install .
```

### From Git (Future)

Once published to a repository:

```bash
pip install git+https://github.com/yourusername/niif-valuation.git
```

## Verify Installation

After installation, verify it works:

```python
# Test import
python -c "from niif_valuation import CalendarManager, MarketProvider, DualBond"

# Run example
python main.py

# Run tests
python test_package.py
```

## Package Information

Check installed package details:

```bash
pip show niif-valuation
```

Output:
```
Name: niif-valuation
Version: 0.1.0
Summary: Financial instruments valuation and accounting according to NIIF 9 (IFRS 9) standards
Location: C:\Users\Usuario\Python Folder
Requires: numpy, openpyxl, pandas, scipy
```

## Dependencies

The package automatically installs:
- `pandas>=2.0.0` - Data manipulation
- `numpy>=1.24.0` - Numerical operations
- `scipy>=1.10.0` - Scientific computing (for XIRR/XNPV)
- `openpyxl>=3.1.0` - Excel export functionality

## Development Dependencies

Install with development tools:

```bash
pip install -e ".[dev]"
```

This includes:
- `pytest` - Testing framework
- `pytest-cov` - Code coverage
- `black` - Code formatter
- `flake8` - Linter
- `mypy` - Type checker

## Uninstall

To remove the package:

```bash
pip uninstall niif-valuation
```

## Files Structure

The installation uses these configuration files:

- `pyproject.toml` - Modern Python packaging (PEP 621)
- `setup.py` - Backwards compatibility
- `MANIFEST.in` - Additional files to include
- `LICENSE` - MIT License
- `.gitignore` - Git ignore patterns

## Usage After Installation

Once installed, import from anywhere:

```python
from niif_valuation import (
    CalendarManager,
    MarketProvider,
    math_engine,
    FixedRateBond,
    InflationLinkedBond,
    DollarLinkedBond,
    DualBond,
    AmortizationSchedule
)

# Create calendar
calendar = CalendarManager(holidays=['2024-01-01'])

# Create market provider
market = MarketProvider(calendar_manager=calendar)

# Create bonds and calculate valuations...
```

## Troubleshooting

### Issue: Package not found after installation

**Solution:** Make sure you're using the same Python environment:
```bash
which python  # Linux/Mac
where python  # Windows
```

### Issue: Import errors

**Solution:** Reinstall with force:
```bash
pip install -e . --force-reinstall
```

### Issue: Dependencies not installed

**Solution:** Install dependencies manually:
```bash
pip install pandas numpy scipy openpyxl
```

## Python Version Requirements

- Minimum: Python 3.8
- Tested on: Python 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- Recommended: Python 3.10 or higher

## Platform Support

The package is pure Python and works on:
- ✓ Windows
- ✓ Linux
- ✓ macOS

## Next Steps

After installation:

1. Read the [README.md](README.md) for usage examples
2. Run `python main.py` to see a complete example
3. Run `python test_package.py` to verify functionality
4. Import the package in your own scripts

## Support

For issues or questions, refer to the documentation in README.md or open an issue on the project repository.
