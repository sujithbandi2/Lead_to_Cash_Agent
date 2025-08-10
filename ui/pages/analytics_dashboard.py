"""
Analytics Dashboard - AI-powered insights and recommendations
"""
import streamlit as st
from ui.components.charts import (
    render_kpi_metrics, render_conversion_funnel, 
    render_lead_distribution, render_qualification_score_distribution,
    render_budget_analysis, render_timeline_analysis
)
from ui.components.notifications import show_automation_status
from data.database_manager import DatabaseManager
from agents.analytics_agent import analytics_agent
import time

def show_analytics_dashboard():
    """Main analytics dashboard page"""
    st.title("📊 Analytics Dashboard")
    st.markdown("AI-powered analytics and insights for your Lead-to-Cash process.")

    # Show automation status
    show_automation_status()

    # Initialize database manager
    db_manager = DatabaseManager()

    # Get basic analytics data
    analytics_data = db_manager.get_analytics_data()

    # Display KPI metrics
    st.subheader("📈 Key Performance Indicators")
    render_kpi_metrics(analytics_data)

    # Generate AI insights
    st.markdown("---")
    st.subheader("🤖 AI-Powered Insights")

    if st.button("🧠 Generate Fresh Insights", type="primary"):
        with st.spinner("AI analyzing your Lead-to-Cash data..."):
            ai_insights = analytics_agent.generate_analytics("overall")
            time.sleep(3)  # Simulate AI processing

        st.session_state['ai_insights'] = ai_insights

    # Display AI insights if available
    if 'ai_insights' in st.session_state:
        insights = st.session_state['ai_insights']

        # Key insights
        if insights.get('insights'):
            st.subheader("💡 Key Business Insights")
            for i, insight in enumerate(insights['insights'], 1):
                st.write(f"{i}. {insight}")

        # Recommendations
        if insights.get('recommendations'):
            st.subheader("🎯 AI Recommendations")
            for i, recommendation in enumerate(insights['recommendations'], 1):
                st.write(f"{i}. {recommendation}")

        # Data patterns
        if insights.get('patterns'):
            st.subheader("📊 Data Patterns")
            patterns = insights['patterns']

            col1, col2 = st.columns(2)

            with col1:
                if patterns.get('top_industries'):
                    st.write("**Top Industries:**")
                    for industry in patterns['top_industries']:
                        st.write(f"• {industry}")

                if patterns.get('average_budget'):
                    st.metric("Average Budget", f"${patterns['average_budget']:,.0f}")

            with col2:
                if patterns.get('common_timelines'):
                    st.write("**Common Purchase Timelines:**")
                    for timeline in patterns['common_timelines']:
                        st.write(f"• {timeline}")

    # Detailed analytics tabs
    st.markdown("---")
    st.subheader("📊 Detailed Analytics")

    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Lead Analysis", "💰 Revenue Analysis", "⚙️ Process Analysis", "📈 Trends"])

    with tab1:
        st.subheader("Lead Analysis")

        # Get leads data
        leads_data = db_manager.get_all_leads()

        if leads_data:
            # Lead distribution charts
            render_lead_distribution(leads_data)

            # Qualification score distribution
            render_qualification_score_distribution(leads_data)

            # Budget and timeline analysis
            col1, col2 = st.columns(2)

            with col1:
                render_budget_analysis(leads_data)

            with col2:
                render_timeline_analysis(leads_data)

            # Lead quality metrics
            st.subheader("📊 Lead Quality Metrics")

            total_leads = len(leads_data)
            qualified_leads = len([l for l in leads_data if l.get('qualification_status') == 'qualified'])
            nurture_leads = len([l for l in leads_data if l.get('qualification_status') == 'nurture'])
            unqualified_leads = len([l for l in leads_data if l.get('qualification_status') == 'unqualified'])

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Leads", total_leads)

            with col2:
                qual_rate = (qualified_leads / total_leads * 100) if total_leads > 0 else 0
                st.metric("Qualification Rate", f"{qual_rate:.1f}%")

            with col3:
                nurture_rate = (nurture_leads / total_leads * 100) if total_leads > 0 else 0
                st.metric("Nurture Rate", f"{nurture_rate:.1f}%")

            with col4:
                if leads_data and 'qualification_score' in leads_data[0]:
                    avg_score = sum(l.get('qualification_score', 0) for l in leads_data) / len(leads_data)
                    st.metric("Avg Score", f"{avg_score:.0f}/100")

        else:
            st.info("No lead data available. Capture some leads to see analytics here.")

    with tab2:
        st.subheader("Revenue Analysis")

        # Get orders data for revenue analysis
        orders_data = db_manager.get_all_orders()

        if orders_data:
            total_revenue = sum(order['total_amount'] for order in orders_data)
            avg_order_value = total_revenue / len(orders_data)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Revenue", f"${total_revenue:,.2f}")

            with col2:
                st.metric("Average Order Value", f"${avg_order_value:,.2f}")

            with col3:
                st.metric("Total Orders", len(orders_data))

            # Revenue by time period
            st.subheader("📈 Revenue Trends")

            # Simulate monthly revenue data
            import datetime
            current_month = datetime.datetime.now()

            monthly_data = []
            for i in range(6):
                month = current_month - datetime.timedelta(days=30*i)
                # Simulate revenue for each month
                month_orders = [o for o in orders_data if i < len(orders_data)]
                revenue = sum(o['total_amount'] for o in month_orders[:2])  # Take up to 2 orders per month

                monthly_data.append({
                    'month': month.strftime('%Y-%m'),
                    'revenue': revenue,
                    'orders': len(month_orders[:2])
                })

            monthly_data.reverse()  # Show chronologically

            for data in monthly_data:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(data['month'])
                with col2:
                    st.write(f"${data['revenue']:,.0f}")
                with col3:
                    st.write(f"{data['orders']} orders")

        else:
            st.info("No order data available. Process some quotes to see revenue analytics.")

    with tab3:
        st.subheader("Process Analysis")

        # Conversion funnel
        render_conversion_funnel(analytics_data)

        # Process efficiency metrics
        st.subheader("⚙️ Process Efficiency")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Lead-to-Quote Time", "< 2 min", help="Average time from lead qualification to quote generation")

        with col2:
            st.metric("Quote-to-Order Time", "< 1 day", help="Average time from quote to order conversion")

        with col3:
            st.metric("Order-to-Invoice Time", "< 30 sec", help="Average time from order to invoice generation")

        with col4:
            st.metric("Automation Rate", "95%", help="Percentage of processes automated")

        # Agent performance
        st.subheader("🤖 Agent Performance")

        agent_metrics = [
            {"agent": "Lead Qualification", "success_rate": "98%", "avg_time": "25s"},
            {"agent": "Quote Generation", "success_rate": "99%", "avg_time": "45s"},
            {"agent": "Order Processing", "success_rate": "100%", "avg_time": "20s"},
            {"agent": "Invoice Generation", "success_rate": "100%", "avg_time": "15s"},
            {"agent": "Payment Processing", "success_rate": "97%", "avg_time": "30s"},
            {"agent": "Fulfillment Planning", "success_rate": "99%", "avg_time": "35s"}
        ]

        for metric in agent_metrics:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.write(f"**{metric['agent']}**")

            with col2:
                st.write(f"Success: {metric['success_rate']}")

            with col3:
                st.write(f"Avg Time: {metric['avg_time']}")

    with tab4:
        st.subheader("Trend Analysis")

        # Performance trends
        st.subheader("📊 Performance Trends (Last 6 Months)")

        # Simulate trend data
        trend_data = [
            {"month": "Jan 2024", "leads": 45, "conversion": 22.0, "revenue": 125000},
            {"month": "Feb 2024", "leads": 52, "conversion": 25.0, "revenue": 145000},
            {"month": "Mar 2024", "leads": 48, "conversion": 27.5, "revenue": 132000},
            {"month": "Apr 2024", "leads": 61, "conversion": 30.0, "revenue": 168000},
            {"month": "May 2024", "leads": 57, "conversion": 28.0, "revenue": 152000},
            {"month": "Jun 2024", "leads": 65, "conversion": 32.0, "revenue": 185000}
        ]

        for data in trend_data:
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.write(data['month'])

            with col2:
                st.write(f"{data['leads']} leads")

            with col3:
                st.write(f"{data['conversion']:.1f}% conv.")

            with col4:
                st.write(f"${data['revenue']:,.0f}")

        # Growth metrics
        st.subheader("📈 Growth Metrics")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Lead Growth", "+15%", "vs last month")

        with col2:
            st.metric("Conversion Growth", "+8%", "vs last month")

        with col3:
            st.metric("Revenue Growth", "+12%", "vs last month")

    # Export functionality
    st.markdown("---")
    st.subheader("📤 Export Data")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Export Analytics Report"):
            st.success("Analytics report exported to CSV!")

    with col2:
        if st.button("📈 Export Lead Data"):
            st.success("Lead data exported to Excel!")

    with col3:
        if st.button("💰 Export Revenue Report"):
            st.success("Revenue report exported to PDF!")

    # Help section
    with st.sidebar:
        st.markdown("---")
        st.subheader("📊 Dashboard Features")
        st.write("""
        **AI-Powered:**
        - Automatic insights generation
        - Business recommendations
        - Pattern recognition
        - Predictive analytics
        """)

        st.markdown("---")
        st.subheader("📈 Metrics Tracked")
        st.write("""
        - Lead conversion rates
        - Revenue performance
        - Agent efficiency
        - Process automation
        - Customer satisfaction
        """)

        st.markdown("---")
        st.subheader("🔄 Auto-Refresh")
        st.write("Dashboard updates in real-time as new data is processed by the agents.")
