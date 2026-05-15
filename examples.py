"""
Example Usage Script for Data Cleaning Pipeline

This script demonstrates how to use the DataCleaner class and utility functions
for real-world data cleaning scenarios.

Author: Data Engineering Team
Version: 1.0.0
"""

import logging
import json
from pathlib import Path
from data_cleaner import DataCleaner, run_cleaning_pipeline
from config import CLEANED_DATA_DIR, RAW_DATA_DIR, LOGGING_CONFIG
from utils import (
    validate_email, clean_email, clean_phone_number, 
    validate_phone, get_data_quality_report, apply_custom_transform
)

# Initialize logging
logging.basicConfig(**LOGGING_CONFIG)
logger = logging.getLogger(__name__)


# ============================================================================
# EXAMPLE 1: Basic CSV Cleaning Pipeline
# ============================================================================

def example_basic_cleaning():
    """
    Example 1: Basic data cleaning workflow.
    
    This example shows:
    - Loading CSV data
    - Removing duplicates
    - Handling missing values
    - Converting data types
    - Exporting results
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 1: Basic CSV Cleaning Pipeline")
    logger.info("=" * 80)
    
    # Initialize cleaner
    cleaner = DataCleaner()
    
    # Load data (replace with your actual file path)
    try:
        cleaner.load_data('sample_data.csv')
    except FileNotFoundError:
        logger.warning("Sample data file not found. Skipping this example.")
        return
    
    # Step 1: Remove duplicates
    logger.info("Step 1: Removing duplicate records...")
    cleaner.remove_duplicates()
    
    # Step 2: Handle missing values using mean strategy
    logger.info("Step 2: Handling missing values...")
    cleaner.handle_missing_values(strategy='mean')
    
    # Step 3: Convert data types
    logger.info("Step 3: Converting data types...")
    type_conversions = {
        'date_created': 'datetime',
        'user_id': 'int',
        'amount': 'float',
    }
    cleaner.convert_data_types(type_conversions)
    
    # Step 4: Validate cleaned data
    logger.info("Step 4: Validating data quality...")
    validation_report = cleaner.validate_data()
    logger.info(f"Validation Report: {json.dumps(validation_report, indent=2, default=str)}")
    
    # Step 5: Export cleaned data
    logger.info("Step 5: Exporting cleaned data...")
    output_path = CLEANED_DATA_DIR / 'example1_cleaned.csv'
    cleaner.export_data(output_path, format='csv')
    
    logger.info(f"✓ Example 1 completed. Output: {output_path}")
    logger.info("")


# ============================================================================
# EXAMPLE 2: Advanced Cleaning with Text Standardization
# ============================================================================

def example_text_standardization():
    """
    Example 2: Advanced text cleaning and standardization.
    
    This example shows:
    - Text standardization (lowercase, trim whitespace)
    - Email validation and cleaning
    - Phone number cleaning
    - Custom column transformations
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 2: Text Standardization & Validation")
    logger.info("=" * 80)
    
    cleaner = DataCleaner()
    
    try:
        cleaner.load_data('customer_data.csv')
    except FileNotFoundError:
        logger.warning("Customer data file not found. Skipping this example.")
        return
    
    # Step 1: Standardize text columns
    logger.info("Step 1: Standardizing text fields...")
    text_columns = ['first_name', 'last_name', 'email', 'city']
    cleaner.standardize_text(columns=text_columns)
    
    # Step 2: Apply custom transformations
    logger.info("Step 2: Applying custom transformations...")
    data = cleaner.get_cleaned_data()
    
    # Create custom transform functions
    transforms = {
        'email': lambda x: clean_email(x) if isinstance(x, str) else x,
        'phone': lambda x: clean_phone_number(x) if isinstance(x, str) else x,
        'first_name': lambda x: x.title() if isinstance(x, str) else x,  # Title case
    }
    
    # Apply transformations
    data = apply_custom_transform(data, transforms)
    cleaner.cleaned_data = data
    
    # Step 3: Validate emails (example filter)
    logger.info("Step 3: Filtering valid emails...")
    if 'email' in cleaner.cleaned_data.columns:
        # Keep only rows with valid email addresses
        before_count = len(cleaner.cleaned_data)
        cleaner.cleaned_data = cleaner.cleaned_data[
            cleaner.cleaned_data['email'].apply(validate_email)
        ]
        after_count = len(cleaner.cleaned_data)
        logger.info(f"Removed {before_count - after_count} invalid emails")
    
    # Step 4: Export results
    logger.info("Step 4: Exporting standardized data...")
    output_path = CLEANED_DATA_DIR / 'example2_standardized.csv'
    cleaner.export_data(output_path, format='csv')
    
    logger.info(f"✓ Example 2 completed. Output: {output_path}")
    logger.info("")


