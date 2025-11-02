# HOW TO RUN - EEG Data Processing Pipeline

This guide provides step-by-step instructions to set up and run the EEG data processing pipeline on your machine.

---

## Prerequisites

**Python Version:** Python 3.10 or higher is required.  
**This project was developed and tested with Python 3.12.4**

To check your Python version:
```bash
python --version
```

---

## Quick Start (TL;DR)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install package in development mode
pip install -e .

# 4. Run the pipeline
python main.py
```

---

## Detailed Setup Instructions

### Step 1: Clone/Download the Repository

If you haven't already, obtain the project files:
```bash
cd /path/to/your/directory
# (files should be present in the elda/ directory)
```

### Step 2: Create a Virtual Environment

Creating a virtual environment ensures dependencies don't interfere with your system Python:

**On macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

**On Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

Install all required packages with **pinned versions** for reproducibility:

```bash
pip install -r requirements.txt
```

This installs:
- `pandas==2.2.2` - Data manipulation
- `pyyaml==6.0.1` - YAML configuration parsing
- `numpy==1.26.4` - Numerical operations
- And their dependencies

**Note:** The `requirements.txt` file contains pinned versions to ensure reproducible runs. All dependencies are locked to specific versions that have been tested together.

### Step 4: Install the Package (Optional but Recommended)

Install the EEG pipeline package in editable/development mode:

```bash
pip install -e .
```

This allows you to:
- Import the package from anywhere: `from elda import Pipeline`
- Make changes to the code without reinstalling
- Run tests against the installed package

---

## Running the Pipeline

### Execute the Main Pipeline

From the project root directory:

```bash
python main.py
```

**What it does:**
1. Loads raw EEG data from `data/s05.csv`
2. Applies bipolar re-referencing using the montage in `config/montage_longitudinal_double_banana.yaml`
3. Removes bad channels specified in `config/bad_channels.yaml`
4. Saves the cleaned data to `output/s05_cleaned.csv`

**Expected output:**
```
============================================================
EEG Data Processing Pipeline
============================================================
Loading input data from: /path/to/data/s05.csv
Loaded data with shape: (31002, 19)
Input channels: ['Fp1', 'Fp2', 'F3', ...]

Building processing pipeline...
  - Added step: BipolarPairing
  - Added step: DropBadChannels

Executing pipeline...
Executing step 1/2: BipolarPairing
Created 16 bipolar channels from 19 unipolar channels
Executing step 2/2: DropBadChannels
Removed 2 bad channels: Fp1-F3, F7-T3

Saving output to: /path/to/output/s05_cleaned.csv
Output data shape: (31002, 14)

============================================================
Pipeline Summary
============================================================
Input:  19 channels, 31002 samples
Output: 14 channels, 31002 samples
Channels removed: 5
============================================================
✓ Pipeline completed successfully!
```

---

## Running Tests

### Install Development Dependencies (Optional)

If you want to run tests:

```bash
pip install -r requirements-dev.txt
```

This adds:
- `pytest==8.2.1` - Testing framework
- `pytest-cov==5.0.0` - Coverage reporting

### Run All Tests

```bash
pytest tests/ -v
```

**Expected output:**
```
tests/test_bipolar_pairing.py::TestBipolarPairing::test_simple_bipolar_computation PASSED
tests/test_bipolar_pairing.py::TestBipolarPairing::test_bipolar_with_yaml_file PASSED
...
tests/test_drop_bad_channels.py::TestDropBadChannels::test_drop_single_channel PASSED
...
======================== 22 passed in 2.31s ========================
```

### Run Tests with Coverage

```bash
pytest tests/ --cov=elda --cov-report=term-missing
```

---

## Programmatic Usage

You can also use the pipeline programmatically in your Python scripts:

```python
from elda import Pipeline, BipolarPairing, DropBadChannels
from elda.utils.io import load_csv, save_csv

