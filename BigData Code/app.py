import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import os

# Set Streamlit Page Config
st.set_page_config(
    page_title="SafeDine - Big Data Hygiene Dashboard",
    page_icon="🍽️",
    layout="wide"
)

# Custom Title Block
st.title("🍽️ SafeDine: Big Data Food Hygiene Analytics")
st.markdown("Real-time NLP hygiene risk evaluation framework built on Apache Spark & Yelp Dataset.")
st.markdown("---")

# Load Processed Data Function
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    possible_paths = [
        os.path.join(base_dir, "safedine_output.csv"),
        os.path.join(base_dir, "data", "safedine_output_csv", "safedine_output.csv"),
        r"F:\BigData Code\safedine_output.csv"
    ]
    for path in possible_paths:
        if os.path.exists(path):
            df = pd.read_csv(path)
            df['stars'] = pd.to_numeric(df['stars'], errors='coerce')
            df['total_analyzed_reviews'] = pd.to_numeric(df['total_analyzed_reviews'], errors='coerce')
            df['negative_hygiene_count'] = pd.to_numeric(df['negative_hygiene_count'], errors='coerce')
            df['hygiene_risk_score'] = pd.to_numeric(df['hygiene_risk_score'], errors='coerce')
            return df
    st.error("No CSV output found! Please run the PySpark pipeline first.")
    return pd.DataFrame()

df = load_data()

if not df.empty:
    # -------------------------------------------------------------
    # KPI Metrics Section
    # -------------------------------------------------------------
    col1, col2, col3, col4 = st.columns(4)
    
    total_outlets = len(df)
    high_risk_count = len(df[(df['hygiene_risk_score'] >= 50) & (df['total_analyzed_reviews'] >= 10)])
    avg_score = df['hygiene_risk_score'].mean()
    total_reviews = df['total_analyzed_reviews'].sum()
    
    col1.metric("Total Food Outlets", f"{total_outlets:,}")
    col2.metric("High Risk Outlets (≥50%)", f"{high_risk_count:,}")
    col3.metric("Avg Hygiene Risk Score", f"{avg_score:.2f}%")
    col4.metric("Total Reviews Analyzed", f"{total_reviews:,}")
    
    st.markdown("---")

    # -------------------------------------------------------------
    # Interactive Search & Filters (Sidebar)
    # -------------------------------------------------------------
    st.sidebar.header("🔍 Filter Options")
    
    min_reviews = st.sidebar.slider("Minimum Review Count", min_value=1, max_value=100, value=10)
    city_list = ["All"] + sorted(df['city'].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("Select City", city_list)
    
    search_query = st.sidebar.text_input("Search Restaurant Name", "")

    # Apply Filters
    filtered_df = df[df['total_analyzed_reviews'] >= min_reviews]
    if selected_city != "All":
        filtered_df = filtered_df[filtered_df['city'] == selected_city]
    if search_query:
        filtered_df = filtered_df[filtered_df['name'].str.contains(search_query, case=False, na=False)]

    # -------------------------------------------------------------
    # Visual Charts
    # -------------------------------------------------------------
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("🚩 Top 10 High Hygiene Risk Outlets")
        top_risk = filtered_df.sort_values(by="hygiene_risk_score", ascending=False).head(10)
        fig_bar = px.bar(
            top_risk, 
            x="hygiene_risk_score", 
            y="name", 
            orientation="h",
            color="hygiene_risk_score",
            color_continuous_scale="Reds",
            labels={"hygiene_risk_score": "Risk Score (%)", "name": "Restaurant"},
            hover_data=["city", "stars", "total_analyzed_reviews"]
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        st.subheader("⭐ Star Rating vs Hygiene Risk Score")
        fig_scatter = px.scatter(
            filtered_df.head(500), # Plot top 500 for performance
            x="stars", 
            y="hygiene_risk_score",
            size="total_analyzed_reviews",
            color="hygiene_risk_score",
            hover_name="name",
            color_continuous_scale="Viridis",
            labels={"stars": "Yelp Star Rating", "hygiene_risk_score": "Risk Score (%)"}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # -------------------------------------------------------------
    # Data Table Section
    # -------------------------------------------------------------
    st.subheader("📋 Processed Hygiene Risk Analytics Table")
    
    # Display Format
    display_cols = ["name", "city", "stars", "total_analyzed_reviews", "negative_hygiene_count", "hygiene_risk_score"]
    st.dataframe(
        filtered_df[display_cols].sort_values(by="hygiene_risk_score", ascending=False),
        use_container_width=True
    )