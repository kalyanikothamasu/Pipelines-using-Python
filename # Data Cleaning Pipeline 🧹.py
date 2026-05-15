# Data Cleaning Pipeline 🧹

A production-ready, modular Python data cleaning pipeline for handling complex data transformations across multiple data types (CSV, JSON, structured data).

## 📋 Features

- **Multi-Format Support**: Load and clean CSV, JSON, and Excel files
- **Comprehensive Cleaning Operations**:
  - Duplicate removal with configurable strategies
  - Missing value handling (multiple imputation strategies)
  - Outlier detection (IQR and Z-score methods)
  - Text standardization and validation
  - Data type conversion
  - Row filtering with custom conditions

- **Utility Functions**: 
  - Email and phone number validation
  - Text processing (cleaning, normalization, truncation)
  - Numeric operations (safe division, value capping)
  - Date parsing and manipulation
  - Data quality reporting

- **Production Ready**:
  - Comprehensive logging
  - Error handling and validation
  - Configuration management
  - Unit tests included
  - Type hints throughout
  - Detailed docstrings

---

## 🚀 Quick Start

### Installation

1. Clone the repository or add to your existing project:
```bash
git clone <repository-url>
cd data-cleaning-pipeline
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Basic Usage

```python
from data_cleaner import DataCleaner

# Initialize cleaner
cleaner = DataCleaner()

# Load data
cleaner.load_data('raw_data.csv')

# Remove duplicates
cleaner.remove_duplicates()

# Handle missing values
cleaner.handle_missing_values(strategy='mean')

# Remove outliers
cleaner.remove_outliers(method='iqr')

# Validate
validation_report = cleaner.validate_data()

# Export
cleaner.export_data('cleaned_data.csv', format='csv')
```

---

## 📚 Detailed Usage

### 1. Loading Data

```python
from data_cleaner import DataCleaner

cleaner = DataCleaner()

# Load CSV
df = cleaner.load_data('data.csv')

# Load JSON
df = cleaner.load_data('data.json')

# Load Excel
df = cleaner.load_data('data.xlsx')
```

### 2. Removing Duplicates

```python
# Remove duplicates across all columns
cleaner.remove_duplicates()

# Remove duplicates based on specific columns
cleaner.remove_duplicates(subset=['user_id', 'email'])
```

**Explanation**: 
- Identifies rows that are exact matches
- `subset` parameter allows checking only specific columns
- Keeps the first occurrence by default

### 3. Handling Missing Values

```python
# Drop rows with any missing values
cleaner.handle_missing_values(strategy='drop')

# Fill numeric columns with mean, drop rows with text nulls
cleaner.handle_missing_values(strategy='mean')

# Fill with median (more robust to outliers)
cleaner.handle_missing_values(strategy='median')

# Forward fill (for time series data)
cleaner.handle_missing_values(strategy='forward_fill')

# Backward fill
cleaner.handle_missing_values(strategy='backward_fill')
```

**Explanation**:
- `drop`: Removes entire rows containing NaN values
- `mean`: Fills numeric columns with their average value
- `median`: Fills numeric columns with their median (better for skewed data)
- `forward_fill`/`backward_fill`: Propagates values forward/backward (useful for time series)

### 4. Removing Outliers

```python
# IQR method (recommended, robust to distribution)
cleaner.remove_outliers(method='iqr', columns=['age', 'salary'])

# Z-score method (assumes normal distribution)
cleaner.remove_outliers(method='zscore', columns=['age', 'salary'])

# Check all numeric columns
cleaner.remove_outliers(method='iqr')
```

**Explanation**:
- **IQR**: Removes values outside Q1 - 1.5×IQR to Q3 + 1.5×IQR
- **Z-score**: Removes values with |z-score| > 3 (very far from mean)

### 5. Text Standardization

```python
# Standardize all text columns
cleaner.standardize_text()

# Standardize specific columns
cleaner.standardize_text(columns=['first_name', 'email', 'city'])
```

**Does**:
- Converts to lowercase
- Removes leading/trailing whitespace
- Normalizes internal whitespace

### 6. Data Type Conversion

```python
type_map = {
    'user_id': 'int',
    'email': 'string',
    'created_date': 'datetime',
    'price': 'float',
}

cleaner.convert_data_types(type_map)
```

**Explanation**:
- Converts columns to specified types
- Handles conversion errors gracefully (sets to NaN)
- Datetime parsing supports multiple formats

### 7. Filtering Rows

```python
# Filter with lambda functions
filters = {
    'age': lambda x: x >= 18,      # Age 18+
    'status': 'active',             # Exact match
    'salary': lambda x: x > 50000,  # Salary > 50k
}

cleaner.filter_rows(filters)
```

**Explanation**:
- Apply multiple conditions simultaneously
- Supports exact matches and callable conditions (lambda)
- Rows must satisfy ALL conditions (AND logic)

### 8. Data Validation

```python
report = cleaner.validate_data()

print(f"Total rows: {report['total_rows']}")
print(f"Missing values: {report['missing_values']}")
print(f"Duplicates: {report['duplicates']}")
print(f"Data types: {report['data_types']}")
print(f"Statistics: {report['column_stats']}")
```

**Report includes**:
- Row and column counts
- Missing value statistics per column
- Duplicate count
- Data type mapping
- Summary statistics for numeric columns

### 9. Exporting Data

```python
# Export to CSV
cleaner.export_data('output.csv', format='csv')

# Export to JSON
cleaner.export_data('output.json', format='json')

# Export to Excel
cleaner.export_data('output.xlsx', format='excel')
```

---

## 🔧 Utility Functions

### Email Validation

```python
from utils import validate_email, clean_email

# Validate email format
is_valid = validate_email('user@example.com')  # True
is_valid = validate_email('invalid.email')     # False

