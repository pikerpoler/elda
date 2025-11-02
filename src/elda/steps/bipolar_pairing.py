"""
Bipolar pairing step for EEG data.

This module implements the bipolar re-referencing transformation,
computing the difference between anode and cathode pairs.
"""

from pathlib import Path
from typing import List, Dict, Union
import pandas as pd
import logging

from .base import BaseStep
from ..utils.io import load_yaml

logger = logging.getLogger(__name__)


class BipolarPairing(BaseStep):
    """
    Transforms unipolar EEG channels into bipolar pairs.
    
    Bipolar referencing computes the voltage difference between two electrodes:
    V_bipolar = V_anode - V_cathode
    
    This reduces common noise and highlights local brain activity differences.
    """
    
    def __init__(self, montage_config: Union[str, Path, List[Dict[str, str]]]):
        """
        Initialize the bipolar pairing step.
        
        Args:
            montage_config: Either a path to a YAML file containing the montage
                          configuration, or a list of dicts with 'anode' and 'cathode' keys.
        
        Example montage config:
            [
                {'anode': 'Fp1', 'cathode': 'F3'},
                {'anode': 'F3', 'cathode': 'C3'},
                ...
            ]
        """
        super().__init__(montage_config)
        
        # Load montage configuration
        if isinstance(montage_config, (str, Path)):
            self.montage_pairs = load_yaml(montage_config)
        else:
            self.montage_pairs = montage_config
        
        if not isinstance(self.montage_pairs, list):
            raise ValueError("Montage configuration must be a list of electrode pairs")
        
        if not self.montage_pairs:
            raise ValueError("Montage configuration is empty")
        
        # Validate montage structure
        for i, pair in enumerate(self.montage_pairs):
            if not isinstance(pair, dict):
                raise ValueError(f"Montage pair {i} is not a dictionary")
            if 'anode' not in pair or 'cathode' not in pair:
                raise ValueError(f"Montage pair {i} must have 'anode' and 'cathode' keys")
    
    @property
    def name(self) -> str:
        """Return the name of this step."""
        return "BipolarPairing"
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform unipolar channels into bipolar pairs.
        
        Args:
            data: DataFrame with unipolar channel data. Columns are channel names,
                 rows are time samples.
        
        Returns:
            DataFrame with bipolar channel data. Column names are in the format
            "Anode-Cathode" (e.g., "Fp1-F3").
        
        Raises:
            ValueError: If required channels are missing from the data.
        """
        if data.empty:
            raise ValueError("Input data is empty")
        
        available_channels = set(data.columns)
        bipolar_data = {}
        
        for pair in self.montage_pairs:
            anode = pair['anode']
            cathode = pair['cathode']
            
            # Validate that both channels exist
            missing_channels = []
            if anode not in available_channels:
                missing_channels.append(anode)
            if cathode not in available_channels:
                missing_channels.append(cathode)
            
            if missing_channels:
                raise ValueError(
                    f"Missing channels for bipolar pair {anode}-{cathode}: "
                    f"{', '.join(missing_channels)}"
                )
            
            # Compute bipolar signal: V_bipolar = V_anode - V_cathode
            bipolar_channel_name = f"{anode}-{cathode}"
            bipolar_data[bipolar_channel_name] = data[anode] - data[cathode]
            
            logger.debug(f"Created bipolar channel: {bipolar_channel_name}")
        
        result = pd.DataFrame(bipolar_data)
        logger.info(f"Created {len(result.columns)} bipolar channels from {len(data.columns)} unipolar channels")
        
        return result

