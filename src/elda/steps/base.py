"""
Base class for pipeline steps.

This module defines the base interface that all pipeline steps must implement.
"""

from abc import ABC, abstractmethod
from typing import Any
import pandas as pd


class BaseStep(ABC):
    """
    Abstract base class for all pipeline steps.
    
    Each step should implement the transform method to process EEG data.
    Steps can be chained together in a pipeline to create complex
    processing workflows.
    """
    
    def __init__(self, config: Any = None):
        """
        Initialize the step.
        
        Args:
            config: Optional configuration for the step. Can be a file path,
                   dictionary, or any other configuration object needed by the step.
        """
        self.config = config
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Return the name of this processing step.
        
        Returns:
            A string identifier for this step.
        """
        pass
    
    @abstractmethod
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform the input data.
        
        Args:
            data: Input DataFrame containing EEG data.
        
        Returns:
            Transformed DataFrame.
        
        Raises:
            ValueError: If the data is invalid or missing required columns.
        """
        pass
    
    def __repr__(self) -> str:
        """String representation of the step."""
        return f"{self.__class__.__name__}(name='{self.name}')"

