"""
Bad channel removal step for EEG data.

This module implements removal of channels that have been marked as
bad during quality control.
"""

from pathlib import Path
from typing import List, Union, Dict
import pandas as pd
import logging

from .base import BaseStep
from ..utils.io import load_yaml

logger = logging.getLogger(__name__)


class DropBadChannels(BaseStep):
    """
    Removes bad channels from EEG data.
    
    Bad channels are typically identified through quality control procedures
    (e.g., excessive noise, artifacts, poor electrode contact) and should be
    excluded from analysis.
    """
    
    def __init__(self, bad_channels_config: Union[str, Path, List[str], Dict]):
        """
        Initialize the bad channel removal step.
        
        Args:
            bad_channels_config: Either:
                - Path to a YAML file containing bad channel names
                - List of bad channel names
                - Dict with 'bad_channels' key containing list of channel names
        
        Example YAML config:
            bad_channels:
              - Fp1-F3
              - F7-T3
        """
        super().__init__(bad_channels_config)
        
        # Load bad channels configuration
        if isinstance(bad_channels_config, (str, Path)):
            config = load_yaml(bad_channels_config)
            if isinstance(config, dict) and 'bad_channels' in config:
                self.bad_channels = config['bad_channels']
            elif isinstance(config, list):
                self.bad_channels = config
            else:
                raise ValueError(
                    "Bad channels config must contain 'bad_channels' key or be a list"
                )
        elif isinstance(bad_channels_config, dict):
            if 'bad_channels' not in bad_channels_config:
                raise ValueError("Config dict must contain 'bad_channels' key")
            self.bad_channels = bad_channels_config['bad_channels']
        elif isinstance(bad_channels_config, list):
            self.bad_channels = bad_channels_config
        else:
            raise ValueError(
                "bad_channels_config must be a path, list, or dict"
            )
        
        if not isinstance(self.bad_channels, list):
            raise ValueError("bad_channels must be a list")
        
        # Remove duplicates and None values
        self.bad_channels = [ch for ch in self.bad_channels if ch is not None]
        self.bad_channels = list(set(self.bad_channels))
        
        logger.info(f"Initialized with {len(self.bad_channels)} bad channels to remove")
    
    @property
    def name(self) -> str:
        """Return the name of this step."""
        return "DropBadChannels"
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Remove bad channels from the data.
        
        Args:
            data: DataFrame with channel data. Columns are channel names.
        
        Returns:
            DataFrame with bad channels removed.
        
        Note:
            If a bad channel is not present in the data, a warning is logged
            but processing continues. This allows for flexible configuration
            across different datasets.
        """
        if data.empty:
            raise ValueError("Input data is empty")
        
        if not self.bad_channels:
            logger.info("No bad channels to remove")
            return data.copy()
        
        available_channels = set(data.columns)
        channels_to_drop = []
        missing_channels = []
        
        for bad_channel in self.bad_channels:
            if bad_channel in available_channels:
                channels_to_drop.append(bad_channel)
            else:
                missing_channels.append(bad_channel)
        
        # Warn about bad channels not found in data
        if missing_channels:
            logger.warning(
                f"Bad channels not found in data (skipping): {', '.join(missing_channels)}"
            )
        
        # Drop the bad channels that exist
        if channels_to_drop:
            result = data.drop(columns=channels_to_drop)
            logger.info(f"Removed {len(channels_to_drop)} bad channels: {', '.join(channels_to_drop)}")
        else:
            logger.info("No bad channels found in data to remove")
            result = data.copy()
        
        if result.empty:
            logger.warning("All channels were removed - result is empty!")
        
        return result

