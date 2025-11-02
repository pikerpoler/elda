"""
EEG data processing pipeline orchestrator.

This module provides the main Pipeline class that chains together
processing steps to transform raw EEG data.
"""

from typing import List
import pandas as pd
import logging

from .steps.base import BaseStep

logger = logging.getLogger(__name__)


class Pipeline:
    """
    Orchestrates execution of multiple processing steps.
    
    The Pipeline class maintains a list of processing steps and executes
    them sequentially, passing the output of each step as input to the next.
    
    Example:
        >>> from pipeline import Pipeline
        >>> from steps import BipolarPairing, DropBadChannels
        >>> 
        >>> pipeline = Pipeline()
        >>> pipeline.add_step(BipolarPairing('config/montage.yaml'))
        >>> pipeline.add_step(DropBadChannels('config/bad_channels.yaml'))
        >>> 
        >>> result = pipeline.run(input_data)
    """
    
    def __init__(self, steps: List[BaseStep] = None):
        """
        Initialize the pipeline.
        
        Args:
            steps: Optional list of initial steps to add to the pipeline.
        """
        self.steps: List[BaseStep] = steps if steps is not None else []
        logger.info(f"Initialized pipeline with {len(self.steps)} steps")
    
    def add_step(self, step: BaseStep) -> 'Pipeline':
        """
        Add a processing step to the pipeline.
        
        Steps are executed in the order they are added.
        
        Args:
            step: A processing step that implements the BaseStep interface.
        
        Returns:
            Self, for method chaining.
        
        Raises:
            TypeError: If step does not implement BaseStep interface.
        """
        if not isinstance(step, BaseStep):
            raise TypeError(f"Step must be an instance of BaseStep, got {type(step)}")
        
        self.steps.append(step)
        logger.info(f"Added step: {step.name}")
        return self
    
    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Execute all steps in the pipeline sequentially.
        
        Args:
            data: Input DataFrame to process.
        
        Returns:
            Transformed DataFrame after all steps have been applied.
        
        Raises:
            ValueError: If input data is invalid or a step fails.
        """
        if data.empty:
            raise ValueError("Input data is empty")
        
        if not self.steps:
            logger.warning("Pipeline has no steps - returning input data unchanged")
            return data.copy()
        
        logger.info(f"Starting pipeline execution with {len(self.steps)} steps")
        logger.info(f"Input data shape: {data.shape}")
        
        current_data = data
        
        for i, step in enumerate(self.steps, 1):
            logger.info(f"Executing step {i}/{len(self.steps)}: {step.name}")
            logger.debug(f"  Input shape: {current_data.shape}")
            
            try:
                current_data = step.transform(current_data)
            except Exception as e:
                logger.error(f"Step {step.name} failed: {e}")
                raise ValueError(f"Pipeline failed at step '{step.name}': {e}") from e
            
            logger.debug(f"  Output shape: {current_data.shape}")
            
            if current_data.empty:
                logger.warning(f"Step {step.name} produced empty output")
        
        logger.info(f"Pipeline execution completed successfully")
        logger.info(f"Final data shape: {current_data.shape}")
        
        return current_data
    
    def __repr__(self) -> str:
        """String representation of the pipeline."""
        step_names = [step.name for step in self.steps]
        return f"Pipeline(steps={step_names})"
    
    def __len__(self) -> int:
        """Return the number of steps in the pipeline."""
        return len(self.steps)

