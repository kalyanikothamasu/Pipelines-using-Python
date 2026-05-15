"""
Data Cleaning Pipeline Module

This module provides a comprehensive data cleaning pipeline capable of handling
mixed data types (CSV, JSON, structured data) with multiple transformation steps.

Author: Data Engineering Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
import logging
from typing import Union, List, Dict, Any, Optional
from pathlib import Path
import json
from datetime import datetime
from config import CLEANING_CONFIG, LOGGING_CONFIG

# Initialize logging
logging.basicConfig(**LOGGING_CONFIG)
logger = logging.getLogger(__name__)


class DataCleaner:
    """
    Main class for orchestrating data cleaning operations.
    
    This class handles:
    - Loading data from multiple formats (CSV, JSON)
    - Applying transformations and cleaning rules
    - Validation of data quality
    - Exporting cleaned data
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the DataCleaner with optional configuration.
        
        Args:
            config (Dict, optional): Custom configuration dictionary. 
                                    Defaults to CLEANING_CONFIG from config module.
        """
        self.config = config or CLEANING_CONFIG
        self.raw_data = None
        self.cleaned_data = None
        self.validation_report = {}
        logger.info("DataCleaner initialized")

    def load_data(self, filepath: Union[str, Path]) -> pd.DataFrame:
        """
        Load data from file (CSV or JSON format).
        
        Args:
            filepath (str or Path): Path to the data file
            
        Returns:
            pd.DataFrame: Loaded data as pandas DataFrame
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
            
        Example:
            >>> cleaner = DataCleaner()
            >>> df = cleaner.load_data('raw_data.csv')
        """
        filepath = Path(filepath)
        
        # Validate file exists
        if not filepath.exists():
            logger.error(f"File not found: {filepath}")
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            # Load based on file extension
            if filepath.suffix.lower() == '.csv':
                self.raw_data = pd.read_csv(filepath, low_memory=False)
                logger.info(f"Loaded CSV file: {filepath} ({len(self.raw_data)} rows)")
                
            elif filepath.suffix.lower() == '.json':
                self.raw_data = pd.read_json(filepath)
                logger.info(f"Loaded JSON file: {filepath} ({len(self.raw_data)} rows)")
                
            else:
                raise ValueError(f"Unsupported file format: {filepath.suffix}")
            
            return self.raw_data
            
        except Exception as e:
            logger.error(f"Error loading file {filepath}: {str(e)}")
            raise

    def remove_duplicates(self, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Remove duplicate rows from the dataset.
        
        This function identifies and removes rows that are exact duplicates,
        optionally based on specific columns only.
        
        Args:
            subset (List[str], optional): Column names to consider for duplicates.
                                         If None, considers all columns.
        
        Returns:
            pd.DataFrame: DataFrame with duplicates removed
            
        Example:
            >>> cleaner.remove_duplicates(subset=['user_id', 'email'])
        """
        if self.raw_data is None:
            logger.warning("No data loaded. Call load_data() first.")
            return None
        
        initial_rows = len(self.raw_data)
        
        # Remove duplicates based on subset or all columns
        self.cleaned_data = self.raw_data.drop_duplicates(subset=subset, keep='first')
        
        removed_count = initial_rows - len(self.cleaned_data)
        logger.info(f"Removed {removed_count} duplicate rows")
        
        return self.cleaned_data

    def handle_missing_values(self, strategy: str = 'drop') -> pd.DataFrame:
        """
        Handle missing/NaN values in the dataset.
        
        Args:
            strategy (str): How to handle missing values:
                - 'drop': Remove rows with missing values
                - 'mean': Fill numeric columns with mean
                - 'median': Fill numeric columns with median
                - 'forward_fill': Forward fill (for time series)
                - 'backward_fill': Backward fill (for time series)
        
        Returns:
            pd.DataFrame: DataFrame with missing values handled
            
        Example:
            >>> cleaner.handle_missing_values(strategy='mean')
        """
        if self.cleaned_data is None:
            self.cleaned_data = self.raw_data.copy()
        
        initial_nulls = self.cleaned_data.isnull().sum().sum()
        
        if initial_nulls == 0:
            logger.info("No missing values found")
            return self.cleaned_data
        
        try:
            # Apply strategy for handling missing values
            if strategy == 'drop':
                self.cleaned_data = self.cleaned_data.dropna()
                logger.info(f"Dropped rows with missing values. Removed {initial_nulls} null entries")
                
            elif strategy == 'mean':
                # Fill numeric columns with mean, drop others
                numeric_cols = self.cleaned_data.select_dtypes(include=[np.number]).columns
                self.cleaned_data[numeric_cols] = self.cleaned_data[numeric_cols].fillna(
                    self.cleaned_data[numeric_cols].mean()
                )
                self.cleaned_data = self.cleaned_data.dropna()
                logger.info("Filled numeric columns with mean, dropped remaining nulls")
                
            elif strategy == 'median':
                # Fill with median (more robust to outliers)
                numeric_cols = self.cleaned_data.select_dtypes(include=[np.number]).columns
                self.cleaned_data[numeric_cols] = self.cleaned_data[numeric_cols].fillna(
                    self.cleaned_data[numeric_cols].median()
                )
                self.cleaned_data = self.cleaned_data.dropna()
                logger.info("Filled numeric columns with median, dropped remaining nulls")
                
            elif strategy == 'forward_fill':
                self.cleaned_data = self.cleaned_data.fillna(method='ffill')
                logger.info("Applied forward fill strategy")
                
            elif strategy == 'backward_fill':
                self.cleaned_data = self.cleaned_data.fillna(method='bfill')
                logger.info("Applied backward fill strategy")
            
            else:
                logger.warning(f"Unknown strategy: {strategy}. Defaulting to 'drop'")
                self.cleaned_data = self.cleaned_data.dropna()
            
            return self.cleaned_data
            
        except Exception as e:
            logger.error(f"Error handling missing values: {str(e)}")
            raise

    def remove_outliers(self, method: str = 'iqr', columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Remove or flag outliers in numeric columns.
        
        Args:
            method (str): Method for outlier detection:
                - 'iqr': Interquartile Range (robust to skewed distributions)
                - 'zscore': Z-score (assumes normal distribution)
            columns (List[str], optional): Specific columns to check. 
                                          If None, checks all numeric columns.
        
        Returns:
            pd.DataFrame: DataFrame with outliers removed
            
        Example:
            >>> cleaner.remove_outliers(method='iqr', columns=['age', 'price'])
        """
        if self.cleaned_data is None:
            self.cleaned_data = self.raw_data.copy()
        
        # Select numeric columns
        if columns is None:
            columns = self.cleaned_data.select_dtypes(include=[np.number]).columns.tolist()
        
        initial_rows = len(self.cleaned_data)
        
        try:
            if method == 'iqr':
                # IQR method: Remove values outside Q1 - 1.5*IQR to Q3 + 1.5*IQR
                Q1 = self.cleaned_data[columns].quantile(0.25)
                Q3 = self.cleaned_data[columns].quantile(0.75)
                IQR = Q3 - Q1
                
                # Create mask for valid values
                mask = ~((self.cleaned_data[columns] < (Q1 - 1.5 * IQR)) | 
                        (self.cleaned_data[columns] > (Q3 + 1.5 * IQR))).any(axis=1)
                self.cleaned_data = self.cleaned_data[mask]
                logger.info(f"IQR method: Removed {initial_rows - len(self.cleaned_data)} outliers")
                
            elif method == 'zscore':
                # Z-score method: Remove values with |z-score| > 3
                from scipy import stats
                z_scores = np.abs(stats.zscore(self.cleaned_data[columns], nan_policy='omit'))
                mask = (z_scores < 3).all(axis=1)
                self.cleaned_data = self.cleaned_data[mask]
                logger.info(f"Z-score method: Removed {initial_rows - len(self.cleaned_data)} outliers")
            
            else:
                logger.warning(f"Unknown method: {method}. Defaulting to 'iqr'")
                return self.remove_outliers(method='iqr', columns=columns)
            
            return self.cleaned_data
            
        except Exception as e:
            logger.error(f"Error removing outliers: {str(e)}")
            raise

    def standardize_text(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Standardize text columns (lowercase, strip whitespace, remove special chars).
        
        Args:
            columns (List[str], optional): Specific text columns to standardize.
                                          If None, applies to all string columns.
        
        Returns:
            pd.DataFrame: DataFrame with standardized text
            
        Example:
            >>> cleaner.standardize_text(columns=['name', 'email'])
        """
        if self.cleaned_data is None:
            self.cleaned_data = self.raw_data.copy()
        
        # Select string columns if not specified
        if columns is None:
            columns = self.cleaned_data.select_dtypes(include=['object']).columns.tolist()
        
        try:
            for col in columns:
                if col in self.cleaned_data.columns:
                    # Convert to lowercase, strip whitespace
                    self.cleaned_data[col] = (self.cleaned_data[col]
                                             .astype(str)
                                             .str.lower()
                                             .str.strip())
            
            logger.info(f"Standardized text in columns: {columns}")
            return self.cleaned_data
            
        except Exception as e:
            logger.error(f"Error standardizing text: {str(e)}")
            raise

    def convert_data_types(self, type_map: Dict[str, str]) -> pd.DataFrame:
        """
        Convert columns to specified data types.
        
        Args:
            type_map (Dict[str, str]): Mapping of column names to target types.
                                      e.g., {'age': 'int', 'price': 'float', 'date': 'datetime'}
        
        Returns:
            pd.DataFrame: DataFrame with converted types
            
        Example:
            >>> cleaner.convert_data_types({'age': 'int', 'date': 'datetime'})
        """
        if self.cleaned_data is None:
            self.cleaned_data = self.raw_data.copy()
        
        try:
            for col, dtype in type_map.items():
                if col in self.cleaned_data.columns:
                    if dtype == 'datetime':
                        self.cleaned_data[col] = pd.to_datetime(self.cleaned_data[col], errors='coerce')
                    elif dtype == 'int':
                        self.cleaned_data[col] = pd.to_numeric(self.cleaned_data[col], errors='coerce').astype('Int64')
                    elif dtype == 'float':
                        self.cleaned_data[col] = pd.to_numeric(self.cleaned_data[col], errors='coerce')
                    elif dtype == 'string':
                        self.cleaned_data[col] = self.cleaned_data[col].astype(str)
                    else:
                        self.cleaned_data[col] = self.cleaned_data[col].astype(dtype)
            
            logger.info(f"Converted data types for columns: {list(type_map.keys())}")
            return self.cleaned_data
            
        except Exception as e:
            logger.error(f"Error converting data types: {str(e)}")
            raise

    def filter_rows(self, conditions: Dict[str, Any]) -> pd.DataFrame:
        """
        Filter rows based on multiple conditions.
        
        Args:
            conditions (Dict[str, Any]): Dictionary of column conditions.
                                        e.g., {'age': ('>= 18'), 'status': 'active'}
        
        Returns:
            pd.DataFrame: Filtered DataFrame
            
        Example:
            >>> cleaner.filter_rows({'age': lambda x: x >= 18, 'status': 'active'})
        """
        if self.cleaned_data is None:
            self.cleaned_data = self.raw_data.copy()
        
        initial_rows = len(self.cleaned_data)
        
        try:
            for col, condition in conditions.items():
                if col in self.cleaned_data.columns:
                    if callable(condition):
                        # If condition is a function/lambda
                        self.cleaned_data = self.cleaned_data[self.cleaned_data[col].apply(condition)]
                    else:
                        # If condition is a value
                        self.cleaned_data = self.cleaned_data[self.cleaned_data[col] == condition]
            
            removed = initial_rows - len(self.cleaned_data)
            logger.info(f"Filtered data: Removed {removed} rows based on conditions")
            return self.cleaned_data
            
        except Exception as e:
            logger.error(f"Error filtering rows: {str(e)}")
            raise

    def validate_data(self) -> Dict[str, Any]:
        """
        Validate data quality and generate a report.
        
        Returns:
            Dict: Validation report with quality metrics
        """
        if self.cleaned_data is None:
            logger.warning("No cleaned data to validate")
            return {}
        
        self.validation_report = {
            'timestamp': datetime.now().isoformat(),
            'total_rows': len(self.cleaned_data),
            'total_columns': len(self.cleaned_data.columns),
            'missing_values': self.cleaned_data.isnull().sum().to_dict(),
            'duplicates': len(self.cleaned_data) - len(self.cleaned_data.drop_duplicates()),
            'data_types': self.cleaned_data.dtypes.astype(str).to_dict(),
            'column_stats': {}
        }
        
        # Add statistics for numeric columns
        for col in self.cleaned_data.select_dtypes(include=[np.number]).columns:
            self.validation_report['column_stats'][col] = {
                'mean': float(self.cleaned_data[col].mean()),
                'median': float(self.cleaned_data[col].median()),
                'std': float(self.cleaned_data[col].std()),
                'min': float(self.cleaned_data[col].min()),
                'max': float(self.cleaned_data[col].max())
            }
        
        logger.info("Data validation completed")
        return self.validation_report

    def export_data(self, filepath: Union[str, Path], format: str = 'csv') -> None:
        """
        Export cleaned data to file.
        
        Args:
            filepath (str or Path): Output file path
            format (str): Export format ('csv', 'json', 'excel')
            
        Example:
            >>> cleaner.export_data('cleaned_data.csv', format='csv')
        """
        if self.cleaned_data is None:
            logger.error("No cleaned data to export")
            raise ValueError("No cleaned data available")
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            if format == 'csv':
                self.cleaned_data.to_csv(filepath, index=False)
                logger.info(f"Exported data to CSV: {filepath}")
                
            elif format == 'json':
                self.cleaned_data.to_json(filepath, orient='records', indent=2)
                logger.info(f"Exported data to JSON: {filepath}")
                
            elif format == 'excel':
                self.cleaned_data.to_excel(filepath, index=False, sheet_name='cleaned_data')
                logger.info(f"Exported data to Excel: {filepath}")
            
            else:
                raise ValueError(f"Unsupported format: {format}")
        
        except Exception as e:
            logger.error(f"Error exporting data: {str(e)}")
            raise

    def get_cleaned_data(self) -> pd.DataFrame:
        """
        Return the cleaned dataset.
        
        Returns:
            pd.DataFrame: The cleaned data
        """
        return self.cleaned_data

    def reset(self) -> None:
        """Reset the cleaner to initial state."""
        self.raw_data = None
        self.cleaned_data = None
        self.validation_report = {}
        logger.info("DataCleaner reset to initial state")


def run_cleaning_pipeline(input_file: str, output_file: str, 
                         cleaning_steps: Optional[List[Dict[str, Any]]] = None) -> pd.DataFrame:
    """
    Run a complete cleaning pipeline with specified steps.
    
    This is a convenience function that orchestrates the entire cleaning process.
    
    Args:
        input_file (str): Path to raw data file
        output_file (str): Path for cleaned data output
        cleaning_steps (List[Dict], optional): List of cleaning steps to apply.
                                              If None, uses default steps from config.
    
    Returns:
        pd.DataFrame: The cleaned dataset
        
    Example:
        >>> steps = [
        ...     {'method': 'remove_duplicates'},
        ...     {'method': 'handle_missing_values', 'strategy': 'mean'},
        ...     {'method': 'remove_outliers', 'method': 'iqr'}
        ... ]
        >>> df = run_cleaning_pipeline('raw.csv', 'cleaned.csv', steps)
    """
    # Initialize cleaner
    cleaner = DataCleaner()
    
    # Load data
    cleaner.load_data(input_file)
    
    # Apply cleaning steps (use defaults if not provided)
    steps = cleaning_steps or CLEANING_CONFIG.get('default_steps', [])
    
    for step in steps:
        method = step.pop('method')
        logger.info(f"Executing step: {method}")
        
        if hasattr(cleaner, method):
            getattr(cleaner, method)(**step)
        else:
            logger.warning(f"Unknown method: {method}")
    
    # Validate
    cleaner.validate_data()
    
    # Export
    cleaner.export_data(output_file)
    
    logger.info(f"Pipeline completed. Output saved to {output_file}")
    return cleaner.get_cleaned_data()


if __name__ == '__main__':
    # Example usage
    logger.info("Starting data cleaning pipeline example")
    
    # Define cleaning steps
    cleaning_steps = [
        {'method': 'remove_duplicates'},
        {'method': 'handle_missing_values', 'strategy': 'mean'},
        {'method': 'remove_outliers', 'method': 'iqr'},
        {'method': 'standardize_text'},
    ]
    
    # Run pipeline (you would replace with actual file paths)
    # result = run_cleaning_pipeline('raw_data.csv', 'cleaned_data.csv', cleaning_steps)