# Standardize email
email = clean_email('  User@EXAMPLE.COM  ')    # 'user@example.com'
```

### Phone Number Handling

```python
from utils import validate_phone, clean_phone_number

# Validate phone
is_valid = validate_phone('+1 (555) 123-4567')  # True

# Extract digits only
digits = clean_phone_number('+1 (555) 123-4567')  # '15551234567'
```

### Text Processing

```python
from utils import (
    normalize_whitespace,
    remove_special_characters,
    truncate_text
)

# Normalize spaces
text = normalize_whitespace('Hello    world')  # 'Hello world'

# Remove special chars
text = remove_special_characters('Hello@World!')  # 'HelloWorld'

# Truncate
text = truncate_text('Long text', max_length=5)  # 'Lo...'
```

### Data Quality Reports

```python
from utils import get_data_quality_report

report = get_data_quality_report(df)

print(f"Completeness: {report['completeness_percent']:.2f}%")
print(f"Duplicates: {report['duplicates_percent']:.2f}%")
print(f"Memory usage: {report['memory_mb']:.2f} MB")
```

---

## ⚙️ Configuration

Edit `config.py` to customize behavior:

```python
CLEANING_CONFIG = {
    'default_steps': [
        {'method': 'remove_duplicates'},
        {'method': 'handle_missing_values', 'strategy': 'mean'},
        {'method': 'remove_outliers', 'method': 'iqr'},
    ],
    
    'outliers': {
        'method': 'iqr',
        'iqr_multiplier': 1.5,
        'zscore_threshold': 3,
    },
    
    'missing_values': {
        'default_strategy': 'mean',
        'min_valid_ratio': 0.5,
    },
}
```

---

## 🏗️ Project Structure

```
data-cleaning-pipeline/
├── data_cleaner.py          # Main DataCleaner class
├── config.py                # Configuration settings
├── utils.py                 # Utility functions
├── examples.py              # Usage examples
├── test_data_cleaner.py     # Unit tests
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── .gitignore              # Git ignore file
```

---

## 📖 Code Example: Complete Pipeline

```python
from data_cleaner import DataCleaner
from utils import get_data_quality_report

# 1. Initialize
cleaner = DataCleaner()

# 2. Load
cleaner.load_data('raw_customers.csv')

# 3. Clean
cleaner.remove_duplicates(subset=['email'])
cleaner.handle_missing_values(strategy='median')
cleaner.standardize_text(columns=['first_name', 'last_name', 'city'])
cleaner.convert_data_types({
    'user_id': 'int',
    'created_date': 'datetime',
    'annual_income': 'float',
})

# 4. Filter
filters = {
    'annual_income': lambda x: x > 0,
    'age': lambda x: x >= 18,
    'country': 'USA',
}
cleaner.filter_rows(filters)

# 5. Remove outliers
cleaner.remove_outliers(method='iqr', columns=['annual_income'])

# 6. Validate
report = cleaner.validate_data()
quality = get_data_quality_report(cleaner.get_cleaned_data())

print(f"✓ Data quality: {quality['completeness_percent']:.2f}%")
print(f"✓ Final rows: {quality['total_rows']}")

# 7. Export
cleaner.export_data('cleaned_customers.csv', format='csv')
```

---

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest test_data_cleaner.py -v

# Run specific test class
python -m pytest test_data_cleaner.py::TestDataCleanerBasics -v

# Run with coverage
python -m pytest test_data_cleaner.py --cov=. --cov-report=html
```

---

## 📊 Logging

The pipeline logs all operations:

```python
import logging

# Set log level
logging.getLogger().setLevel(logging.DEBUG)

# View logs in console or redirect to file
```

Log messages include:
- Data loading confirmation
- Rows removed/modified per operation
- Data quality metrics
- Errors and warnings

---

## 🐛 Error Handling

All functions include error handling:

```python
try:
    cleaner.load_data('nonexistent.csv')
except FileNotFoundError:
    print("File not found - please check path")

try:
    cleaner.convert_data_types({'age': 'invalid_type'})
except ValueError as e:
    print(f"Conversion error: {e}")
```

---

## 📝 Best Practices

1. **Load & Validate First**
   ```python
   cleaner.load_data('data.csv')
   report = cleaner.validate_data()
   print(report)  # Check initial state
   ```

2. **Remove Duplicates Early**
   ```python
   cleaner.remove_duplicates()  # Do this first
   ```

3. **Handle Missing Values Before Type Conversion**
   ```python
   cleaner.handle_missing_values()
   cleaner.convert_data_types(type_map)
   ```

4. **Validate After Each Major Step**
   ```python
   cleaner.remove_outliers()
   report = cleaner.validate_data()
   ```

5. **Keep Original Data**
   ```python
   raw_data = cleaner.load_data('data.csv')
   # Keep a copy before cleaning
   ```

---

## 🤝 Contributing

Contributions welcome! Please:
1. Write tests for new features
2. Update docstrings
3. Follow existing code style
4. Add examples in `examples.py`

---

## 📄 License

MIT License - feel free to use in your projects

---

## 📞 Support

For issues or questions:
1. Check `examples.py` for usage patterns
2. Review docstrings in source code
3. Run tests to verify functionality
4. Check logs for detailed error messages

---

## 📚 Further Reading

- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Data Cleaning Best Practices](https://en.wikipedia.org/wiki/Data_cleansing)
- [Outlier Detection Methods](https://en.wikipedia.org/wiki/Anomaly_detection)

---

## Version History

- **v1.0.0** (Current)
  - Initial release
  - Core cleaning functionality
  - Utility functions
  - Comprehensive tests
  - Full documentation

---

Made with ❤️ by Data Engineering Team