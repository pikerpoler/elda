# EEG Data Processing Pipeline

A modular, production-ready pipeline for processing physiological EEG (electroencephalography) signals. This pipeline transforms raw unipolar EEG recordings into bipolar re-referenced signals and removes bad channels identified during quality control.

## Features

- **Modular Architecture**: Step-based design allows easy extension and composition
- **Type Safety**: Full type hints throughout the codebase
- **Comprehensive Testing**: Unit tests for all components
- **Clean Code**: Follows Python best practices and PEP 8 standards
- **Extensible**: Simple interface for adding new processing steps
- **Production-Ready**: Error handling, logging, and validation
- **Reproducible**: Pinned dependencies ensure identical runs across machines

## 🚀 Quick Start

**Want to run this pipeline immediately?** See **[HOW_TO_RUN.md](HOW_TO_RUN.md)** for step-by-step setup instructions.

### Prerequisites

- **Python 3.10+** (tested with Python 3.12.4)
- See [.python-version](.python-version) for the exact version used in development

### Reproducible Environment

This project uses **pinned dependencies** to ensure reproducible runs:

- **`requirements.in`** → **`requirements.txt`** (production dependencies with exact versions)
- **`requirements-dev.in`** → **`requirements-dev.txt`** (development dependencies with exact versions)

All dependencies are locked to tested versions. See [HOW_TO_RUN.md](HOW_TO_RUN.md) for complete setup instructions.

## Project Structure

```
elda/
├── src/                                 # Source code (modern src layout)
│   └── elda/                            # Main package
│       ├── __init__.py                  # Package initialization
│       ├── pipeline.py                  # Pipeline orchestrator
│       ├── steps/                       # Pipeline steps
│       │   ├── __init__.py
│       │   ├── base.py                  # Base step interface
│       │   ├── bipolar_pairing.py       # Bipolar re-referencing
│       │   └── drop_bad_channels.py     # Bad channel removal
│       └── utils/                       # Utility functions
│           ├── __init__.py
│           └── io.py                    # File I/O operations
├── tests/                               # Unit tests
│   ├── __init__.py
│   ├── test_bipolar_pairing.py
│   └── test_drop_bad_channels.py
├── config/                              # Configuration files
│   ├── montage_longitudinal_double_banana.yaml  # Bipolar montage definition
│   └── bad_channels.yaml                # Bad channels to remove
├── data/                                # Input data
│   └── s05.csv                          # Raw unipolar EEG data
├── output/                              # Generated outputs
│   └── s05_cleaned.csv                  # Processed bipolar data
├── main.py                              # Entry point script
├── setup.py                             # Package setup (setuptools)
├── pyproject.toml                       # Modern Python packaging
├── requirements.in                      # High-level dependencies
├── requirements.txt                     # Pinned production dependencies
├── requirements-dev.in                  # High-level dev dependencies
├── requirements-dev.txt                 # Pinned dev dependencies
├── .python-version                      # Python version specification
├── HOW_TO_RUN.md                        # Setup and execution guide
└── README.md                            # This file
```

## Installation

### Option 1: Development Installation (Recommended)

Install the package in editable mode with development dependencies:

```bash
# Install in editable mode with dependencies
pip install -e .

# Or install with development tools
pip install -e ".[dev]"
```

This allows you to modify the code and see changes immediately without reinstalling.

### Option 2: Standard Installation

Install just the required dependencies:

```bash
pip install -r requirements.txt
```

### Verify Installation

```bash
# Test the package imports
python -c "from elda import Pipeline, BipolarPairing, DropBadChannels; print('✓ Package installed successfully!')"

# Run tests
pytest tests/ -v
```

## Usage

### Running the Pipeline

Execute the complete pipeline with default configurations:

```bash
python main.py
```

This will:
1. Load raw EEG data from `data/s05.csv`
2. Apply bipolar re-referencing using the montage in `config/montage_longitudinal_double_banana.yaml`
3. Remove bad channels specified in `config/bad_channels.yaml`
4. Save cleaned data to `output/s05_cleaned.csv`

### Using the Pipeline Programmatically

```python
from elda import Pipeline, BipolarPairing, DropBadChannels
from elda.utils.io import load_csv, save_csv

# Load data
data = load_csv('data/s05.csv')

# Create and configure pipeline
pipeline = Pipeline()
pipeline.add_step(BipolarPairing('config/montage_longitudinal_double_banana.yaml'))
pipeline.add_step(DropBadChannels('config/bad_channels.yaml'))

# Execute pipeline
result = pipeline.run(data)

# Save output
save_csv(result, 'output/processed.csv')
```

## Configuration

### Montage Configuration

The montage YAML file defines bipolar electrode pairs. Each pair specifies an anode and cathode:

```yaml
- anode: Fp1
  cathode: F3
- anode: F3
  cathode: C3
# ... more pairs
```

