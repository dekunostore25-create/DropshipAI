"""
AI-Powered Product Title Generator
Uses OpenAI GPT-5 for generating SEO-optimized product titles
"""

import os
import json
from openai import OpenAI
import streamlit as st

class TitleGenerator:
    def __init__(self):
        """Initialize OpenAI client for title generation"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            st.error("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
            return
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-5"
    
    def generate_titles(self, product_data, tone="Professional", target_audience="General", count=5):
        """
        Generate multiple product titles using AI
        
        Args:
            product_data (dict): Product information
            tone (str): Content tone (Professional, Casual, Persuasive, etc.)
            target_audience (str): Target audience
            count (int): Number of titles to generate
            
        Returns:
            list: Generated product titles
        """
        if not self.api_key:
            return ["API key not available - cannot generate titles"]
        
        try:
            # Prepare product context
            product_context = self._prepare_product_context(product_data)
            
            # Create prompt for title generation
            prompt = self._create_title_prompt(product_context, tone, target_audience, count)
            
            # Generate titles using OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert e-commerce copywriter specializing in creating compelling, SEO-optimized product titles that drive conversions. Generate titles that are engaging, descriptive, and optimized for search visibility."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=2048
            )
            
            # Parse response
            result = json.loads(response.choices[0].message.content)
            titles = result.get('titles', [])
            
            # Ensure we have the requested number of titles
            if len(titles) < count:
                # Generate additional titles if needed
                additional_titles = self._generate_additional_titles(product_context, tone, count - len(titles))
                titles.extend(additional_titles)
            
            return titles[:count]
            
        except Exception as e:
            st.error(f"Error generating titles: {str(e)}")
            return self._fallback_titles(product_data, count)
    
    def optimize_title_for_platform(self, title, platform="Shopify"):
        """
        Optimize title for specific e-commerce platform
        
        Args:
            title (str): Original title
            platform (str): Platform name (Shopify, Amazon, eBay, etc.)
            
        Returns:
            str: Platform-optimized title
        """
        if not self.api_key:
            return title
        
        try:
            prompt = f"""
            Optimize this product title for {platform}:
            "{title}"
            
            Platform-specific requirements:
            - Shopify: Focus on brand appeal and customer benefits
            - Amazon: Include key search terms and product features
            - eBay: Emphasize value and condition
            
            Return the optimized title as JSON: {{"optimized_title": "..."}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert in platform-specific e-commerce optimization. Create titles that perform well on each platform's search algorithm."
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
            return result.get('optimized_title', title)
            
        except Exception as e:
            st.error(f"Error optimizing title: {str(e)}")
            return title
    
    def analyze_title_effectiveness(self, title, product_data):
        """
        Analyze title effectiveness and provide improvement suggestions
        
        Args:
            title (str): Product title to analyze
            product_data (dict): Product information
            
        Returns:
            dict: Analysis results with scores and suggestions
        """
        if not self.api_key:
            return {"score": 0, "suggestions": ["API key not available"]}
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Analyze this product title for effectiveness:
            Title: "{title}"
            
            Product Context: {product_context}
            
            Provide analysis as JSON with:
            {{
                "overall_score": number (0-100),
                "seo_score": number (0-100),
                "engagement_score": number (0-100),
                "clarity_score": number (0-100),
                "length_optimal": boolean,
                "keywords_present": [list of important keywords found],
                "missing_keywords": [list of important keywords missing],
                "suggestions": [list of improvement suggestions],
                "emotional_triggers": [list of emotional words/phrases found]
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert in e-commerce title optimization and conversion rate optimization. Provide detailed, actionable analysis."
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
            st.error(f"Error analyzing title: {str(e)}")
            return {"score": 0, "suggestions": ["Error in analysis"]}
    
    def generate_variation_titles(self, base_title, variation_type="length"):
        """
        Generate title variations based on different criteria
        
        Args:
            base_title (str): Original title
            variation_type (str): Type of variation (length, tone, keywords)
            
        Returns:
            list: Title variations
        """
        if not self.api_key:
            return [base_title]
        
        try:
            prompt = f"""
            Create 5 variations of this product title:
            Original: "{base_title}"
            
            Variation type: {variation_type}
            - length: Create shorter and longer versions
            - tone: Create formal, casual, and persuasive versions
            - keywords: Focus on different keyword combinations
            - benefit: Emphasize different product benefits
            
            Return as JSON: {{"variations": [list of 5 title variations]}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=1024
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('variations', [base_title])
            
        except Exception as e:
            st.error(f"Error generating variations: {str(e)}")
            return [base_title]
    
    def _prepare_product_context(self, product_data):
        """Prepare product context for AI prompts"""
        context = {
            'name': product_data.get('product_name', 'Product'),
            'price': product_data.get('price', 0),
            'category': product_data.get('category', 'General'),
            'features': product_data.get('features', []),
            'rating': product_data.get('rating', 0),
            'reviews': product_data.get('reviews', 0)
        }
        
        # Add trend information if available
        if 'trend_status' in product_data:
            context['trend_status'] = product_data['trend_status']
        
        return json.dumps(context)
    
    def _create_title_prompt(self, product_context, tone, target_audience, count):
        """Create optimized prompt for title generation"""
        return f"""
        Generate {count} compelling product titles for an e-commerce store.
        
        Product Information: {product_context}
        
        Requirements:
        - Tone: {tone}
        - Target Audience: {target_audience}
        - Length: 60-80 characters (optimal for most platforms)
        - Include key benefits and features
        - Use emotional triggers appropriate for the audience
        - Optimize for search visibility
        - Make titles click-worthy and conversion-focused
        
        Best Practices:
        - Start with the most important keyword
        - Include power words that create urgency or desire
        - Mention key features or benefits
        - Consider seasonal relevance if applicable
        - Avoid excessive capitalization or special characters
        
        Return as JSON format: 
        {{
            "titles": [
                "Title 1",
                "Title 2",
                ...
            ]
        }}
        """
    
    def _generate_additional_titles(self, product_context, tone, count):
        """Generate additional titles if initial generation was insufficient"""
        try:
            prompt = f"""
            Generate {count} more product titles for:
            {product_context}
            
            Tone: {tone}
            Focus on different angles and benefits.
            
            Return as JSON: {{"titles": [...]}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_completion_tokens=1024
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('titles', [])
            
        except Exception as e:
            return []
    
    def _fallback_titles(self, product_data, count):
        """Generate fallback titles when AI is not available"""
        base_name = product_data.get('product_name', 'Premium Product')
        price = product_data.get('price', 0)
        rating = product_data.get('rating', 4.0)
        
        fallback_titles = [
            f"{base_name} - High Quality & Fast Shipping",
            f"Premium {base_name} - Customer Rated {rating}★",
            f"{base_name} - Best Value at ${price:.2f}",
            f"Top Rated {base_name} - Order Today!",
            f"{base_name} - Professional Grade Quality"
        ]
        
        return fallback_titles[:count]
