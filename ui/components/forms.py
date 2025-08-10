"""
Reusable form components for Streamlit UI
"""
import streamlit as st
from typing import Dict, List, Optional
from config.settings import QUALIFICATION_CRITERIA, PRODUCT_CATEGORIES
from utils.validation_utils import validate_lead_form, validate_product_selection

def render_lead_capture_form() -> Optional[Dict]:
    """
    Render lead capture form

    Returns:
        Dict: Form data if submitted and valid, None otherwise
    """
    st.subheader("📝 Lead Information")

    with st.form("lead_capture_form"):
        col1, col2 = st.columns(2)

        with col1:
            full_name = st.text_input("Full Name *", placeholder="John Doe")
            email = st.text_input("Email Address *", placeholder="john@company.com")
            phone = st.text_input("Phone Number *", placeholder="(555) 123-4567")
            company_name = st.text_input("Company Name *", placeholder="Acme Electronics")

        with col2:
            role = st.text_input("Role/Designation *", placeholder="Engineering Manager")

            interest_category = st.selectbox(
                "Interest Category *",
                options=list(PRODUCT_CATEGORIES.keys()),
                index=0
            )

            estimated_budget = st.number_input(
                "Estimated Budget (USD) *",
                min_value=1000,
                max_value=10000000,
                value=50000,
                step=1000
            )

            purchase_timeline = st.selectbox(
                "Purchase Timeline *",
                options=QUALIFICATION_CRITERIA['valid_timelines'],
                index=1
            )

        st.markdown("---")

        # Additional information
        st.subheader("Additional Information")

        col3, col4 = st.columns(2)

        with col3:
            company_size = st.selectbox(
                "Company Size",
                options=QUALIFICATION_CRITERIA['company_size_ranges'],
                index=2
            )

        with col4:
            industry = st.selectbox(
                "Industry",
                options=QUALIFICATION_CRITERIA['target_industries'],
                index=0
            )

        # Submit button
        submitted = st.form_submit_button("Submit", type="primary")

        if submitted:
            form_data = {
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'company_name': company_name,
                'role': role,
                'interest_category': interest_category,
                'estimated_budget': estimated_budget,
                'purchase_timeline': purchase_timeline,
                'company_size': company_size,
                'industry': industry
            }

            # Validate form
            is_valid, errors = validate_lead_form(form_data)

            if is_valid:
                st.success("✅ Lead information submitted successfully!")
                return form_data
            else:
                for error in errors:
                    st.error(f"❌ {error}")

    return None

def render_product_selection_form(available_products: List[Dict]) -> Optional[List[Dict]]:
    """
    Render product selection form

    Args:
        available_products: List of available products

    Returns:
        List[Dict]: Selected products with quantities
    """
    st.subheader("🛒 Select Products")

    if not available_products:
        st.warning("No products available. Please initialize the product database.")
        return None

    selected_products = []

    # Group products by category
    categories = {}
    for product in available_products:
        category = product['category']
        if category not in categories:
            categories[category] = []
        categories[category].append(product)

    # Create tabs for each category
    category_tabs = st.tabs(list(categories.keys()))

    for i, (category, products) in enumerate(categories.items()):
        with category_tabs[i]:
            st.write(f"Select from {category} products:")

            for product in products:
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

                with col1:
                    st.write(f"**{product['name']}**")
                    st.write(f"{product['description']}")
                    st.write(f"Lead Time: {product['lead_time_days']} days")

                with col2:
                    st.write(f"**${product['base_price']:,.2f}**")
                    st.write(f"per {product['unit']}")

                with col3:
                    quantity = st.number_input(
                        "Quantity",
                        min_value=0,
                        max_value=10000,
                        value=0,
                        step=1,
                        key=f"qty_{product['product_id']}"
                    )

                with col4:
                    total = quantity * product['base_price']
                    st.write("**Total**")
                    st.write(f"${total:,.2f}")

                if quantity > 0:
                    selected_products.append({
                        'product_id': product['product_id'],
                        'name': product['name'],
                        'base_price': product['base_price'],
                        'quantity': quantity,
                        'total': total
                    })

                st.divider()

    if selected_products:
        st.subheader("Selected Products Summary")

        total_cost = sum(p['total'] for p in selected_products)

        for product in selected_products:
            st.write(f"• {product['name']}: {product['quantity']} units × ${product['base_price']:,.2f} = ${product['total']:,.2f}")

        st.write(f"**Total: ${total_cost:,.2f}**")

        if st.button("Request Quote", type="primary"):
            # Validate selection
            is_valid, errors = validate_product_selection(selected_products)

            if is_valid:
                return selected_products
            else:
                for error in errors:
                    st.error(f"❌ {error}")

    return None

def render_quote_approval_form(quote_data: Dict) -> Optional[str]:
    """
    Render quote approval form

    Args:
        quote_data: Quote details

    Returns:
        str: Action taken ('approve', 'reject', 'modify')
    """
    st.subheader("💰 Quote Approval")

    # Display quote details
    st.write("**Quote Details:**")
    st.write(f"Quote ID: {quote_data['quote_id']}")
    st.write(f"Total Amount: ${quote_data['total']:,.2f}")
    st.write(f"Valid Until: {quote_data['valid_until']}")

    # Display line items
    st.write("**Items:**")
    for item in quote_data.get('products', []):
        st.write(f"• {item.get('name', 'Product')}: {item.get('quantity', 1)} × ${item.get('unit_price', 0):,.2f}")

    # Action buttons
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("✅ Approve Quote", type="primary"):
            st.success("Quote approved! Proceeding to order creation.")
            return "approve"

    with col2:
        if st.button("❌ Reject Quote", type="secondary"):
            st.error("Quote rejected.")
            return "reject"

    with col3:
        if st.button("🔄 Request Modification", type="secondary"):
            st.info("Modification requested.")
            return "modify"

    return None

def render_filter_form() -> Dict:
    """
    Render data filter form

    Returns:
        Dict: Filter criteria
    """
    st.subheader("🔍 Filters")

    with st.expander("Filter Options", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            date_range = st.date_input(
                "Date Range",
                value=[],
                help="Select start and end dates"
            )

            status_filter = st.multiselect(
                "Status",
                options=["new", "qualified", "nurture", "converted", "unqualified"],
                default=[]
            )

        with col2:
            category_filter = st.multiselect(
                "Product Category",
                options=list(PRODUCT_CATEGORIES.keys()),
                default=[]
            )

            budget_range = st.slider(
                "Budget Range (USD)",
                min_value=1000,
                max_value=1000000,
                value=(10000, 100000),
                step=1000,
                format="${%d}"
            )

    return {
        'date_range': date_range,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'budget_range': budget_range
    }

def render_search_form() -> Optional[str]:
    """
    Render search form

    Returns:
        str: Search query
    """
    search_query = st.text_input(
        "🔍 Search",
        placeholder="Search leads, companies, products...",
        help="Enter keywords to search across all data"
    )

    return search_query if search_query.strip() else None
