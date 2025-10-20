"""
AI-Powered Product Description Generator
Uses OpenAI GPT-5 for creating compelling product descriptions
"""

import os
import json
from openai import OpenAI
import streamlit as st

class DescriptionGenerator:
    def __init__(self):
        """Initialize OpenAI client for description generation"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            st.error("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
            return
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-5"
    
    def create_descriptions(self, product_data, tone="Professional", target_audience="General", count=3):
        """
        Generate compelling product descriptions using AI
        
        Args:
            product_data (dict): Product information
            tone (str): Content tone
            target_audience (str): Target audience
            count (int): Number of descriptions to generate
            
        Returns:
            list: Generated product descriptions
        """
        if not self.api_key:
            return ["API key not available - cannot generate descriptions"]
        
        try:
            # Prepare product context
            product_context = self._prepare_product_context(product_data)
            
            # Create prompt for description generation
            prompt = self._create_description_prompt(product_context, tone, target_audience, count)
            
            # Generate descriptions using OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert e-commerce copywriter specializing in creating persuasive product descriptions that convert browsers into buyers. Focus on benefits over features, create emotional connections, and include strong calls to action."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=4096
            )
            
            # Parse response
            result = json.loads(response.choices[0].message.content)
            descriptions = result.get('descriptions', [])
            
            return descriptions[:count]
            
        except Exception as e:
            st.error(f"Error generating descriptions: {str(e)}")
            return self._fallback_descriptions(product_data, count)
    
    def create_bullet_points(self, product_data, focus="benefits"):
        """
        Generate bullet points highlighting key product aspects
        
        Args:
            product_data (dict): Product information
            focus (str): Focus area (benefits, features, specifications)
            
        Returns:
            list: Generated bullet points
        """
        if not self.api_key:
            return ["API key not available"]
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Create compelling bullet points for this product:
            {product_context}
            
            Focus: {focus}
            - benefits: Highlight customer benefits and outcomes
            - features: List key product features
            - specifications: Technical details and specs
            
            Generate 5-7 bullet points that are:
            - Clear and concise
            - Customer-focused
            - Scannable and easy to read
            - Action-oriented when possible
            
            Return as JSON: {{"bullet_points": [list of bullet points]}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at creating scannable, benefit-focused bullet points that help customers make quick purchasing decisions."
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
            return result.get('bullet_points', [])
            
        except Exception as e:
            st.error(f"Error generating bullet points: {str(e)}")
            return ["High-quality product", "Fast shipping", "Great customer reviews"]
    
    def generate_seo_description(self, product_data, max_length=160):
        """
        Generate SEO-optimized meta description
        
        Args:
            product_data (dict): Product information
            max_length (int): Maximum character length
            
        Returns:
            str: SEO-optimized description
        """
        if not self.api_key:
            return "High-quality product with fast shipping and great reviews."
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Create an SEO-optimized meta description for this product:
            {product_context}
            
            Requirements:
            - Maximum {max_length} characters
            - Include primary keywords naturally
            - Create urgency or desire
            - Include a call to action
            - Be compelling for search results
            
            Return as JSON: {{"seo_description": "..."}}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an SEO expert specializing in e-commerce meta descriptions that improve click-through rates from search results."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=512
            )
            
            result = json.loads(response.choices[0].message.content)
            return result.get('seo_description', '')
            
        except Exception as e:
            st.error(f"Error generating SEO description: {str(e)}")
            return "High-quality product with excellent reviews and fast shipping."
    
    def create_social_media_posts(self, product_data, platforms=["Instagram", "Facebook", "Twitter"]):
        """
        Generate social media posts for product promotion
        
        Args:
            product_data (dict): Product information
            platforms (list): Social media platforms
            
        Returns:
            dict: Platform-specific social media posts
        """
        if not self.api_key:
            return {platform: "Check out this amazing product!" for platform in platforms}
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Create engaging social media posts for this product:
            {product_context}
            
            Platforms: {', '.join(platforms)}
            
            Platform-specific requirements:
            - Instagram: Visual-focused, emoji-rich, hashtag-friendly
            - Facebook: Community-focused, story-telling approach
            - Twitter: Concise, trending, shareable
            - TikTok: Fun, trendy, engaging for young audience
            - LinkedIn: Professional, value-focused
            
            For each platform, create a post that:
            - Matches the platform's tone and style
            - Includes relevant hashtags
            - Has a clear call to action
            - Is optimized for engagement
            
            Return as JSON: {{
                "Instagram": "post content with hashtags",
                "Facebook": "post content",
                "Twitter": "post content with hashtags",
                ...
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a social media marketing expert who creates viral, engaging content optimized for each platform's unique audience and algorithm."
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
            return result
            
        except Exception as e:
            st.error(f"Error generating social media posts: {str(e)}")
            return {platform: f"Check out this amazing {product_data.get('product_name', 'product')}!" for platform in platforms}
    
    def generate_email_marketing_content(self, product_data, email_type="promotional"):
        """
        Generate email marketing content for the product
        
        Args:
            product_data (dict): Product information
            email_type (str): Type of email (promotional, welcome, abandoned_cart)
            
        Returns:
            dict: Email content with subject and body
        """
        if not self.api_key:
            return {"subject": "Great Product Available", "body": "Check out this amazing product!"}
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Create email marketing content for this product:
            {product_context}
            
            Email Type: {email_type}
            
            Email types:
            - promotional: Introducing new product or sale
            - welcome: Welcome new subscribers with product highlight
            - abandoned_cart: Remind about product in cart
            - cross_sell: Suggest related products
            - review_request: Request product review after purchase
            
            Create compelling email content with:
            - Attention-grabbing subject line
            - Engaging email body
            - Clear value proposition
            - Strong call to action
            - Personal and conversational tone
            
            Return as JSON: {{
                "subject_line": "compelling subject",
                "preview_text": "preview text for email",
                "email_body": "full email content with formatting suggestions",
                "call_to_action": "primary CTA text"
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an email marketing specialist who creates high-converting email campaigns with compelling subject lines and engaging content."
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
            st.error(f"Error generating email content: {str(e)}")
            return {
                "subject_line": f"Don't Miss Out on {product_data.get('product_name', 'This Product')}",
                "email_body": "Check out this amazing product with great reviews and fast shipping!"
            }
    
    def optimize_for_conversions(self, description, product_data):
        """
        Optimize existing description for better conversions
        
        Args:
            description (str): Existing product description
            product_data (dict): Product information
            
        Returns:
            dict: Optimized description with improvement suggestions
        """
        if not self.api_key:
            return {"optimized_description": description, "suggestions": []}
        
        try:
            product_context = self._prepare_product_context(product_data)
            
            prompt = f"""
            Optimize this product description for better conversions:
            
            Original Description: "{description}"
            Product Context: {product_context}
            
            Analyze and improve by:
            - Strengthening emotional appeal
            - Adding social proof elements
            - Improving readability and flow
            - Adding urgency or scarcity
            - Enhancing call to action
            - Including more benefits vs features
            
            Return as JSON: {{
                "optimized_description": "improved description",
                "improvements_made": [list of improvements],
                "conversion_score_before": number (1-10),
                "conversion_score_after": number (1-10),
                "key_changes": [list of key changes made]
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a conversion rate optimization expert specializing in e-commerce product descriptions that maximize sales."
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
            st.error(f"Error optimizing description: {str(e)}")
            return {"optimized_description": description, "suggestions": ["Error in optimization"]}
    
    def _prepare_product_context(self, product_data):
        """Prepare comprehensive product context for AI prompts"""
        context = {
            'name': product_data.get('product_name', 'Product'),
            'price': product_data.get('price', 0),
            'category': product_data.get('category', 'General'),
            'features': product_data.get('features', []),
            'rating': product_data.get('rating', 0),
            'reviews': product_data.get('reviews', 0),
            'brand': product_data.get('brand', 'Brand'),
            'dimensions': product_data.get('dimensions', ''),
            'weight': product_data.get('weight', ''),
            'availability': product_data.get('availability', 'In Stock'),
            'shipping_time': product_data.get('shipping_time', 0)
        }
        
        # Add analysis data if available
        if 'trend_status' in product_data:
            context['trend_status'] = product_data['trend_status']
        if 'competition_level' in product_data:
            context['competition_level'] = product_data['competition_level']
        if 'profit_margin' in product_data:
            context['profit_margin'] = product_data['profit_margin']
        
        return json.dumps(context, indent=2)
    
    def _create_description_prompt(self, product_context, tone, target_audience, count):
        """Create comprehensive prompt for description generation"""
        return f"""
        Create {count} compelling product descriptions for an e-commerce store.
        
        Product Information: {product_context}
        
        Requirements:
        - Tone: {tone}
        - Target Audience: {target_audience}
        - Length: 150-300 words each
        - Focus on benefits over features
        - Include emotional triggers and social proof
        - Add urgency or scarcity elements
        - End with strong call to action
        
        Description Structure:
        1. Hook: Attention-grabbing opening
        2. Problem: Address customer pain point
        3. Solution: How product solves the problem
        4. Benefits: Key customer benefits
        5. Social Proof: Reviews, ratings, popularity
        6. Call to Action: Clear next step
        
        Tone Guidelines:
        - Professional: Authoritative, trustworthy, detailed
        - Casual: Friendly, conversational, relatable
        - Persuasive: Urgent, benefit-focused, action-oriented
        - Luxury: Premium, exclusive, sophisticated
        - Budget-friendly: Value-focused, practical, smart choice
        
        Target Audience Considerations:
        - General: Broad appeal, clear benefits
        - Young Adults: Trendy, social, lifestyle-focused
        - Professionals: Efficiency, quality, time-saving
        - Parents: Safety, durability, family benefits
        - Tech Enthusiasts: Features, specifications, innovation
        
        Return as JSON format: 
        {{
            "descriptions": [
                "Description 1 with full formatting...",
                "Description 2 with full formatting...",
                ...
            ]
        }}
        """
    
    def _fallback_descriptions(self, product_data, count):
        """Generate fallback descriptions when AI is not available"""
        name = product_data.get('product_name', 'Premium Product')
        price = product_data.get('price', 0)
        rating = product_data.get('rating', 4.0)
        features = product_data.get('features', ['High Quality', 'Fast Shipping'])
        
        fallback_descriptions = [
            f"Discover the amazing {name} that customers love! With a {rating}-star rating and thousands of positive reviews, this product delivers exceptional quality and value. Key features include {', '.join(features[:3])}. Perfect for anyone looking for reliable performance and great value. Order now and experience the difference!",
            
            f"Transform your experience with the {name}! This premium product offers outstanding performance and durability at just ${price:.2f}. Customers consistently rate it {rating} stars for its quality and reliability. Don't miss out on this popular item - order today for fast, secure shipping!",
            
            f"Why choose the {name}? Because quality matters! This top-rated product combines {', '.join(features[:2]).lower()} with unbeatable value. Join thousands of satisfied customers who have made this their go-to choice. Limited stock available - secure yours now!"
        ]
        
        return fallback_descriptions[:count]
