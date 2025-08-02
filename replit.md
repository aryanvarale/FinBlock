# FinBlock - Financial Analysis Platform

## Overview

FinBlock is a Streamlit-based financial analysis platform designed to transform sales data into actionable insights and strategic recommendations. The application allows users to upload Excel files containing sales data and provides comprehensive analysis through data processing, visualizations, and automated recommendations for business optimization.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework
- **Layout**: Wide layout with expandable sidebar for controls
- **State Management**: Streamlit session state for persistent data storage across user interactions
- **File Upload**: Built-in Streamlit file uploader with Excel format validation

### Backend Architecture
- **Modular Design**: Separated into distinct modules for specific functionality:
  - `data_processor.py`: Handles data loading, cleaning, and preprocessing
  - `visualizations.py`: Creates interactive charts and graphs
  - `recommendations.py`: Generates strategic business recommendations
  - `utils.py`: Utility functions for validation and formatting

### Data Processing Pipeline
- **Data Loading**: Supports both .xlsx and .xls Excel file formats using pandas and openpyxl
- **Data Cleaning**: Standardizes column names, handles missing values, and validates data types
- **Column Mapping**: Intelligent mapping of common sales data column variations to standardized names
- **Validation**: File size limits (50MB), format validation, and data integrity checks

### Visualization Engine
- **Dual Library Approach**: Uses both Plotly and Matplotlib/Seaborn for different visualization needs
- **Interactive Charts**: Plotly for interactive web-based visualizations
- **Chart Types**: Bar charts for sales by product, with automatic top-20 filtering for readability
- **Responsive Design**: Charts adapt to different screen sizes with proper height and styling

### Recommendation System
- **Performance Analysis**: Identifies low-performing products using percentile-based thresholds
- **Statistical Metrics**: Calculates performance scores, aggregated sales data, and variance analysis
- **Strategic Insights**: Generates actionable recommendations based on data patterns

### Error Handling and Validation
- **File Validation**: Comprehensive validation for file format, size, and content integrity
- **Exception Management**: Structured error handling with user-friendly error messages
- **Data Quality Checks**: Validates presence of required columns and data completeness

## External Dependencies

### Python Libraries
- **streamlit**: Web application framework for the user interface
- **pandas**: Data manipulation and analysis library
- **numpy**: Numerical computing library for statistical operations
- **matplotlib**: Static plotting library for chart generation
- **seaborn**: Statistical data visualization built on matplotlib
- **plotly**: Interactive plotting library for web-based visualizations
- **scipy**: Scientific computing library for statistical analysis
- **openpyxl**: Excel file reading and writing capabilities

### File Format Support
- **Excel Files**: .xlsx and .xls format support for data upload
- **Data Structure**: Expects tabular sales data with columns for products, sales amounts, quantities, and dates

### Browser Requirements
- **Modern Web Browser**: Required for Streamlit interface and Plotly interactive visualizations
- **JavaScript**: Enabled for interactive chart functionality