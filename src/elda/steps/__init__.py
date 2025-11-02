"""
EEG processing pipeline steps.

This package contains individual processing steps that can be
composed into a complete EEG data processing pipeline.
"""

from .base import BaseStep
from .bipolar_pairing import BipolarPairing
from .drop_bad_channels import DropBadChannels

__all__ = ['BaseStep', 'BipolarPairing', 'DropBadChannels']