# ============================================================================
# EXAMPLE 3: Outlier Detection and Removal
# ============================================================================

def example_outlier_handling():
    """
    Example 3: Detecting and handling outliers.
    
    This example shows:
    - Loading numeric data
    - Outlier detection using IQR method
    - Outlier detection using Z-score method
    - Data quality reporting
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 3: Outlier Detection & Removal")
    logger.info("=" * 80)
    
    cleaner = DataCleaner()
    
    try:
        cleaner.load_data('sales_data.csv')
    except FileNotFoundError:
        logger.warning("Sales data file not found. Skipping this example.")
        return
    
    # Get initial statistics
    logger.info("Initial data statistics:")
    initial_report = get_data_quality_report(cleaner.raw_data)
    logger.info(f"  Rows: {initial_report['total_rows']}")
    logger.info(f"  Duplicates: {initial_report['duplicates_count']}")
    
    # Step 1: Remove duplicates
    logger.info("Step 1: Removing duplicates...")
    cleaner.remove_duplicates()
    
    # Step 2: Handle missing values
    logger.info("Step 2: Handling missing values...")
    cleaner.handle_missing_values(strategy='median')
    
    # Step 3: Remove outliers using IQR method
    logger.info("Step 3: Removing outliers (IQR method)...")
    numeric_cols = ['price', 'quantity', 'revenue']
    cleaner.remove_outliers(method='iqr', columns=numeric_cols)
    
    # Step 4: Generate quality report
    logger.info("Step 4: Generating data quality report...")
    final_report = get_data_quality_report(cleaner.get_cleaned_data())
    logger.info(f"  Final rows: {final_report['total_rows']}")
    logger.info(f"  Completeness: {final_report['completeness_percent']:.2f}%")
    logger.info(f"  Duplicates remaining: {final_report['duplicates_count']}")
    
    # Step 5: Export
    logger.info("Step 5: Exporting cleaned data...")
    output_path = CLEANED_DATA_DIR / 'example3_outliers_removed.csv'
    cleaner.export_data(output_path, format='csv')
    
    logger.info(f"✓ Example 3 completed. Output: {output_path}")
    logger.info("")


# ============================================================================
# EXAMPLE 4: Complete Pipeline with Multiple Steps
# ============================================================================

def example_complete_pipeline():
    """
    Example 4: Running a complete end-to-end cleaning pipeline.
    
    This example shows:
    - Defining a multi-step cleaning pipeline
    - Using the run_cleaning_pipeline convenience function
    - Generating final validation report
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 4: Complete End-to-End Pipeline")
    logger.info("=" * 80)
    
    # Define the complete cleaning pipeline
    cleaning_steps = [
        {
            'method': 'remove_duplicates',
            'subset': None,  # Consider all columns
        },
        {
            'method': 'handle_missing_values',
            'strategy': 'mean',  # Fill numeric columns with mean
        },
        {
            'method': 'remove_outliers',
            'method': 'iqr',  # Use IQR for outlier detection
        },
        {
            'method': 'standardize_text',
            # Will standardize all text columns
        },
    ]
    
    # Run the pipeline
    try:
        logger.info("Executing complete pipeline...")
        result_df = run_cleaning_pipeline(
            input_file='raw_data.csv',
            output_file=CLEANED_DATA_DIR / 'example4_complete_pipeline.csv',
            cleaning_steps=cleaning_steps
        )
        
        # Generate final report
        logger.info("Pipeline Summary:")
        logger.info(f"  Processed rows: {len(result_df)}")
        logger.info(f"  Processed columns: {len(result_df.columns)}")
        
        logger.info(f"✓ Example 4 completed successfully")
        logger.info("")
        
    except FileNotFoundError:
        logger.warning("Input file not found. Skipping this example.")


