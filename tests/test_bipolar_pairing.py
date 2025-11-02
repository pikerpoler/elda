"""
Unit tests for the BipolarPairing step.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile
import yaml

from elda.steps.bipolar_pairing import BipolarPairing


class TestBipolarPairing:
    """Test suite for BipolarPairing step."""
    
    def test_simple_bipolar_computation(self):
        """Test basic bipolar signal computation."""
        # Create simple test data
        data = pd.DataFrame({
            'Fp1': [10, 20, 30],
            'F3': [5, 10, 15],
            'C3': [2, 4, 6]
        })
        
        # Define montage
        montage = [
            {'anode': 'Fp1', 'cathode': 'F3'},
            {'anode': 'F3', 'cathode': 'C3'}
        ]
        
        # Create step and transform
        step = BipolarPairing(montage)
        result = step.transform(data)
        
        # Verify output
        assert result.shape == (3, 2)
        assert 'Fp1-F3' in result.columns
        assert 'F3-C3' in result.columns
        
        # Verify computation: V_bipolar = V_anode - V_cathode
        assert list(result['Fp1-F3']) == [5, 10, 15]  # [10-5, 20-10, 30-15]
        assert list(result['F3-C3']) == [3, 6, 9]      # [5-2, 10-4, 15-6]
    
    def test_bipolar_with_yaml_file(self):
        """Test loading montage from YAML file."""
        # Create test data
        data = pd.DataFrame({
            'A': [1, 2, 3],
            'B': [4, 5, 6]
        })
        
        # Create temporary YAML file
        montage_config = [
            {'anode': 'A', 'cathode': 'B'}
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(montage_config, f)
            temp_path = f.name
        
        try:
            step = BipolarPairing(temp_path)
            result = step.transform(data)
            
            assert 'A-B' in result.columns
            assert list(result['A-B']) == [-3, -3, -3]  # [1-4, 2-5, 3-6]
        finally:
            Path(temp_path).unlink()
    
    def test_missing_anode_channel(self):
        """Test error handling when anode channel is missing."""
        data = pd.DataFrame({
            'F3': [1, 2, 3],
            'C3': [4, 5, 6]
        })
        
        montage = [
            {'anode': 'Fp1', 'cathode': 'F3'}  # Fp1 doesn't exist
        ]
        
        step = BipolarPairing(montage)
        
        with pytest.raises(ValueError, match="Missing channels.*Fp1"):
            step.transform(data)
    
    def test_missing_cathode_channel(self):
        """Test error handling when cathode channel is missing."""
        data = pd.DataFrame({
            'Fp1': [1, 2, 3],
            'F3': [4, 5, 6]
        })
        
        montage = [
            {'anode': 'Fp1', 'cathode': 'C3'}  # C3 doesn't exist
        ]
        
        step = BipolarPairing(montage)
        
        with pytest.raises(ValueError, match="Missing channels.*C3"):
            step.transform(data)
    
    def test_missing_both_channels(self):
        """Test error handling when both channels are missing."""
        data = pd.DataFrame({
            'X': [1, 2, 3]
        })
        
        montage = [
            {'anode': 'A', 'cathode': 'B'}  # Both don't exist
        ]
        
        step = BipolarPairing(montage)
        
        with pytest.raises(ValueError, match="Missing channels"):
            step.transform(data)
    
    def test_empty_data(self):
        """Test error handling with empty DataFrame."""
        data = pd.DataFrame()
        
        montage = [
            {'anode': 'A', 'cathode': 'B'}
        ]
        
        step = BipolarPairing(montage)
        
        with pytest.raises(ValueError, match="Input data is empty"):
            step.transform(data)
    
    def test_empty_montage(self):
        """Test error handling with empty montage."""
        with pytest.raises(ValueError, match="Montage configuration is empty"):
            BipolarPairing([])
    
    def test_invalid_montage_structure(self):
        """Test error handling with invalid montage structure."""
        # Missing 'cathode' key
        montage = [
            {'anode': 'A'}
        ]
        
        with pytest.raises(ValueError, match="must have 'anode' and 'cathode' keys"):
            BipolarPairing(montage)
    
    def test_multiple_pairs(self):
        """Test with multiple bipolar pairs."""
        data = pd.DataFrame({
            'Fp1': [10, 20],
            'F3': [5, 10],
            'C3': [2, 4],
            'P3': [1, 2]
        })
        
        montage = [
            {'anode': 'Fp1', 'cathode': 'F3'},
            {'anode': 'F3', 'cathode': 'C3'},
            {'anode': 'C3', 'cathode': 'P3'}
        ]
        
        step = BipolarPairing(montage)
        result = step.transform(data)
        
        assert result.shape == (2, 3)
        assert list(result.columns) == ['Fp1-F3', 'F3-C3', 'C3-P3']
        assert list(result['Fp1-F3']) == [5, 10]
        assert list(result['F3-C3']) == [3, 6]
        assert list(result['C3-P3']) == [1, 2]
    
    def test_step_name(self):
        """Test that step has correct name."""
        montage = [{'anode': 'A', 'cathode': 'B'}]
        step = BipolarPairing(montage)
        assert step.name == "BipolarPairing"
    
    def test_with_real_eeg_values(self):
        """Test with realistic EEG voltage values."""
        # Typical EEG values in microvolts
        data = pd.DataFrame({
            'Fp1': [-21.457, -21.907, -22.713],
            'F3': [3.8501, 4.6034, 5.2023],
            'F7': [-4.228, -4.8626, -5.8985]
        })
        
        montage = [
            {'anode': 'Fp1', 'cathode': 'F3'},
            {'anode': 'Fp1', 'cathode': 'F7'}
        ]
        
        step = BipolarPairing(montage)
        result = step.transform(data)
        
        assert result.shape == (3, 2)
        # Verify calculations
        np.testing.assert_allclose(
            result['Fp1-F3'].values,
            [-25.3071, -26.5104, -27.9153],
            rtol=1e-4
        )

