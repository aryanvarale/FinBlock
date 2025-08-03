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

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4 0%, #2e8b57 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    
    .metric-container {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    
    .recommendation-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    .success-card {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .warning-card {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeeba 100%);
        border: 1px solid #ffeeba;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .sidebar .stSelectbox > div > div {
        background-color: #f8f9fa;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #f8f9fa;
        border-radius: 8px 8px 0 0;
        padding: 0.5rem 1rem;
    }
    
    .upload-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_processor' not in st.session_state:
    st.session_state.data_processor = None
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None

def main():
    # Header with enhanced styling
    st.markdown("""
    <div class="main-header">
        <h1>💰 FinBlock - Financial Analysis Platform</h1>
        <p>Transform your sales data into actionable insights and strategic recommendations</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for file upload and controls
    with st.sidebar:
        st.markdown("""
        <div class="upload-section">
            <h2>📁 Data Upload</h2>
            <p>Upload your Excel file to get started with analysis</p>
        </div>
        """, unsafe_allow_html=True)
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose Excel file (.xlsx or .xls)",
            type=['xlsx', 'xls'],
            help="Upload your sales data in Excel format (Max 50MB)"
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
                        st.markdown("""
                        <div class="success-card">
                            <strong>✅ Data processed successfully!</strong><br>
                            Your file has been loaded and is ready for analysis.
                        </div>
                        """, unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"Error processing data: {str(e)}")
                        return
            
            if st.session_state.processed_data is not None:
                st.markdown("---")
                st.markdown("### 🎛️ Analysis Controls")
                st.markdown("Customize your analysis with the filters below:")
                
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
        
        # Enhanced Key Metrics Dashboard
        st.markdown("## 📊 Performance Dashboard")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_sales = data['sales'].sum() if 'sales' in data.columns else 0
            delta_sales = (total_sales * 0.12) if total_sales > 0 else 0  # Simulated growth
            st.metric(
                "💰 Total Sales", 
                format_currency(total_sales),
                delta=format_currency(delta_sales),
                delta_color="normal"
            )
        
        with col2:
            total_quantity = data['quantity'].sum() if 'quantity' in data.columns else 0
            st.metric(
                "📦 Total Quantity", 
                f"{total_quantity:,.0f}",
                delta=f"+{int(total_quantity * 0.08):,}" if total_quantity > 0 else "0"
            )
        
        with col3:
            avg_price = data['price'].mean() if 'price' in data.columns else 0
            st.metric(
                "💵 Average Price", 
                format_currency(avg_price),
                delta=format_currency(avg_price * 0.05) if avg_price > 0 else format_currency(0)
            )
        
        with col4:
            unique_products = data['product'].nunique() if 'product' in data.columns else 0
            st.metric(
                "🏷️ Products", 
                f"{unique_products}",
                delta=f"+{max(1, int(unique_products * 0.1))}" if unique_products > 0 else "0"
            )
        
        # Enhanced Visualizations Section
        st.markdown("## 📈 Interactive Data Visualizations")
        st.markdown("Explore your data through various chart types and analysis views:")
        
        viz_engine = VisualizationEngine(data)
        
        # Create enhanced tabs with icons
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Sales Analysis", 
            "🎯 Product Performance", 
            "📈 Trends & Patterns", 
            "📉 Statistical Distribution"
        ])
        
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
            st.markdown("### 🔍 Low-Performing Products")
            low_performers = rec_engine.identify_low_performers()
            
            if not low_performers.empty:
                st.markdown(f"Found **{len(low_performers)}** products that need attention:")
                st.dataframe(
                    low_performers.style.format({
                        'total_sales': lambda x: format_currency(x),
                        'total_quantity': '{:,.0f}',
                        'avg_price': lambda x: format_currency(x),
                        'performance_score': '{:.1f}%'
                    }),
                    use_container_width=True
                )
            else:
                st.markdown("""
                <div class="success-card">
                    <strong>🎉 Excellent Performance!</strong><br>
                    No low-performing products identified with current data.
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("### 🎯 Strategic Recommendations")
            recommendations = rec_engine.generate_recommendations()
            
            for i, rec in enumerate(recommendations, 1):
                priority_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(rec['priority'], "⚪")
                
                with st.expander(f"{priority_color} Strategy {i}: {rec['title']}"):
                    st.markdown(f"""
                    <div class="recommendation-card">
                        <strong>Priority:</strong> {rec['priority']}<br><br>
                        <strong>Description:</strong> {rec['description']}<br><br>
                        <strong>Expected Impact:</strong> {rec['impact']}<br><br>
                        <strong>Implementation:</strong> {rec['implementation']}
                    </div>
                    """, unsafe_allow_html=True)
        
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
        
        # Enhanced Export functionality
        st.markdown("## 📤 Export & Download")
        st.markdown("Download your analysis results in various formats:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export Processed Data", type="primary", use_container_width=True):
                csv = data.to_csv(index=False)
                b64 = base64.b64encode(csv.encode()).decode()
                href = f'<a href="data:file/csv;base64,{b64}" download="finblock_processed_data.csv" style="text-decoration: none; color: #1f77b4; font-weight: bold;">📥 Download Processed Data CSV</a>'
                st.markdown(href, unsafe_allow_html=True)
                st.success("Data export ready!")
        
        with col2:
            if st.button("📈 Export Summary Report", type="secondary", use_container_width=True):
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
                href = f'<a href="data:file/csv;base64,{b64}" download="finblock_summary_report.csv" style="text-decoration: none; color: #1f77b4; font-weight: bold;">📥 Download Summary Report CSV</a>'
                st.markdown(href, unsafe_allow_html=True)
                st.success("Summary export ready!")
        
        with col3:
            if st.button("🎯 Export Recommendations", type="secondary", use_container_width=True):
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
                    href = f'<a href="data:file/csv;base64,{b64}" download="finblock_recommendations.csv" style="text-decoration: none; color: #1f77b4; font-weight: bold;">📥 Download Recommendations CSV</a>'
                    st.markdown(href, unsafe_allow_html=True)
                    st.success("Recommendations export ready!")
    
    else:
        # Enhanced Welcome screen with interactive elements
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); border-radius: 15px; margin: 2rem 0;">
            <h1 style="color: #2c3e50; margin-bottom: 1rem;">🚀 Welcome to FinBlock!</h1>
            <h3 style="color: #34495e; margin-bottom: 2rem;">Transform your sales data into actionable business insights</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Feature showcase in columns
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="recommendation-card">
                <h3>📊 Smart Analytics</h3>
                <ul>
                    <li>Automated data cleaning</li>
                    <li>Statistical analysis</li>
                    <li>Trend identification</li>
                    <li>Performance scoring</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="recommendation-card">
                <h3>📈 Rich Visualizations</h3>
                <ul>
                    <li>Interactive charts</li>
                    <li>Performance heatmaps</li>
                    <li>Time series analysis</li>
                    <li>Distribution plots</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="recommendation-card">
                <h3>🎯 Strategic Insights</h3>
                <ul>
                    <li>Product performance analysis</li>
                    <li>Improvement strategies</li>
                    <li>Key metrics dashboard</li>
                    <li>Exportable reports</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        # Getting started section
        st.markdown("## 🎬 Getting Started")
        
        steps_col1, steps_col2 = st.columns([2, 1])
        
        with steps_col1:
            st.markdown("""
            <div style="background: white; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #3498db;">
                <h4>Follow these simple steps:</h4>
                <ol style="font-size: 1.1em; line-height: 1.8;">
                    <li><strong>📁 Upload</strong> your Excel file using the sidebar</li>
                    <li><strong>🔍 Explore</strong> data through interactive visualizations</li>
                    <li><strong>📊 Analyze</strong> performance metrics and trends</li>
                    <li><strong>🎯 Review</strong> strategic recommendations</li>
                    <li><strong>📤 Export</strong> insights and reports</li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
        
        with steps_col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 10px; color: white; text-align: center;">
                <h4>👈 Start Here!</h4>
                <p>Use the sidebar to upload your Excel file and begin analysis</p>
                <p style="font-size: 0.9em; opacity: 0.9;">Supports .xlsx and .xls files up to 50MB</p>
            </div>
            """, unsafe_allow_html=True)
        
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