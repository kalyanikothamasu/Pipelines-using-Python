"""
Utility Functions for Data Cleaning Pipeline

This module provides helper functions for common data cleaning operations:
- Text processing with regex patterns
- Custom validation and transformation
- Data quality checks
- Batch processing utilities

Author: Data Engineering Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
import re
import logging
from typing import List, Callable, Dict, Any, Tuple
from datetime import datetime
from config import TEXT_PATTERNS

# Initialize logging
logger = logging.getLogger(__name__)


# ============================================================================
# TEXT VALIDATION & CLEANING UTILITIES
# ============================================================================

def validate_email(email: str) -> bool:
    """
    Validate email address format.
    
    Args:
        email (str): Email address to validate
        
    Returns:
        bool: True if valid email format, False otherwise
        
    Example:
        >>> validate_email('user@example.com')
        True
    """
    if not isinstance(email, str):
        return False
    return bool(re.match(TEXT_PATTERNS['email'], email.strip()))


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format (flexible, allows various formats).
    
    Args:
        phone (str): Phone number to validate
        
    Returns:
        bool: True if valid phone format, False otherwise
        
    Example:
        >>> validate_phone('+1 (555) 123-4567')
        True
    """
    if not isinstance(phone, str):
        return False
    return bool(re.match(TEXT_PATTERNS['phone'], phone.strip()))


def validate_url(url: str) -> bool:
    """
    Validate URL format.
    
    Args:
        url (str): URL to validate
        
    Returns:
        bool: True if valid URL format, False otherwise
        
    Example:
        >>> validate_url('https://www.example.com')
        True
    """
    if not isinstance(url, str):
        return False
    return bool(re.match(TEXT_PATTERNS['url'], url.strip()))


def clean_phone_number(phone: str) -> str:
    """
    Standardize phone number to consistent format.
    
    Removes all non-digit characters and returns digits only.
    
    Args:
        phone (str): Raw phone number
        
    Returns:
        str: Cleaned phone number (digits only)
        
    Example:
        >>> clean_phone_number('+1 (555) 123-4567')
        '15551234567'
    """
    if not isinstance(phone, str):
        return ''
    return re.sub(r'\D', '', phone)


def clean_email(email: str) -> str:
    """
    Standardize email to lowercase and strip whitespace.
    
    Args:
        email (str): Raw email address
        
    Returns:
        str: Cleaned email address
        
    Example:
        >>> clean_email('  User@EXAMPLE.COM  ')
        'user@example.com'
    """
    if not isinstance(email, str):
        return ''
    return email.strip().lower()


def remove_special_characters(text: str, keep_chars: str = '') -> str:
    """
    Remove special characters from text, optionally keeping specific ones.
    
    Args:
        text (str): Text to clean
        keep_chars (str): Characters to keep (in addition to alphanumeric)
                         Example: ' -' to keep spaces and hyphens
    
    Returns:
        str: Text with special characters removed
        
    Example:
        >>> remove_special_characters('Hello@World#2024', keep_chars='#')
        'HelloWorld#2024'
    """
    if not isinstance(text, str):
        return ''
    # Pattern: remove everything except alphanumeric, and specified keep_chars
    pattern = f'[^a-zA-Z0-9{re.escape(keep_chars)}]'
    return re.sub(pattern, '', text)


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace by replacing multiple spaces with single space.
    
    Handles leading, trailing, and multiple internal spaces.
    
    Args:
        text (str): Text with irregular whitespace
        
    Returns:
        str: Text with normalized whitespace
        
    Example:
        >>> normalize_whitespace('Hello    world  test')
        'Hello world test'
    """
    if not isinstance(text, str):
        return ''
    return ' '.join(text.split())


def truncate_text(text: str, max_length: int, suffix: str = '...') -> str:
    """
    Truncate text to maximum length with optional suffix.
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length allowed
        suffix (str): Suffix to add if truncated
        
    Returns:
        str: Truncated text
        
    Example:
        >>> truncate_text('This is a long text', max_length=10)
        'This is...'
    """
    if not isinstance(text, str):
        return ''
    if len(text) > max_length:
        return text[:max_length - len(suffix)] + suffix
    return text


# ============================================================================
# NUMERIC DATA UTILITIES
# ============================================================================

def is_numeric(value: Any) -> bool:
    """
    Check if a value is numeric.
    
    Args:
        value: Value to check
        
    Returns:
        bool: True if numeric, False otherwise
        
    Example:
        >>> is_numeric(42)
        True
        >>> is_numeric('42')
        True
    """
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def safe_divide(numerator: float, denominator: float, default: float = 0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.
    
    Args:
        numerator (float): Numerator
        denominator (float): Denominator
        default (float): Default value if division fails
        
    Returns:
        float: Result of division or default value
        
    Example:
        >>> safe_divide(10, 0, default=0)
        0
    """
    try:
        return numerator / denominator if denominator != 0 else default
    except (TypeError, ValueError):
        return default