# ============================================================================
# EXAMPLE 5: Custom Filtering and Date Handling
# ============================================================================

def example_custom_filtering():
    """
    Example 5: Applying custom filters and date transformations.
    
    This example shows:
    - Filtering rows based on conditions
    - Date handling and conversion
    - Complex conditional filtering
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 5: Custom Filtering & Date Handling")
    logger.info("=" * 80)
    
    cleaner = DataCleaner()
    
    try:
        cleaner.load_data('transaction_data.csv')
    except FileNotFoundError:
        logger.warning("Transaction data file not found. Skipping this example.")
        return
    
    # Step 1: Convert date columns
    logger.info("Step 1: Converting date columns...")
    type_conversions = {
        'transaction_date': 'datetime',
        'created_date': 'datetime',
        'amount': 'float',
    }
    cleaner.convert_data_types(type_conversions)
    
    # Step 2: Apply custom filters
    logger.info("Step 2: Applying custom filters...")
    
    # Example filters
    filters = {
        'amount': lambda x: x > 0,  # Only positive amounts
        'status': 'completed',      # Only completed transactions
    }
    cleaner.filter_rows(filters)
    
    # Step 3: Get quality metrics
    logger.info("Step 3: Computing quality metrics...")
    report = get_data_quality_report(cleaner.get_cleaned_data())
    logger.info(f"  Filtered rows: {report['total_rows']}")
    logger.info(f"  Completeness: {report['completeness_percent']:.2f}%")
    
    # Step 4: Export
    logger.info("Step 4: Exporting filtered data...")
    output_path = CLEANED_DATA_DIR / 'example5_filtered.csv'
    cleaner.export_data(output_path, format='csv')
    
    logger.info(f"✓ Example 5 completed. Output: {output_path}")
    logger.info("")


# ============================================================================
# EXAMPLE 6: Multi-Format Data Handling
# ============================================================================

def example_json_handling():
    """
    Example 6: Loading and cleaning JSON data.
    
    This example shows:
    - Loading JSON files
    - Handling nested structures
    - Converting to standard format
    """
    logger.info("=" * 80)
    logger.info("EXAMPLE 6: JSON Data Handling")
    logger.info("=" * 80)
    
    cleaner = DataCleaner()
    
    try:
        logger.info("Loading JSON data...")
        cleaner.load_data('data.json')
        
        # Apply standard cleaning
        logger.info("Applying standard cleaning...")
        cleaner.remove_duplicates()
        cleaner.handle_missing_values(strategy='drop')
        
        # Export to multiple formats
        logger.info("Exporting in multiple formats...")
        cleaner.export_data(CLEANED_DATA_DIR / 'example6_from_json.csv', format='csv')
        cleaner.export_data(CLEANED_DATA_DIR / 'example6_from_json.json', format='json')
        
        logger.info(f"✓ Example 6 completed")
        logger.info("")
        
    except FileNotFoundError:
        logger.warning("JSON data file not found. Skipping this example.")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main function to run all examples.
    
    Uncomment the examples you want to run.
    """
    logger.info("\n")
    logger.info("╔" + "=" * 78 + "╗")
    logger.info("║" + " " * 78 + "║")
    logger.info("║" + "  DATA CLEANING PIPELINE - USAGE EXAMPLES".center(78) + "║")
    logger.info("║" + " " * 78 + "║")
    logger.info("╚" + "=" * 78 + "╝")
    logger.info("\n")
    
    # Run examples (uncomment to execute)
    # example_basic_cleaning()
    # example_text_standardization()
    # example_outlier_handling()
    # example_complete_pipeline()
    # example_custom_filtering()
    # example_json_handling()
    
    logger.info("=" * 80)
    logger.info("All examples completed!")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
