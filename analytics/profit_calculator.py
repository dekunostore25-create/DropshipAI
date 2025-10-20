"""
Profit Calculator Module
Comprehensive profit analysis and pricing optimization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

class ProfitCalculator:
    def __init__(self):
        """Initialize profit calculator with default cost structures"""
        self.default_costs = {
            'shipping': 3.50,
            'processing': 2.00,
            'marketing': 5.00,
            'payment_processing_rate': 0.029,  # 2.9%
            'refund_rate': 0.05,  # 5% refund rate
            'chargeback_fee': 15.00
        }
        
        self.profit_margins = {
            'minimum': 0.30,  # 30%
            'target': 0.50,   # 50%
            'premium': 0.70   # 70%
        }
    
    def calculate_costs(self, product_price, custom_costs=None):
        """
        Calculate total costs for a product
        
        Args:
            product_price (float): Base product cost
            custom_costs (dict): Custom cost overrides
            
        Returns:
            dict: Detailed cost breakdown
        """
        try:
            costs = self.default_costs.copy()
            if custom_costs:
                costs.update(custom_costs)
            
            # Base costs
            base_cost = float(product_price)
            shipping_cost = costs['shipping']
            processing_cost = costs['processing']
            marketing_cost = costs['marketing']
            
            # Variable costs
            payment_processing = base_cost * costs['payment_processing_rate']
            refund_cost = base_cost * costs['refund_rate']
            
            # Total cost calculation
            total_cost = (
                base_cost + 
                shipping_cost + 
                processing_cost + 
                marketing_cost + 
                payment_processing + 
                refund_cost
            )
            
            return {
                'base_cost': base_cost,
                'shipping_cost': shipping_cost,
                'processing_cost': processing_cost,
                'marketing_cost': marketing_cost,
                'payment_processing': payment_processing,
                'refund_cost': refund_cost,
                'total_cost': total_cost,
                'cost_breakdown': {
                    'Product Cost': base_cost,
                    'Shipping': shipping_cost,
                    'Processing': processing_cost,
                    'Marketing': marketing_cost,
                    'Payment Fees': payment_processing,
                    'Refund Reserve': refund_cost
                }
            }
            
        except Exception as e:
            st.error(f"Error calculating costs: {str(e)}")
            return {'total_cost': 0, 'cost_breakdown': {}}
    
    def optimal_pricing(self, total_cost, target_margin=0.50):
        """
        Calculate optimal selling price based on target margin
        
        Args:
            total_cost (float): Total product cost
            target_margin (float): Target profit margin (0.0 to 1.0)
            
        Returns:
            dict: Pricing recommendations
        """
        try:
            # Calculate prices for different margin targets
            pricing_options = {}
            
            for margin_name, margin_value in self.profit_margins.items():
                if margin_value > 0:
                    price = total_cost / (1 - margin_value)
                    profit = price - total_cost
                    
                    pricing_options[margin_name] = {
                        'selling_price': round(price, 2),
                        'profit': round(profit, 2),
                        'margin': margin_value,
                        'margin_percent': f"{margin_value * 100:.1f}%"
                    }
            
            # Calculate custom target price
            if target_margin > 0 and target_margin < 1:
                target_price = total_cost / (1 - target_margin)
                target_profit = target_price - total_cost
                
                pricing_options['custom_target'] = {
                    'selling_price': round(target_price, 2),
                    'profit': round(target_profit, 2),
                    'margin': target_margin,
                    'margin_percent': f"{target_margin * 100:.1f}%"
                }
            
            # Recommend optimal price (target margin)
            optimal_price = total_cost / (1 - self.profit_margins['target'])
            
            return {
                'optimal_price': round(optimal_price, 2),
                'pricing_options': pricing_options,
                'recommendation': self._generate_pricing_recommendation(total_cost, optimal_price)
            }
            
        except Exception as e:
            st.error(f"Error calculating optimal pricing: {str(e)}")
            return {'optimal_price': 0, 'pricing_options': {}}
    
    def roi_prediction(self, product_data, selling_price, time_period_days=30):
        """
        Predict ROI based on product data and pricing
        
        Args:
            product_data (dict): Product information
            selling_price (float): Proposed selling price
            time_period_days (int): Prediction time period
            
        Returns:
            dict: ROI prediction analysis
        """
        try:
            # Calculate costs
            base_cost = product_data.get('price', 0)
            cost_analysis = self.calculate_costs(base_cost)
            total_cost = cost_analysis['total_cost']
            
            # Calculate profit per unit
            profit_per_unit = selling_price - total_cost
            margin = profit_per_unit / selling_price if selling_price > 0 else 0
            
            # Estimate sales based on product data
            estimated_daily_sales = self._estimate_daily_sales(product_data, selling_price)
            estimated_total_sales = estimated_daily_sales * time_period_days
            
            # Calculate projections
            total_revenue = estimated_total_sales * selling_price
            total_profit = estimated_total_sales * profit_per_unit
            total_investment = estimated_total_sales * total_cost
            
            # ROI calculations
            roi_percentage = (total_profit / max(total_investment, 1)) * 100
            break_even_units = max(1, int(total_cost / max(profit_per_unit, 0.01)))
            break_even_days = break_even_units / max(estimated_daily_sales, 0.1)
            
            # Risk assessment
            risk_level = self._assess_risk_level(product_data, margin)
            
            return {
                'time_period_days': time_period_days,
                'estimated_daily_sales': round(estimated_daily_sales, 2),
                'estimated_total_sales': int(estimated_total_sales),
                'profit_per_unit': round(profit_per_unit, 2),
                'profit_margin': round(margin * 100, 2),
                'total_revenue': round(total_revenue, 2),
                'total_profit': round(total_profit, 2),
                'total_investment': round(total_investment, 2),
                'roi_percentage': round(roi_percentage, 2),
                'break_even_units': break_even_units,
                'break_even_days': round(break_even_days, 1),
                'risk_level': risk_level,
                'projections': self._generate_projections(estimated_daily_sales, profit_per_unit, time_period_days)
            }
            
        except Exception as e:
            st.error(f"Error predicting ROI: {str(e)}")
            return {'roi_percentage': 0, 'risk_level': 'high'}
    
    def compare_pricing_strategies(self, product_data, price_range):
        """
        Compare different pricing strategies across a price range
        
        Args:
            product_data (dict): Product information
            price_range (tuple): (min_price, max_price)
            
        Returns:
            pd.DataFrame: Comparison of pricing strategies
        """
        try:
            min_price, max_price = price_range
            base_cost = product_data.get('price', 0)
            cost_analysis = self.calculate_costs(base_cost)
            total_cost = cost_analysis['total_cost']
            
            # Generate price points
            price_points = np.linspace(min_price, max_price, 20)
            
            comparison_data = []
            
            for price in price_points:
                if price <= total_cost:
                    continue  # Skip unprofitable prices
                
                profit = price - total_cost
                margin = profit / price
                
                # Estimate sales at this price point
                estimated_sales = self._estimate_daily_sales(product_data, price)
                daily_profit = estimated_sales * profit
                monthly_profit = daily_profit * 30
                
                # Calculate metrics
                roi_30d = (monthly_profit / (estimated_sales * 30 * total_cost)) * 100
                
                comparison_data.append({
                    'Price': round(price, 2),
                    'Profit_Per_Unit': round(profit, 2),
                    'Margin_Percent': round(margin * 100, 1),
                    'Est_Daily_Sales': round(estimated_sales, 2),
                    'Daily_Profit': round(daily_profit, 2),
                    'Monthly_Profit': round(monthly_profit, 2),
                    'ROI_30D_Percent': round(roi_30d, 1)
                })
            
            df = pd.DataFrame(comparison_data)
            
            if not df.empty:
                # Find optimal price point (highest monthly profit)
                optimal_idx = df['Monthly_Profit'].idxmax()
                optimal_row = df.loc[optimal_idx]
                
                return {
                    'comparison_df': df,
                    'optimal_price': optimal_row['Price'],
                    'optimal_monthly_profit': optimal_row['Monthly_Profit'],
                    'price_elasticity_analysis': self._analyze_price_elasticity(df)
                }
            
            return {'comparison_df': pd.DataFrame(), 'optimal_price': 0}
            
        except Exception as e:
            st.error(f"Error comparing pricing strategies: {str(e)}")
            return {'comparison_df': pd.DataFrame()}
    
    def calculate_break_even_analysis(self, product_data, selling_price, fixed_costs=0):
        """
        Perform break-even analysis
        
        Args:
            product_data (dict): Product information
            selling_price (float): Selling price per unit
            fixed_costs (float): Fixed costs (advertising, setup, etc.)
            
        Returns:
            dict: Break-even analysis results
        """
        try:
            base_cost = product_data.get('price', 0)
            cost_analysis = self.calculate_costs(base_cost)
            variable_cost_per_unit = cost_analysis['total_cost']
            
            # Break-even calculations
            contribution_margin = selling_price - variable_cost_per_unit
            
            if contribution_margin <= 0:
                return {
                    'break_even_units': float('inf'),
                    'break_even_revenue': float('inf'),
                    'message': 'Price is below variable costs - cannot break even'
                }
            
            break_even_units = fixed_costs / contribution_margin
            break_even_revenue = break_even_units * selling_price
            
            # Time to break-even
            estimated_daily_sales = self._estimate_daily_sales(product_data, selling_price)
            days_to_break_even = break_even_units / max(estimated_daily_sales, 0.1)
            
            # Margin of safety
            current_sales_estimate = estimated_daily_sales * 30  # Monthly
            margin_of_safety = max(0, (current_sales_estimate - break_even_units) / current_sales_estimate * 100)
            
            return {
                'break_even_units': round(break_even_units, 0),
                'break_even_revenue': round(break_even_revenue, 2),
                'contribution_margin': round(contribution_margin, 2),
                'contribution_margin_ratio': round((contribution_margin / selling_price) * 100, 2),
                'days_to_break_even': round(days_to_break_even, 1),
                'margin_of_safety_percent': round(margin_of_safety, 2),
                'fixed_costs': fixed_costs,
                'variable_cost_per_unit': round(variable_cost_per_unit, 2)
            }
            
        except Exception as e:
            st.error(f"Error in break-even analysis: {str(e)}")
            return {'break_even_units': 0}
    
    def _estimate_daily_sales(self, product_data, selling_price):
        """Estimate daily sales based on product data and price"""
        try:
            base_sales = 2.0  # Base daily sales
            
            # Price sensitivity adjustment
            base_cost = product_data.get('price', 0)
            if base_cost > 0:
                price_ratio = selling_price / base_cost
                # Lower multiplier for higher prices (price sensitivity)
                price_multiplier = max(0.3, 2.0 / price_ratio)
            else:
                price_multiplier = 1.0
            
            # Quality adjustment (rating)
            rating = product_data.get('rating', 4.0)
            rating_multiplier = max(0.5, (rating - 2.0) / 3.0)
            
            # Review count adjustment (social proof)
            reviews = product_data.get('reviews', 100)
            if reviews >= 1000:
                review_multiplier = 1.5
            elif reviews >= 500:
                review_multiplier = 1.3
            elif reviews >= 100:
                review_multiplier = 1.1
            else:
                review_multiplier = 0.8
            
            # Trend adjustment
            trend_status = product_data.get('trend_status', 'stable')
            trend_multipliers = {
                'rising': 1.4,
                'stable': 1.0,
                'declining': 0.6
            }
            trend_multiplier = trend_multipliers.get(trend_status, 1.0)
            
            # Competition adjustment
            competition_level = product_data.get('competition_level', 'medium')
            competition_multipliers = {
                'low': 1.3,
                'medium': 1.0,
                'high': 0.7
            }
            competition_multiplier = competition_multipliers.get(competition_level, 1.0)
            
            # Calculate final estimate
            estimated_sales = (
                base_sales * 
                price_multiplier * 
                rating_multiplier * 
                review_multiplier * 
                trend_multiplier * 
                competition_multiplier
            )
            
            return max(0.1, estimated_sales)  # Minimum 0.1 sales per day
            
        except Exception as e:
            return 1.0  # Default fallback
    
    def _assess_risk_level(self, product_data, profit_margin):
        """Assess risk level based on product data and margin"""
        try:
            risk_factors = 0
            
            # Low profit margin
            if profit_margin < 0.3:
                risk_factors += 2
            elif profit_margin < 0.4:
                risk_factors += 1
            
            # High competition
            competition_level = product_data.get('competition_level', 'medium')
            if competition_level == 'high':
                risk_factors += 2
            elif competition_level == 'medium':
                risk_factors += 1
            
            # Declining trend
            trend_status = product_data.get('trend_status', 'stable')
            if trend_status == 'declining':
                risk_factors += 2
            elif trend_status == 'stable':
                risk_factors += 0.5
            
            # Low rating
            rating = product_data.get('rating', 4.0)
            if rating < 4.0:
                risk_factors += 1
            elif rating < 4.3:
                risk_factors += 0.5
            
            # Few reviews
            reviews = product_data.get('reviews', 100)
            if reviews < 50:
                risk_factors += 1
            elif reviews < 100:
                risk_factors += 0.5
            
            # Determine risk level
            if risk_factors <= 1:
                return 'low'
            elif risk_factors <= 3:
                return 'medium'
            else:
                return 'high'
                
        except Exception as e:
            return 'medium'
    
    def _generate_pricing_recommendation(self, total_cost, optimal_price):
        """Generate pricing strategy recommendation"""
        try:
            margin = (optimal_price - total_cost) / optimal_price
            
            recommendations = []
            
            if margin >= 0.6:
                recommendations.append("Excellent margin - consider premium positioning")
            elif margin >= 0.4:
                recommendations.append("Good margin - balance between profit and competitiveness")
            else:
                recommendations.append("Low margin - focus on volume or reduce costs")
            
            if optimal_price < 20:
                recommendations.append("Low price point - suitable for impulse purchases")
            elif optimal_price > 50:
                recommendations.append("High price point - ensure strong value proposition")
            
            recommendations.append("Monitor competitor pricing regularly")
            recommendations.append("Test different price points to optimize")
            
            return recommendations
            
        except Exception as e:
            return ["Error generating recommendations"]
    
    def _generate_projections(self, daily_sales, profit_per_unit, days):
        """Generate sales and profit projections"""
        try:
            projections = []
            
            # Weekly projections
            for week in range(1, min(int(days/7) + 1, 9)):  # Max 8 weeks
                week_sales = daily_sales * 7
                week_profit = week_sales * profit_per_unit
                
                projections.append({
                    'period': f'Week {week}',
                    'estimated_sales': round(week_sales, 1),
                    'estimated_profit': round(week_profit, 2)
                })
            
            # Monthly projection if applicable
            if days >= 30:
                month_sales = daily_sales * 30
                month_profit = month_sales * profit_per_unit
                
                projections.append({
                    'period': 'Month 1',
                    'estimated_sales': round(month_sales, 1),
                    'estimated_profit': round(month_profit, 2)
                })
            
            return projections
            
        except Exception as e:
            return []
    
    def _analyze_price_elasticity(self, comparison_df):
        """Analyze price elasticity from comparison data"""
        try:
            if comparison_df.empty or len(comparison_df) < 3:
                return "Insufficient data for elasticity analysis"
            
            # Calculate elasticity between first and last price points
            price_change = (comparison_df['Price'].iloc[-1] - comparison_df['Price'].iloc[0]) / comparison_df['Price'].iloc[0]
            sales_change = (comparison_df['Est_Daily_Sales'].iloc[-1] - comparison_df['Est_Daily_Sales'].iloc[0]) / comparison_df['Est_Daily_Sales'].iloc[0]
            
            if price_change != 0:
                elasticity = sales_change / price_change
                
                if elasticity < -1:
                    return "Highly elastic - sales very sensitive to price changes"
                elif elasticity < -0.5:
                    return "Moderately elastic - some price sensitivity"
                else:
                    return "Inelastic - sales relatively insensitive to price"
            
            return "Price elasticity could not be determined"
            
        except Exception as e:
            return "Error in elasticity analysis"
