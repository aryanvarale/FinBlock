import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import streamlit as st
from io import BytesIO

class DataProcessor:
    """
    Handles data loading, cleaning, and preprocessing for financial analysis
    """
    
    def __init__(self, uploaded_file):
        self.uploaded_file = uploaded_file
        self.raw_data = None
        self.processed_data = None
        
    def load_data(self) -> pd.DataFrame:
        """
        Load data from uploaded Excel file
        """
        try:
            # Read Excel file
            if self.uploaded_file.name.endswith('.xlsx'):
                self.raw_data = pd.read_excel(self.uploaded_file, engine='openpyxl')
            else:
                self.raw_data = pd.read_excel(self.uploaded_file)
            
            return self.raw_data
            
        except Exception as e:
            raise Exception(f"Error loading Excel file: {str(e)}")
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize the data
        """
        # Create a copy to avoid modifying original
        cleaned_df = df.copy()
        
        # Standardize column names (lowercase and remove spaces)
        cleaned_df.columns = cleaned_df.columns.str.lower().str.strip().str.replace(' ', '_')
        
        # Common column name mappings
        column_mappings = {
            'product_name': 'product',
            'product_id': 'product',
            'item': 'product',
            'item_name': 'product',
            'sales_amount': 'sales',
            'revenue': 'sales',
            'total_sales': 'sales',
            'sale': 'sales',
            'qty': 'quantity',
            'units': 'quantity',
            'unit_price': 'price',
            'price_per_unit': 'price',
            'cost': 'price',
            'transaction_date': 'date',
            'sale_date': 'date',
            'order_date': 'date',
            'area': 'region',
            'location': 'region',
            'territory': 'region',
            'cat': 'category',
            'type': 'category',
            'product_category': 'category'
        }
        
        # Apply column mappings
        cleaned_df = cleaned_df.rename(columns=column_mappings)
        
        # Remove completely empty rows and columns
        cleaned_df = cleaned_df.dropna(how='all').dropna(axis=1, how='all')
        
        # Handle missing values in key columns
        if 'product' in cleaned_df.columns:
            cleaned_df['product'] = cleaned_df['product'].fillna('Unknown Product')
        
        if 'sales' in cleaned_df.columns:
            # Convert sales to numeric, coerce errors to NaN
            cleaned_df['sales'] = pd.to_numeric(cleaned_df['sales'], errors='coerce')
            # Fill NaN sales with 0
            cleaned_df['sales'] = cleaned_df['sales'].fillna(0)
        
        if 'quantity' in cleaned_df.columns:
            cleaned_df['quantity'] = pd.to_numeric(cleaned_df['quantity'], errors='coerce')
            cleaned_df['quantity'] = cleaned_df['quantity'].fillna(0)
        
        if 'price' in cleaned_df.columns:
            cleaned_df['price'] = pd.to_numeric(cleaned_df['price'], errors='coerce')
            # If we have sales and quantity but missing price, calculate it
            if 'sales' in cleaned_df.columns and 'quantity' in cleaned_df.columns:
                mask = cleaned_df['price'].isna() & (cleaned_df['quantity'] > 0)
                cleaned_df.loc[mask, 'price'] = cleaned_df.loc[mask, 'sales'] / cleaned_df.loc[mask, 'quantity']
            cleaned_df['price'] = cleaned_df['price'].fillna(0)
        
        # Handle date columns
        if 'date' in cleaned_df.columns:
            cleaned_df['date'] = pd.to_datetime(cleaned_df['date'], errors='coerce')
        
        # Remove rows where all numeric columns are zero or NaN
        numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            # Keep rows where at least one numeric column has a positive value
            mask = (cleaned_df[numeric_cols] > 0).any(axis=1)
            cleaned_df = cleaned_df[mask]
        
        return cleaned_df
    
    def validate_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate the processed data and return validation results
        """
        validation_result = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'info': {
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'columns': list(df.columns)
            }
        }
        
        # Check if we have minimum required data
        if len(df) == 0:
            validation_result['valid'] = False
            validation_result['errors'].append("No data rows found after processing")
            return validation_result
        
        # Check for required columns
        required_cols = ['product', 'sales']
        missing_required = [col for col in required_cols if col not in df.columns]
        
        if missing_required:
            validation_result['valid'] = False
            validation_result['errors'].append(f"Missing required columns: {missing_required}")
        
        # Check data quality
        if 'sales' in df.columns:
            negative_sales = (df['sales'] < 0).sum()
            if negative_sales > 0:
                validation_result['warnings'].append(f"Found {negative_sales} rows with negative sales")
            
            zero_sales = (df['sales'] == 0).sum()
            if zero_sales > len(df) * 0.5:  # More than 50% zero sales
                validation_result['warnings'].append(f"High number of zero sales: {zero_sales} rows")
        
        # Check for duplicate products (potential data quality issue)
        if 'product' in df.columns:
            duplicates = df['product'].duplicated().sum()
            if duplicates > 0:
                validation_result['warnings'].append(f"Found {duplicates} duplicate product entries")
        
        return validation_result
    
    def enhance_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add calculated fields and derived metrics
        """
        enhanced_df = df.copy()
        
        # Calculate total revenue if we have price and quantity
        if 'price' in enhanced_df.columns and 'quantity' in enhanced_df.columns:
            if 'sales' not in enhanced_df.columns:
                enhanced_df['sales'] = enhanced_df['price'] * enhanced_df['quantity']
        
        # Add performance metrics
        if 'sales' in enhanced_df.columns:
            # Sales ranking
            enhanced_df['sales_rank'] = enhanced_df['sales'].rank(method='dense', ascending=False)
            
            # Sales percentile
            enhanced_df['sales_percentile'] = enhanced_df['sales'].rank(pct=True)
            
            # Performance category
            enhanced_df['performance_category'] = pd.cut(
                enhanced_df['sales_percentile'],
                bins=[0, 0.25, 0.75, 1.0],
                labels=['Low', 'Medium', 'High']
            )
        
        # Add time-based features if date is available
        if 'date' in enhanced_df.columns:
            enhanced_df['year'] = enhanced_df['date'].dt.year
            enhanced_df['month'] = enhanced_df['date'].dt.month
            enhanced_df['quarter'] = enhanced_df['date'].dt.quarter
            enhanced_df['day_of_week'] = enhanced_df['date'].dt.day_name()
            enhanced_df['month_name'] = enhanced_df['date'].dt.month_name()
        
        # Add aggregated metrics by product
        if 'product' in enhanced_df.columns and 'sales' in enhanced_df.columns:
            product_stats = enhanced_df.groupby('product')['sales'].agg([
                'sum', 'mean', 'count', 'std'
            ]).reset_index()
            product_stats.columns = ['product', 'total_sales', 'avg_sales', 'transaction_count', 'sales_std']
            
            # Merge back to main dataframe
            enhanced_df = enhanced_df.merge(product_stats, on='product', how='left')
        
        return enhanced_df
    
    def process_data(self) -> pd.DataFrame:
        """
        Main processing pipeline
        """
        try:
            # Load data
            self.load_data()
            
            if self.raw_data is None or self.raw_data.empty:
                raise Exception("No data found in the uploaded file")
            
            # Clean data
            cleaned_data = self.clean_data(self.raw_data)
            
            # Validate data
            validation_result = self.validate_data(cleaned_data)
            
            if not validation_result['valid']:
                error_msg = "; ".join(validation_result['errors'])
                raise Exception(f"Data validation failed: {error_msg}")
            
            # Show warnings if any
            if validation_result['warnings']:
                for warning in validation_result['warnings']:
                    st.warning(warning)
            
            # Enhance data
            self.processed_data = self.enhance_data(cleaned_data)
            
            # Display data info
            st.info(f"✅ Processed {len(self.processed_data)} rows with {len(self.processed_data.columns)} columns")
            
            return self.processed_data
            
        except Exception as e:
            raise Exception(f"Data processing failed: {str(e)}")
    
    def get_data_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics of the processed data
        """
        if self.processed_data is None:
            return {}
        
        summary = {
            'total_rows': len(self.processed_data),
            'total_columns': len(self.processed_data.columns),
            'columns': list(self.processed_data.columns),
            'data_types': self.processed_data.dtypes.to_dict(),
            'missing_values': self.processed_data.isnull().sum().to_dict(),
            'numeric_columns': list(self.processed_data.select_dtypes(include=[np.number]).columns),
            'categorical_columns': list(self.processed_data.select_dtypes(include=['object']).columns),
            'date_columns': list(self.processed_data.select_dtypes(include=['datetime64']).columns)
        }
        
        # Add descriptive statistics for numeric columns
        if summary['numeric_columns']:
            summary['descriptive_stats'] = self.processed_data[summary['numeric_columns']].describe().to_dict()
        
        return summary