def cap_values(series: pd.Series, lower_percentile: float = 1, 
               upper_percentile: float = 99) -> pd.Series:
    """
    Cap/winsorize values at specified percentiles.
    
    Useful for handling extreme outliers while preserving data.
    
    Args:
        series (pd.Series): Data series to cap
        lower_percentile (float): Lower percentile cutoff (0-100)
        upper_percentile (float): Upper percentile cutoff (0-100)
        
    Returns:
        pd.Series: Series with capped values
        
    Example:
        >>> capped = cap_values(df['price'], lower_percentile=5, upper_percentile=95)
    """
    lower = series.quantile(lower_percentile / 100)
    upper = series.quantile(upper_percentile / 100)
    return series.clip(lower=lower, upper=upper)


# ============================================================================
# DATE/TIME UTILITIES
# ============================================================================

def parse_date(date_string: str, formats: List[str] = None) -> datetime:
    """
    Parse date string with multiple possible formats.
    
    Tries multiple date formats to handle various input styles.
    
    Args:
        date_string (str): Date string to parse
        formats (List[str]): List of date formats to try
        
    Returns:
        datetime: Parsed datetime object or None if parsing fails
        
    Example:
        >>> parse_date('01/15/2024', formats=['%m/%d/%Y', '%Y-%m-%d'])
    """
    if not isinstance(date_string, str):
        return None
    
    # Default formats if none provided
    if formats is None:
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%Y/%m/%d',
            '%m-%d-%Y',
            '%d-%m-%Y',
            '%B %d, %Y',
            '%b %d, %Y',
        ]
    
    for date_format in formats:
        try:
            return datetime.strptime(date_string.strip(), date_format)
        except ValueError:
            continue
    
    logger.warning(f"Could not parse date: {date_string}")
    return None


def calculate_age(birth_date: datetime, reference_date: datetime = None) -> int:
    """
    Calculate age in years from birth date.
    
    Args:
        birth_date (datetime): Birth date
        reference_date (datetime): Reference date (default: today)
        
    Returns:
        int: Age in years
        
    Example:
        >>> birth = datetime(1990, 5, 15)
        >>> calculate_age(birth)
        33
    """
    if reference_date is None:
        reference_date = datetime.now()
    
    age = reference_date.year - birth_date.year
    if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


# ============================================================================
# DATAFRAME UTILITIES
# ============================================================================

