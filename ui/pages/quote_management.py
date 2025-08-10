"""
Quote Management Page - Autonomous order processing and management
"""
import streamlit as st
from ui.components.notifications import (
    show_success_notification, show_agent_activity, 
    show_order_notification, show_automation_status,
    show_process_status
)
from data.database_manager import DatabaseManager
from agents.order_processing_agent import order_processing_agent
from agents.invoice_generation_agent import invoice_generation_agent
from agents.payment_processing_agent import payment_processing_agent
from agents.fulfillment_agent import fulfillment_agent
import time

def show_quote_management():
    """Main quote management page"""
    st.title("💰 Quote Management & Order Processing")
    st.markdown("Manage quotes and process orders. All downstream processes are automated by AI agents.")

    # Show automation status
    show_automation_status()

    # Initialize database manager
    db_manager = DatabaseManager()

    # Check if we have an active quote
    if 'current_quote' in st.session_state and st.session_state.get('quote_accepted'):
        quote_result = st.session_state['current_quote']
        lead_id = st.session_state.get('lead_id')

        # Process the accepted quote automatically
        st.success("🎉 Quote Accepted! Processing order automatically...")

        # Define process steps
        process_steps = [
            {"name": "Order Creation", "status": "running", "description": "Creating order from accepted quote"},
            {"name": "Invoice Generation", "status": "pending", "description": "Generating invoice automatically"},
            {"name": "Payment Processing", "status": "pending", "description": "Processing payment information"},
            {"name": "Fulfillment", "status": "pending", "description": "Scheduling production and delivery"}
        ]

        # Step 1: Order Processing
        show_process_status("Autonomous Order Processing", process_steps, 0)
        show_agent_activity("Creating order from accepted quote...", "Order Processing Agent", "running")

        with st.spinner("Processing order..."):
            order_result = order_processing_agent.process_order(quote_result['quote_id'])
            time.sleep(2)

        if order_result and order_result.get('order_id'):
            show_agent_activity("Order created successfully", "Order Processing Agent", "completed")

            order_id = order_result['order_id']
            order_data = db_manager.get_order(order_id)

            # Show order notification
            show_order_notification(order_data)

            # Step 2: Invoice Generation
            process_steps[0]['status'] = 'completed'
            process_steps[1]['status'] = 'running'
            show_process_status("Autonomous Order Processing", process_steps, 1)

            show_agent_activity("Generating invoice automatically...", "Invoice Generation Agent", "running")

            with st.spinner("Generating invoice PDF..."):
                invoice_result = invoice_generation_agent.generate_invoice(order_id)
                time.sleep(2)

            show_agent_activity("Invoice generated and sent", "Invoice Generation Agent", "completed")

            # Step 3: Payment Processing (Simulated)
            process_steps[1]['status'] = 'completed'
            process_steps[2]['status'] = 'running'
            show_process_status("Autonomous Order Processing", process_steps, 2)

            show_agent_activity("Processing payment automatically...", "Payment Processing Agent", "running")

            with st.spinner("Processing payment..."):
                # Simulate payment processing
                payment_data = {
                    'amount': order_data['total_amount'],
                    'method': 'Credit Card',
                    'customer_id': lead_id
                }

                payment_result = payment_processing_agent.process_payment(
                    invoice_result['invoice_id'], 
                    payment_data
                )
                time.sleep(2)

            show_agent_activity("Payment processed successfully", "Payment Processing Agent", "completed")

            # Step 4: Fulfillment
            process_steps[2]['status'] = 'completed'
            process_steps[3]['status'] = 'running'
            show_process_status("Autonomous Order Processing", process_steps, 3)

            show_agent_activity("Scheduling production and fulfillment...", "Fulfillment Agent", "running")

            with st.spinner("Processing fulfillment..."):
                fulfillment_result = fulfillment_agent.fulfill_order(order_id)
                time.sleep(2)

            show_agent_activity("Order queued for production", "Fulfillment Agent", "completed")

            # All steps completed
            process_steps[3]['status'] = 'completed'
            show_process_status("Autonomous Order Processing", process_steps, 4)

            st.balloons()
            st.success("🎉 Complete Lead-to-Cash process completed autonomously!")

            # Show final summary
            st.subheader("📊 Process Summary")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Order ID", order_id)

            with col2:
                st.metric("Invoice ID", invoice_result.get('invoice_id', 'N/A'))

            with col3:
                st.metric("Payment ID", payment_result.get('payment_id', 'N/A'))

            with col4:
                st.metric("Tracking #", fulfillment_result.get('tracking_number', 'TBD'))

            # Process timeline
            st.subheader("⏰ Process Timeline")

            timeline_data = [
                {"step": "Lead Capture", "time": "Manual", "agent": "User Input"},
                {"step": "Lead Qualification", "time": "< 30s", "agent": "AI Qualification Agent"},
                {"step": "Product Selection", "time": "Manual", "agent": "User Selection"},
                {"step": "Quote Generation", "time": "< 60s", "agent": "AI Quote Agent"},
                {"step": "Order Processing", "time": "< 30s", "agent": "AI Order Agent"},
                {"step": "Invoice Generation", "time": "< 30s", "agent": "AI Invoice Agent"},
                {"step": "Payment Processing", "time": "< 30s", "agent": "AI Payment Agent"},
                {"step": "Fulfillment Planning", "time": "< 30s", "agent": "AI Fulfillment Agent"}
            ]

            for item in timeline_data:
                col1, col2, col3 = st.columns([2, 1, 2])

                with col1:
                    st.write(f"✅ {item['step']}")

                with col2:
                    st.write(item['time'])

                with col3:
                    st.write(item['agent'])

            # Clear session
            if st.button("🔄 Start New Lead-to-Cash Process"):
                # Clear session state
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()

        else:
            st.error("❌ Order processing failed. Please try again.")

    else:
        # Show quote management interface
        st.subheader("📋 Active Quotes")

        all_quotes = []
        leads_data = db_manager.get_all_leads()

        for lead in leads_data:
            quotes = db_manager.get_quotes_by_lead(lead['lead_id'])
            for quote in quotes:
                quote['lead_name'] = lead['full_name']
                quote['company'] = lead['company_name']
                all_quotes.append(quote)

        if all_quotes:
            # Filter active quotes
            active_quotes = [q for q in all_quotes if q['status'] == 'active']

            if active_quotes:
                for quote in active_quotes:
                    with st.expander(f"Quote {quote['quote_id']} - {quote['lead_name']} ({quote['company']})"):
                        col1, col2 = st.columns(2)

                        with col1:
                            st.write(f"**Customer:** {quote['lead_name']}")
                            st.write(f"**Company:** {quote['company']}")
                            st.write(f"**Total Amount:** ${quote['total']:,.2f}")
                            st.write(f"**Status:** {quote['status'].title()}")

                        with col2:
                            st.write(f"**Created:** {quote['created_at']}")
                            st.write(f"**Valid Until:** {quote['valid_until']}")
                            st.write(f"**Items:** {len(quote['products'])} products")

                        # Action buttons
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            if st.button(f"✅ Accept Quote {quote['quote_id']}", key=f"accept_{quote['quote_id']}"):
                                # Set session state for processing
                                st.session_state['current_quote'] = {'quote_id': quote['quote_id']}
                                st.session_state['quote_accepted'] = True
                                st.rerun()

                        # with col2:
                            # if st.button(f"📧 Send Quote {quote['quote_id']}", key=f"send_{quote['quote_id']}"):
                            #     st.success(f"Quote {quote['quote_id']} sent to customer!")

                        with col3:
                            if st.button(f"🗑️ Cancel Quote {quote['quote_id']}", key=f"cancel_{quote['quote_id']}"):
                                st.info(f"Quote {quote['quote_id']} cancelled.")
            else:
                st.info("No active quotes found.")
        else:
            st.info("No quotes available. Create leads and select products to generate quotes.")

    # Show order history
    st.markdown("---")
    st.subheader("📦 Order History")

    orders = db_manager.get_all_orders()
    if orders:
        for order in orders[-5:]:  # Show last 5 orders
            with st.expander(f"Order {order['order_id']} - ${order['total_amount']:,.2f}"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**Order Date:** {order['order_date']}")
                    st.write(f"**Status:** {order['status'].title()}")
                    st.write(f"**Payment Status:** {order['payment_status'].title()}")

                with col2:
                    st.write(f"**Total Amount:** ${order['total_amount']:,.2f}")
                    st.write(f"**Expected Delivery:** {order['expected_delivery']}")

                    # Show tracking button
                    if st.button(f"📍 Track Order {order['order_id']}", key=f"track_{order['order_id']}"):
                        # st.switch_page("pages/order_tracking.py")
                        st.switch_page("order_tracking")

    else:
        st.info("No orders found.")

    # Help section
    # with st.sidebar:
    #     st.markdown("---")
    #     st.subheader("🤖 Autonomous Features")
    #     st.write("""
    #     **Fully Automated:**
    #     - Order creation from quotes
    #     - Invoice generation & PDF creation
    #     - Payment processing
    #     - Production scheduling
    #     - Fulfillment planning
    #     - Customer notifications
    #     """)

    #     st.markdown("---")
    #     st.subheader("⚡ Processing Speed")
    #     st.write("""
    #     - **Order Processing:** < 30 seconds
    #     - **Invoice Generation:** < 30 seconds  
    #     - **Payment Processing:** < 30 seconds
    #     - **Fulfillment Planning:** < 30 seconds
    #     - **Total Automation Time:** < 2 minutes
    #     """)
