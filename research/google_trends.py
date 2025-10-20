"""
Google Trends Analysis Module
Uses pytrends library for free Google Trends data access
"""

from pytrends.request import TrendReq
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import streamlit as st

class TrendAnalyzer:
    def __init__(self, hl='en-US', tz=360):
        """Initialize Google Trends analyzer"""
        self.pytrends = TrendReq(hl=hl, tz=tz)
        
    def get_trends_data(self, keywords, timeframe='today 3-m', geo=''):
        """
        Get Google Trends data for specified keywords
        
        Args:
            keywords (list): List of keywords to analyze
            timeframe (str): Time period ('today 1-m', 'today 3-m', etc.)
            geo (str): Geographic location ('' for worldwide)
        
        Returns:
            pd.DataFrame: Trends data with dates as index and keywords as columns
        """
        try:
            # Build payload
            self.pytrends.build_payload(keywords, cat=0, timeframe=timeframe, geo=geo, gprop='')
            
            # Get interest over time
            data = self.pytrends.interest_over_time()
            
            if not data.empty:
                # Remove 'isPartial' column if present
                if 'isPartial' in data.columns:
                    data = data.drop(columns=['isPartial'])
                
                return data
            else:
                return pd.DataFrame()
                
        except Exception as e:
            st.error(f"Error fetching trends data: {str(e)}")
            return pd.DataFrame()
    
    def get_regional_data(self, keyword):
        """
        Get regional interest data for a keyword
        
        Args:
            keyword (str): Keyword to analyze
            
        Returns:
            pd.DataFrame: Regional interest data
        """
        try:
            self.pytrends.build_payload([keyword], cat=0, timeframe='today 12-m', geo='', gprop='')
            regional_data = self.pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True, inc_geo_code=False)
            
            # Reset index to make region a column
            regional_data = regional_data.reset_index()
            regional_data.columns = ['region', 'value']
            
            # Filter out zero values and sort
            regional_data = regional_data[regional_data['value'] > 0].sort_values('value', ascending=False)
            
            return regional_data
            
        except Exception as e:
            st.error(f"Error fetching regional data: {str(e)}")
            return pd.DataFrame()
    
    def get_related_queries(self, keyword):
        """
        Get related queries for a keyword
        
        Args:
            keyword (str): Keyword to analyze
            
        Returns:
            dict: Related queries (top and rising)
        """
        try:
            self.pytrends.build_payload([keyword], cat=0, timeframe='today 12-m', geo='', gprop='')
            related_queries = self.pytrends.related_queries()
            
            return related_queries.get(keyword, {})
            
        except Exception as e:
            st.error(f"Error fetching related queries: {str(e)}")
            return {}
    
    def identify_rising_trends(self, trends_data, threshold=20):
        """
        Identify rising trends from trends data
        
        Args:
            trends_data (pd.DataFrame): Trends data from get_trends_data()
            threshold (float): Minimum growth percentage to consider rising
            
        Returns:
            list: List of rising trends with growth metrics
        """
        rising_trends = []
        
        if trends_data.empty:
            return rising_trends
        
        try:
            for keyword in trends_data.columns:
                values = trends_data[keyword].values
                
                # Skip if all values are zero
                if np.all(values == 0):
                    continue
                
                # Calculate recent growth (last 4 weeks vs previous 4 weeks)
                if len(values) >= 8:
                    recent_avg = np.mean(values[-4:])
                    previous_avg = np.mean(values[-8:-4])
                    
                    if previous_avg > 0:
                        growth_rate = ((recent_avg - previous_avg) / previous_avg) * 100
                        
                        if growth_rate > threshold:
                            rising_trends.append({
                                'keyword': keyword,
                                'growth': growth_rate,
                                'current_value': recent_avg,
                                'previous_value': previous_avg
                            })
            
            # Sort by growth rate
            rising_trends.sort(key=lambda x: x['growth'], reverse=True)
            
        except Exception as e:
            st.error(f"Error identifying rising trends: {str(e)}")
        
        return rising_trends
    
    def get_trending_searches(self, geo='US'):
        """
        Get current trending searches
        
        Args:
            geo (str): Country code (e.g., 'US', 'GB')
            
        Returns:
            pd.DataFrame: Trending searches data
        """
        try:
            trending_searches = self.pytrends.trending_searches(pn=geo)
            return trending_searches
            
        except Exception as e:
            st.error(f"Error fetching trending searches: {str(e)}")
            return pd.DataFrame()
    
    def analyze_seasonality(self, keyword, years=2):
        """
        Analyze seasonal patterns for a keyword
        
        Args:
            keyword (str): Keyword to analyze
            years (int): Number of years to analyze
            
        Returns:
            dict: Seasonality analysis results
        """
        try:
            # Get data for the specified period
            timeframe = f'today {years*12}-m'
            self.pytrends.build_payload([keyword], cat=0, timeframe=timeframe, geo='', gprop='')
            data = self.pytrends.interest_over_time()
            
            if data.empty or 'isPartial' in data.columns:
                if 'isPartial' in data.columns:
                    data = data.drop(columns=['isPartial'])
            
            if data.empty:
                return {}
            
            # Extract seasonal patterns
            data['month'] = data.index.month
            data['quarter'] = data.index.quarter
            
            monthly_avg = data.groupby('month')[keyword].mean()
            quarterly_avg = data.groupby('quarter')[keyword].mean()
            
            # Find peak seasons
            peak_month = monthly_avg.idxmax()
            peak_quarter = quarterly_avg.idxmax()
            
            return {
                'keyword': keyword,
                'peak_month': peak_month,
                'peak_quarter': peak_quarter,
                'monthly_averages': monthly_avg.to_dict(),
                'quarterly_averages': quarterly_avg.to_dict(),
                'overall_trend': 'rising' if data[keyword].iloc[-1] > data[keyword].iloc[0] else 'declining'
            }
            
        except Exception as e:
            st.error(f"Error analyzing seasonality: {str(e)}")
            return {}
    
    def compare_keywords(self, keywords, timeframe='today 12-m'):
        """
        Compare multiple keywords and rank them by various metrics
        
        Args:
            keywords (list): List of keywords to compare
            timeframe (str): Time period to analyze
            
        Returns:
            pd.DataFrame: Comparison results with rankings
        """
        try:
            comparison_results = []
            
            # Get trends data for all keywords
            trends_data = self.get_trends_data(keywords, timeframe)
            
            if trends_data.empty:
                return pd.DataFrame()
            
            for keyword in keywords:
                if keyword not in trends_data.columns:
                    continue
                
                values = trends_data[keyword].values
                
                # Skip if all values are zero
                if np.all(values == 0):
                    continue
                
                # Calculate metrics
                avg_interest = np.mean(values)
                max_interest = np.max(values)
                current_interest = values[-1] if len(values) > 0 else 0
                
                # Calculate trend direction (linear regression slope)
                x = np.arange(len(values))
                trend_slope = np.polyfit(x, values, 1)[0] if len(values) > 1 else 0
                
                # Calculate volatility (standard deviation)
                volatility = np.std(values)
                
                comparison_results.append({
                    'keyword': keyword,
                    'avg_interest': avg_interest,
                    'max_interest': max_interest,
                    'current_interest': current_interest,
                    'trend_slope': trend_slope,
                    'volatility': volatility,
                    'trend_direction': 'rising' if trend_slope > 0 else 'declining'
                })
            
            # Create DataFrame and add rankings
            df = pd.DataFrame(comparison_results)
            
            if not df.empty:
                df['avg_interest_rank'] = df['avg_interest'].rank(ascending=False)
                df['trend_rank'] = df['trend_slope'].rank(ascending=False)
                df['current_interest_rank'] = df['current_interest'].rank(ascending=False)
                
                # Calculate overall score (weighted combination)
                df['overall_score'] = (
                    df['avg_interest'] * 0.3 +
                    df['current_interest'] * 0.3 +
                    df['trend_slope'] * 0.4
                )
                df['overall_rank'] = df['overall_score'].rank(ascending=False)
                
                # Sort by overall rank
                df = df.sort_values('overall_rank')
            
            return df
            
        except Exception as e:
            st.error(f"Error comparing keywords: {str(e)}")
            return pd.DataFrame()
