"""
Chart components for Streamlit dashboard
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, List, Optional

def render_kpi_metrics(metrics: Dict):
    """
    Render KPI metric cards

    Args:
        metrics: Dictionary containing KPI values
    """
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Leads",
            value=metrics.get('total_leads', 0),
            delta=f"+{metrics.get('new_leads_this_month', 0)} this month"
        )

    with col2:
        st.metric(
            label="Qualified Leads",
            value=metrics.get('qualified_leads', 0),
            delta=f"{metrics.get('qualification_rate', 0):.1f}% rate"
        )

    with col3:
        st.metric(
            label="Total Revenue",
            value=f"${metrics.get('total_revenue', 0):,.0f}",
            delta=f"+{metrics.get('revenue_growth', 0):.1f}%"
        )

    with col4:
        st.metric(
            label="Conversion Rate",
            value=f"{metrics.get('conversion_rate', 0):.1f}%",
            delta=f"±{metrics.get('conversion_change', 0):.1f}%"
        )

def render_conversion_funnel(data: Dict):
    """
    Render conversion funnel chart

    Args:
        data: Conversion data at each stage
    """
    stages = ['Total Leads', 'Qualified', 'Quotes', 'Orders', 'Revenue']
    values = [
        data.get('total_leads', 0),
        data.get('qualified_leads', 0),
        data.get('total_quotes', 0),
        data.get('total_orders', 0),
        data.get('total_revenue', 0) / 1000  # Scale revenue for visualization
    ]

    # Create funnel chart
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        textinfo="value+percent initial",
        textfont=dict(size=12),
        marker=dict(
            color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        )
    ))

    fig.update_layout(
        title="Lead-to-Cash Conversion Funnel",
        font_size=12,
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

def render_revenue_timeline(orders_data: List[Dict]):
    """
    Render revenue timeline chart

    Args:
        orders_data: List of order records
    """
    if not orders_data:
        st.info("No order data available for timeline.")
        return

    df = pd.DataFrame(orders_data)

    if 'order_date' not in df.columns or df.empty:
        st.info("No valid order data for timeline.")
        return

    # Convert date column
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['month'] = df['order_date'].dt.to_period('M')

    # Group by month and sum revenue
    monthly_revenue = df.groupby('month')['total_amount'].sum().reset_index()
    monthly_revenue['month_str'] = monthly_revenue['month'].astype(str)

    # Create line chart
    fig = px.line(
        monthly_revenue,
        x='month_str',
        y='total_amount',
        title='Revenue Timeline',
        labels={'total_amount': 'Revenue ($)', 'month_str': 'Month'}
    )

    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

def render_lead_distribution(leads_data: List[Dict]):
    """
    Render lead distribution charts

    Args:
        leads_data: List of lead records
    """
    if not leads_data:
        st.info("No lead data available.")
        return

    df = pd.DataFrame(leads_data)

    col1, col2 = st.columns(2)

    with col1:
        # Lead status distribution
        if 'qualification_status' in df.columns:
            status_counts = df['qualification_status'].value_counts()

            fig = px.pie(
                values=status_counts.values,
                names=status_counts.index,
                title='Lead Status Distribution'
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Industry distribution
        if 'interest_category' in df.columns:
            industry_counts = df['interest_category'].value_counts().head(5)

            fig = px.bar(
                x=industry_counts.index,
                y=industry_counts.values,
                title='Top 5 Industries',
                labels={'x': 'Industry', 'y': 'Number of Leads'}
            )

            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

def render_product_performance(products_data: List[Dict], orders_data: List[Dict]):
    """
    Render product performance chart

    Args:
        products_data: List of product records
        orders_data: List of order records
    """
    if not orders_data:
        st.info("No order data available for product performance.")
        return

    # Create product performance data
    performance_data = []

    for order in orders_data:
        # In real implementation, would parse order items
        performance_data.append({
            'product_category': 'Electronics',  # Placeholder
            'revenue': order.get('total_amount', 0),
            'quantity': 1  # Placeholder
        })

    if performance_data:
        df = pd.DataFrame(performance_data)

        # Group by category
        category_performance = df.groupby('product_category').agg({
            'revenue': 'sum',
            'quantity': 'sum'
        }).reset_index()

        fig = px.bar(
            category_performance,
            x='product_category',
            y='revenue',
            title='Revenue by Product Category',
            labels={'revenue': 'Revenue ($)', 'product_category': 'Category'}
        )

        st.plotly_chart(fig, use_container_width=True)

def render_qualification_score_distribution(leads_data: List[Dict]):
    """
    Render qualification score distribution

    Args:
        leads_data: List of lead records
    """
    if not leads_data:
        st.info("No lead data available.")
        return

    df = pd.DataFrame(leads_data)

    if 'qualification_score' not in df.columns:
        st.info("No qualification scores available.")
        return

    # Filter valid scores
    df = df[df['qualification_score'] > 0]

    if df.empty:
        st.info("No scored leads available.")
        return

    fig = px.histogram(
        df,
        x='qualification_score',
        nbins=20,
        title='Lead Qualification Score Distribution',
        labels={'qualification_score': 'Score', 'count': 'Number of Leads'}
    )

    # Add vertical lines for qualification thresholds
    fig.add_vline(x=50, line_dash="dash", line_color="orange", annotation_text="Nurture Threshold")
    fig.add_vline(x=70, line_dash="dash", line_color="green", annotation_text="Qualified Threshold")

    st.plotly_chart(fig, use_container_width=True)

def render_budget_analysis(leads_data: List[Dict]):
    """
    Render budget analysis chart

    Args:
        leads_data: List of lead records
    """
    if not leads_data:
        st.info("No lead data available.")
        return

    df = pd.DataFrame(leads_data)

    if 'estimated_budget' not in df.columns:
        st.info("No budget data available.")
        return

    # Create budget ranges
    df['budget_range'] = pd.cut(
        df['estimated_budget'],
        bins=[0, 10000, 50000, 100000, 500000, float('inf')],
        labels=['<$10K', '$10K-$50K', '$50K-$100K', '$100K-$500K', '>$500K']
    )

    budget_counts = df['budget_range'].value_counts()

    fig = px.pie(
        values=budget_counts.values,
        names=budget_counts.index,
        title='Lead Budget Distribution'
    )

    st.plotly_chart(fig, use_container_width=True)

def render_timeline_analysis(leads_data: List[Dict]):
    """
    Render purchase timeline analysis

    Args:
        leads_data: List of lead records
    """
    if not leads_data:
        st.info("No lead data available.")
        return

    df = pd.DataFrame(leads_data)

    if 'purchase_timeline' not in df.columns:
        st.info("No timeline data available.")
        return

    timeline_counts = df['purchase_timeline'].value_counts()

    fig = px.bar(
        x=timeline_counts.index,
        y=timeline_counts.values,
        title='Purchase Timeline Distribution',
        labels={'x': 'Timeline', 'y': 'Number of Leads'}
    )

    st.plotly_chart(fig, use_container_width=True)
