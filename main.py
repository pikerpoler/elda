"""
Main entry point for the EEG data processing pipeline.

This script loads raw EEG data, applies the configured processing steps,
and saves the cleaned output.
"""

import logging
from pathlib import Path
import sys

from elda.pipeline import Pipeline
from elda.steps import BipolarPairing, DropBadChannels
from elda.utils.io import load_csv, save_csv


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """
    Execute the EEG data processing pipeline.
    
    Steps:
    1. Load raw unipolar EEG data from CSV
    2. Apply bipolar re-referencing using montage configuration
    3. Remove bad channels identified during quality control
    4. Save cleaned data to output directory
    """
    # Define file paths
    base_dir = Path(__file__).parent
    data_path = base_dir / "data" / "s05.csv"
    montage_path = base_dir / "config" / "montage_longitudinal_double_banana.yaml"
    bad_channels_path = base_dir / "config" / "bad_channels.yaml"
    output_path = base_dir / "output" / "s05_cleaned.csv"
    
    logger.info("=" * 60)
    logger.info("EEG Data Processing Pipeline")
    logger.info("=" * 60)
    
    # Load input data
    logger.info(f"Loading input data from: {data_path}")
    try:
        input_data = load_csv(data_path)
        logger.info(f"Loaded data with shape: {input_data.shape}")
        logger.info(f"Input channels: {list(input_data.columns)}")
    except Exception as e:
        logger.error(f"Failed to load input data: {e}")
        return 1
    
    # Create pipeline
    logger.info("\nBuilding processing pipeline...")
    try:
        pipeline = Pipeline()
        
        # Add bipolar pairing step
        bipolar_step = BipolarPairing(montage_path)
        pipeline.add_step(bipolar_step)
        logger.info(f"  - Added step: {bipolar_step.name}")
        
        # Add bad channel removal step
        drop_step = DropBadChannels(bad_channels_path)
        pipeline.add_step(drop_step)
        logger.info(f"  - Added step: {drop_step.name}")
        
    except Exception as e:
        logger.error(f"Failed to build pipeline: {e}")
        return 1
    
    # Run pipeline
    logger.info("\nExecuting pipeline...")
    try:
        output_data = pipeline.run(input_data)
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        return 1
    
    # Save output
    logger.info(f"\nSaving output to: {output_path}")
    try:
        save_csv(output_data, output_path)
        logger.info(f"Output data shape: {output_data.shape}")
        logger.info(f"Output channels: {list(output_data.columns)}")
    except Exception as e:
        logger.error(f"Failed to save output: {e}")
        return 1
    
    # Print summary
    logger.info("\n" + "=" * 60)
    logger.info("Pipeline Summary")
    logger.info("=" * 60)
    logger.info(f"Input:  {input_data.shape[1]} channels, {input_data.shape[0]} samples")
    logger.info(f"Output: {output_data.shape[1]} channels, {output_data.shape[0]} samples")
    logger.info(f"Channels removed: {input_data.shape[1] - output_data.shape[1]}")
    logger.info("=" * 60)
    logger.info("✓ Pipeline completed successfully!")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

