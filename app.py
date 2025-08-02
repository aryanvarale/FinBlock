import streamlit as st
import pandas as pd
import numpy as np
from io import BytesIO
import base64
from data_processor import DataProcessor
from visualizations import VisualizationEngine
from recommendations import RecommendationEngine
from utils import validate_excel_file, format_currency

# Configure page
st.set_page_config(
    page_title="FinBlock - Financial Analysis Platform",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'data_processor' not in st.session_state:
    st.session_state.data_processor = None
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None

def main():
    # Header
    st.title("💰 FinBlock - Financial Analysis Platform")
    st.markdown("Transform your sales data into actionable insights and strategic recommendations")
    
    # Sidebar for file upload and controls
    with st.sidebar:
        st.header("📁 Data Upload")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload Excel file",
            type=['xlsx', 'xls'],
            help="Upload your sales data in Excel format"
        )
        
        if uploaded_file is not None:
            if st.session_state.uploaded_file != uploaded_file:
                st.session_state.uploaded_file = uploaded_file
                
                # Validate file
                validation_result = validate_excel_file(uploaded_file)
                if not validation_result['valid']:
                    st.error(f"File validation failed: {validation_result['message']}")
                    return
                
                # Process data
                with st.spinner("Processing your data..."):
                    try:
                        st.session_state.data_processor = DataProcessor(uploaded_file)
                        st.session_state.processed_data = st.session_state.data_processor.process_data()
                        st.success("✅ Data processed successfully!")
                    except Exception as e:
                        st.error(f"Error processing data: {str(e)}")
                        return
            
            if st.session_state.processed_data is not None:
                st.markdown("---")
                st.subheader("📊 Analysis Options")
                
                # Date range filter
                if 'date' in st.session_state.processed_data.columns:
                    date_col = pd.to_datetime(st.session_state.processed_data['date'])
                    min_date = date_col.min().date()
                    max_date = date_col.max().date()
                    
                    date_range = st.date_input(
                        "Select date range",
                        value=(min_date, max_date),
                        min_value=min_date,
                        max_value=max_date
                    )
                
                # Product filter
                if 'product' in st.session_state.processed_data.columns:
                    products = st.session_state.processed_data['product'].unique()
                    selected_products = st.multiselect(
                        "Select products",
                        options=products,
                        default=products
                    )
                
                # Analysis type
                analysis_type = st.selectbox(
                    "Analysis Focus",
                    ["Overall Performance", "Product Analysis", "Time Series", "Regional Analysis"]
                )
    
    # Main content area
    if st.session_state.processed_data is not None:
        data = st.session_state.processed_data.copy()
        
        # Apply filters if they exist
        if 'date_range' in locals() and len(date_range) == 2:
            date_col = pd.to_datetime(data['date'])
            data = data[(date_col.dt.date >= date_range[0]) & (date_col.dt.date <= date_range[1])]
        
        if 'selected_products' in locals() and selected_products:
            data = data[data['product'].isin(selected_products)]
        
        if data.empty:
            st.warning("No data available for the selected filters.")
            return
        
        # Key Metrics Dashboard
        st.header("📈 Key Performance Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_sales = data['sales'].sum() if 'sales' in data.columns else 0
            st.metric("Total Sales", format_currency(total_sales))
        
        with col2:
            total_quantity = data['quantity'].sum() if 'quantity' in data.columns else 0
            st.metric("Total Quantity", f"{total_quantity:,.0f}")
        
        with col3:
            avg_price = data['price'].mean() if 'price' in data.columns else 0
            st.metric("Average Price", format_currency(avg_price))
        
        with col4:
            unique_products = data['product'].nunique() if 'product' in data.columns else 0
            st.metric("Products", f"{unique_products}")
        
        # Visualizations
        st.header("📊 Data Visualizations")
        
        viz_engine = VisualizationEngine(data)
        
        # Create tabs for different visualization categories
        tab1, tab2, tab3, tab4 = st.tabs(["Sales Analysis", "Product Performance", "Trends", "Distribution"])
        
        with tab1:
            st.subheader("Sales Overview")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Sales by product bar chart
                fig = viz_engine.create_sales_by_product_chart()
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Sales by product chart requires 'product' and 'sales' columns")
            
            with col2:
                # Sales pie chart
                fig = viz_engine.create_sales_pie_chart()
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Sales distribution chart requires 'product' and 'sales' columns")
        
        with tab2:
            st.subheader("Product Performance Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Product performance heatmap
                fig = viz_engine.create_performance_heatmap()
                if fig:
                    st.pyplot(fig, use_container_width=True)
                else:
                    st.info("Performance heatmap requires numerical columns")
            
            with col2:
                # Quantity vs Price scatter
                fig = viz_engine.create_quantity_price_scatter()
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Scatter plot requires 'quantity' and 'price' columns")
        
        with tab3:
            st.subheader("Sales Trends")
            
            # Time series analysis
            fig = viz_engine.create_time_series_chart()
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Time series chart requires 'date' and 'sales' columns")
        
        with tab4:
            st.subheader("Statistical Distribution")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Sales distribution histogram
                fig = viz_engine.create_sales_distribution()
                if fig:
                    st.pyplot(fig, use_container_width=True)
                else:
                    st.info("Distribution chart requires 'sales' column")
            
            with col2:
                # Box plot for outlier detection
                fig = viz_engine.create_sales_boxplot()
                if fig:
                    st.pyplot(fig, use_container_width=True)
                else:
                    st.info("Box plot requires 'sales' column")
        
        # Low Performance Analysis and Recommendations
        st.header("🎯 Strategic Recommendations")
        
        rec_engine = RecommendationEngine(data)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Low-Performing Products")
            low_performers = rec_engine.identify_low_performers()
            
            if not low_performers.empty:
                st.dataframe(
                    low_performers.style.format({
                        'sales': lambda x: format_currency(x),
                        'quantity': '{:,.0f}',
                        'price': lambda x: format_currency(x)
                    }),
                    use_container_width=True
                )
            else:
                st.info("No low-performing products identified with current data")
        
        with col2:
            st.subheader("Improvement Strategies")
            recommendations = rec_engine.generate_recommendations()
            
            for i, rec in enumerate(recommendations, 1):
                with st.expander(f"Strategy {i}: {rec['title']}"):
                    st.write(f"**Priority:** {rec['priority']}")
                    st.write(f"**Description:** {rec['description']}")
                    st.write(f"**Expected Impact:** {rec['impact']}")
                    st.write(f"**Implementation:** {rec['implementation']}")
        
        # Statistical Analysis
        st.header("📋 Statistical Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Correlation Analysis")
            correlation_matrix = rec_engine.calculate_correlations()
            if correlation_matrix is not None:
                fig = viz_engine.create_correlation_heatmap(correlation_matrix)
                if fig:
                    st.pyplot(fig, use_container_width=True)
            else:
                st.info("Correlation analysis requires numerical columns")
        
        with col2:
            st.subheader("Key Statistics")
            stats = rec_engine.calculate_key_statistics()
            
            for stat_name, stat_value in stats.items():
                if isinstance(stat_value, (int, float)):
                    if 'sales' in stat_name.lower() or 'revenue' in stat_name.lower():
                        st.metric(stat_name, format_currency(stat_value))
                    else:
                        st.metric(stat_name, f"{stat_value:,.2f}")
                else:
                    st.metric(stat_name, str(stat_value))
        
        # Export functionality
        st.header("📤 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export Processed Data"):
                csv = data.to_csv(index=False)
                b64 = base64.b64encode(csv.encode()).decode()
                href = f'<a href="data:file/csv;base64,{b64}" download="finblock_processed_data.csv">Download CSV</a>'
                st.markdown(href, unsafe_allow_html=True)
        
        with col2:
            if st.button("📈 Export Summary Report"):
                summary_data = {
                    'Total Sales': [format_currency(total_sales)],
                    'Total Quantity': [f"{total_quantity:,.0f}"],
                    'Average Price': [format_currency(avg_price)],
                    'Number of Products': [unique_products],
                    'Low Performers Count': [len(low_performers)]
                }
                summary_df = pd.DataFrame(summary_data)
                csv = summary_df.to_csv(index=False)
                b64 = base64.b64encode(csv.encode()).decode()
                href = f'<a href="data:file/csv;base64,{b64}" download="finblock_summary_report.csv">Download Summary</a>'
                st.markdown(href, unsafe_allow_html=True)
        
        with col3:
            if st.button("🎯 Export Recommendations"):
                rec_data = []
                for i, rec in enumerate(recommendations, 1):
                    rec_data.append({
                        'Strategy': f"Strategy {i}",
                        'Title': rec['title'],
                        'Priority': rec['priority'],
                        'Description': rec['description'],
                        'Expected Impact': rec['impact']
                    })
                
                if rec_data:
                    rec_df = pd.DataFrame(rec_data)
                    csv = rec_df.to_csv(index=False)
                    b64 = base64.b64encode(csv.encode()).decode()
                    href = f'<a href="data:file/csv;base64,{b64}" download="finblock_recommendations.csv">Download Recommendations</a>'
                    st.markdown(href, unsafe_allow_html=True)
    
    else:
        # Welcome screen
        st.markdown("""
        ## Welcome to FinBlock! 🚀
        
        **Transform your sales data into actionable business insights**
        
        ### What FinBlock can do for you:
        
        ✅ **Comprehensive Data Analysis**
        - Upload Excel files with your sales data
        - Automated data cleaning and preprocessing
        - Statistical analysis and trend identification
        
        ✅ **Rich Visualizations**
        - Interactive charts and graphs
        - Performance heatmaps
        - Time series analysis
        - Distribution analysis
        
        ✅ **Strategic Insights**
        - Identify low-performing products automatically
        - Generate actionable improvement strategies
        - Calculate key performance metrics
        - Export detailed reports
        
        ### Getting Started:
        1. 📁 Upload your Excel file using the sidebar
        2. 🔍 Explore your data through interactive visualizations
        3. 📊 Analyze performance metrics and trends
        4. 🎯 Review strategic recommendations
        5. 📤 Export insights and reports
        
        **Ready to unlock your data's potential? Upload your Excel file to begin!**
        """)
        
        st.markdown("---")
        
        # Sample data format guide
        with st.expander("📋 Expected Data Format"):
            st.markdown("""
            **Your Excel file should contain the following columns (column names are case-insensitive):**
            
            - **Product** (required): Product name or identifier
            - **Sales** (required): Sales amount/revenue
            - **Quantity** (optional): Number of units sold
            - **Price** (optional): Unit price
            - **Date** (optional): Transaction date
            - **Region** (optional): Geographic region
            - **Category** (optional): Product category
            
            **Example:**
            ```
            Product    | Sales  | Quantity | Price | Date       | Region
            Product A  | 1250   | 25       | 50    | 2024-01-15 | North
            Product B  | 980    | 14       | 70    | 2024-01-16 | South
            ```
            """)

if __name__ == "__main__":
    main()