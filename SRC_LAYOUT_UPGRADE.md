# Modern src/ Layout Upgrade 🎯

## What Changed

The project was restructured from a **flat layout** to a **modern src/ layout**, demonstrating professional Python packaging practices.

### Before (Flat Layout)
```
elda/
├── steps/
├── utils/
├── pipeline.py
├── main.py
└── tests/
```

### After (src/ Layout)
```
elda/
├── src/
│   └── elda/           # Package directory
│       ├── __init__.py
│       ├── pipeline.py
│       ├── steps/
│       └── utils/
├── tests/              # Outside package
├── main.py             # Entry point
├── setup.py
└── pyproject.toml
```

---

## Why src/ Layout is Better

### 1. **Follows Modern Standards** (PEP 517/518)
- The Python Packaging Authority (PyPA) recommends src/ layout
- Shows you're up-to-date with current best practices
- Aligns with modern Python packaging ecosystem

### 2. **Import Isolation**
**Problem with flat layout:**
```bash
# Tests might import from local directory instead of installed package
$ pytest
# Could accidentally import from ./steps/ not from installed elda
```

**Solution with src/ layout:**
```bash
# Tests always import from installed package
$ pip install -e .
$ pytest
# Imports from src/elda/ (the installed package)
```

### 3. **Prevents Common Pitfalls**
- Avoids accidental imports from development directory
- Ensures tests run against installed code
- Catches import errors before deployment

### 4. **Professional Packaging**
```bash
# Easy editable install
pip install -e .

# Easy distribution
python -m build
pip install dist/elda-1.0.0-py3-none-any.whl
```

---

## Implementation Details

### Package Files Added

**`src/elda/__init__.py`** - Package initialization:
```python
"""EEG Data Processing Pipeline"""
__version__ = "1.0.0"

from .pipeline import Pipeline
from .steps import BaseStep, BipolarPairing, DropBadChannels

__all__ = ['Pipeline', 'BaseStep', 'BipolarPairing', 'DropBadChannels']
```

**`setup.py`** - Traditional setup:
```python
from setuptools import setup, find_packages

setup(
    name="elda",
    version="1.0.0",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=["pandas>=2.0.0", "pyyaml>=6.0"],
)
```

**`pyproject.toml`** - Modern packaging:
```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "elda"
version = "1.0.0"
dependencies = ["pandas>=2.0.0", "pyyaml>=6.0"]
```

### Updated Imports

**Old (flat layout):**
```python
from steps import BipolarPairing
from utils.io import load_csv
```

**New (src/ layout):**
```python
from elda.steps import BipolarPairing
from elda.utils.io import load_csv
```

**Even better (using __init__.py exports):**
```python
from elda import BipolarPairing  # Exported in __init__.py
```

---

## For the Interview

### Key Talking Points

1. **"I used the modern src/ layout..."**
   - Shows knowledge of PEP 517/518
   - Demonstrates packaging expertise
   - Indicates experience with production Python

2. **"This ensures import isolation..."**
   - Tests import from installed package
   - Prevents accidental local imports
   - Catches deployment issues early

3. **"The package is pip-installable..."**
   - `pip install -e .` for development
   - Easy to distribute as wheel
   - Ready for PyPI if needed

4. **"I included both setup.py and pyproject.toml..."**
   - setup.py: backward compatibility
   - pyproject.toml: modern standard (PEP 517/518)
   - Shows awareness of ecosystem transition

### If Asked: "Why not flat layout?"

**Honest answer:**
> "Both are valid, but src/ is the modern best practice. The flat layout is simpler for small scripts, but src/ is better for production packages because:
> 1. It follows PEP 517/518 standards
> 2. It ensures tests import from installed code
> 3. It makes packaging more reliable
> 4. It's what the PyPA recommends
> 
> For a production data pipeline that might be deployed as a package, src/ is the professional choice."

### Demonstrate Understanding

```bash
# Show the installation
$ pip install -e .
Processing /path/to/elda
Installing collected packages: elda
Successfully installed elda-1.0.0

# Show it works
$ python -c "from elda import Pipeline; print('✓ Package installed')"
✓ Package installed

# Show tests use installed package
$ pytest tests/ -v
tests/test_bipolar_pairing.py::TestBipolarPairing::test_simple_bipolar_computation PASSED
```

---

## Benefits Summary

| Aspect | Flat Layout | src/ Layout |
|--------|-------------|-------------|
| **Simplicity** | ✅ Simpler | ⚠️ One extra level |
| **Standards** | ❌ Older pattern | ✅ PEP 517/518 |
| **Import Safety** | ⚠️ Can be confused | ✅ Always clean |
| **Packaging** | ⚠️ Manual care | ✅ Automatic |
| **Professional** | ⚠️ Acceptable | ✅ Expected |
| **Distribution** | ⚠️ Error-prone | ✅ Reliable |

---

## References

- [Python Packaging User Guide - src/ layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [PEP 517 - Build Backend Interface](https://peps.python.org/pep-0517/)
- [PEP 518 - pyproject.toml](https://peps.python.org/pep-0518/)
- [setuptools - Package Discovery](https://setuptools.pypa.io/en/latest/userguide/package_discovery.html)

---

## Quick Commands

```bash
# Install in development mode
pip install -e .

# Run tests
pytest tests/ -v

# Build distribution
python -m build

# Check package structure
pip show elda
```

---

**Bottom Line:** The src/ layout upgrade demonstrates professional Python packaging knowledge and modern best practices. It's a strong signal in an interview context! 🚀

