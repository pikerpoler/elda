"""
I/O utility functions for loading and saving data.

This module provides functions for reading and writing CSV and YAML files
used in the EEG processing pipeline.
"""

from pathlib import Path
from typing import Any, Dict, List, Union
import pandas as pd
import yaml


def load_csv(filepath: Union[str, Path]) -> pd.DataFrame:
    """
    Load EEG data from a CSV file.
    
    Args:
        filepath: Path to the CSV file containing EEG data.
    
    Returns:
        DataFrame with EEG channel data. Each column represents a channel,
        and each row represents a time sample.
    
    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If the CSV file is empty or malformed.
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    try:
        # Try UTF-8 with BOM handling first
        data = pd.read_csv(filepath, encoding='utf-8-sig')
    except UnicodeDecodeError:
        try:
            # Fallback to Latin-1/ISO-8859-1 encoding
            data = pd.read_csv(filepath, encoding='latin-1')
        except Exception as e:
            raise ValueError(f"Error reading CSV file {filepath}: {e}")
    except Exception as e:
        raise ValueError(f"Error reading CSV file {filepath}: {e}")
    
    if data.empty:
        raise ValueError(f"CSV file is empty: {filepath}")
    
    # Strip whitespace from column names
    data.columns = data.columns.str.strip()
    
    return data


def load_yaml(filepath: Union[str, Path]) -> Any:
    """
    Load configuration from a YAML file.
    
    Args:
        filepath: Path to the YAML configuration file.
    
    Returns:
        The parsed YAML content (typically a dict or list).
    
    Raises:
        FileNotFoundError: If the YAML file does not exist.
        ValueError: If the YAML file is malformed.
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"YAML file not found: {filepath}")
    
    try:
        with open(filepath, 'r') as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML file {filepath}: {e}")
    except Exception as e:
        raise ValueError(f"Error reading YAML file {filepath}: {e}")
    
    return config


def save_csv(data: pd.DataFrame, filepath: Union[str, Path]) -> None:
    """
    Save processed EEG data to a CSV file.
    
    Args:
        data: DataFrame containing processed EEG data.
        filepath: Path where the CSV file should be saved.
    
    Raises:
        ValueError: If the data is empty or invalid.
    """
    if data.empty:
        raise ValueError("Cannot save empty DataFrame")
    
    filepath = Path(filepath)
    
    # Create parent directory if it doesn't exist
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        data.to_csv(filepath, index=False)
    except Exception as e:
        raise ValueError(f"Error saving CSV file {filepath}: {e}")

