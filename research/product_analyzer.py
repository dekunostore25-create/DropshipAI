"""
Product Analysis Engine
Combines data from multiple sources to analyze product potential
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
from .google_trends import TrendAnalyzer
from .amazon_scout import AmazonScout

class ProductAnalyzer:
    def __init__(self):
        """Initialize product analyzer with data sources"""
        self.trend_analyzer = TrendAnalyzer()
        self.amazon_scout = AmazonScout()
        
    def search_products(self, search_term, filters):
        """
        Search and analyze products based on criteria
        
        Args:
            search_term (str): Product search keywords
            filters (dict): Search and filtering criteria
            
        Returns:
            list: Analyzed products meeting criteria
        """
        try:
            # Search products from Amazon
            amazon_products = self.amazon_scout.search_products(
                keywords=search_term,
                category=filters.get('category'),
                price_range=filters.get('price_range'),
                min_reviews=filters.get('min_reviews')
            )
            
            # Analyze each product
            analyzed_products = []
            
            for product in amazon_products:
                analysis = self.analyze_product(product, filters)
                
                # Apply quality filters
                if self._meets_criteria(analysis, filters):
                    analyzed_products.append(analysis)
            
            # Sort by potential score
            analyzed_products.sort(key=lambda x: x.get('potential_score', 0), reverse=True)
            
            return analyzed_products[:20]  # Return top 20 products
            
        except Exception as e:
            st.error(f"Error searching products: {str(e)}")
            return []
    
    def analyze_product(self, product, filters=None):
        """
        Perform comprehensive analysis on a single product
        
        Args:
            product (dict): Product information
            filters (dict): Analysis criteria
            
        Returns:
            dict: Enhanced product data with analysis
        """
        try:
            # Start with base product data
            analysis = product.copy()
            
            # Add trend analysis
            trend_data = self._analyze_product_trends(product['product_name'])
            analysis.update(trend_data)
            
            # Add competition analysis
            competition_data = self._analyze_competition(product)
            analysis.update(competition_data)
            
            # Add profitability analysis
            profit_data = self._analyze_profitability(product)
            analysis.update(profit_data)
            
            # Calculate potential score
            potential_score = self._calculate_potential_score(analysis)
            analysis['potential_score'] = potential_score
            
            # Add recommendations
            analysis['recommendations'] = self._generate_recommendations(analysis)
            
            return analysis
            
        except Exception as e:
            st.error(f"Error analyzing product: {str(e)}")
            return product
    
    def _analyze_product_trends(self, product_name):
        """Analyze Google Trends data for product"""
        try:
            # Extract key terms from product name
            keywords = self._extract_keywords(product_name)
            
            if not keywords:
                return {'trend_status': 'unknown', 'search_volume': 0}
            
            # Get trends data
            trends_data = self.trend_analyzer.get_trends_data(keywords[:3])  # Limit to 3 keywords
            
            if trends_data.empty:
                return {'trend_status': 'no_data', 'search_volume': 0}
            
            # Calculate trend metrics
            latest_values = trends_data.iloc[-1].values
            previous_values = trends_data.iloc[-5:-1].mean().values if len(trends_data) >= 5 else trends_data.iloc[:-1].mean().values
            
            # Determine trend status
            if len(latest_values) > 0 and len(previous_values) > 0:
                avg_latest = np.mean(latest_values)
                avg_previous = np.mean(previous_values)
                
                growth_rate = (avg_latest - avg_previous) / max(avg_previous, 1)
                
                if growth_rate > 0.2:
                    trend_status = 'rising'
                elif growth_rate < -0.2:
                    trend_status = 'declining'
                else:
                    trend_status = 'stable'
                
                return {
                    'trend_status': trend_status,
                    'search_volume': int(avg_latest),
                    'trend_growth': growth_rate * 100,
                    'keywords_analyzed': keywords[:3]
                }
            
            return {'trend_status': 'stable', 'search_volume': 50}
            
        except Exception as e:
            return {'trend_status': 'error', 'search_volume': 0, 'error': str(e)}
    
    def _analyze_competition(self, product):
        """Analyze competitive landscape"""
        try:
            # Get similar products
            similar_products = self.amazon_scout.find_similar_products(
                product.get('product_id', ''), 
                limit=10
            )
            
            if not similar_products:
                return {
                    'competition_level': 'low',
                    'competitor_count': 0,
                    'avg_competitor_price': 0,
                    'price_position': 'unknown'
                }
            
            # Analyze competition metrics
            competitor_prices = [p.get('price', 0) for p in similar_products]
            competitor_ratings = [p.get('rating', 0) for p in similar_products]
            
            avg_competitor_price = np.mean(competitor_prices)
            avg_competitor_rating = np.mean(competitor_ratings)
            
            current_price = product.get('price', 0)
            current_rating = product.get('rating', 0)
            
            # Determine price position
            if current_price < avg_competitor_price * 0.9:
                price_position = 'low'
            elif current_price > avg_competitor_price * 1.1:
                price_position = 'high'
            else:
                price_position = 'competitive'
            
            # Determine competition level
            competition_level = 'high' if len(similar_products) > 7 else 'medium' if len(similar_products) > 3 else 'low'
            
            return {
                'competition_level': competition_level,
                'competitor_count': len(similar_products),
                'avg_competitor_price': avg_competitor_price,
                'avg_competitor_rating': avg_competitor_rating,
                'price_position': price_position,
                'rating_advantage': current_rating - avg_competitor_rating
            }
            
        except Exception as e:
            return {
                'competition_level': 'unknown',
                'competitor_count': 0,
                'error': str(e)
            }
    
    def _analyze_profitability(self, product):
        """Calculate profitability metrics"""
        try:
            base_price = product.get('price', 0)
            
            # Estimate costs
            shipping_cost = 3.50
            processing_cost = 2.00
            marketing_cost = 5.00
            payment_processing = base_price * 0.029  # 2.9%
            
            total_cost = base_price + shipping_cost + processing_cost + marketing_cost + payment_processing
            
            # Calculate optimal selling price (50% margin target)
            optimal_price = total_cost / 0.5
            
            # Calculate metrics at different price points
            profit_at_optimal = optimal_price - total_cost
            margin_at_optimal = profit_at_optimal / optimal_price
            
            # ROI estimation
            estimated_daily_sales = self._estimate_sales_potential(product)
            estimated_monthly_profit = profit_at_optimal * estimated_daily_sales * 30
            
            return {
                'total_cost': total_cost,
                'optimal_selling_price': optimal_price,
                'profit_margin': margin_at_optimal,
                'estimated_profit': profit_at_optimal,
                'estimated_daily_sales': estimated_daily_sales,
                'estimated_monthly_profit': estimated_monthly_profit,
                'breakeven_sales': max(1, int(total_cost / profit_at_optimal)) if profit_at_optimal > 0 else 999
            }
            
        except Exception as e:
            return {
                'total_cost': 0,
                'optimal_selling_price': 0,
                'profit_margin': 0,
                'error': str(e)
            }
    
    def _calculate_potential_score(self, analysis):
        """Calculate overall potential score for the product"""
        try:
            score = 0
            
            # Trend score (0-30 points)
            trend_status = analysis.get('trend_status', 'stable')
            search_volume = analysis.get('search_volume', 0)
            
            if trend_status == 'rising':
                score += 25
            elif trend_status == 'stable':
                score += 15
            elif trend_status == 'declining':
                score += 5
            
            score += min(search_volume / 10, 5)  # Up to 5 points for search volume
            
            # Profitability score (0-25 points)
            profit_margin = analysis.get('profit_margin', 0)
            score += min(profit_margin * 50, 25)  # Up to 25 points for margin
            
            # Competition score (0-20 points)
            competition_level = analysis.get('competition_level', 'high')
            if competition_level == 'low':
                score += 20
            elif competition_level == 'medium':
                score += 12
            else:
                score += 5
            
            # Quality score (0-15 points)
            rating = analysis.get('rating', 0)
            reviews = analysis.get('reviews', 0)
            
            score += min((rating - 3) * 7.5, 15)  # Up to 15 points for rating
            score += min(reviews / 200, 5)  # Up to 5 points for review count
            
            # Price position score (0-10 points)
            price_position = analysis.get('price_position', 'competitive')
            if price_position == 'competitive':
                score += 10
            elif price_position == 'low':
                score += 7
            else:
                score += 4
            
            return min(score, 100)  # Cap at 100
            
        except Exception as e:
            return 0
    
    def _meets_criteria(self, product, filters):
        """Check if product meets filtering criteria"""
        try:
            # Price range check
            price_range = filters.get('price_range')
            if price_range:
                product_price = product.get('price', 0)
                if not (price_range[0] <= product_price <= price_range[1]):
                    return False
            
            # Minimum reviews check
            min_reviews = filters.get('min_reviews', 0)
            if product.get('reviews', 0) < min_reviews:
                return False
            
            # Rating threshold check
            rating_threshold = filters.get('rating_threshold', 0)
            if product.get('rating', 0) < rating_threshold:
                return False
            
            # Profit margin target check
            profit_target = filters.get('profit_margin_target', 0)
            if product.get('profit_margin', 0) < profit_target:
                return False
            
            # Shipping days check
            shipping_max = filters.get('shipping_max_days', 999)
            if product.get('shipping_time', 0) > shipping_max:
                return False
            
            return True
            
        except Exception as e:
            return False
    
    def _extract_keywords(self, product_name):
        """Extract searchable keywords from product name"""
        try:
            # Remove common stopwords and clean the name
            stopwords = {'and', 'or', 'with', 'for', 'the', 'a', 'an', 'in', 'on', 'at', 'by'}
            
            # Simple keyword extraction
            words = product_name.lower().replace('-', ' ').split()
            keywords = [word for word in words if word not in stopwords and len(word) > 2]
            
            # Return most relevant keywords (limit to avoid API limits)
            return keywords[:3]
            
        except Exception as e:
            return []
    
    def _estimate_sales_potential(self, product):
        """Estimate daily sales potential based on product metrics"""
        try:
            base_sales = 2  # Baseline sales per day
            
            # Adjust based on rating
            rating = product.get('rating', 4.0)
            rating_multiplier = max(0.5, (rating - 2) / 3)  # 0.5x to 1x multiplier
            
            # Adjust based on review count (social proof)
            reviews = product.get('reviews', 0)
            if reviews > 1000:
                review_multiplier = 1.5
            elif reviews > 500:
                review_multiplier = 1.3
            elif reviews > 100:
                review_multiplier = 1.1
            else:
                review_multiplier = 0.8
            
            # Adjust based on trend
            trend_status = product.get('trend_status', 'stable')
            if trend_status == 'rising':
                trend_multiplier = 1.4
            elif trend_status == 'stable':
                trend_multiplier = 1.0
            else:
                trend_multiplier = 0.7
            
            # Adjust based on competition
            competition_level = product.get('competition_level', 'medium')
            if competition_level == 'low':
                competition_multiplier = 1.3
            elif competition_level == 'medium':
                competition_multiplier = 1.0
            else:
                competition_multiplier = 0.7
            
            estimated_sales = base_sales * rating_multiplier * review_multiplier * trend_multiplier * competition_multiplier
            
            return max(1, int(estimated_sales))
            
        except Exception as e:
            return 2
    
    def _generate_recommendations(self, analysis):
        """Generate actionable recommendations based on analysis"""
        try:
            recommendations = []
            
            # Trend-based recommendations
            trend_status = analysis.get('trend_status', 'stable')
            if trend_status == 'rising':
                recommendations.append("✅ Strong upward trend - good timing for entry")
            elif trend_status == 'declining':
                recommendations.append("⚠️ Declining trend - consider alternative products")
            
            # Price recommendations
            price_position = analysis.get('price_position', 'competitive')
            if price_position == 'high':
                recommendations.append("💰 Price is above average - ensure value proposition is strong")
            elif price_position == 'low':
                recommendations.append("💡 Price advantage - good opportunity for competitive pricing")
            
            # Profit recommendations
            profit_margin = analysis.get('profit_margin', 0)
            if profit_margin > 0.5:
                recommendations.append("🎯 Excellent profit margins - highly profitable product")
            elif profit_margin < 0.3:
                recommendations.append("📉 Low profit margins - consider price optimization")
            
            # Competition recommendations
            competition_level = analysis.get('competition_level', 'medium')
            if competition_level == 'low':
                recommendations.append("🏆 Low competition - great market opportunity")
            elif competition_level == 'high':
                recommendations.append("⚔️ High competition - differentiation strategy needed")
            
            # Quality recommendations
            rating = analysis.get('rating', 0)
            if rating > 4.5:
                recommendations.append("⭐ High-quality product - leverage in marketing")
            elif rating < 4.0:
                recommendations.append("🔍 Quality concerns - investigate customer feedback")
            
            return recommendations[:5]  # Limit to top 5 recommendations
            
        except Exception as e:
            return ["Error generating recommendations"]
