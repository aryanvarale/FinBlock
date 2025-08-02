import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class RecommendationEngine:
    """
    Generates strategic recommendations based on sales data analysis
    """
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.low_performers = None
        self.statistics = None
    
    def identify_low_performers(self, threshold_percentile: float = 25) -> pd.DataFrame:
        """
        Identify products performing below the specified percentile
        """
        if 'product' not in self.data.columns or 'sales' not in self.data.columns:
            return pd.DataFrame()
        
        # Aggregate sales by product
        product_performance = self.data.groupby('product').agg({
            'sales': ['sum', 'mean', 'count', 'std'],
            'quantity': 'sum' if 'quantity' in self.data.columns else 'count',
            'price': 'mean' if 'price' in self.data.columns else 'count'
        }).reset_index()
        
        # Flatten column names
        product_performance.columns = [
            'product', 'total_sales', 'avg_sales', 'transaction_count', 'sales_std',
            'total_quantity', 'avg_price'
        ]
        
        # Calculate percentile threshold
        threshold = np.percentile(product_performance['total_sales'], threshold_percentile)
        
        # Identify low performers
        self.low_performers = product_performance[
            product_performance['total_sales'] <= threshold
        ].sort_values('total_sales')
        
        # Add performance metrics
        if not self.low_performers.empty:
            self.low_performers['performance_score'] = (
                self.low_performers['total_sales'] / product_performance['total_sales'].max() * 100
            ).round(2)
            
            self.low_performers['improvement_potential'] = (
                threshold - self.low_performers['total_sales']
            ).round(2)
        
        return self.low_performers
    
    def analyze_sales_patterns(self) -> Dict[str, Any]:
        """
        Analyze patterns in sales data to identify trends and issues
        """
        patterns = {}
        
        if 'sales' in self.data.columns:
            # Basic sales statistics
            patterns['sales_stats'] = {
                'mean': self.data['sales'].mean(),
                'median': self.data['sales'].median(),
                'std': self.data['sales'].std(),
                'skewness': stats.skew(self.data['sales']),
                'kurtosis': stats.kurtosis(self.data['sales'])
            }
            
            # Sales distribution analysis
            patterns['sales_distribution'] = {
                'zero_sales_count': (self.data['sales'] == 0).sum(),
                'negative_sales_count': (self.data['sales'] < 0).sum(),
                'high_sales_threshold': np.percentile(self.data['sales'], 90),
                'low_sales_threshold': np.percentile(self.data['sales'], 10)
            }
        
        # Time-based patterns if date is available
        if 'date' in self.data.columns and 'sales' in self.data.columns:
            monthly_sales = self.data.groupby(self.data['date'].dt.month)['sales'].sum()
            patterns['seasonal_trends'] = {
                'best_month': monthly_sales.idxmax(),
                'worst_month': monthly_sales.idxmin(),
                'seasonal_variation': monthly_sales.std() / monthly_sales.mean()
            }
        
        # Product diversity analysis
        if 'product' in self.data.columns:
            patterns['product_diversity'] = {
                'total_products': self.data['product'].nunique(),
                'products_with_zero_sales': self.data[self.data['sales'] == 0]['product'].nunique() if 'sales' in self.data.columns else 0
            }
        
        return patterns
    
    def generate_recommendations(self) -> List[Dict[str, str]]:
        """
        Generate strategic recommendations based on data analysis
        """
        recommendations = []
        
        # Get low performers if not already identified
        if self.low_performers is None:
            self.identify_low_performers()
        
        # Analyze patterns
        patterns = self.analyze_sales_patterns()
        
        # Recommendation 1: Low Performer Strategy
        if not self.low_performers.empty:
            low_count = len(self.low_performers)
            recommendations.append({
                'title': 'Revitalize Low-Performing Products',
                'priority': 'High',
                'description': f'Focus on {low_count} underperforming products that represent significant improvement opportunities.',
                'impact': 'Could increase overall revenue by 15-25% through targeted interventions',
                'implementation': 'Conduct market research, review pricing strategy, improve marketing, or consider product discontinuation for worst performers'
            })
        
        # Recommendation 2: Pricing Strategy
        if 'price' in self.data.columns and 'sales' in self.data.columns:
            price_sales_corr = self.data['price'].corr(self.data['sales'])
            if price_sales_corr < -0.3:  # Strong negative correlation
                recommendations.append({
                    'title': 'Optimize Pricing Strategy',
                    'priority': 'High',
                    'description': 'Strong negative correlation between price and sales suggests pricing sensitivity.',
                    'impact': 'Price optimization could improve sales volume by 10-20%',
                    'implementation': 'Implement dynamic pricing, offer discounts for low performers, or create value bundles'
                })
            elif price_sales_corr > 0.3:  # Strong positive correlation
                recommendations.append({
                    'title': 'Premium Product Strategy',
                    'priority': 'Medium',
                    'description': 'Higher prices correlate with higher sales, indicating premium positioning opportunity.',
                    'impact': 'Focus on high-value products could increase profit margins by 15-30%',
                    'implementation': 'Enhance product quality, improve branding, target affluent customer segments'
                })
        
        # Recommendation 3: Inventory Management
        if 'quantity' in self.data.columns:
            zero_quantity = (self.data['quantity'] == 0).sum()
            total_records = len(self.data)
            if zero_quantity / total_records > 0.1:  # More than 10% zero quantity
                recommendations.append({
                    'title': 'Improve Inventory Management',
                    'priority': 'Medium',
                    'description': 'High number of zero-quantity transactions indicates potential stock-out issues.',
                    'impact': 'Better inventory management could reduce lost sales by 5-15%',
                    'implementation': 'Implement demand forecasting, establish safety stock levels, improve supply chain efficiency'
                })
        
        # Recommendation 4: Seasonal Strategy
        if 'seasonal_trends' in patterns:
            seasonal_var = patterns['seasonal_trends']['seasonal_variation']
            if seasonal_var > 0.5:  # High seasonal variation
                recommendations.append({
                    'title': 'Develop Seasonal Marketing Strategy',
                    'priority': 'Medium',
                    'description': 'High seasonal variation in sales indicates opportunity for targeted seasonal campaigns.',
                    'impact': 'Seasonal marketing could smooth demand and increase off-peak sales by 20-40%',
                    'implementation': 'Create seasonal promotions, adjust inventory for peak periods, develop off-season products'
                })
        
        # Recommendation 5: Product Portfolio Optimization
        if 'product_diversity' in patterns:
            zero_sales_products = patterns['product_diversity']['products_with_zero_sales']
            total_products = patterns['product_diversity']['total_products']
            if zero_sales_products / total_products > 0.2:  # More than 20% products have zero sales
                recommendations.append({
                    'title': 'Optimize Product Portfolio',
                    'priority': 'Medium',
                    'description': 'Significant portion of products generate no sales, indicating portfolio bloat.',
                    'impact': 'Portfolio optimization could reduce costs by 10-20% and improve focus',
                    'implementation': 'Discontinue non-performing products, focus resources on winners, introduce new products based on successful patterns'
                })
        
        # Recommendation 6: Sales Distribution Analysis
        if 'sales' in self.data.columns:
            sales_skew = patterns['sales_stats']['skewness']
            if sales_skew > 2:  # Highly right-skewed
                recommendations.append({
                    'title': 'Address Sales Distribution Imbalance',
                    'priority': 'Low',
                    'description': 'Sales are heavily concentrated in few products, creating dependency risk.',
                    'impact': 'Diversifying sales could reduce risk and create new revenue streams',
                    'implementation': 'Develop mid-tier products, cross-selling strategies, market expansion for underperformers'
                })
        
        # Recommendation 7: Data Quality Improvement
        missing_data_cols = self.data.isnull().sum()
        high_missing_cols = missing_data_cols[missing_data_cols > len(self.data) * 0.1].index.tolist()
        if high_missing_cols:
            recommendations.append({
                'title': 'Improve Data Collection',
                'priority': 'Low',
                'description': f'Missing data in key fields ({", ".join(high_missing_cols)}) limits analysis accuracy.',
                'impact': 'Better data quality could improve decision-making accuracy by 25-50%',
                'implementation': 'Implement data validation, train staff on data entry, automate data collection where possible'
            })
        
        return recommendations
    
    def calculate_correlations(self) -> Optional[pd.DataFrame]:
        """
        Calculate correlation matrix for numerical variables
        """
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) < 2:
            return None
        
        return self.data[numeric_cols].corr()
    
    def calculate_key_statistics(self) -> Dict[str, Any]:
        """
        Calculate key business statistics
        """
        stats = {}
        
        if 'sales' in self.data.columns:
            stats['Total Sales'] = self.data['sales'].sum()
            stats['Average Sales'] = self.data['sales'].mean()
            stats['Median Sales'] = self.data['sales'].median()
            stats['Sales Standard Deviation'] = self.data['sales'].std()
            stats['Top Product Sales'] = self.data.groupby('product')['sales'].sum().max() if 'product' in self.data.columns else 0
        
        if 'quantity' in self.data.columns:
            stats['Total Quantity Sold'] = self.data['quantity'].sum()
            stats['Average Quantity per Transaction'] = self.data['quantity'].mean()
        
        if 'price' in self.data.columns:
            stats['Average Price'] = self.data['price'].mean()
            stats['Price Range'] = self.data['price'].max() - self.data['price'].min()
        
        if 'product' in self.data.columns:
            stats['Number of Products'] = self.data['product'].nunique()
            stats['Products with Sales'] = self.data[self.data['sales'] > 0]['product'].nunique() if 'sales' in self.data.columns else 0
        
        if 'date' in self.data.columns:
            date_range = self.data['date'].max() - self.data['date'].min()
            stats['Analysis Period (Days)'] = date_range.days
        
        # Performance ratios
        if self.low_performers is not None and not self.low_performers.empty:
            stats['Low Performers Count'] = len(self.low_performers)
            stats['Low Performers Percentage'] = (len(self.low_performers) / self.data['product'].nunique() * 100) if 'product' in self.data.columns else 0
        
        return stats
    
    def get_improvement_suggestions(self, product: str) -> Dict[str, Any]:
        """
        Get specific improvement suggestions for a given product
        """
        if 'product' not in self.data.columns:
            return {}
        
        product_data = self.data[self.data['product'] == product]
        
        if product_data.empty:
            return {'error': 'Product not found'}
        
        suggestions = {
            'product': product,
            'current_performance': {},
            'suggestions': []
        }
        
        # Current performance metrics
        if 'sales' in product_data.columns:
            suggestions['current_performance']['total_sales'] = product_data['sales'].sum()
            suggestions['current_performance']['avg_sales'] = product_data['sales'].mean()
            suggestions['current_performance']['transaction_count'] = len(product_data)
        
        # Specific suggestions based on performance
        avg_sales = product_data['sales'].mean() if 'sales' in product_data.columns else 0
        overall_avg = self.data['sales'].mean() if 'sales' in self.data.columns else 0
        
        if avg_sales < overall_avg * 0.5:  # Performing poorly
            suggestions['suggestions'].extend([
                'Consider price reduction or promotional pricing',
                'Investigate product quality issues',
                'Enhance marketing and visibility',
                'Bundle with popular products'
            ])
        elif avg_sales < overall_avg:  # Below average
            suggestions['suggestions'].extend([
                'Optimize pricing strategy',
                'Improve product positioning',
                'Target specific customer segments'
            ])
        else:  # Good performance
            suggestions['suggestions'].extend([
                'Maintain current strategy',
                'Consider premium positioning',
                'Expand to new markets'
            ])
        
        return suggestions