# Load data
data = load_csv('data/s05.csv')

# Create and configure pipeline
pipeline = Pipeline()
pipeline.add_step(BipolarPairing('config/montage_longitudinal_double_banana.yaml'))
pipeline.add_step(DropBadChannels('config/bad_channels.yaml'))

# Execute
result = pipeline.run(data)

# Save output
save_csv(result, 'output/my_output.csv')
```

---

## Configuration Files

### Input Data
- **`data/s05.csv`** - Raw unipolar EEG data (19 channels, 31,002 samples)

### Configuration
- **`config/montage_longitudinal_double_banana.yaml`** - Defines bipolar electrode pairs
- **`config/bad_channels.yaml`** - Lists channels to exclude

### Output
- **`output/s05_cleaned.csv`** - Processed bipolar data (generated after running)

You can modify the configuration files to process different montages or exclude different channels.

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'elda'"

**Solution:** Make sure you installed the package:
```bash
pip install -e .
```

Or run from the project root directory without installing:
```bash
# The imports in main.py will work from the root directory
python main.py
```

### Issue: "ImportError: No module named 'pandas'"

**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Wrong Python version

**Solution:** Check your Python version:
```bash
python --version
```

If you have multiple Python versions, use:
```bash
python3.12 -m venv venv
source venv/bin/activate
```

### Issue: "FileNotFoundError: CSV file not found"

**Solution:** Make sure you're running from the project root directory:
```bash
cd /path/to/elda
python main.py
```

### Issue: CSV encoding error

**Solution:** The pipeline automatically handles common encodings (UTF-8, Latin-1). If you have a different CSV file with encoding issues, the error message will guide you.

---

## Dependency Management

### About Pinned Dependencies

This project uses **pinned dependencies** for reproducibility:

- **`requirements.in`** - High-level dependencies (what we need)
- **`requirements.txt`** - Pinned versions (exactly what to install)
- **`requirements-dev.in`** - Development dependencies
- **`requirements-dev.txt`** - Pinned development dependencies

This ensures that:
- ✅ The code runs identically on any machine
- ✅ Dependencies are tested together
- ✅ No surprises from automatic updates

### Updating Dependencies (Advanced)

If you need to update dependencies:

```bash
# Install pip-tools
pip install pip-tools

# Recompile requirements with latest compatible versions
pip-compile requirements.in
pip-compile requirements-dev.in

# Install updated versions
pip-sync requirements.txt requirements-dev.txt
```

---

## System Requirements

**Minimum:**
- Python 3.10 or higher
- 50 MB disk space
- 2 GB RAM (for the provided dataset)

**Recommended:**
- Python 3.12.4 (version used for development)
- 100 MB disk space
- 4 GB RAM

**Operating Systems:**
- ✅ macOS (tested on macOS 14+)
- ✅ Linux (Ubuntu 20.04+, other distributions)
- ✅ Windows 10/11

---

## Additional Information

### Project Structure
```
elda/
├── main.py                 # Entry point script
├── requirements.txt        # Pinned production dependencies
├── requirements-dev.txt    # Pinned development dependencies
├── src/elda/              # Source code package
│   ├── pipeline.py        # Pipeline orchestrator
│   ├── steps/             # Processing steps
│   └── utils/             # Utility functions
├── tests/                 # Unit tests
├── config/                # Configuration files
├── data/                  # Input data
└── output/                # Generated outputs
```

### For More Information

See the [README.md](README.md) for:
- Detailed architecture documentation
- Extending the pipeline with custom steps
- API documentation
- Design principles

---

## Support

If you encounter any issues:

1. Check the Troubleshooting section above
2. Verify Python version: `python --version`
3. Verify dependencies: `pip list`
4. Check you're in the project root directory
5. Ensure virtual environment is activated

---

**Version:** 1.0.0  
**Python:** 3.10+ (tested with 3.12.4)  
**Last Updated:** November 2024

