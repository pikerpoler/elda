"""
EEG Data Processing Pipeline

A modular, production-ready pipeline for processing EEG signals.
"""

__version__ = "1.0.0"
__author__ = "Nadav"

from .pipeline import Pipeline
from .steps import BaseStep, BipolarPairing, DropBadChannels

__all__ = [
    'Pipeline',
    'BaseStep',
    'BipolarPairing',
    'DropBadChannels',
]

