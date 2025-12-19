"""
Data Validator
Automated data quality checks and validation reporting.
"""

import pandas as pd
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataValidator:
    """
    Performs automated data quality checks and generates validation reports.
    """
    
    def __init__(self, output_dir='./validation_reports'):
        """
        Initialize data validator.
        
        Args:
            output_dir: Directory for validation reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.validation_results = {}
    
    def validate_completeness(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Check for missing values in dataset.
        
        Args:
            df: pandas DataFrame to validate
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Checking data completeness...")
        
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isnull().sum().sum()
        completeness_rate = ((total_cells - missing_cells) / total_cells) * 100
        
        missing_by_column = df.isnull().sum().to_dict()
        
        result = {
            'total_records': len(df),
            'total_columns': len(df.columns),
            'completeness_rate': round(completeness_rate, 2),
            'missing_by_column': {k: v for k, v in missing_by_column.items() if v > 0},
            'status': 'PASS' if completeness_rate >= 95 else 'FAIL'
        }
        
        logger.info(f"Completeness: {completeness_rate:.2f}% - {result['status']}")
        return result
    
    def validate_duplicates(self, df: pd.DataFrame, subset=None) -> Dict[str, Any]:
        """
        Check for duplicate records.
        
        Args:
            df: pandas DataFrame to validate
            subset: Columns to check for duplicates (None = all columns)
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Checking for duplicates...")
        
        duplicate_count = df.duplicated(subset=subset).sum()
        duplicate_rate = (duplicate_count / len(df)) * 100 if len(df) > 0 else 0
        
        result = {
            'total_records': len(df),
            'duplicate_records': int(duplicate_count),
            'duplicate_rate': round(duplicate_rate, 2),
            'status': 'PASS' if duplicate_count == 0 else 'FAIL'
        }
        
        logger.info(f"Duplicates: {duplicate_count} ({duplicate_rate:.2f}%) - {result['status']}")
        return result
    
    def validate_data_types(self, df: pd.DataFrame, expected_types: Dict[str, str]) -> Dict[str, Any]:
        """
        Validate column data types match expectations.
        
        Args:
            df: pandas DataFrame to validate
            expected_types: Dictionary of column names to expected types
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Checking data types...")
        
        type_mismatches = {}
        for column, expected_type in expected_types.items():
            if column in df.columns:
                actual_type = str(df[column].dtype)
                if expected_type not in actual_type:
                    type_mismatches[column] = {
                        'expected': expected_type,
                        'actual': actual_type
                    }
        
        result = {
            'columns_checked': len(expected_types),
            'type_mismatches': type_mismatches,
            'status': 'PASS' if len(type_mismatches) == 0 else 'FAIL'
        }
        
        logger.info(f"Data types: {len(type_mismatches)} mismatches - {result['status']}")
        return result
    
    def validate_range(self, df: pd.DataFrame, column: str, min_val=None, max_val=None) -> Dict[str, Any]:
        """
        Validate numeric column values are within expected range.
        
        Args:
            df: pandas DataFrame to validate
            column: Column name to check
            min_val: Minimum expected value
            max_val: Maximum expected value
            
        Returns:
            Dictionary with validation results
        """
        logger.info(f"Checking range for column: {column}")
        
        if column not in df.columns:
            return {'status': 'ERROR', 'message': f'Column {column} not found'}
        
        out_of_range = 0
        if min_val is not None:
            out_of_range += (df[column] < min_val).sum()
        if max_val is not None:
            out_of_range += (df[column] > max_val).sum()
        
        result = {
            'column': column,
            'min_value': float(df[column].min()) if not df[column].empty else None,
            'max_value': float(df[column].max()) if not df[column].empty else None,
            'expected_min': min_val,
            'expected_max': max_val,
            'out_of_range_count': int(out_of_range),
            'status': 'PASS' if out_of_range == 0 else 'FAIL'
        }
        
        logger.info(f"Range check: {out_of_range} out of range values - {result['status']}")
        return result
    
    def run_full_validation(self, df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run complete validation suite.
        
        Args:
            df: pandas DataFrame to validate
            config: Validation configuration
            
        Returns:
            Complete validation results
        """
        logger.info("Starting full validation...")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'dataset_info': {
                'records': len(df),
                'columns': len(df.columns)
            },
            'validations': {}
        }
        
        # Run completeness check
        results['validations']['completeness'] = self.validate_completeness(df)
        
        # Run duplicate check
        results['validations']['duplicates'] = self.validate_duplicates(df)
        
        # Run data type validation if configured
        if 'expected_types' in config:
            results['validations']['data_types'] = self.validate_data_types(
                df, config['expected_types']
            )
        
        # Run range validations if configured
        if 'range_checks' in config:
            results['validations']['ranges'] = {}
            for column, ranges in config['range_checks'].items():
                results['validations']['ranges'][column] = self.validate_range(
                    df, column, ranges.get('min'), ranges.get('max')
                )
        
        # Determine overall status
        all_validations = []
        for validation_type, validation_result in results['validations'].items():
            if isinstance(validation_result, dict):
                all_validations.append(validation_result.get('status', 'UNKNOWN'))
            elif isinstance(validation_result, dict):
                for col_result in validation_result.values():
                    all_validations.append(col_result.get('status', 'UNKNOWN'))
        
        results['overall_status'] = 'PASS' if all(s == 'PASS' for s in all_validations) else 'FAIL'
        
        logger.info(f"Validation complete - Overall: {results['overall_status']}")
        return results
    
    def save_report(self, results: Dict[str, Any], filename: str = None):
        """
        Save validation results to file.
        
        Args:
            results: Validation results dictionary
            filename: Output filename
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"validation_report_{timestamp}.txt"
        
        output_path = self.output_dir / filename
        
        with open(output_path, 'w') as f:
            f.write("DATA VALIDATION REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Timestamp: {results['timestamp']}\n")
            f.write(f"Overall Status: {results['overall_status']}\n\n")
            
            f.write("Dataset Info:\n")
            f.write(f"  Records: {results['dataset_info']['records']}\n")
            f.write(f"  Columns: {results['dataset_info']['columns']}\n\n")
            
            f.write("Validation Results:\n")
            for validation_type, validation_result in results['validations'].items():
                f.write(f"\n{validation_type.upper()}:\n")
                f.write(f"  {validation_result}\n")
        
        logger.info(f"Report saved to {output_path}")
        return output_path


def main():
    """
    Example usage of DataValidator.
    """
    # Create sample data
    sample_data = {
        'id': [1, 2, 3, 4, 5],
        'value': [10, 20, 30, 40, 50],
        'category': ['A', 'B', 'A', 'C', None]
    }
    df = pd.DataFrame(sample_data)
    
    # Initialize validator
    validator = DataValidator()
    
    # Define validation config
    config = {
        'expected_types': {
            'id': 'int',
            'value': 'int',
            'category': 'object'
        },
        'range_checks': {
            'value': {'min': 0, 'max': 100}
        }
    }
    
    # Run validation
    results = validator.run_full_validation(df, config)
    
    # Save report
    report_path = validator.save_report(results)
    print(f"✓ Validation complete. Report saved to {report_path}")


if __name__ == "__main__":
    main()
