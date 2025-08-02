import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
import warnings
warnings.filterwarnings('ignore')

class VisualizationEngine:
    """
    Creates various visualizations for financial data analysis
    """
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.color_palette = px.colors.qualitative.Set3
        
        # Set matplotlib style
        plt.style.use('default')
        sns.set_palette("husl")
    
    def create_sales_by_product_chart(self) -> Optional[go.Figure]:
        """
        Create bar chart showing sales by product
        """
        if 'product' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        # Aggregate sales by product
        product_sales = self.data.groupby('product')['sales'].sum().sort_values(ascending=False)
        
        # Take top 20 products to avoid overcrowding
        if len(product_sales) > 20:
            product_sales = product_sales.head(20)
        
        fig = px.bar(
            x=product_sales.index,
            y=product_sales.values,
            title="Sales by Product",
            labels={'x': 'Product', 'y': 'Total Sales'},
            color=product_sales.values,
            color_continuous_scale='Blues'
        )
        
        fig.update_layout(
            xaxis_tickangle=-45,
            height=500,
            showlegend=False
        )
        
        return fig
    
    def create_sales_pie_chart(self) -> Optional[go.Figure]:
        """
        Create pie chart showing sales distribution by product
        """
        if 'product' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        # Aggregate sales by product
        product_sales = self.data.groupby('product')['sales'].sum().sort_values(ascending=False)
        
        # Take top 10 for pie chart readability
        if len(product_sales) > 10:
            top_products = product_sales.head(9)
            others = product_sales.iloc[9:].sum()
            if others > 0:
                top_products['Others'] = others
            product_sales = top_products
        
        fig = px.pie(
            values=product_sales.values,
            names=product_sales.index,
            title="Sales Distribution by Product"
        )
        
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=500)
        
        return fig
    
    def create_time_series_chart(self) -> Optional[go.Figure]:
        """
        Create time series chart of sales over time
        """
        if 'date' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        # Aggregate sales by date
        daily_sales = self.data.groupby('date')['sales'].sum().reset_index()
        daily_sales = daily_sales.sort_values('date')
        
        fig = px.line(
            daily_sales,
            x='date',
            y='sales',
            title="Sales Trend Over Time",
            labels={'date': 'Date', 'sales': 'Total Sales'}
        )
        
        # Add moving average if we have enough data points
        if len(daily_sales) > 7:
            daily_sales['moving_avg'] = daily_sales['sales'].rolling(window=7, center=True).mean()
            
            fig.add_scatter(
                x=daily_sales['date'],
                y=daily_sales['moving_avg'],
                mode='lines',
                name='7-day Moving Average',
                line=dict(color='red', dash='dash')
            )
        
        fig.update_layout(height=500)
        
        return fig
    
    def create_quantity_price_scatter(self) -> Optional[go.Figure]:
        """
        Create scatter plot of quantity vs price
        """
        if 'quantity' not in self.data.columns or 'price' not in self.data.columns:
            return None
        
        # Filter out zero values for better visualization
        filtered_data = self.data[(self.data['quantity'] > 0) & (self.data['price'] > 0)]
        
        if filtered_data.empty:
            return None
        
        fig = px.scatter(
            filtered_data,
            x='quantity',
            y='price',
            title="Quantity vs Price Analysis",
            labels={'quantity': 'Quantity Sold', 'price': 'Unit Price'},
            color='sales' if 'sales' in filtered_data.columns else None,
            size='sales' if 'sales' in filtered_data.columns else None,
            hover_data=['product'] if 'product' in filtered_data.columns else None
        )
        
        fig.update_layout(height=500)
        
        return fig
    
    def create_performance_heatmap(self) -> Optional[plt.Figure]:
        """
        Create heatmap showing correlation between numerical variables
        """
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) < 2:
            return None
        
        # Calculate correlation matrix
        correlation_matrix = self.data[numeric_cols].corr()
        
        # Create heatmap
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(
            correlation_matrix,
            annot=True,
            cmap='coolwarm',
            center=0,
            square=True,
            fmt='.2f',
            ax=ax
        )
        
        ax.set_title('Performance Metrics Correlation Heatmap', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        return fig
    
    def create_sales_distribution(self) -> Optional[plt.Figure]:
        """
        Create histogram showing distribution of sales
        """
        if 'sales' not in self.data.columns:
            return None
        
        # Filter out zero sales for better distribution visualization
        sales_data = self.data[self.data['sales'] > 0]['sales']
        
        if sales_data.empty:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create histogram
        ax.hist(sales_data, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        
        # Add statistical lines
        mean_sales = sales_data.mean()
        median_sales = sales_data.median()
        
        ax.axvline(mean_sales, color='red', linestyle='--', linewidth=2, label=f'Mean: ${mean_sales:,.2f}')
        ax.axvline(median_sales, color='green', linestyle='--', linewidth=2, label=f'Median: ${median_sales:,.2f}')
        
        ax.set_title('Distribution of Sales Values', fontsize=14, fontweight='bold')
        ax.set_xlabel('Sales Amount ($)')
        ax.set_ylabel('Frequency')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        return fig
    
    def create_sales_boxplot(self) -> Optional[plt.Figure]:
        """
        Create box plot for sales to identify outliers
        """
        if 'sales' not in self.data.columns:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create box plot
        box_data = [self.data[self.data['sales'] > 0]['sales']]  # Exclude zero sales
        
        if not box_data[0].empty:
            bp = ax.boxplot(box_data, patch_artist=True, labels=['Sales'])
            bp['boxes'][0].set_facecolor('lightblue')
            bp['boxes'][0].set_alpha(0.7)
        
        ax.set_title('Sales Distribution - Outlier Detection', fontsize=14, fontweight='bold')
        ax.set_ylabel('Sales Amount ($)')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        return fig
    
    def create_correlation_heatmap(self, correlation_matrix: pd.DataFrame) -> Optional[plt.Figure]:
        """
        Create correlation heatmap from provided correlation matrix
        """
        if correlation_matrix is None or correlation_matrix.empty:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
        
        sns.heatmap(
            correlation_matrix,
            mask=mask,
            annot=True,
            cmap='RdYlBu_r',
            center=0,
            square=True,
            fmt='.2f',
            cbar_kws={"shrink": .8},
            ax=ax
        )
        
        ax.set_title('Variable Correlation Matrix', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        return fig
    
    def create_regional_analysis(self) -> Optional[go.Figure]:
        """
        Create regional sales analysis if region data is available
        """
        if 'region' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        regional_sales = self.data.groupby('region')['sales'].sum().sort_values(ascending=False)
        
        fig = px.bar(
            x=regional_sales.index,
            y=regional_sales.values,
            title="Sales by Region",
            labels={'x': 'Region', 'y': 'Total Sales'},
            color=regional_sales.values,
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(height=500, showlegend=False)
        
        return fig
    
    def create_category_analysis(self) -> Optional[go.Figure]:
        """
        Create category-wise sales analysis if category data is available
        """
        if 'category' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        category_sales = self.data.groupby('category')['sales'].sum().sort_values(ascending=False)
        
        fig = px.treemap(
            names=category_sales.index,
            values=category_sales.values,
            title="Sales by Category (Treemap)"
        )
        
        fig.update_layout(height=500)
        
        return fig
    
    def create_monthly_trend(self) -> Optional[go.Figure]:
        """
        Create monthly sales trend if date data is available
        """
        if 'date' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        # Create month-year column
        monthly_data = self.data.copy()
        monthly_data['month_year'] = monthly_data['date'].dt.to_period('M')
        
        monthly_sales = monthly_data.groupby('month_year')['sales'].sum().reset_index()
        monthly_sales['month_year'] = monthly_sales['month_year'].astype(str)
        
        fig = px.line(
            monthly_sales,
            x='month_year',
            y='sales',
            title="Monthly Sales Trend",
            labels={'month_year': 'Month-Year', 'sales': 'Total Sales'}
        )
        
        fig.update_layout(
            height=500,
            xaxis_tickangle=-45
        )
        
        return fig
    
    def create_top_bottom_performers(self) -> Optional[go.Figure]:
        """
        Create chart showing top and bottom performing products
        """
        if 'product' not in self.data.columns or 'sales' not in self.data.columns:
            return None
        
        product_sales = self.data.groupby('product')['sales'].sum().sort_values(ascending=False)
        
        # Get top 5 and bottom 5
        top_5 = product_sales.head(5)
        bottom_5 = product_sales.tail(5)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Top 5 Performers', 'Bottom 5 Performers'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Top performers
        fig.add_trace(
            go.Bar(x=top_5.index, y=top_5.values, name="Top 5", marker_color='green'),
            row=1, col=1
        )
        
        # Bottom performers
        fig.add_trace(
            go.Bar(x=bottom_5.index, y=bottom_5.values, name="Bottom 5", marker_color='red'),
            row=1, col=2
        )
        
        fig.update_layout(
            height=500,
            title_text="Product Performance Comparison",
            showlegend=False
        )
        
        return fig
