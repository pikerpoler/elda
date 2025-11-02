"""
Unit tests for the DropBadChannels step.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import yaml

from elda.steps.drop_bad_channels import DropBadChannels


class TestDropBadChannels:
    """Test suite for DropBadChannels step."""
    
    def test_drop_single_channel(self):
        """Test dropping a single bad channel."""
        data = pd.DataFrame({
            'Fp1-F3': [1, 2, 3],
            'F3-C3': [4, 5, 6],
            'C3-P3': [7, 8, 9]
        })
        
        bad_channels = ['F3-C3']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        assert result.shape == (3, 2)
        assert 'Fp1-F3' in result.columns
        assert 'C3-P3' in result.columns
        assert 'F3-C3' not in result.columns
    
    def test_drop_multiple_channels(self):
        """Test dropping multiple bad channels."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4],
            'C': [5, 6],
            'D': [7, 8]
        })
        
        bad_channels = ['A', 'C']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        assert result.shape == (2, 2)
        assert list(result.columns) == ['B', 'D']
    
    def test_bad_channel_not_in_data(self):
        """Test handling when bad channel doesn't exist in data."""
        data = pd.DataFrame({
            'A': [1, 2, 3],
            'B': [4, 5, 6]
        })
        
        bad_channels = ['C']  # C doesn't exist
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should not raise error, just log warning
        assert result.shape == data.shape
        assert list(result.columns) == ['A', 'B']
    
    def test_mixed_existing_and_missing_channels(self):
        """Test with mix of existing and non-existing bad channels."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4],
            'C': [5, 6]
        })
        
        bad_channels = ['A', 'D', 'C']  # D doesn't exist
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should drop A and C, ignore D
        assert result.shape == (2, 1)
        assert list(result.columns) == ['B']
    
    def test_empty_bad_channels_list(self):
        """Test with empty bad channels list."""
        data = pd.DataFrame({
            'A': [1, 2, 3],
            'B': [4, 5, 6]
        })
        
        step = DropBadChannels([])
        result = step.transform(data)
        
        # Should return copy of original data
        assert result.shape == data.shape
        assert list(result.columns) == list(data.columns)
        pd.testing.assert_frame_equal(result, data)
    
    def test_empty_data(self):
        """Test error handling with empty DataFrame."""
        data = pd.DataFrame()
        bad_channels = ['A']
        
        step = DropBadChannels(bad_channels)
        
        with pytest.raises(ValueError, match="Input data is empty"):
            step.transform(data)
    
    def test_with_yaml_file(self):
        """Test loading bad channels from YAML file."""
        data = pd.DataFrame({
            'Fp1-F3': [1, 2],
            'F7-T3': [3, 4],
            'C3-P3': [5, 6]
        })
        
        # Create temporary YAML file
        config = {
            'bad_channels': ['Fp1-F3', 'F7-T3']
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config, f)
            temp_path = f.name
        
        try:
            step = DropBadChannels(temp_path)
            result = step.transform(data)
            
            assert result.shape == (2, 1)
            assert list(result.columns) == ['C3-P3']
        finally:
            Path(temp_path).unlink()
    
    def test_with_dict_config(self):
        """Test initialization with dictionary config."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4],
            'C': [5, 6]
        })
        
        config = {'bad_channels': ['A', 'C']}
        step = DropBadChannels(config)
        result = step.transform(data)
        
        assert result.shape == (2, 1)
        assert list(result.columns) == ['B']
    
    def test_invalid_config_no_bad_channels_key(self):
        """Test error when dict config missing 'bad_channels' key."""
        config = {'channels': ['A', 'B']}  # Wrong key
        
        with pytest.raises(ValueError, match="must contain 'bad_channels' key"):
            DropBadChannels(config)
    
    def test_all_channels_removed(self):
        """Test when all channels are marked as bad."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4]
        })
        
        bad_channels = ['A', 'B']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should produce empty DataFrame (edge case)
        assert result.empty
        assert len(result.columns) == 0
    
    def test_duplicate_bad_channels(self):
        """Test handling of duplicate entries in bad channels list."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4],
            'C': [5, 6]
        })
        
        bad_channels = ['A', 'A', 'B', 'A']  # Duplicates
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should handle duplicates gracefully
        assert result.shape == (2, 1)
        assert list(result.columns) == ['C']
    
    def test_none_in_bad_channels(self):
        """Test handling of None values in bad channels list."""
        data = pd.DataFrame({
            'A': [1, 2],
            'B': [3, 4]
        })
        
        bad_channels = ['A', None, 'B']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should filter out None and drop A and B
        assert result.empty
    
    def test_step_name(self):
        """Test that step has correct name."""
        step = DropBadChannels(['A'])
        assert step.name == "DropBadChannels"
    
    def test_preserves_data_integrity(self):
        """Test that values in remaining channels are preserved."""
        data = pd.DataFrame({
            'A': [1.5, 2.7, 3.9],
            'B': [4.1, 5.2, 6.3],
            'C': [7.8, 8.9, 9.0]
        })
        
        bad_channels = ['B']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Verify data integrity
        pd.testing.assert_series_equal(result['A'], data['A'])
        pd.testing.assert_series_equal(result['C'], data['C'])
    
    def test_case_sensitive_channel_names(self):
        """Test that channel names are case-sensitive."""
        data = pd.DataFrame({
            'Fp1-F3': [1, 2],
            'fp1-f3': [3, 4]  # Different case
        })
        
        bad_channels = ['Fp1-F3']
        step = DropBadChannels(bad_channels)
        result = step.transform(data)
        
        # Should only drop exact match
        assert result.shape == (2, 1)
        assert 'fp1-f3' in result.columns
        assert 'Fp1-F3' not in result.columns

