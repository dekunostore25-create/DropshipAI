"""
Application Configuration Settings
Central configuration management for the dropshipping research agent
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional
import streamlit as st

@dataclass
class APIConfig:
    """API configuration settings"""
    openai_api_key: str
    google_trends_enabled: bool = True
    amazon_api_enabled: bool = False  # Would be True with proper Amazon API setup
    
class AppConfig:
    """Main application configuration class"""
    
    def __init__(self):
        """Initialize configuration with environment variables and defaults"""
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment variables and set defaults"""
        
        # API Configuration
        self.api_config = APIConfig(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            google_trends_enabled=True,
            amazon_api_enabled=False
        )
        
        # Application Settings
        self.app_settings = {
            "app_name": "AI Dropshipping Research Agent",
            "version": "1.0.0",
            "debug_mode": os.getenv("DEBUG", "False").lower() == "true",
            "timezone": "UTC",
            "date_format": "%Y-%m-%d",
            "datetime_format": "%Y-%m-%d %H:%M:%S"
        }
        
        # Search and Analysis Settings
        self.search_settings = {
            "max_results_per_search": 20,
            "default_search_timeframe": "today 3-m",
            "trend_analysis_threshold": 20,  # Minimum growth % for rising trends
            "competitor_analysis_limit": 10,
            "max_keywords_per_analysis": 3
        }
        
        # Product Filtering Defaults
        self.filter_defaults = {
            "price_range": (8, 25),
            "min_reviews": 50,
            "rating_threshold": 4.3,
            "shipping_max_days": 15,
            "profit_margin_target": 0.4,
            "max_competition_level": "medium"
        }
        
        # Cost Structure Defaults
        self.cost_defaults = {
            "shipping_cost": 3.50,
            "processing_fee": 2.00,
            "marketing_cost": 5.00,
            "payment_processing_rate": 0.029,  # 2.9%
            "refund_rate": 0.05,  # 5%
            "chargeback_fee": 15.00
        }
        
        # Profit Margin Targets
        self.profit_targets = {
            "minimum_margin": 0.30,  # 30%
            "target_margin": 0.50,   # 50%
            "premium_margin": 0.70   # 70%
        }
        
        # Content Generation Settings
        self.content_settings = {
            "default_tone": "Professional",
            "default_audience": "General",
            "title_length_range": (60, 80),
            "description_length_range": (150, 300),
            "max_hashtags": 30,
            "max_title_variations": 5,
            "max_description_variations": 3
        }
        
        # Data Export Settings
        self.export_settings = {
            "supported_formats": ["csv", "json", "excel"],
            "max_export_records": 10000,
            "include_analytics": True,
            "compress_large_exports": True
        }
        
        # UI Settings
        self.ui_settings = {
            "items_per_page": 10,
            "chart_height": 400,
            "chart_width": 800,
            "sidebar_width": 300,
            "max_chart_points": 100
        }
        
        # Caching Settings
        self.cache_settings = {
            "trends_cache_ttl": 3600,  # 1 hour
            "product_cache_ttl": 1800,  # 30 minutes
            "analytics_cache_ttl": 900,  # 15 minutes
            "max_cache_size": 1000
        }
        
        # Social Media Platform Settings
        self.social_platforms = {
            "Instagram": {
                "max_hashtags": 30,
                "optimal_hashtags": 11,
                "character_limit": 2200,
                "image_required": True
            },
            "TikTok": {
                "max_hashtags": 100,
                "optimal_hashtags": 5,
                "character_limit": 300,
                "video_required": True
            },
            "Twitter": {
                "max_hashtags": 10,
                "optimal_hashtags": 3,
                "character_limit": 280,
                "image_optional": True
            },
            "Facebook": {
                "max_hashtags": 30,
                "optimal_hashtags": 5,
                "character_limit": 63206,
                "image_recommended": True
            },
            "LinkedIn": {
                "max_hashtags": 10,
                "optimal_hashtags": 5,
                "character_limit": 3000,
                "professional_tone": True
            }
        }
        
        # Category Mappings
        self.categories = {
            "Electronics": {
                "keywords": ["tech", "gadget", "electronic", "device", "smart"],
                "avg_profit_margin": 0.45,
                "competition_level": "high",
                "seasonal_trends": False
            },
            "Fashion": {
                "keywords": ["clothing", "apparel", "fashion", "style", "wear"],
                "avg_profit_margin": 0.55,
                "competition_level": "high",
                "seasonal_trends": True
            },
            "Home & Garden": {
                "keywords": ["home", "garden", "decor", "furniture", "kitchen"],
                "avg_profit_margin": 0.50,
                "competition_level": "medium",
                "seasonal_trends": True
            },
            "Sports": {
                "keywords": ["fitness", "sports", "exercise", "workout", "athletic"],
                "avg_profit_margin": 0.40,
                "competition_level": "medium",
                "seasonal_trends": True
            },
            "Beauty": {
                "keywords": ["beauty", "cosmetics", "skincare", "makeup", "personal care"],
                "avg_profit_margin": 0.60,
                "competition_level": "high",
                "seasonal_trends": False
            },
            "Automotive": {
                "keywords": ["car", "auto", "vehicle", "automotive", "parts"],
                "avg_profit_margin": 0.35,
                "competition_level": "medium",
                "seasonal_trends": False
            }
        }
        
        # Risk Assessment Weights
        self.risk_weights = {
            "profit_margin": 0.25,
            "competition_level": 0.20,
            "trend_status": 0.20,
            "rating": 0.15,
            "review_count": 0.10,
            "price_volatility": 0.10
        }
        
        # Validation rules
        self.validation_rules = {
            "min_product_price": 1.00,
            "max_product_price": 1000.00,
            "min_rating": 1.0,
            "max_rating": 5.0,
            "min_reviews": 0,
            "max_profit_margin": 0.95,
            "min_profit_margin": 0.05
        }
    
    def get_api_config(self) -> APIConfig:
        """Get API configuration"""
        return self.api_config
    
    def get_filter_defaults(self) -> Dict:
        """Get default filter settings"""
        return self.filter_defaults.copy()
    
    def get_cost_defaults(self) -> Dict:
        """Get default cost structure"""
        return self.cost_defaults.copy()
    
    def get_profit_targets(self) -> Dict:
        """Get profit margin targets"""
        return self.profit_targets.copy()
    
    def get_platform_settings(self, platform: str) -> Dict:
        """Get settings for specific social media platform"""
        return self.social_platforms.get(platform, {})
    
    def get_category_info(self, category: str) -> Dict:
        """Get information about a product category"""
        return self.categories.get(category, {})
    
    def validate_product_data(self, product_data: Dict) -> List[str]:
        """
        Validate product data against configuration rules
        
        Args:
            product_data (dict): Product data to validate
            
        Returns:
            list: List of validation errors (empty if valid)
        """
        errors = []
        
        try:
            # Price validation
            price = product_data.get('price', 0)
            if price < self.validation_rules['min_product_price']:
                errors.append(f"Price too low: ${price:.2f} (minimum: ${self.validation_rules['min_product_price']:.2f})")
            if price > self.validation_rules['max_product_price']:
                errors.append(f"Price too high: ${price:.2f} (maximum: ${self.validation_rules['max_product_price']:.2f})")
            
            # Rating validation
            rating = product_data.get('rating', 0)
            if rating < self.validation_rules['min_rating'] or rating > self.validation_rules['max_rating']:
                errors.append(f"Invalid rating: {rating} (must be between {self.validation_rules['min_rating']} and {self.validation_rules['max_rating']})")
            
            # Reviews validation
            reviews = product_data.get('reviews', 0)
            if reviews < self.validation_rules['min_reviews']:
                errors.append(f"Invalid review count: {reviews} (must be at least {self.validation_rules['min_reviews']})")
            
            # Profit margin validation
            profit_margin = product_data.get('profit_margin', 0)
            if profit_margin < self.validation_rules['min_profit_margin']:
                errors.append(f"Profit margin too low: {profit_margin*100:.1f}% (minimum: {self.validation_rules['min_profit_margin']*100:.1f}%)")
            if profit_margin > self.validation_rules['max_profit_margin']:
                errors.append(f"Profit margin too high: {profit_margin*100:.1f}% (maximum: {self.validation_rules['max_profit_margin']*100:.1f}%)")
            
            return errors
            
        except Exception as e:
            return [f"Validation error: {str(e)}"]
    
    def is_feature_enabled(self, feature: str) -> bool:
        """Check if a feature is enabled"""
        feature_flags = {
            "google_trends": self.api_config.google_trends_enabled,
            "amazon_api": self.api_config.amazon_api_enabled,
            "openai_content": bool(self.api_config.openai_api_key),
            "data_export": True,
            "analytics": True,
            "profit_calculator": True
        }
        
        return feature_flags.get(feature, False)
    
    def get_trend_timeframes(self) -> List[str]:
        """Get available Google Trends timeframes"""
        return [
            "today 1-m",
            "today 3-m", 
            "today 12-m",
            "today 5-y",
            "2019-01-01 2024-12-31"
        ]
    
    def get_supported_countries(self) -> Dict[str, str]:
        """Get supported countries for trend analysis"""
        return {
            "": "Worldwide",
            "US": "United States",
            "GB": "United Kingdom", 
            "CA": "Canada",
            "AU": "Australia",
            "DE": "Germany",
            "FR": "France",
            "JP": "Japan",
            "IN": "India",
            "BR": "Brazil"
        }
    
    def get_email_templates(self) -> Dict[str, Dict]:
        """Get email marketing template configurations"""
        return {
            "promotional": {
                "subject_length": (30, 50),
                "body_length": (200, 500),
                "cta_required": True,
                "personalization": True
            },
            "welcome": {
                "subject_length": (20, 40),
                "body_length": (150, 300),
                "cta_required": True,
                "personalization": True
            },
            "abandoned_cart": {
                "subject_length": (25, 45),
                "body_length": (100, 250),
                "cta_required": True,
                "urgency": True
            },
            "review_request": {
                "subject_length": (20, 35),
                "body_length": (75, 150),
                "cta_required": True,
                "personal_touch": True
            }
        }
    
    def update_setting(self, section: str, key: str, value) -> bool:
        """
        Update a configuration setting
        
        Args:
            section (str): Configuration section
            key (str): Setting key
            value: New value
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if section == "filter_defaults":
                self.filter_defaults[key] = value
            elif section == "cost_defaults":
                self.cost_defaults[key] = value
            elif section == "content_settings":
                self.content_settings[key] = value
            elif section == "app_settings":
                self.app_settings[key] = value
            else:
                return False
            
            return True
            
        except Exception as e:
            st.error(f"Error updating setting: {str(e)}")
            return False
    
    def reset_defaults(self):
        """Reset all settings to default values"""
        self.__init__()
    
    def get_debug_info(self) -> Dict:
        """Get debug information about current configuration"""
        return {
            "api_keys_configured": {
                "openai": bool(self.api_config.openai_api_key),
            },
            "features_enabled": {
                "google_trends": self.api_config.google_trends_enabled,
                "amazon_api": self.api_config.amazon_api_enabled,
                "openai_content": bool(self.api_config.openai_api_key)
            },
            "settings_loaded": {
                "filter_defaults": len(self.filter_defaults),
                "cost_defaults": len(self.cost_defaults),
                "categories": len(self.categories),
                "social_platforms": len(self.social_platforms)
            },
            "environment": {
                "debug_mode": self.app_settings["debug_mode"],
                "timezone": self.app_settings["timezone"]
            }
        }

# Global configuration instance
config = AppConfig()

# Convenience functions for common config access
def get_filter_defaults():
    """Get default filter settings"""
    return config.get_filter_defaults()

def get_cost_defaults():
    """Get default cost structure"""
    return config.get_cost_defaults()

def get_profit_targets():
    """Get profit margin targets"""
    return config.get_profit_targets()

def is_openai_configured():
    """Check if OpenAI is configured"""
    return bool(config.api_config.openai_api_key)

def get_category_keywords(category):
    """Get keywords for a category"""
    category_info = config.get_category_info(category)
    return category_info.get('keywords', [])

def validate_product(product_data):
    """Validate product data"""
    return config.validate_product_data(product_data)
