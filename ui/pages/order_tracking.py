"""
Order Tracking Page - Real-time order and fulfillment tracking
"""
import streamlit as st
from ui.components.notifications import show_automation_status
from ui.components.charts import render_kpi_metrics
from data.database_manager import DatabaseManager
from datetime import datetime, timedelta
import random

def show_order_tracking():
    """Main order tracking page"""
    st.title("📦 Order Tracking & Fulfillment")
    st.markdown("Track orders and fulfillment status in real-time. All updates are automated by AI agents.")

    # Show automation status
    show_automation_status()

    # Initialize database manager
    db_manager = DatabaseManager()

    # Get all orders
    orders = db_manager.get_all_orders()

    if not orders:
        st.info("No orders found. Create leads and generate quotes to see orders here.")
        if st.button("🔙 Go to Lead Capture"):
            st.switch_page("pages/lead_capture.py")
        return

    # Order summary metrics
    st.subheader("📊 Order Overview")

    total_orders = len(orders)
    total_revenue = sum(order['total_amount'] for order in orders)

    # Calculate status distribution
    status_counts = {}
    for order in orders:
        status = order['status']
        status_counts[status] = status_counts.get(status, 0) + 1

    # Display metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Orders", total_orders)

    with col2:
        st.metric("Total Revenue", f"${total_revenue:,.2f}")

    with col3:
        st.metric("Avg Order Value", f"${total_revenue/total_orders:,.2f}" if total_orders > 0 else "$0")

    with col4:
        st.metric("In Production", status_counts.get('in_production', 0))

    # Order filters
    st.subheader("🔍 Filter Orders")

    col1, col2, col3 = st.columns(3)

    with col1:
        status_filter = st.selectbox(
            "Order Status",
            options=["All"] + list(set(order['status'] for order in orders)),
            index=0
        )

    with col2:
        payment_filter = st.selectbox(
            "Payment Status", 
            options=["All"] + list(set(order['payment_status'] for order in orders)),
            index=0
        )

    with col3:
        date_filter = st.date_input(
            "Order Date Range",
            value=[datetime.now() - timedelta(days=30), datetime.now()],
            help="Select date range to filter orders"
        )

    # Filter orders based on selection
    filtered_orders = orders.copy()

    if status_filter != "All":
        filtered_orders = [o for o in filtered_orders if o['status'] == status_filter]

    if payment_filter != "All":
        filtered_orders = [o for o in filtered_orders if o['payment_status'] == payment_filter]

    # Display filtered orders
    st.subheader(f"📋 Orders ({len(filtered_orders)} found)")

    for order in filtered_orders:
        # Get lead information for this order
        quote = db_manager.get_quote(order['quote_id'])
        lead = db_manager.get_lead(order['lead_id']) if quote else None

        with st.expander(f"Order {order['order_id']} - {lead['company_name'] if lead else 'Unknown'} - ${order['total_amount']:,.2f}"):
            # Order details
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Customer Information:**")
                if lead:
                    st.write(f"• Company: {lead['company_name']}")
                    st.write(f"• Contact: {lead['full_name']}")
                    st.write(f"• Email: {lead['email']}")
                    st.write(f"• Phone: {lead['phone']}")

                st.write("**Order Details:**")
                st.write(f"• Order Date: {order['order_date']}")
                st.write(f"• Expected Delivery: {order['expected_delivery']}")
                st.write(f"• Total Amount: ${order['total_amount']:,.2f}")

            with col2:
                st.write("**Status Information:**")
                st.write(f"• Order Status: {order['status'].title()}")
                st.write(f"• Payment Status: {order['payment_status'].title()}")

                # Status indicator
                status_colors = {
                    'confirmed': '🟢',
                    'in_production': '🟡',
                    'shipped': '🔵',
                    'delivered': '✅',
                    'cancelled': '❌'
                }

                status_icon = status_colors.get(order['status'], '⚪')
                st.write(f"• Status: {status_icon} {order['status'].replace('_', ' ').title()}")

                # Payment status indicator
                payment_colors = {
                    'pending': '🟡',
                    'paid': '✅',
                    'failed': '❌',
                    'refunded': '🔄'
                }

                payment_icon = payment_colors.get(order['payment_status'], '⚪')
                st.write(f"• Payment: {payment_icon} {order['payment_status'].title()}")

            # Tracking information (simulated)
            if order['status'] in ['shipped', 'delivered']:
                st.write("**📍 Tracking Information:**")

                # Generate simulated tracking number
                tracking_num = f"TRK{order['order_id'][-6:]}"
                st.write(f"• Tracking Number: {tracking_num}")
                st.write(f"• Carrier: FedEx")
                st.write(f"• Service: Standard Ground")

                # Simulated tracking updates
                st.write("**📦 Shipment Updates:**")

                base_date = datetime.strptime(str(order['order_date'])[:19], '%Y-%m-%d %H:%M:%S')

                tracking_events = [
                    {"date": base_date + timedelta(days=1), "event": "Order processed", "location": "Manufacturing Facility"},
                    {"date": base_date + timedelta(days=3), "event": "In production", "location": "Production Floor"},
                    {"date": base_date + timedelta(days=7), "event": "Quality control passed", "location": "QC Department"},
                    {"date": base_date + timedelta(days=8), "event": "Packed and ready", "location": "Shipping Department"},
                    {"date": base_date + timedelta(days=9), "event": "Picked up by carrier", "location": "Manufacturing Facility"},
                    {"date": base_date + timedelta(days=10), "event": "In transit", "location": "Distribution Center"},
                ]

                if order['status'] == 'delivered':
                    tracking_events.append({
                        "date": base_date + timedelta(days=12), 
                        "event": "Delivered", 
                        "location": "Customer Location"
                    })

                for event in tracking_events:
                    st.write(f"• {event['date'].strftime('%Y-%m-%d %H:%M')} - {event['event']} ({event['location']})")

            # Production timeline (if in production)
            if order['status'] == 'in_production':
                st.write("**🏭 Production Timeline:**")

                production_steps = [
                    {"step": "Materials Sourcing", "status": "✅ Complete", "duration": "2 days"},
                    {"step": "PCB Assembly", "status": "🔄 In Progress", "duration": "3 days"},
                    {"step": "Component Testing", "status": "⏳ Pending", "duration": "1 day"},
                    {"step": "Final Assembly", "status": "⏳ Pending", "duration": "2 days"},
                    {"step": "Quality Control", "status": "⏳ Pending", "duration": "1 day"},
                    {"step": "Packaging", "status": "⏳ Pending", "duration": "1 day"}
                ]

                for step in production_steps:
                    st.write(f"• {step['status']} {step['step']} ({step['duration']})")

            # Action buttons
            st.write("**Actions:**")
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button(f"📧 Notify Customer", key=f"notify_{order['order_id']}"):
                    st.success("Customer notification sent!")

            with col2:
                if st.button(f"📄 View Invoice", key=f"invoice_{order['order_id']}"):
                    st.info("Invoice viewer would open here")

            with col3:
                if st.button(f"🔄 Update Status", key=f"update_{order['order_id']}"):
                    st.info("Status update dialog would appear here")

    # Order analytics
    st.markdown("---")
    st.subheader("📈 Order Analytics")

    # Create tabs for different analytics
    tab1, tab2, tab3 = st.tabs(["📊 Status Overview", "💰 Revenue Analysis", "⏱️ Timeline Analysis"])

    with tab1:
        # Status distribution
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Order Status Distribution:**")
            for status, count in status_counts.items():
                percentage = (count / total_orders) * 100 if total_orders > 0 else 0
                st.write(f"• {status.replace('_', ' ').title()}: {count} ({percentage:.1f}%)")

        with col2:
            # Payment status distribution
            payment_counts = {}
            for order in orders:
                status = order['payment_status']
                payment_counts[status] = payment_counts.get(status, 0) + 1

            st.write("**Payment Status Distribution:**")
            for status, count in payment_counts.items():
                percentage = (count / total_orders) * 100 if total_orders > 0 else 0
                st.write(f"• {status.title()}: {count} ({percentage:.1f}%)")

    with tab2:
        # Revenue analysis
        if orders:
            # Calculate monthly revenue
            monthly_revenue = {}
            for order in orders:
                order_date = datetime.strptime(str(order['order_date'])[:7], '%Y-%m')
                month_key = order_date.strftime('%Y-%m')
                monthly_revenue[month_key] = monthly_revenue.get(month_key, 0) + order['total_amount']

            st.write("**Monthly Revenue:**")
            for month, revenue in sorted(monthly_revenue.items()):
                st.write(f"• {month}: ${revenue:,.2f}")

            # Average order value by status
            st.write("**Average Order Value by Status:**")
            for status in status_counts:
                status_orders = [o for o in orders if o['status'] == status]
                avg_value = sum(o['total_amount'] for o in status_orders) / len(status_orders)
                st.write(f"• {status.replace('_', ' ').title()}: ${avg_value:,.2f}")

    with tab3:
        # Timeline analysis
        st.write("**Order Processing Times:**")
        st.write("• Average Lead Time: 10-14 business days")
        st.write("• Production Time: 5-7 business days")
        st.write("• Shipping Time: 3-5 business days")
        st.write("• Quality Control: 1-2 business days")

        st.write("**On-Time Delivery Rate:**")
        # Simulate delivery performance
        on_time_rate = random.randint(85, 95)
        st.write(f"• Current Month: {on_time_rate}%")
        st.write(f"• Target: 95%")

    # Help section
    # with st.sidebar:
    #     st.markdown("---")
    #     st.subheader("📦 Order Statuses")
    #     st.write("""
    #     - **Confirmed**: Order received and validated
    #     - **In Production**: Manufacturing in progress
    #     - **Shipped**: Order dispatched to customer
    #     - **Delivered**: Order received by customer
    #     - **Cancelled**: Order cancelled by customer/system
    #     """)

    #     st.markdown("---")
    #     st.subheader("💳 Payment Statuses")
    #     st.write("""
    #     - **Pending**: Payment processing
    #     - **Paid**: Payment completed
    #     - **Failed**: Payment unsuccessful
    #     - **Refunded**: Payment returned
    #     """)
