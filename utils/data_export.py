"""
Data Export Utilities
Export research data and analytics reports in various formats
"""

import pandas as pd
import json
import csv
from datetime import datetime
import io
import streamlit as st

class DataExporter:
    def __init__(self):
        """Initialize data exporter"""
        self.supported_formats = ['csv', 'json', 'excel']
    
    def export_to_csv(self, data, filename=None):
        """
        Export data to CSV format
        
        Args:
            data (list): List of product dictionaries
            filename (str): Optional filename
            
        Returns:
            str: CSV data as string
        """
        try:
            if not data:
                return "No data to export"
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Clean and prepare data for CSV export
            cleaned_df = self._clean_dataframe_for_export(df)
            
            # Convert to CSV string
            csv_buffer = io.StringIO()
            cleaned_df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            return csv_data
            
        except Exception as e:
            st.error(f"Error exporting to CSV: {str(e)}")
            return "Export failed"
    
    def export_to_json(self, data, filename=None):
        """
        Export data to JSON format
        
        Args:
            data (list): List of product dictionaries
            filename (str): Optional filename
            
        Returns:
            str: JSON data as string
        """
        try:
            if not data:
                return json.dumps({"message": "No data to export", "data": []})
            
            # Clean data for JSON export
            cleaned_data = self._clean_data_for_json(data)
            
            export_data = {
                "export_timestamp": datetime.now().isoformat(),
                "total_products": len(cleaned_data),
                "data": cleaned_data
            }
            
            return json.dumps(export_data, indent=2, default=str)
            
        except Exception as e:
            st.error(f"Error exporting to JSON: {str(e)}")
            return json.dumps({"error": str(e)})
    
    def export_to_excel(self, data, filename=None):
        """
        Export data to Excel format
        
        Args:
            data (list): List of product dictionaries
            filename (str): Optional filename
            
        Returns:
            bytes: Excel file as bytes
        """
        try:
            if not data:
                # Create empty Excel file
                df = pd.DataFrame({"message": ["No data to export"]})
            else:
                df = pd.DataFrame(data)
                df = self._clean_dataframe_for_export(df)
            
            # Create Excel file in memory
            excel_buffer = io.BytesIO()
            
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                # Main data sheet
                df.to_excel(writer, sheet_name='Product_Research', index=False)
                
                # Summary sheet if we have data
                if data:
                    summary_df = self._create_summary_sheet(data)
                    summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            excel_buffer.seek(0)
            return excel_buffer.getvalue()
            
        except Exception as e:
            st.error(f"Error exporting to Excel: {str(e)}")
            return b"Export failed"
    
    def generate_analytics_report(self, data):
        """
        Generate comprehensive analytics report
        
        Args:
            data (list): List of product dictionaries
            
        Returns:
            str: JSON formatted analytics report
        """
        try:
            if not data:
                return json.dumps({"message": "No data available for analytics"})
            
            df = pd.DataFrame(data)
            
            # Calculate analytics
            analytics = {
                "report_generated": datetime.now().isoformat(),
                "total_products_analyzed": len(data),
                "summary_statistics": self._calculate_summary_stats(df),
                "category_analysis": self._analyze_by_category(df),
                "price_analysis": self._analyze_pricing(df),
                "profit_analysis": self._analyze_profitability(df),
                "trend_analysis": self._analyze_trends(df),
                "quality_analysis": self._analyze_quality_metrics(df),
                "recommendations": self._generate_recommendations(df)
            }
            
            return json.dumps(analytics, indent=2, default=str)
            
        except Exception as e:
            st.error(f"Error generating analytics report: {str(e)}")
            return json.dumps({"error": str(e)})
    
    def export_filtered_data(self, data, filters):
        """
        Export data with applied filters
        
        Args:
            data (list): List of product dictionaries
            filters (dict): Filter criteria
            
        Returns:
            str: CSV data with filters applied
        """
        try:
            if not data:
                return "No data to filter and export"
            
            # Apply filters
            filtered_data = self._apply_export_filters(data, filters)
            
            if not filtered_data:
                return "No products match the filter criteria"
            
            # Export filtered data
            return self.export_to_csv(filtered_data)
            
        except Exception as e:
            st.error(f"Error exporting filtered data: {str(e)}")
            return "Export failed"
    
    def create_product_comparison_report(self, products):
        """
        Create a detailed comparison report for selected products
        
        Args:
            products (list): List of products to compare
            
        Returns:
            str: JSON formatted comparison report
        """
        try:
            if len(products) < 2:
                return json.dumps({"message": "Need at least 2 products for comparison"})
            
            comparison = {
                "comparison_date": datetime.now().isoformat(),
                "products_compared": len(products),
                "comparison_metrics": self._compare_products(products),
                "winner_analysis": self._determine_best_product(products),
                "detailed_comparison": self._create_detailed_comparison(products)
            }
            
            return json.dumps(comparison, indent=2, default=str)
            
        except Exception as e:
            st.error(f"Error creating comparison report: {str(e)}")
            return json.dumps({"error": str(e)})
    
    def _clean_dataframe_for_export(self, df):
        """Clean DataFrame for export"""
        try:
            # Make a copy to avoid modifying original
            cleaned_df = df.copy()
            
            # Convert lists to strings for CSV compatibility
            for col in cleaned_df.columns:
                if cleaned_df[col].dtype == 'object':
                    cleaned_df[col] = cleaned_df[col].apply(
                        lambda x: ', '.join(x) if isinstance(x, list) else str(x)
                    )
            
            # Handle datetime columns
            datetime_cols = cleaned_df.select_dtypes(include=['datetime64']).columns
            for col in datetime_cols:
                cleaned_df[col] = cleaned_df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # Round numeric columns
            numeric_cols = cleaned_df.select_dtypes(include=['float64', 'int64']).columns
            for col in numeric_cols:
                if 'price' in col.lower() or 'cost' in col.lower() or 'profit' in col.lower():
                    cleaned_df[col] = cleaned_df[col].round(2)
                elif 'margin' in col.lower() or 'rating' in col.lower():
                    cleaned_df[col] = cleaned_df[col].round(3)
            
            return cleaned_df
            
        except Exception as e:
            return df
    
    def _clean_data_for_json(self, data):
        """Clean data for JSON export"""
        try:
            cleaned_data = []
            
            for item in data:
                cleaned_item = {}
                for key, value in item.items():
                    # Handle different data types
                    if isinstance(value, (pd.Timestamp, datetime)):
                        cleaned_item[key] = value.isoformat()
                    elif isinstance(value, (pd.Series, list)):
                        cleaned_item[key] = list(value) if hasattr(value, '__iter__') else str(value)
                    elif pd.isna(value):
                        cleaned_item[key] = None
                    else:
                        cleaned_item[key] = value
                
                cleaned_data.append(cleaned_item)
            
            return cleaned_data
            
        except Exception as e:
            return data
    
    def _create_summary_sheet(self, data):
        """Create summary sheet for Excel export"""
        try:
            df = pd.DataFrame(data)
            
            summary_data = []
            
            # Overall statistics
            summary_data.append(["Total Products", len(data)])
            
            if 'price' in df.columns:
                summary_data.append(["Average Price", f"${df['price'].mean():.2f}"])
                summary_data.append(["Price Range", f"${df['price'].min():.2f} - ${df['price'].max():.2f}"])
            
            if 'rating' in df.columns:
                summary_data.append(["Average Rating", f"{df['rating'].mean():.2f}"])
            
            if 'profit_margin' in df.columns:
                avg_margin = df['profit_margin'].mean() * 100
                summary_data.append(["Average Profit Margin", f"{avg_margin:.1f}%"])
            
            # Category breakdown
            if 'category' in df.columns:
                category_counts = df['category'].value_counts()
                summary_data.append(["", ""])  # Empty row
                summary_data.append(["Category Breakdown", ""])
                for category, count in category_counts.items():
                    summary_data.append([category, count])
            
            # Trend analysis
            if 'trend_status' in df.columns:
                trend_counts = df['trend_status'].value_counts()
                summary_data.append(["", ""])  # Empty row
                summary_data.append(["Trend Analysis", ""])
                for trend, count in trend_counts.items():
                    summary_data.append([trend.title(), count])
            
            return pd.DataFrame(summary_data, columns=['Metric', 'Value'])
            
        except Exception as e:
            return pd.DataFrame({"Error": [str(e)]})
    
    def _calculate_summary_stats(self, df):
        """Calculate summary statistics"""
        try:
            stats = {
                "total_products": len(df),
                "date_range": {
                    "from": df['date_added'].min() if 'date_added' in df.columns else None,
                    "to": df['date_added'].max() if 'date_added' in df.columns else None
                }
            }
            
            # Numeric statistics
            numeric_columns = ['price', 'rating', 'reviews', 'profit_margin']
            for col in numeric_columns:
                if col in df.columns:
                    stats[f"{col}_stats"] = {
                        "mean": float(df[col].mean()),
                        "median": float(df[col].median()),
                        "min": float(df[col].min()),
                        "max": float(df[col].max()),
                        "std": float(df[col].std())
                    }
            
            return stats
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_by_category(self, df):
        """Analyze products by category"""
        try:
            if 'category' not in df.columns:
                return {"message": "No category data available"}
            
            category_analysis = {}
            
            for category in df['category'].unique():
                if pd.isna(category):
                    continue
                    
                category_data = df[df['category'] == category]
                
                category_analysis[category] = {
                    "count": len(category_data),
                    "avg_price": float(category_data['price'].mean()) if 'price' in df.columns else None,
                    "avg_rating": float(category_data['rating'].mean()) if 'rating' in df.columns else None,
                    "avg_profit_margin": float(category_data['profit_margin'].mean()) if 'profit_margin' in df.columns else None
                }
            
            return category_analysis
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_pricing(self, df):
        """Analyze pricing patterns"""
        try:
            if 'price' not in df.columns:
                return {"message": "No pricing data available"}
            
            # Price ranges
            price_ranges = {
                "under_10": len(df[df['price'] < 10]),
                "10_to_25": len(df[(df['price'] >= 10) & (df['price'] < 25)]),
                "25_to_50": len(df[(df['price'] >= 25) & (df['price'] < 50)]),
                "over_50": len(df[df['price'] >= 50])
            }
            
            # Price vs profitability correlation
            price_profit_correlation = None
            if 'profit_margin' in df.columns:
                price_profit_correlation = float(df['price'].corr(df['profit_margin']))
            
            return {
                "price_distribution": price_ranges,
                "price_profit_correlation": price_profit_correlation,
                "optimal_price_range": self._find_optimal_price_range(df)
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_profitability(self, df):
        """Analyze profit margins and profitability"""
        try:
            if 'profit_margin' not in df.columns:
                return {"message": "No profit margin data available"}
            
            # Profitability tiers
            high_margin = df[df['profit_margin'] > 0.5]
            medium_margin = df[(df['profit_margin'] >= 0.3) & (df['profit_margin'] <= 0.5)]
            low_margin = df[df['profit_margin'] < 0.3]
            
            return {
                "high_margin_products": len(high_margin),
                "medium_margin_products": len(medium_margin),
                "low_margin_products": len(low_margin),
                "avg_profit_margin": float(df['profit_margin'].mean()),
                "most_profitable_category": self._find_most_profitable_category(df)
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_trends(self, df):
        """Analyze trend patterns"""
        try:
            if 'trend_status' not in df.columns:
                return {"message": "No trend data available"}
            
            trend_counts = df['trend_status'].value_counts().to_dict()
            
            return {
                "trend_distribution": trend_counts,
                "rising_trend_percentage": (trend_counts.get('rising', 0) / len(df)) * 100,
                "stable_trend_percentage": (trend_counts.get('stable', 0) / len(df)) * 100,
                "declining_trend_percentage": (trend_counts.get('declining', 0) / len(df)) * 100
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_quality_metrics(self, df):
        """Analyze quality-related metrics"""
        try:
            quality_analysis = {}
            
            if 'rating' in df.columns:
                high_rated = df[df['rating'] >= 4.5]
                medium_rated = df[(df['rating'] >= 4.0) & (df['rating'] < 4.5)]
                low_rated = df[df['rating'] < 4.0]
                
                quality_analysis['rating_distribution'] = {
                    "high_rated": len(high_rated),
                    "medium_rated": len(medium_rated),
                    "low_rated": len(low_rated)
                }
            
            if 'reviews' in df.columns:
                high_reviews = df[df['reviews'] >= 1000]
                medium_reviews = df[(df['reviews'] >= 100) & (df['reviews'] < 1000)]
                low_reviews = df[df['reviews'] < 100]
                
                quality_analysis['review_distribution'] = {
                    "high_reviews": len(high_reviews),
                    "medium_reviews": len(medium_reviews),
                    "low_reviews": len(low_reviews)
                }
            
            return quality_analysis
            
        except Exception as e:
            return {"error": str(e)}
    
    def _generate_recommendations(self, df):
        """Generate actionable recommendations based on data analysis"""
        try:
            recommendations = []
            
            # Price recommendations
            if 'price' in df.columns:
                avg_price = df['price'].mean()
                if avg_price < 15:
                    recommendations.append("Consider higher-priced products for better margins")
                elif avg_price > 40:
                    recommendations.append("Focus on value proposition for higher-priced items")
            
            # Profit margin recommendations
            if 'profit_margin' in df.columns:
                avg_margin = df['profit_margin'].mean()
                if avg_margin < 0.4:
                    recommendations.append("Improve profit margins by optimizing costs or pricing")
                else:
                    recommendations.append("Good profit margins - maintain current strategy")
            
            # Trend recommendations
            if 'trend_status' in df.columns:
                rising_count = len(df[df['trend_status'] == 'rising'])
                total_count = len(df)
                if rising_count / total_count < 0.3:
                    recommendations.append("Focus more on trending/rising products")
            
            # Quality recommendations
            if 'rating' in df.columns:
                low_rated_count = len(df[df['rating'] < 4.0])
                if low_rated_count > 0:
                    recommendations.append("Avoid low-rated products (below 4.0 stars)")
            
            return recommendations
            
        except Exception as e:
            return ["Error generating recommendations"]
    
    def _apply_export_filters(self, data, filters):
        """Apply filters to data before export"""
        try:
            filtered_data = data.copy()
            
            # Price range filter
            if 'price_range' in filters and filters['price_range']:
                min_price, max_price = filters['price_range']
                filtered_data = [
                    item for item in filtered_data 
                    if min_price <= item.get('price', 0) <= max_price
                ]
            
            # Rating filter
            if 'min_rating' in filters and filters['min_rating']:
                min_rating = filters['min_rating']
                filtered_data = [
                    item for item in filtered_data 
                    if item.get('rating', 0) >= min_rating
                ]
            
            # Category filter
            if 'category' in filters and filters['category']:
                category = filters['category']
                filtered_data = [
                    item for item in filtered_data 
                    if item.get('category', '').lower() == category.lower()
                ]
            
            # Profit margin filter
            if 'min_margin' in filters and filters['min_margin']:
                min_margin = filters['min_margin']
                filtered_data = [
                    item for item in filtered_data 
                    if item.get('profit_margin', 0) >= min_margin
                ]
            
            return filtered_data
            
        except Exception as e:
            return data
    
    def _compare_products(self, products):
        """Compare multiple products across key metrics"""
        try:
            if len(products) < 2:
                return {}
            
            comparison_metrics = {}
            
            # Compare prices
            prices = [p.get('price', 0) for p in products]
            comparison_metrics['price_comparison'] = {
                'lowest': min(prices),
                'highest': max(prices),
                'average': sum(prices) / len(prices)
            }
            
            # Compare ratings
            ratings = [p.get('rating', 0) for p in products]
            comparison_metrics['rating_comparison'] = {
                'lowest': min(ratings),
                'highest': max(ratings),
                'average': sum(ratings) / len(ratings)
            }
            
            # Compare profit margins
            margins = [p.get('profit_margin', 0) for p in products]
            comparison_metrics['margin_comparison'] = {
                'lowest': min(margins),
                'highest': max(margins),
                'average': sum(margins) / len(margins)
            }
            
            return comparison_metrics
            
        except Exception as e:
            return {"error": str(e)}
    
    def _determine_best_product(self, products):
        """Determine the best product based on overall score"""
        try:
            if not products:
                return {}
            
            best_product = max(products, key=lambda x: x.get('potential_score', 0))
            
            return {
                'best_product_name': best_product.get('product_name', 'Unknown'),
                'best_product_score': best_product.get('potential_score', 0),
                'reasons': [
                    f"Profit margin: {best_product.get('profit_margin', 0)*100:.1f}%",
                    f"Rating: {best_product.get('rating', 0):.2f}",
                    f"Trend status: {best_product.get('trend_status', 'Unknown')}"
                ]
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _create_detailed_comparison(self, products):
        """Create detailed side-by-side comparison"""
        try:
            comparison_fields = [
                'product_name', 'price', 'rating', 'reviews', 
                'profit_margin', 'trend_status', 'potential_score'
            ]
            
            detailed_comparison = []
            
            for product in products:
                product_comparison = {}
                for field in comparison_fields:
                    product_comparison[field] = product.get(field, 'N/A')
                detailed_comparison.append(product_comparison)
            
            return detailed_comparison
            
        except Exception as e:
            return []
    
    def _find_optimal_price_range(self, df):
        """Find the optimal price range based on profitability"""
        try:
            if 'price' not in df.columns or 'profit_margin' not in df.columns:
                return "Insufficient data for price range analysis"
            
            # Group by price ranges and calculate average margin
            df['price_range'] = pd.cut(df['price'], bins=5)
            range_analysis = df.groupby('price_range')['profit_margin'].mean()
            
            optimal_range = range_analysis.idxmax()
            
            return f"{optimal_range.left:.2f} - {optimal_range.right:.2f}"
            
        except Exception as e:
            return "Unable to determine optimal price range"
    
    def _find_most_profitable_category(self, df):
        """Find the most profitable product category"""
        try:
            if 'category' not in df.columns or 'profit_margin' not in df.columns:
                return "Insufficient data for category analysis"
            
            category_margins = df.groupby('category')['profit_margin'].mean()
            most_profitable = category_margins.idxmax()
            
            return most_profitable
            
        except Exception as e:
            return "Unable to determine most profitable category"