def get_memory_usage(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get detailed memory usage information for a DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame to analyze
        
    Returns:
        Dict: Memory usage statistics
        
    Example:
        >>> memory_info = get_memory_usage(df)
        >>> print(f"Total memory: {memory_info['total_mb']:.2f} MB")
    """
    memory_usage = df.memory_usage(deep=True).sum() / 1024**2  # Convert to MB
    return {
        'total_mb': memory_usage,
        'rows': len(df),
        'columns': len(df.columns),
        'mb_per_row': memory_usage / len(df) if len(df) > 0 else 0,
    }


def find_matching_columns(df: pd.DataFrame, pattern: str) -> List[str]:
    """
    Find columns matching a regex pattern.
    
    Args:
        df (pd.DataFrame): DataFrame to search
        pattern (str): Regex pattern to match
        
    Returns:
        List[str]: Column names matching pattern
        
    Example:
        >>> find_matching_columns(df, r'^date_')
        ['date_created', 'date_modified']
    """
    matching = []
    for col in df.columns:
        if re.search(pattern, col):
            matching.append(col)
    return matching


def rename_columns_batch(df: pd.DataFrame, rule: Callable[[str], str]) -> pd.DataFrame:
    """
    Apply a transformation function to all column names.
    
    Args:
        df (pd.DataFrame): DataFrame to transform
        rule (Callable): Function that transforms column name
        
    Returns:
        pd.DataFrame: DataFrame with renamed columns
        
    Example:
        >>> # Convert all columns to lowercase with underscores
        >>> df = rename_columns_batch(df, lambda x: x.lower().replace(' ', '_'))
    """
    df.columns = [rule(col) for col in df.columns]
    return df


def split_columns(df: pd.DataFrame, column: str, delimiter: str, 
                  new_names: List[str] = None) -> pd.DataFrame:
    """
    Split a column into multiple columns based on delimiter.
    
    Args:
        df (pd.DataFrame): Input DataFrame
        column (str): Column to split
        delimiter (str): Delimiter to split on
        new_names (List[str]): Names for new columns
        
    Returns:
        pd.DataFrame: DataFrame with split columns added
        
    Example:
        >>> df = split_columns(df, 'full_name', ' ', new_names=['first_name', 'last_name'])
    """
    split_data = df[column].str.split(delimiter, expand=True)
    if new_names:
        split_data.columns = new_names
    return pd.concat([df, split_data], axis=1)


def get_data_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate comprehensive data quality report.
    
    Args:
        df (pd.DataFrame): DataFrame to analyze
        
    Returns:
        Dict: Quality metrics and statistics
        
    Example:
        >>> report = get_data_quality_report(df)
        >>> print(report['completeness_percent'])
    """
    total_cells = len(df) * len(df.columns)
    missing_cells = df.isnull().sum().sum()
    
    report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'total_cells': total_cells,
        'missing_cells': missing_cells,
        'missing_percent': (missing_cells / total_cells * 100) if total_cells > 0 else 0,
        'completeness_percent': 100 - (missing_cells / total_cells * 100) if total_cells > 0 else 100,
        'duplicates_count': len(df) - len(df.drop_duplicates()),
        'duplicates_percent': ((len(df) - len(df.drop_duplicates())) / len(df) * 100) if len(df) > 0 else 0,
        'memory_mb': df.memory_usage(deep=True).sum() / 1024**2,
        'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
        'text_columns': len(df.select_dtypes(include=['object']).columns),
    }
    
    return report


# ============================================================================
# CUSTOM TRANSFORMATION UTILITIES
# ============================================================================

def apply_custom_transform(df: pd.DataFrame, transforms: Dict[str, Callable]) -> pd.DataFrame:
    """
    Apply custom transformation functions to specific columns.
    
    Args:
        df (pd.DataFrame): Input DataFrame
        transforms (Dict[str, Callable]): Mapping of column names to transformation functions
        
    Returns:
        pd.DataFrame: DataFrame with applied transformations
        
    Example:
        >>> transforms = {
        ...     'age': lambda x: x * 2,
        ...     'name': lambda x: x.upper()
        ... }
        >>> df = apply_custom_transform(df, transforms)
    """
    result = df.copy()
    for column, func in transforms.items():
        if column in result.columns:
            try:
                result[column] = result[column].apply(func)
                logger.info(f"Applied transformation to column: {column}")
            except Exception as e:
                logger.error(f"Error transforming column {column}: {str(e)}")
    
    return result


if __name__ == '__main__':
    # Example usage of utility functions
    logger.info("Testing utility functions...")
    
    # Test email validation
    print(f"Valid email: {validate_email('test@example.com')}")
    print(f"Invalid email: {validate_email('invalid.email')}")
    
    # Test phone cleaning
    print(f"Cleaned phone: {clean_phone_number('+1 (555) 123-4567')}")
    
    # Test whitespace normalization
    print(f"Normalized: {normalize_whitespace('Hello    world  test')}")
