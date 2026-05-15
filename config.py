"""
Configuration Module for Data Cleaning Pipeline

This module contains all configurable settings for the data cleaning operations,
making it easy to adjust parameters without modifying core code.

Author: Data Engineering Team
Version: 1.0.0
"""

import logging
from pathlib import Path

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    'level': logging.INFO,
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'datefmt': '%Y-%m-%d %H:%M:%S'
}

# ============================================================================
# PATH CONFIGURATION
# ============================================================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent

# Data directories
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
CLEANED_DATA_DIR = DATA_DIR / 'cleaned'
LOGS_DIR = PROJECT_ROOT / 'logs'

# Create directories if they don't exist
for directory in [RAW_DATA_DIR, CLEANED_DATA_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ============================================================================
# DATA CLEANING CONFIGURATION
# ============================================================================

CLEANING_CONFIG = {
    # Default cleaning steps to apply if none specified
    'default_steps': [
        {'method': 'remove_duplicates', 'subset': None},
        {'method': 'handle_missing_values', 'strategy': 'mean'},
        {'method': 'remove_outliers', 'method': 'iqr'},
        {'method': 'standardize_text'},
    ],
    
    # Duplicate handling options
    'duplicates': {
        'keep': 'first',  # Options: 'first', 'last', False (remove all)
        'subset': None,   # Column(s) to consider for duplicates
    },
    
    # Missing value handling strategies
    'missing_values': {
        'default_strategy': 'mean',  # Options: 'drop', 'mean', 'median', 'forward_fill', 'backward_fill'
        'min_valid_ratio': 0.5,      # Minimum ratio of non-null values to keep column
    },
    
    # Outlier detection settings
    'outliers': {
        'method': 'iqr',              # Options: 'iqr', 'zscore'
        'iqr_multiplier': 1.5,        # Standard IQR multiplier (1.5 = standard)
        'zscore_threshold': 3,        # Z-score threshold for outlier detection
    },
    
    # Text standardization rules
    'text_standardization': {
        'lowercase': True,             # Convert to lowercase
        'strip_whitespace': True,      # Remove leading/trailing spaces
        'remove_special_chars': False, # Remove special characters (careful with emails/domains)
        'remove_extra_spaces': True,   # Replace multiple spaces with single space
    },
    
    # Data type conversion mappings
    'data_types': {
        # Example: 'date_column': 'datetime',
        # Example: 'age': 'int',
        # Example: 'price': 'float',
    },
    
    # Filtering rules (optional)
    'filter_rules': {
        # Example: 'age': lambda x: x >= 18,
        # Example: 'status': 'active',
    },
    
    # Validation thresholds
    'validation': {
        'max_missing_percent': 20,     # Warn if column has >20% missing values
        'max_duplicate_percent': 5,    # Warn if >5% duplicates found
        'require_non_empty': True,     # Require at least some non-null values
    }
}

# ============================================================================
# EXPORT CONFIGURATION
# ============================================================================

EXPORT_CONFIG = {
    'format': 'csv',                  # Default export format: 'csv', 'json', 'excel'
    'include_index': False,            # Include row index in export
    'encoding': 'utf-8',               # Character encoding for files
    'csv_separator': ',',              # CSV delimiter
}

# ============================================================================
# COLUMN-SPECIFIC RULES
# ============================================================================

# Define cleaning rules for specific columns if needed
COLUMN_RULES = {
    # Example:
    # 'email': {
    #     'standardize_text': True,
    #     'validate_email': True,
    # },
    # 'phone': {
    #     'pattern': r'^\d{3}-\d{3}-\d{4}$',
    #     'standardize': True,
    # }
}

# ============================================================================
# REGEX PATTERNS FOR TEXT CLEANING
# ============================================================================

TEXT_PATTERNS = {
    'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    'phone': r'^\+?[\d\s\-\(\)]{10,}$',
    'url': r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)',
    'alphanumeric': r'^[a-zA-Z0-9]+$',
}

# ============================================================================
# REPORT CONFIGURATION
# ============================================================================

REPORT_CONFIG = {
    'generate_validation_report': True,
    'report_format': 'json',           # Options: 'json', 'html', 'csv'
    'include_statistics': True,
    'include_quality_metrics': True,
    'output_dir': LOGS_DIR,
}


# ============================================================================
# FUNCTION TO LOAD CUSTOM CONFIG
# ============================================================================

def load_custom_config(config_file: str) -> dict:
    """
    Load custom configuration from a JSON or Python file.
    
    Args:
        config_file (str): Path to custom config file
        
    Returns:
        dict: Configuration dictionary
        
    Example:
        >>> custom_config = load_custom_config('my_config.json')
    """
    import json
    from pathlib import Path
    
    config_path = Path(config_file)
    
    if not config_path.exists():
        logging.warning(f"Config file not found: {config_file}")
        return CLEANING_CONFIG
    
    try:
        with open(config_path, 'r') as f:
            custom_config = json.load(f)
        logging.info(f"Loaded custom config from {config_file}")
        return {**CLEANING_CONFIG, **custom_config}
    except Exception as e:
        logging.error(f"Error loading config: {str(e)}")
        return CLEANING_CONFIG
