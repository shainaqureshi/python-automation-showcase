# Data Validator

Automated data quality checks and validation reporting for data pipelines.

## Features

- **Completeness Checks**: Identify missing values
- **Duplicate Detection**: Find duplicate records
- **Data Type Validation**: Ensure schema compliance
- **Range Validation**: Check numeric values are within bounds
- **Automated Reporting**: Generate detailed validation reports

## Usage

```python
from validator import DataValidator
import pandas as pd

# Load your data
df = pd.read_csv('your_data.csv')

# Initialize validator
validator = DataValidator(output_dir='./reports')

# Define validation rules
config = {
    'expected_types': {
        'customer_id': 'int',
        'amount': 'float',
        'date': 'datetime'
    },
    'range_checks': {
        'amount': {'min': 0, 'max': 10000}
    }
}

# Run validation
results = validator.run_full_validation(df, config)

# Save report
validator.save_report(results)

# Check status
if results['overall_status'] == 'PASS':
    print("✓ All validations passed!")
else:
    print("✗ Validation issues found")
```

## Example Output

```
DATA VALIDATION REPORT
==================================================

Timestamp: 2025-12-18T10:30:00
Overall Status: PASS

Dataset Info:
  Records: 1000
  Columns: 5

Validation Results:
  Completeness: 98.5% - PASS
  Duplicates: 0 - PASS
  Data Types: All correct - PASS
```