The bipolar signal is computed as: **V_bipolar = V_anode - V_cathode**

### Bad Channels Configuration

The bad channels YAML file lists channels to exclude:

```yaml
bad_channels:
  - Fp1-F3
  - F7-T3
```

## Extending the Pipeline

### Creating a New Processing Step

1. **Create a new file** in `src/elda/steps/` directory
2. **Inherit from `BaseStep`** and implement required methods:

```python
from elda.steps.base import BaseStep
import pandas as pd

class MyCustomStep(BaseStep):
    """Description of what this step does."""
    
    def __init__(self, config=None):
        super().__init__(config)
        # Initialize your step
    
    @property
    def name(self) -> str:
        return "MyCustomStep"
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform the input data.
        
        Args:
            data: Input DataFrame
            
        Returns:
            Transformed DataFrame
        """
        # Your transformation logic here
        result = data.copy()
        # ... process result ...
        return result
```

3. **Add the step to your pipeline:**

```python
from elda import Pipeline, BipolarPairing, DropBadChannels
from elda.steps.my_custom_step import MyCustomStep

pipeline = Pipeline()
pipeline.add_step(BipolarPairing('config/montage.yaml'))
pipeline.add_step(MyCustomStep(my_config))
pipeline.add_step(DropBadChannels('config/bad_channels.yaml'))
```

### Example: Adding a Filtering Step

Here's an example of adding a bandpass filter step:

```python
from elda.steps.base import BaseStep
import pandas as pd
from scipy import signal

class BandpassFilter(BaseStep):
    """Apply bandpass filter to EEG signals."""
    
    def __init__(self, lowcut: float, highcut: float, fs: float):
        super().__init__({'lowcut': lowcut, 'highcut': highcut, 'fs': fs})
        self.lowcut = lowcut
        self.highcut = highcut
        self.fs = fs
    
    @property
    def name(self) -> str:
        return "BandpassFilter"
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data.copy()
        
        # Design filter
        nyq = 0.5 * self.fs
        low = self.lowcut / nyq
        high = self.highcut / nyq
        b, a = signal.butter(4, [low, high], btype='band')
        
        # Apply to each channel
        for col in result.columns:
            result[col] = signal.filtfilt(b, a, result[col])
        
        return result
```

## Running Tests

Execute the test suite:

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest tests/ --cov=steps --cov-report=html

# Run specific test file
pytest tests/test_bipolar_pairing.py -v
```

## Data Format

### Input Data (CSV)
- Each column represents a unipolar EEG channel
- Each row represents a time sample
- Column names should match electrode labels (e.g., `Fp1`, `F3`, `C3`)

Example:
```csv
Fp1, Fp2, F3, F4, ...
-21.457, 1.2673, 3.8501, 0.14114, ...
-21.907, 1.4651, 4.6034, -1.1988, ...
```

### Output Data (CSV)
- Each column represents a bipolar channel (format: `Anode-Cathode`)
- Same number of rows as input
- Bad channels removed

Example:
```csv
F3-C3, C3-P3, ...
3.8501, 2.1502, ...
4.6034, 1.9023, ...
```

## Troubleshooting

### Missing Channels Error
```
ValueError: Missing channels for bipolar pair Fp1-F3: Fp1
```
**Solution**: Ensure all channels referenced in your montage exist in the input data. Check for typos and whitespace.

### Empty Output
```
WARNING: All channels were removed - result is empty!
```
**Solution**: Check your bad channels configuration. You may have marked all channels as bad.

### Import Errors
```
ModuleNotFoundError: No module named 'pandas'
```
**Solution**: Install dependencies: `pip install -r requirements.txt`

## Technical Details

### Bipolar Re-referencing

Bipolar re-referencing reduces common noise by computing the voltage difference between adjacent electrodes:

**V_bipolar(t) = V_anode(t) - V_cathode(t)**

This technique:
- Reduces common-mode noise (artifacts affecting both electrodes equally)
- Highlights local voltage gradients
- Improves spatial specificity of the signal

### Design Principles

1. **Separation of Concerns**: Each step handles one transformation
2. **Single Responsibility**: Steps do one thing and do it well
3. **Open/Closed Principle**: Easy to extend without modifying existing code
4. **Dependency Inversion**: Steps depend on abstract base class
5. **Explicit is Better Than Implicit**: Clear, readable code with type hints

## Performance

For the provided dataset (`s05.csv`):
- Input: 19 unipolar channels × 31,002 samples
- Processing time: < 1 second
- Output: 14 bipolar channels × 31,002 samples (after removing 2 bad channels)

## License

This project is provided as-is for educational and research purposes.

## Author

Developed as part of a data engineering interview assignment, demonstrating:
- Clean code architecture
- Test-driven development
- Production-ready practices
- Extensible design patterns

