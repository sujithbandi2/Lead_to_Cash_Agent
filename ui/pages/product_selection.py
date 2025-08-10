"""
Product Selection Page - Manual product selection with automatic quote generation
"""
import streamlit as st
from ui.components.forms import render_product_selection_form
from ui.components.notifications import (
    show_success_notification, show_agent_activity, 
    show_automation_status
)
from data.database_manager import DatabaseManager
from agents.quote_generation_agent import quote_generation_agent
from agents.engagement_agent import engagement_agent
import time

def show_product_selection():
    """Main product selection page"""
    st.title("🛒 Product Selection & Quote Generation")
    # st.markdown("Select products for your qualified leads. Our AI will automatically generate optimized quotes.")

    # Show automation status
    show_automation_status()

    # Initialize database manager
    db_manager = DatabaseManager()

    # Check if we have a lead in session
    if 'lead_id' not in st.session_state:
        st.warning("⚠️ No active lead session. Please capture a lead first.")
        if st.button("🔙 Go to Lead Capture"):
            st.switch_page("pages/lead_capture.py")
        return

    lead_id = st.session_state['lead_id']
    lead_data = db_manager.get_lead(lead_id)

    if not lead_data:
        st.error("❌ Lead not found. Please capture a new lead.")
        return

    # Show current lead info
    # st.success(f"✅ Active Lead: {lead_data['full_name']} ({lead_data['company_name']})")

    # Initialize products if not exists
    all_products = db_manager.get_all_products()
    if not all_products:
        st.info("🔄 Initializing product catalog...")
        db_manager.initialize_products()
        all_products = db_manager.get_all_products()

    # Render product selection form
    selected_products = render_product_selection_form(all_products)

    if selected_products:
        st.session_state['selected_products'] = selected_products

        # Show processing steps
        show_agent_activity("Processing product selection...", "Quote Generation Agent", "running")

        with st.spinner("AI analyzing requirements and generating optimized quote..."):
            # Generate quote using AI agent
            quote_result = quote_generation_agent.generate_quote(lead_id, selected_products)
            time.sleep(3)  # Simulate AI processing

        show_agent_activity("Quote generated successfully", "Quote Generation Agent", "completed")

        # Show quote results
        if quote_result and quote_result.get('quote_id'):
            quote_data = quote_result['quote_data']
            # show_quote_notification(quote_data)

            # Store quote in session
            st.session_state['current_quote'] = quote_result

            # Show detailed quote information
            st.subheader("📋 Quote Details")

            # Quote summary
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Quote ID", quote_result['quote_id'])

            with col2:
                st.metric("Total Amount", f"${quote_data['total_amount']:,.2f}")

            with col3:
                st.metric("Valid Until", quote_data['valid_until'].strftime("%Y-%m-%d"))

            # Line items
            st.subheader("📦 Selected Items")

            for item in quote_data['line_items']:
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

                    with col1:
                        st.write(f"**{item['name']}**")

                    with col2:
                        st.write(f"{item['quantity']} units")

                    with col3:
                        st.write(f"${item['unit_price']:,.2f}")

                    with col4:
                        st.write(f"**${item['line_total']:,.2f}**")

            # Pricing breakdown
            st.subheader("💰 Pricing Breakdown")

            with st.container():
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write("**Subtotal**")
                    if quote_data['discount_amount'] > 0:
                        st.write(f"**Discount ({quote_data['discount_rate']*100:.1f}%)**")
                    st.write("**Tax**")
                    st.write("**Total Amount**")

                with col2:
                    st.write(f"${quote_data['subtotal']:,.2f}")
                    if quote_data['discount_amount'] > 0:
                        st.write(f"-${quote_data['discount_amount']:,.2f}")
                    st.write(f"${quote_data['tax_amount']:,.2f}")
                    st.write(f"**${quote_data['total_amount']:,.2f}**")

            # AI Pricing Analysis
            pricing_analysis = quote_result.get('pricing_analysis', {})
            if pricing_analysis:
                with st.expander("🧠 AI Pricing Analysis"):
                    st.write(f"**Customer Segment:** {pricing_analysis.get('customer_segment', 'N/A')}")
                    st.write(f"**Risk Level:** {pricing_analysis.get('risk_level', 'N/A')}")
                    st.write(f"**Pricing Strategy:** {pricing_analysis.get('pricing_strategy', 'N/A')}")
                    st.write(f"**Payment Terms:** {pricing_analysis.get('payment_terms', 'N/A').replace('_', ' ').title()}")

                    if pricing_analysis.get('reasoning'):
                        st.write("**AI Reasoning:**")
                        st.write(pricing_analysis['reasoning'])

            # Quote summary from AI
            if quote_data.get('summary'):
                with st.expander("📄 Quote Summary"):
                    st.write(quote_data['summary'])

            # Send quote notification email
            show_agent_activity("Sending quote notification email...", "Engagement Agent", "running")

            with st.spinner("Preparing quote notification email..."):
                # Send quote notification
                engagement_result = engagement_agent.send_engagement_email(
                    {**lead_data, 'lead_id': lead_id}, 
                    "quote_ready"
                )
                time.sleep(1)

            show_agent_activity("Quote notification sent", "Engagement Agent", "completed")

            # Action buttons
            # st.markdown("---")
            # st.subheader("🎯 Next Actions")

            # col1, col2 = st.columns(2)

            # with col1:
            #     if st.button("✅ Accept Quote", type="primary"):
            #         st.session_state['quote_accepted'] = True
            #         show_success_notification("Quote accepted! Proceeding to order creation.")
            #         if st.button("➡️ Go to Order Processing"):
            #             st.switch_page("pages/quote_management.py")

            # with col2:
            #     if st.button("🔄 Modify Quote"):
            #         st.info("Quote modification requested. Our team will contact you shortly.")

            # with col3:
            #     if st.button("📧 Send Quote"):
            #         st.success("Quote sent via email!")

    # Show quote history for this lead
    st.markdown("---")
    st.subheader("📈 Quote History")

    quotes = db_manager.get_quotes_by_lead(lead_id)
    if quotes:
        for quote in quotes:
            with st.expander(f"Quote {quote['quote_id']} - ${quote['total']:,.2f}"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**Created:** {quote['created_at']}")
                    st.write(f"**Valid Until:** {quote['valid_until']}")
                    st.write(f"**Status:** {quote['status']}")

                with col2:
                    st.write(f"**Subtotal:** ${quote['subtotal']:,.2f}")
                    st.write(f"**Discount:** ${quote['discount']:,.2f}")
                    st.write(f"**Total:** ${quote['total']:,.2f}")
    else:
        st.info("No previous quotes for this lead.")

    # Help section
    with st.sidebar:
        st.markdown("---")
        st.subheader("💡 How It Works")
        st.write("""
        1. **Select Products**: Choose from our catalog
        2. **AI Analysis**: System analyzes requirements
        3. **Smart Pricing**: AI optimizes pricing strategy
        4. **Quote Generation**: Professional quote created
        5. **Email Notification**: Quote sent to customer
        """)

        st.markdown("---")
        st.subheader("🎯 AI Features")
        st.write("""
        - **Volume Discounts**: Automatic calculation
        - **Customer Segmentation**: Enterprise/Mid-market/Small
        - **Risk Assessment**: Low/Medium/High risk scoring
        - **Payment Terms**: Optimized terms recommendation
        """)
