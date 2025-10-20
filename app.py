import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os

# Import our modules
from research.google_trends import TrendAnalyzer
from research.amazon_scout import AmazonScout
from research.product_analyzer import ProductAnalyzer
from content.title_generator import TitleGenerator
from content.description_ai import DescriptionGenerator
from content.hashtag_researcher import HashtagResearcher
from analytics.profit_calculator import ProfitCalculator
from utils.data_export import DataExporter
from config.settings import AppConfig

# Page config
st.set_page_config(
    page_title="AI Dropshipping Research Agent",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'products' not in st.session_state:
    st.session_state.products = []
if 'research_history' not in st.session_state:
    st.session_state.research_history = []

def main():
    st.title("🚀 AI Dropshipping Research Agent")
    st.markdown("Automate your product research with AI-powered trend analysis and profit optimization")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a section:",
        ["Dashboard", "Trend Analysis", "Product Research", "Content Generation", "Profit Calculator", "Analytics"]
    )
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Trend Analysis":
        show_trend_analysis()
    elif page == "Product Research":
        show_product_research()
    elif page == "Content Generation":
        show_content_generation()
    elif page == "Profit Calculator":
        show_profit_calculator()
    elif page == "Analytics":
        show_analytics()

def show_dashboard():
    st.header("📊 Dashboard Overview")
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Products Analyzed",
            value=len(st.session_state.products),
            delta=f"+{len([p for p in st.session_state.products if p.get('date_added', '') == datetime.now().strftime('%Y-%m-%d')])}"
        )
    
    with col2:
        profitable_products = [p for p in st.session_state.products if p.get('profit_margin', 0) > 0.4]
        st.metric(
            label="Profitable Products",
            value=len(profitable_products),
            delta=f"{(len(profitable_products)/max(len(st.session_state.products), 1))*100:.1f}%"
        )
    
    with col3:
        avg_profit = sum([p.get('profit_margin', 0) for p in st.session_state.products]) / max(len(st.session_state.products), 1)
        st.metric(
            label="Avg Profit Margin",
            value=f"{avg_profit*100:.1f}%",
            delta="Above 40% target" if avg_profit > 0.4 else "Below target"
        )
    
    with col4:
        trending_count = len([p for p in st.session_state.products if p.get('trend_status') == 'rising'])
        st.metric(
            label="Trending Products",
            value=trending_count,
            delta=f"{(trending_count/max(len(st.session_state.products), 1))*100:.1f}%"
        )
    
    # Recent products table
    if st.session_state.products:
        st.subheader("Recent Product Analysis")
        
        # Convert to DataFrame for better display
        df = pd.DataFrame(st.session_state.products)
        
        # Select relevant columns for display
        display_cols = ['product_name', 'price', 'profit_margin', 'trend_status', 'rating']
        if all(col in df.columns for col in display_cols):
            display_df = df[display_cols].head(10)
            display_df['profit_margin'] = display_df['profit_margin'].apply(lambda x: f"{x*100:.1f}%")
            st.dataframe(display_df, use_container_width=True)
        
        # Export functionality
        if st.button("📥 Export All Data"):
            exporter = DataExporter()
            export_data = exporter.export_to_csv(st.session_state.products)
            st.download_button(
                label="Download CSV",
                data=export_data,
                file_name=f"dropshipping_research_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    else:
        st.info("No products analyzed yet. Start by using the Trend Analysis or Product Research sections.")

def show_trend_analysis():
    st.header("📈 Google Trends Analysis")
    
    # Initialize trend analyzer
    trend_analyzer = TrendAnalyzer()
    
    # Input section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        keywords = st.text_input(
            "Enter keywords to analyze (comma-separated):",
            placeholder="e.g., wireless headphones, phone case, fitness tracker"
        )
    
    with col2:
        timeframe = st.selectbox(
            "Timeframe:",
            ["today 1-m", "today 3-m", "today 12-m", "today 5-y"]
        )
    
    if st.button("🔍 Analyze Trends") and keywords:
        with st.spinner("Analyzing trends..."):
            try:
                keyword_list = [k.strip() for k in keywords.split(',')]
                trends_data = trend_analyzer.get_trends_data(keyword_list, timeframe)
                
                if not trends_data.empty:
                    # Display trends chart
                    fig = px.line(
                        trends_data.reset_index(),
                        x='date',
                        y=trends_data.columns,
                        title="Google Trends - Search Interest Over Time",
                        labels={'value': 'Search Interest', 'date': 'Date'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Rising trends analysis
                    rising_trends = trend_analyzer.identify_rising_trends(trends_data)
                    
                    if rising_trends:
                        st.subheader("🚀 Rising Trends Detected")
                        for trend in rising_trends:
                            col1, col2, col3 = st.columns([2, 1, 1])
                            with col1:
                                st.write(f"**{trend['keyword']}**")
                            with col2:
                                st.metric("Growth", f"+{trend['growth']:.1f}%")
                            with col3:
                                st.metric("Current Interest", f"{trend['current_value']}")
                    
                    # Regional analysis
                    st.subheader("🌍 Regional Interest")
                    for keyword in keyword_list[:3]:  # Limit to 3 keywords for performance
                        regional_data = trend_analyzer.get_regional_data(keyword)
                        if not regional_data.empty:
                            fig = px.bar(
                                regional_data.head(10),
                                x='value',
                                y='region',
                                orientation='h',
                                title=f"Top Regions for '{keyword}'",
                                labels={'value': 'Interest Level', 'region': 'Region'}
                            )
                            st.plotly_chart(fig, use_container_width=True)
                
                else:
                    st.error("No trend data available for the specified keywords.")
                    
            except Exception as e:
                st.error(f"Error analyzing trends: {str(e)}")

def show_product_research():
    st.header("🔍 Product Research Engine")
    
    # Research filters
    st.subheader("Research Filters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        price_range = st.slider(
            "Price Range ($)",
            min_value=1,
            max_value=100,
            value=(8, 25),
            step=1
        )
        
        min_reviews = st.number_input(
            "Minimum Reviews",
            min_value=0,
            value=50,
            step=10
        )
    
    with col2:
        rating_threshold = st.slider(
            "Minimum Rating",
            min_value=1.0,
            max_value=5.0,
            value=4.3,
            step=0.1
        )
        
        profit_margin_target = st.slider(
            "Target Profit Margin",
            min_value=0.1,
            max_value=1.0,
            value=0.4,
            step=0.05,
            format="%.0f%%"
        )
    
    with col3:
        shipping_days = st.number_input(
            "Max Shipping Days",
            min_value=1,
            max_value=30,
            value=15
        )
        
        category = st.selectbox(
            "Category",
            ["Electronics", "Fashion", "Home & Garden", "Sports", "Beauty", "Automotive"]
        )
    
    # Search functionality
    search_term = st.text_input(
        "Product Search Term:",
        placeholder="e.g., bluetooth headphones, phone accessories"
    )
    
    if st.button("🔍 Search Products") and search_term:
        with st.spinner("Searching for products..."):
            try:
                # Initialize analyzers
                amazon_scout = AmazonScout()
                product_analyzer = ProductAnalyzer()
                profit_calc = ProfitCalculator()
                
                # Search products (simulated for demo - in real implementation would call APIs)
                filters = {
                    'price_range': price_range,
                    'min_reviews': min_reviews,
                    'rating_threshold': rating_threshold,
                    'shipping_max_days': shipping_days,
                    'profit_margin_target': profit_margin_target,
                    'category': category
                }
                
                products = product_analyzer.search_products(search_term, filters)
                
                if products:
                    st.subheader(f"Found {len(products)} Products")
                    
                    # Display products in a table
                    df = pd.DataFrame(products)
                    
                    # Add profit calculations
                    for i, product in enumerate(products):
                        total_cost = profit_calc.calculate_costs(product['price'])
                        optimal_price = profit_calc.optimal_pricing(total_cost)
                        profit_margin = (optimal_price - total_cost) / optimal_price
                        
                        df.loc[i, 'total_cost'] = total_cost
                        df.loc[i, 'suggested_price'] = optimal_price
                        df.loc[i, 'profit_margin'] = profit_margin
                    
                    # Format display
                    display_df = df.copy()
                    display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
                    display_df['total_cost'] = display_df['total_cost'].apply(lambda x: f"${x:.2f}")
                    display_df['suggested_price'] = display_df['suggested_price'].apply(lambda x: f"${x:.2f}")
                    display_df['profit_margin'] = display_df['profit_margin'].apply(lambda x: f"{x*100:.1f}%")
                    
                    st.dataframe(display_df, use_container_width=True)
                    
                    # Save to session state
                    for product in products:
                        product['date_added'] = datetime.now().strftime('%Y-%m-%d')
                        st.session_state.products.append(product)
                    
                    st.success(f"Added {len(products)} products to your research database!")
                
                else:
                    st.warning("No products found matching your criteria. Try adjusting the filters.")
                    
            except Exception as e:
                st.error(f"Error searching products: {str(e)}")

def show_content_generation():
    st.header("✍️ AI Content Generation")
    
    # Check for OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        st.error("OpenAI API key not found. Please set the OPENAI_API_KEY environment variable.")
        return
    
    # Product selection
    if not st.session_state.products:
        st.warning("No products available. Please add products through the Product Research section first.")
        return
    
    # Select product for content generation
    product_names = [p.get('product_name', 'Unknown') for p in st.session_state.products]
    selected_product_name = st.selectbox("Select product for content generation:", product_names)
    
    if selected_product_name:
        # Find the selected product
        selected_product = next(
            (p for p in st.session_state.products if p.get('product_name') == selected_product_name),
            None
        )
        
        if selected_product:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Product Details")
                st.write(f"**Name:** {selected_product.get('product_name', 'N/A')}")
                st.write(f"**Price:** ${selected_product.get('price', 0):.2f}")
                st.write(f"**Rating:** {selected_product.get('rating', 'N/A')}")
                st.write(f"**Reviews:** {selected_product.get('reviews', 'N/A')}")
            
            with col2:
                st.subheader("Content Generation Options")
                
                content_types = st.multiselect(
                    "Select content to generate:",
                    ["Product Titles", "Descriptions", "Hashtags", "All"]
                )
                
                tone = st.selectbox(
                    "Content Tone:",
                    ["Professional", "Casual", "Persuasive", "Luxury", "Budget-friendly"]
                )
                
                target_audience = st.selectbox(
                    "Target Audience:",
                    ["General", "Young Adults", "Professionals", "Parents", "Tech Enthusiasts"]
                )
            
            if st.button("🎨 Generate Content") and content_types:
                with st.spinner("Generating AI content..."):
                    try:
                        # Initialize generators
                        title_gen = TitleGenerator()
                        desc_gen = DescriptionGenerator()
                        hashtag_gen = HashtagResearcher()
                        
                        results = {}
                        
                        if "Product Titles" in content_types or "All" in content_types:
                            titles = title_gen.generate_titles(selected_product, tone, target_audience)
                            results['titles'] = titles
                        
                        if "Descriptions" in content_types or "All" in content_types:
                            descriptions = desc_gen.create_descriptions(selected_product, tone, target_audience)
                            results['descriptions'] = descriptions
                        
                        if "Hashtags" in content_types or "All" in content_types:
                            hashtags = hashtag_gen.research_hashtags(selected_product)
                            results['hashtags'] = hashtags
                        
                        # Display results
                        st.subheader("Generated Content")
                        
                        if 'titles' in results:
                            st.write("**Product Titles:**")
                            for i, title in enumerate(results['titles'], 1):
                                st.write(f"{i}. {title}")
                        
                        if 'descriptions' in results:
                            st.write("**Product Descriptions:**")
                            for i, desc in enumerate(results['descriptions'], 1):
                                st.write(f"**Option {i}:**")
                                st.write(desc)
                                st.write("---")
                        
                        if 'hashtags' in results:
                            st.write("**Hashtags:**")
                            hashtag_text = " ".join([f"#{tag}" for tag in results['hashtags']])
                            st.write(hashtag_text)
                        
                        # Copy to clipboard functionality
                        all_content = ""
                        if 'titles' in results:
                            all_content += "TITLES:\n" + "\n".join(results['titles']) + "\n\n"
                        if 'descriptions' in results:
                            all_content += "DESCRIPTIONS:\n" + "\n".join(results['descriptions']) + "\n\n"
                        if 'hashtags' in results:
                            all_content += "HASHTAGS:\n" + " ".join([f"#{tag}" for tag in results['hashtags']])
                        
                        st.text_area("All Generated Content:", all_content, height=200)
                        
                    except Exception as e:
                        st.error(f"Error generating content: {str(e)}")

def show_profit_calculator():
    st.header("💰 Profit Calculator")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Cost Breakdown")
        
        product_price = st.number_input("Product Cost ($)", min_value=0.01, value=10.00, step=0.01)
        shipping_cost = st.number_input("Shipping Cost ($)", min_value=0.00, value=3.50, step=0.01)
        processing_fee = st.number_input("Processing Fee ($)", min_value=0.00, value=2.00, step=0.01)
        marketing_cost = st.number_input("Marketing Cost ($)", min_value=0.00, value=5.00, step=0.01)
        
        # Additional costs
        payment_processing = st.number_input("Payment Processing (%, e.g., 2.9)", min_value=0.0, value=2.9, step=0.1) / 100
        
    with col2:
        st.subheader("Pricing Strategy")
        
        target_margin = st.slider("Target Profit Margin (%)", min_value=10, max_value=80, value=50, step=5) / 100
        selling_price = st.number_input("Selling Price ($)", min_value=0.01, value=25.00, step=0.01)
        
        # Calculate automatically
        profit_calc = ProfitCalculator()
        
        total_cost = product_price + shipping_cost + processing_fee + marketing_cost
        payment_fee = selling_price * payment_processing
        total_cost_with_fees = total_cost + payment_fee
        
        profit = selling_price - total_cost_with_fees
        actual_margin = profit / selling_price if selling_price > 0 else 0
        
        # Optimal pricing suggestion
        optimal_price = profit_calc.optimal_pricing(total_cost, target_margin)
        
    # Results display
    st.subheader("📊 Profit Analysis")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Costs",
            f"${total_cost_with_fees:.2f}",
            delta=f"${payment_fee:.2f} (fees)"
        )
    
    with col2:
        st.metric(
            "Profit",
            f"${profit:.2f}",
            delta=f"{actual_margin*100:.1f}%"
        )
    
    with col3:
        color = "normal" if actual_margin >= target_margin else "inverse"
        st.metric(
            "Actual Margin",
            f"{actual_margin*100:.1f}%",
            delta=f"Target: {target_margin*100:.1f}%"
        )
    
    with col4:
        st.metric(
            "Suggested Price",
            f"${optimal_price:.2f}",
            delta=f"${optimal_price - selling_price:.2f}"
        )
    
    # Profit visualization
    fig = go.Figure(data=[
        go.Bar(name='Product Cost', x=['Breakdown'], y=[product_price], marker_color='red'),
        go.Bar(name='Shipping', x=['Breakdown'], y=[shipping_cost], marker_color='orange'),
        go.Bar(name='Processing', x=['Breakdown'], y=[processing_fee], marker_color='yellow'),
        go.Bar(name='Marketing', x=['Breakdown'], y=[marketing_cost], marker_color='blue'),
        go.Bar(name='Payment Fees', x=['Breakdown'], y=[payment_fee], marker_color='purple'),
        go.Bar(name='Profit', x=['Breakdown'], y=[profit], marker_color='green')
    ])
    
    fig.update_layout(
        barmode='stack',
        title='Cost and Profit Breakdown',
        xaxis_title='',
        yaxis_title='Amount ($)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ROI projections
    st.subheader("📈 ROI Projections")
    
    col1, col2 = st.columns(2)
    
    with col1:
        daily_sales = st.number_input("Expected Daily Sales", min_value=1, value=5, step=1)
        conversion_rate = st.slider("Conversion Rate (%)", min_value=0.1, max_value=10.0, value=2.0, step=0.1) / 100
    
    with col2:
        # Calculate projections
        daily_profit = daily_sales * profit
        monthly_profit = daily_profit * 30
        
        st.metric("Daily Profit", f"${daily_profit:.2f}")
        st.metric("Monthly Profit", f"${monthly_profit:.2f}")
        st.metric("Break-even Sales", f"{max(1, int(total_cost_with_fees / profit)) if profit > 0 else 'N/A'}")

def show_analytics():
    st.header("📈 Performance Analytics")
    
    if not st.session_state.products:
        st.info("No data available yet. Start by analyzing products in the Product Research section.")
        return
    
    df = pd.DataFrame(st.session_state.products)
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_price = df['price'].mean() if 'price' in df.columns else 0
        st.metric("Average Product Price", f"${avg_price:.2f}")
    
    with col2:
        avg_rating = df['rating'].mean() if 'rating' in df.columns else 0
        st.metric("Average Rating", f"{avg_rating:.2f}")
    
    with col3:
        high_margin_count = len([p for p in st.session_state.products if p.get('profit_margin', 0) > 0.4])
        st.metric("High Margin Products", high_margin_count)
    
    with col4:
        trending_count = len([p for p in st.session_state.products if p.get('trend_status') == 'rising'])
        st.metric("Trending Products", trending_count)
    
    # Charts
    if 'price' in df.columns and 'profit_margin' in df.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            # Price distribution
            fig = px.histogram(df, x='price', title='Price Distribution', nbins=20)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Profit margin vs price scatter
            fig = px.scatter(
                df, 
                x='price', 
                y='profit_margin', 
                title='Profit Margin vs Price',
                labels={'profit_margin': 'Profit Margin', 'price': 'Price ($)'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Top performers table
    if len(st.session_state.products) > 0:
        st.subheader("🏆 Top Performing Products")
        
        # Sort by profit margin
        sorted_products = sorted(
            st.session_state.products, 
            key=lambda x: x.get('profit_margin', 0), 
            reverse=True
        )[:10]
        
        top_df = pd.DataFrame(sorted_products)
        if not top_df.empty:
            display_cols = ['product_name', 'price', 'profit_margin', 'rating', 'reviews']
            available_cols = [col for col in display_cols if col in top_df.columns]
            
            if available_cols:
                display_df = top_df[available_cols].copy()
                if 'profit_margin' in display_df.columns:
                    display_df['profit_margin'] = display_df['profit_margin'].apply(lambda x: f"{x*100:.1f}%")
                if 'price' in display_df.columns:
                    display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
                
                st.dataframe(display_df, use_container_width=True)
    
    # Export all analytics
    if st.button("📊 Export Analytics Report"):
        exporter = DataExporter()
        report_data = exporter.generate_analytics_report(st.session_state.products)
        
        st.download_button(
            label="Download Analytics Report",
            data=report_data,
            file_name=f"analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

if __name__ == "__main__":
    main()
