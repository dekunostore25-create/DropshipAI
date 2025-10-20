"""
AI-Powered Hashtag Research Tool
Researches and generates relevant hashtags for product marketing
"""

import os
import json
import re
from openai import OpenAI
import streamlit as st
from research.google_trends import TrendAnalyzer

class HashtagResearcher:
    def __init__(self):
        """Initialize hashtag researcher with multiple data sources"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            st.error("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
            return
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-5"
        self.trend_analyzer = TrendAnalyzer()
    
    def research_hashtags(self, product_data, platform="Instagram", count=30):
        """
        Research and generate relevant hashtags for product
        
        Args:
            product_data (dict): Product information
            platform (str): Social media platform
            count (int): Number of hashtags to generate
            
        Returns:
            list: Relevant hashtags for the product
        """
        try:
            # Get AI-generated hashtags
            ai_hashtags = self._generate_ai_hashtags(product_data, platform, count)
            
            # Get trend-based hashtags
            trend_hashtags = self._get_trending_hashtags(product_data)
            
            # Get competitor hashtags (simulated)
            competitor_hashtags = self._analyze_competitor_hashtags(product_data)
            
            # Combine and optimize hashtag list
            all_hashtags = list(set(ai_hashtags + trend_hashtags + competitor_hashtags))
            
            # Score and rank hashtags
            ranked_hashtags = self._rank_hashtags(all_hashtags, product_data, platform)
            
            return ranked_hashtags[:count]
            
        except Exception as e:
            st.error(f"Error researching hashtags: {str(e)}")
            return self._fallback_hashtags(product_data, count)
    
    def generate_platform_specific_hashtags(self, product_data, platforms=["Instagram", "TikTok", "Twitter"]):
        """
        Generate hashtags optimized for specific social media platforms
        
        Args:
            product_data (dict): Product information
            platforms (list): List of platforms
            
        Returns:
            dict: Platform-specific hashtag recommendations
        """
        if not self.api_key:
            return {platform: self._fallback_hashtags(product_data, 20) for platform in platforms}
        
        try:
            platform_hashtags = {}
            
            for platform in platforms:
                hashtags = self._generate_platform_hashtags(product_data, platform)
                platform_hashtags[platform] = hashtags
            
            return platform_hashtags
            
        except Exception as e:
            st.error(f"Error generating platform-specific hashtags: {str(e)}")
            return {platform: self._fallback_hashtags(product_data, 20) for platform in platforms}
    
    def analyze_hashtag_performance(self, hashtags, product_category):
        """
        Analyze potential performance of hashtags
        
        Args:
            hashtags (list): List of hashtags to analyze
            product_category (str): Product category
            
        Returns:
            dict: Performance analysis for each hashtag
        """
        if not self.api_key:
            return {tag: {"score": 50, "difficulty": "medium"} for tag in hashtags}
        
        try:
            prompt = f"""
            Analyze these hashtags for a {product_category} product:
            {hashtags}
            
            For each hashtag, provide:
            - Popularity score (1-100)
            - Competition level (low/medium/high)
            - Engagement potential (1-10)
            - Best platforms for this hashtag
            - Similar/related hashtags
            
            Return as JSON: {{
                "hashtag_analysis": {{
                    "#hashtag1": {{
                        "popularity_score": number,
                        "competition": "low/medium/high",
                        "engagement_potential": number,
                        "best_platforms": [list],
                        "similar_hashtags": [list]
                    }},
                    ...
                }}
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a social media marketing expert specializing in hashtag strategy and performance optimization."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=2048
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('hashtag_analysis', {})
            
        except Exception as e:
            st.error(f"Error analyzing hashtag performance: {str(e)}")
            return {}
    
    def find_niche_hashtags(self, product_data, max_posts=10000):
        """
        Find niche hashtags with lower competition but good engagement
        
        Args:
            product_data (dict): Product information
            max_posts (int): Maximum number of posts for hashtag to be considered niche
            
        Returns:
            list: Niche hashtag recommendations
        """
        if not self.api_key:
            return self._fallback_hashtags(product_data, 15)
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Find niche hashtags for this product that have:
            - Lower competition (under {max_posts} posts)
            - High engagement potential
            - Relevant to the target audience
            - Specific to product benefits/features
            
            Product: {product_context}
            
            Generate hashtags that are:
            - Long-tail and specific
            - Community-focused
            - Benefit-oriented
            - Problem-solving focused
            - Lifestyle-related
            
            Return as JSON: {{"niche_hashtags": [list of 15-20 niche hashtags]}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at finding untapped, niche hashtags that can help products reach highly engaged, specific audiences."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=1024
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('niche_hashtags', [])
            
        except Exception as e:
            st.error(f"Error finding niche hashtags: {str(e)}")
            return []
    
    def create_hashtag_strategy(self, product_data, campaign_goals=["awareness", "engagement"]):
        """
        Create comprehensive hashtag strategy for different campaign goals
        
        Args:
            product_data (dict): Product information
            campaign_goals (list): Marketing campaign objectives
            
        Returns:
            dict: Complete hashtag strategy with recommendations
        """
        if not self.api_key:
            return {"strategy": "Use a mix of popular and niche hashtags"}
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Create a comprehensive hashtag strategy for this product:
            {product_context}
            
            Campaign Goals: {', '.join(campaign_goals)}
            
            Goal-specific strategies:
            - awareness: Broad, popular hashtags for reach
            - engagement: Community and trending hashtags
            - conversion: Purchase-intent and benefit-focused
            - brand_building: Brand and lifestyle hashtags
            - community: Niche and user-generated content tags
            
            Create strategy including:
            - Primary hashtags (high volume, brand relevant)
            - Secondary hashtags (medium volume, specific)
            - Niche hashtags (low volume, highly targeted)
            - Trending hashtags (current trends)
            - Branded hashtags (unique to campaign)
            
            Return as JSON: {{
                "hashtag_strategy": {{
                    "primary_hashtags": [5-7 hashtags],
                    "secondary_hashtags": [8-10 hashtags],
                    "niche_hashtags": [6-8 hashtags],
                    "trending_hashtags": [3-5 hashtags],
                    "branded_hashtags": [2-3 hashtags],
                    "strategy_notes": "explanation of approach",
                    "posting_recommendations": "when and how to use"
                }}
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a social media strategist who creates data-driven hashtag strategies that achieve specific marketing goals."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=2048
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            st.error(f"Error creating hashtag strategy: {str(e)}")
            return {"strategy": "Error creating strategy"}
    
    def _generate_ai_hashtags(self, product_data, platform, count):
        """Generate hashtags using AI"""
        if not self.api_key:
            return []
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Generate {count} relevant hashtags for this product on {platform}:
            {product_context}
            
            Platform-specific considerations:
            - Instagram: Mix of popular and niche, visual-focused
            - TikTok: Trending, fun, challenge-oriented
            - Twitter: News-focused, conversational, event-based
            - LinkedIn: Professional, industry-focused, B2B
            - Facebook: Community-focused, local, interest-based
            
            Include hashtags for:
            - Product category and type
            - Key features and benefits
            - Target audience and lifestyle
            - Use cases and problems solved
            - Emotions and aspirations
            - Seasonal and trending topics
            
            Return as JSON: {{"hashtags": [list without # symbol]}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a {platform} marketing expert who creates highly effective hashtag strategies for maximum reach and engagement."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=1024
            )
            
            result = json.loads(response.choices[0].message.content)
            hashtags = result.get('hashtags', [])
            
            # Clean hashtags (remove # if present)
            clean_hashtags = [tag.replace('#', '').strip() for tag in hashtags]
            
            return clean_hashtags
            
        except Exception as e:
            return []
    
    def _get_trending_hashtags(self, product_data):
        """Get trending hashtags related to the product"""
        try:
            # Extract keywords from product
            product_name = product_data.get('product_name', '')
            category = product_data.get('category', '')
            
            # Use trend analyzer to find related trending terms
            keywords = [product_name, category]
            keywords = [k for k in keywords if k]  # Remove empty strings
            
            if not keywords:
                return []
            
            # Get related queries from Google Trends
            related_hashtags = []
            for keyword in keywords[:2]:  # Limit to 2 keywords
                try:
                    related_queries = self.trend_analyzer.get_related_queries(keyword)
                    
                    if 'top' in related_queries:
                        top_queries = related_queries['top']
                        if top_queries is not None and not top_queries.empty:
                            # Convert top queries to hashtags
                            for query in top_queries['query'].head(5):
                                # Clean and convert to hashtag format
                                hashtag = re.sub(r'[^\w\s]', '', str(query))
                                hashtag = hashtag.replace(' ', '').lower()
                                if len(hashtag) > 2:
                                    related_hashtags.append(hashtag)
                    
                except Exception:
                    continue
            
            return related_hashtags[:10]  # Limit to 10 trending hashtags
            
        except Exception as e:
            return []
    
    def _analyze_competitor_hashtags(self, product_data):
        """Analyze competitor hashtags (simulated for demo)"""
        try:
            category = product_data.get('category', 'general')
            
            # Simulated competitor hashtag analysis
            # In production, this would scrape competitor social media posts
            competitor_hashtags_by_category = {
                'Electronics': ['tech', 'gadgets', 'innovation', 'wireless', 'smart', 'device', 'electronic'],
                'Fashion': ['style', 'fashion', 'outfit', 'trendy', 'clothing', 'apparel', 'wear'],
                'Home & Garden': ['home', 'decor', 'garden', 'lifestyle', 'homeimprovement', 'design'],
                'Sports': ['fitness', 'workout', 'sports', 'active', 'health', 'training', 'exercise'],
                'Beauty': ['beauty', 'skincare', 'cosmetics', 'selfcare', 'makeup', 'beautytips'],
                'Automotive': ['auto', 'car', 'automotive', 'vehicle', 'driving', 'carcare']
            }
            
            return competitor_hashtags_by_category.get(category, ['product', 'shopping', 'deals', 'quality'])
            
        except Exception as e:
            return []
    
    def _rank_hashtags(self, hashtags, product_data, platform):
        """Rank hashtags by relevance and potential performance"""
        try:
            # Simple scoring system based on relevance
            product_name = product_data.get('product_name', '').lower()
            category = product_data.get('category', '').lower()
            features = [f.lower() for f in product_data.get('features', [])]
            
            scored_hashtags = []
            
            for hashtag in hashtags:
                hashtag_lower = hashtag.lower()
                score = 0
                
                # Score based on relevance to product
                if any(word in hashtag_lower for word in product_name.split()):
                    score += 10
                if category in hashtag_lower:
                    score += 8
                if any(feature in hashtag_lower for feature in features):
                    score += 6
                
                # Score based on hashtag quality
                if 3 <= len(hashtag) <= 20:  # Good length
                    score += 3
                if hashtag.isalpha():  # No numbers or special chars
                    score += 2
                
                scored_hashtags.append((hashtag, score))
            
            # Sort by score and return hashtags only
            scored_hashtags.sort(key=lambda x: x[1], reverse=True)
            return [hashtag for hashtag, score in scored_hashtags]
            
        except Exception as e:
            return hashtags
    
    def _generate_platform_hashtags(self, product_data, platform):
        """Generate hashtags specific to a platform"""
        base_hashtags = self.research_hashtags(product_data, platform, 20)
        
        platform_specific = {
            'Instagram': ['insta', 'ig', 'instadaily', 'photooftheday', 'instagood'],
            'TikTok': ['tiktok', 'fyp', 'viral', 'trending', 'challenge'],
            'Twitter': ['twitter', 'tweet', 'breaking', 'news', 'discussion'],
            'LinkedIn': ['linkedin', 'professional', 'business', 'career', 'industry'],
            'Facebook': ['facebook', 'community', 'family', 'friends', 'local']
        }
        
        # Add platform-specific hashtags
        platform_tags = platform_specific.get(platform, [])
        all_hashtags = base_hashtags + platform_tags
        
        # Remove duplicates while preserving order
        seen = set()
        unique_hashtags = []
        for hashtag in all_hashtags:
            if hashtag.lower() not in seen:
                seen.add(hashtag.lower())
                unique_hashtags.append(hashtag)
        
        return unique_hashtags[:25]
    
    def _prepare_product_context(self, product_data):
        """Prepare product context for hashtag generation"""
        context = {
            'name': product_data.get('product_name', 'Product'),
            'category': product_data.get('category', 'General'),
            'features': product_data.get('features', []),
            'price': product_data.get('price', 0),
            'target_audience': 'General'  # Could be enhanced with audience data
        }
        
        return json.dumps(context)
    
    def _fallback_hashtags(self, product_data, count):
        """Generate fallback hashtags when AI is not available"""
        product_name = product_data.get('product_name', 'product')
        category = product_data.get('category', 'general')
        
        # Generate basic hashtags
        base_words = product_name.lower().replace('-', ' ').split()
        category_words = category.lower().split()
        
        fallback_hashtags = []
        
        # Add product-based hashtags
        for word in base_words[:3]:
            if len(word) > 2:
                fallback_hashtags.append(word)
        
        # Add category hashtags
        for word in category_words:
            if len(word) > 2:
                fallback_hashtags.append(word)
        
        # Add generic popular hashtags
        generic_hashtags = [
            'shopping', 'deals', 'sale', 'quality', 'new', 'trending',
            'musthave', 'bestseller', 'popular', 'amazing', 'great',
            'product', 'shop', 'buy', 'online', 'store'
        ]
        
        fallback_hashtags.extend(generic_hashtags)
        
        # Remove duplicates and return requested count
        unique_hashtags = list(dict.fromkeys(fallback_hashtags))
        return unique_hashtags[:count]
