"""
Unit Tests for Data Cleaning Pipeline

This module contains comprehensive unit tests for:
- DataCleaner class methods
- Utility function validation and transformation
- Edge cases and error handling

Run tests with: python -m pytest test_data_cleaner.py -v

Author: Data Engineering Team
Version: 1.0.0
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime
from data_cleaner import DataCleaner
from utils import (
    validate_email, validate_phone, clean_email, clean_phone_number,
    remove_special_characters, normalize_whitespace, truncate_text,
    is_numeric, safe_divide, cap_values, get_data_quality_report
)


class TestDataCleanerBasics(unittest.TestCase):
    """Test basic DataCleaner functionality."""
    
    def setUp(self):
        """Set up test fixtures before each test."""
        # Create sample data
        self.test_data = pd.DataFrame({
            'id': [1, 2, 3, 4, 5, 5],  # Last 5 is duplicate
            'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve', 'Eve'],
            'email': ['alice@example.com', 'bob@example.com', None, 'david@example.com', 'eve@example.com', 'eve@example.com'],
            'age': [25, 30, None, 45, 28, 28],
            'salary': [50000, 60000, 55000, 75000, 52000, 52000],
        })
        
        self.cleaner = DataCleaner()
        self.cleaner.raw_data = self.test_data.copy()
        self.cleaner.cleaned_data = self.test_data.copy()
    
    def test_remove_duplicates(self):
        """Test duplicate removal functionality."""
        initial_rows = len(self.cleaner.cleaned_data)
        self.cleaner.remove_duplicates()
        final_rows = len(self.cleaner.cleaned_data)
        
        # Should remove 1 duplicate row
        self.assertEqual(initial_rows - final_rows, 1)
        self.assertEqual(final_rows, 5)
    
    def test_remove_duplicates_subset(self):
        """Test duplicate removal with column subset."""
        self.cleaner.remove_duplicates(subset=['id'])
        self.assertEqual(len(self.cleaner.cleaned_data), 5)
    
    def test_handle_missing_values_drop(self):
        """Test dropping rows with missing values."""
        self.cleaner.handle_missing_values(strategy='drop')
        # Should remove rows with NaN in email or age
        self.assertTrue(self.cleaner.cleaned_data.isnull().sum().sum() == 0)
    
    def test_handle_missing_values_mean(self):
        """Test filling missing values with mean."""
        self.cleaner.handle_missing_values(strategy='mean')
        # Age column should have no NaN values
        self.assertEqual(self.cleaner.cleaned_data['age'].isnull().sum(), 0)
    
    def test_convert_data_types(self):
        """Test data type conversion."""
        type_map = {'age': 'int', 'salary': 'float'}
        self.cleaner.convert_data_types(type_map)
        
        self.assertTrue(pd.api.types.is_integer_dtype(self.cleaner.cleaned_data['age']))
        self.assertTrue(pd.api.types.is_float_dtype(self.cleaner.cleaned_data['salary']))
    
    def test_standardize_text(self):
        """Test text standardization."""
        self.cleaner.cleaned_data['name'] = ['  Alice  ', '  BOB  ', '  Charlie  ', '  David  ', '  Eve  ', '  Eve  ']
        self.cleaner.standardize_text(columns=['name'])
        
        # Check that names are lowercase and stripped
        self.assertEqual(self.cleaner.cleaned_data['name'].iloc[0], 'alice')
        self.assertEqual(self.cleaner.cleaned_data['name'].iloc[1], 'bob')
        self.assertTrue(all(not x.startswith(' ') and not x.endswith(' ') for x in self.cleaner.cleaned_data['name']))
    
    def test_filter_rows(self):
        """Test row filtering."""
        initial_rows = len(self.cleaner.cleaned_data)
        self.cleaner.filter_rows({'age': lambda x: x > 30})
        
        self.assertLess(len(self.cleaner.cleaned_data), initial_rows)
        self.assertTrue(all(self.cleaner.cleaned_data['age'] > 30))
    
    def test_validate_data(self):
        """Test data validation report generation."""
        report = self.cleaner.validate_data()
        
        self.assertIn('total_rows', report)
        self.assertIn('total_columns', report)
        self.assertIn('missing_values', report)
        self.assertIn('duplicates', report)
        self.assertEqual(report['total_rows'], len(self.cleaner.cleaned_data))


class TestRemoveOutliers(unittest.TestCase):
    """Test outlier detection and removal."""
    
    def setUp(self):
        """Set up test data with outliers."""
        self.test_data = pd.DataFrame({
            'value': [10, 12, 11, 13, 9, 100],  # 100 is outlier
            'category': ['A', 'B', 'A', 'B', 'A', 'B']
        })
        
        self.cleaner = DataCleaner()
        self.cleaner.cleaned_data = self.test_data.copy()
    
    def test_remove_outliers_iqr(self):
        """Test IQR outlier detection."""
        initial_rows = len(self.cleaner.cleaned_data)
        self.cleaner.remove_outliers(method='iqr', columns=['value'])
        final_rows = len(self.cleaner.cleaned_data)
        
        # Should remove the outlier (100)
        self.assertLess(final_rows, initial_rows)
        self.assertTrue(self.cleaner.cleaned_data['value'].max() < 100)


class TestEmailValidation(unittest.TestCase):
    """Test email validation utility."""
    
    def test_valid_emails(self):
        """Test validation of valid email addresses."""
        valid_emails = [
            'user@example.com',
            'john.doe@company.co.uk',
            'test123@domain.org',
        ]
        for email in valid_emails:
            self.assertTrue(validate_email(email), f"Failed for {email}")
    
    def test_invalid_emails(self):
        """Test rejection of invalid email addresses."""
        invalid_emails = [
            'invalid.email',
            '@example.com',
            'user@',
            'user name@example.com',
        ]
        for email in invalid_emails:
            self.assertFalse(validate_email(email), f"Failed for {email}")
    
    def test_non_string_email(self):
        """Test handling of non-string input."""
        self.assertFalse(validate_email(None))
        self.assertFalse(validate_email(123))


class TestPhoneValidation(unittest.TestCase):
    """Test phone number validation and cleaning."""
    
    def test_valid_phones(self):
        """Test validation of valid phone numbers."""
        valid_phones = [
            '+1 (555) 123-4567',
            '555-123-4567',
            '5551234567',
            '+44 20 7946 0958',
        ]
        for phone in valid_phones:
            self.assertTrue(validate_phone(phone), f"Failed for {phone}")
    
    def test_clean_phone_number(self):
        """Test phone number cleaning (extracting digits)."""
        phone = '+1 (555) 123-4567'
        cleaned = clean_phone_number(phone)
        
        self.assertEqual(cleaned, '15551234567')
        self.assertTrue(cleaned.isdigit())


class TestEmailCleaning(unittest.TestCase):
    """Test email cleaning utility."""
    
    def test_clean_email(self):
        """Test email standardization."""
        test_cases = [
            ('  User@EXAMPLE.COM  ', 'user@example.com'),
            ('JOhn@Gmail.COM', 'john@gmail.com'),
            ('  spaces around  ', '  spaces around  '),
        ]
        
        for input_email, expected in test_cases:
            result = clean_email(input_email)
            self.assertEqual(result, expected)


class TestTextUtilities(unittest.TestCase):
    """Test text processing utilities."""
    
    def test_remove_special_characters(self):
        """Test special character removal."""
        text = 'Hello@World#2024!'
        result = remove_special_characters(text)
        self.assertEqual(result, 'HelloWorld2024')
    
    def test_remove_special_characters_keep(self):
        """Test keeping specific characters."""
        text = 'Hello@World#2024!'
        result = remove_special_characters(text, keep_chars='#')
        self.assertEqual(result, 'HelloWorld#2024')
    
    def test_normalize_whitespace(self):
        """Test whitespace normalization."""
        test_cases = [
            ('Hello    world', 'Hello world'),
            ('  text  with  spaces  ', 'text with spaces'),
            ('normal text', 'normal text'),
        ]
        
        for input_text, expected in test_cases:
            result = normalize_whitespace(input_text)
            self.assertEqual(result, expected)
    
    def test_truncate_text(self):
        """Test text truncation."""
        text = 'This is a long text'
        result = truncate_text(text, max_length=10)
        self.assertEqual(len(result), 10)
        self.assertTrue(result.endswith('...'))


class TestNumericUtilities(unittest.TestCase):
    """Test numeric utility functions."""
    
    def test_is_numeric(self):
        """Test numeric type checking."""
        self.assertTrue(is_numeric(42))
        self.assertTrue(is_numeric(3.14))
        self.assertTrue(is_numeric('42'))
        self.assertFalse(is_numeric('abc'))
        self.assertFalse(is_numeric(None))
    
    def test_safe_divide(self):
        """Test safe division with zero handling."""
        self.assertEqual(safe_divide(10, 2), 5.0)
        self.assertEqual(safe_divide(10, 0, default=0), 0)
        self.assertEqual(safe_divide(10, 0, default=-1), -1)
    
    def test_cap_values(self):
        """Test value capping/winsorization."""
        series = pd.Series([1, 2, 3, 4, 5, 100])
        capped = cap_values(series, lower_percentile=25, upper_percentile=75)
        
        # Values should be between 25th and 75th percentiles
        self.assertLessEqual(capped.max(), series.quantile(0.75))
        self.assertGreaterEqual(capped.min(), series.quantile(0.25))


class TestDataQuality(unittest.TestCase):
    """Test data quality assessment."""
    
    def setUp(self):
        """Set up test data."""
        self.test_data = pd.DataFrame({
            'col1': [1, 2, None, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e'],
            'col3': [1, 1, 2, 2, 2]
        })
    
    def test_data_quality_report(self):
        """Test quality report generation."""
        report = get_data_quality_report(self.test_data)
        
        self.assertEqual(report['total_rows'], 5)
        self.assertEqual(report['total_columns'], 3)
        self.assertGreater(report['completeness_percent'], 0)
        self.assertLessEqual(report['completeness_percent'], 100)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.cleaner = DataCleaner()
    
    def test_empty_dataframe(self):
        """Test handling of empty DataFrame."""
        empty_df = pd.DataFrame()
        self.cleaner.raw_data = empty_df
        self.cleaner.cleaned_data = empty_df.copy()
        
        report = self.cleaner.validate_data()
        self.assertEqual(report['total_rows'], 0)
    
    def test_single_row(self):
        """Test handling of single-row DataFrame."""
        single_df = pd.DataFrame({'col': [1]})
        self.cleaner.raw_data = single_df
        self.cleaner.cleaned_data = single_df.copy()
        
        self.cleaner.remove_duplicates()
        self.assertEqual(len(self.cleaner.cleaned_data), 1)
    
    def test_all_null_column(self):
        """Test handling of column with all null values."""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': [None, None, None]
        })
        self.cleaner.raw_data = df
        self.cleaner.cleaned_data = df.copy()
        
        self.cleaner.handle_missing_values(strategy='drop')
        # Should remove all rows since col2 is all null
        self.assertEqual(len(self.cleaner.cleaned_data), 0)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflows."""
    
    def test_complete_workflow(self):
        """Test a complete cleaning workflow."""
        # Create realistic data
        df = pd.DataFrame({
            'id': [1, 2, 3, 4, 5, 5],
            'name': ['  Alice  ', '  BOB  ', None, '  David  ', '  Eve  ', '  Eve  '],
            'email': ['alice@example.com', 'bob@example.com', None, 'david@example.com', 'eve@example.com', 'eve@example.com'],
            'age': [25, 30, 28, 45, 28, 28],
            'salary': [50000, 60000, 55000, 75000, 52000, 52000]
        })
        
        cleaner = DataCleaner()
        cleaner.raw_data = df
        cleaner.cleaned_data = df.copy()
        
        # Apply cleaning pipeline
        cleaner.remove_duplicates()
        cleaner.handle_missing_values(strategy='drop')
        cleaner.standardize_text(columns=['name'])
        cleaner.convert_data_types({'age': 'int', 'salary': 'float'})
        
        result = cleaner.get_cleaned_data()
        
        # Verify results
        self.assertEqual(len(result), 4)  # Removed 1 duplicate, 1 with null name
        self.assertEqual(result['name'].isnull().sum(), 0)
        self.assertTrue(all(x.islower() or x == '' for x in result['name']))


def run_tests():
    """Run all tests."""
    unittest.main(verbosity=2)


if __name__ == '__main__':
    run_tests()
