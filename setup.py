"""
Setup script for niif_valuation package.
This file provides backwards compatibility for older pip versions.
For modern installations, use pyproject.toml.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="niif-valuation",
    version="0.2.0",
    author="NIIF Valuation Team",
    description="Financial instruments valuation and accounting according to NIIF 9 (IFRS 9) standards",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "openpyxl>=3.1.0",
    ],
    extras_require={
        "api": ["requests>=2.28.0"],
        "pdf": ["reportlab>=4.0.0"],
        "full": ["requests>=2.28.0", "reportlab>=4.0.0"],
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Accounting",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    keywords="finance niif ifrs bonds valuation accounting amortization",
)
