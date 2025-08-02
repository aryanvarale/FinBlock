import pandas as pd
import numpy as np
from typing import Dict, Any, Union
import streamlit as st
from io import BytesIO

def validate_excel_file(uploaded_file) -> Dict[str, Any]:
    """
    Validate uploaded Excel file
    """
    validation_result = {
        'valid': True,
        'message': '',
        'warnings': []
    }
    
    try:
        # Check file size (limit to 50MB)
        file_size = len(uploaded_file.getvalue())
        if file_size > 50 * 1024 * 1024:  # 50MB
            validation_result['valid'] = False
            validation_result['message'] = 'File size exceeds 50MB limit'
            return validation_result
        
        # Check file extension
        if not uploaded_file.name.lower().endswith(('.xlsx', '.xls')):
            validation_result['valid'] = False
            validation_result['message'] = 'Invalid file format. Please upload .xlsx or .xls files only'
            return validation_result
        
        # Try to read the file to check if it's a valid Excel file
        try:
            # Reset file pointer
            uploaded_file.seek(0)
            if uploaded_file.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_file, engine='openpyxl', nrows=5)
            else:
                df = pd.read_excel(uploaded_file, nrows=5)
            
            if df.empty:
                validation_result['valid'] = False
                validation_result['message'] = 'Excel file is empty'
                return validation_result
            
            # Reset file pointer for actual processing
            uploaded_file.seek(0)
            
        except Exception as e:
            validation_result['valid'] = False
            validation_result['message'] = f'Invalid Excel file: {str(e)}'
            return validation_result
        
        validation_result['message'] = 'File validation successful'
        
    except Exception as e:
        validation_result['valid'] = False
        validation_result['message'] = f'File validation error: {str(e)}'
    
    return validation_result

def format_currency(amount: float, currency_symbol: str = '$') -> str:
    """
    Format numerical amount as currency
    """
    if pd.isna(amount) or amount is None:
        return f"{currency_symbol}0.00"
    
    try:
        # Handle negative values
        if amount < 0:
            return f"-{currency_symbol}{abs(amount):,.2f}"
        else:
            return f"{currency_symbol}{amount:,.2f}"
    except (ValueError, TypeError):
        return f"{currency_symbol}0.00"

def format_percentage(value: float, decimal_places: int = 2) -> str:
    """
    Format numerical value as percentage
    """
    if pd.isna(value) or value is None:
        return "0.00%"
    
    try:
        return f"{value:.{decimal_places}f}%"
    except (ValueError, TypeError):
        return "0.00%"

def calculate_growth_rate(current_value: float, previous_value: float) -> float:
    """
    Calculate growth rate between two values
    """
    if pd.isna(current_value) or pd.isna(previous_value) or previous_value == 0:
        return 0.0
    
    try:
        growth_rate = ((current_value - previous_value) / previous_value) * 100
        return round(growth_rate, 2)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0.0

def detect_outliers(data: pd.Series, method: str = 'iqr') -> pd.Series:
    """
    Detect outliers in a pandas Series using specified method
    """
    if data.empty or not pd.api.types.is_numeric_dtype(data):
        return pd.Series(dtype=bool)
    
    if method == 'iqr':
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return (data < lower_bound) | (data > upper_bound)
    
    elif method == 'zscore':
        z_scores = np.abs(stats.zscore(data.dropna()))
        threshold = 3
        return pd.Series(z_scores > threshold, index=data.index)
    
    else:
        return pd.Series(dtype=bool)

def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize column names
    """
    cleaned_df = df.copy()
    
    # Convert to lowercase and replace spaces with underscores
    cleaned_df.columns = (
        cleaned_df.columns
        .str.lower()
        .str.strip()
        .str.replace(' ', '_')
        .str.replace('-', '_')
        .str.replace('.', '_')
        .str.replace('(', '')
        .str.replace(')', '')
        .str.replace('[', '')
        .str.replace(']', '')
    )
    
    return cleaned_df

def get_data_types_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get summary of data types in the DataFrame
    """
    summary = {
        'total_columns': len(df.columns),
        'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
        'text_columns': len(df.select_dtypes(include=['object']).columns),
        'datetime_columns': len(df.select_dtypes(include=['datetime64']).columns),
        'boolean_columns': len(df.select_dtypes(include=['bool']).columns),
        'missing_values': df.isnull().sum().sum(),
        'duplicate_rows': df.duplicated().sum()
    }
    
    return summary

def create_download_link(df: pd.DataFrame, filename: str, link_text: str) -> str:
    """
    Create a download link for a DataFrame
    """
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{link_text}</a>'
    return href

def safe_divide(numerator: Union[int, float], denominator: Union[int, float]) -> float:
    """
    Safely divide two numbers, returning 0 if denominator is 0
    """
    try:
        if denominator == 0 or pd.isna(denominator) or pd.isna(numerator):
            return 0.0
        return float(numerator) / float(denominator)
    except (ValueError, TypeError):
        return 0.0

def categorize_performance(value: float, thresholds: Dict[str, float]) -> str:
    """
    Categorize performance based on thresholds
    """
    if pd.isna(value):
        return 'Unknown'
    
    try:
        if value >= thresholds.get('high', 0.75):
            return 'High'
        elif value >= thresholds.get('medium', 0.25):
            return 'Medium'
        else:
            return 'Low'
    except (ValueError, TypeError):
        return 'Unknown'

def calculate_market_share(product_sales: float, total_sales: float) -> float:
    """
    Calculate market share percentage for a product
    """
    if pd.isna(product_sales) or pd.isna(total_sales) or total_sales == 0:
        return 0.0
    
    try:
        market_share = (product_sales / total_sales) * 100
        return round(market_share, 2)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0.0

def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate data quality and return quality metrics
    """
    quality_metrics = {
        'completeness': {},
        'consistency': {},
        'validity': {},
        'overall_score': 0
    }
    
    # Completeness: Check for missing values
    total_cells = df.size
    missing_cells = df.isnull().sum().sum()
    quality_metrics['completeness']['missing_percentage'] = (missing_cells / total_cells) * 100
    quality_metrics['completeness']['complete_rows'] = len(df.dropna())
    quality_metrics['completeness']['total_rows'] = len(df)
    
    # Consistency: Check for duplicate rows
    quality_metrics['consistency']['duplicate_rows'] = df.duplicated().sum()
    quality_metrics['consistency']['duplicate_percentage'] = (df.duplicated().sum() / len(df)) * 100
    
    # Validity: Check data types and ranges
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    quality_metrics['validity']['negative_values'] = {}
    
    for col in numeric_cols:
        negative_count = (df[col] < 0).sum()
        quality_metrics['validity']['negative_values'][col] = negative_count
    
    # Calculate overall quality score (0-100)
    completeness_score = max(0, 100 - quality_metrics['completeness']['missing_percentage'])
    consistency_score = max(0, 100 - quality_metrics['consistency']['duplicate_percentage'])
    
    quality_metrics['overall_score'] = round((completeness_score + consistency_score) / 2, 2)
    
    return quality_metrics

# Import required modules for some utility functions
import base64
from scipy import stats
