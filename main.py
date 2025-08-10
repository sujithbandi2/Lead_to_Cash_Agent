"""
Lead-to-Cash Autonomous Agent POC
Electronics Manufacturing Company
Built with Streamlit, LangGraph, Groq API
"""
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.settings import APP_CONFIG
from ui.pages.lead_capture import show_lead_capture
from ui.pages.product_selection import show_product_selection  
from ui.pages.quote_management import show_quote_management
from ui.pages.order_tracking import show_order_tracking
from ui.pages.analytics_dashboard import show_analytics_dashboard
from data.database_manager import DatabaseManager

def main():
    # Initialize database
    db_manager = DatabaseManager()

    # Page configuration
    st.set_page_config(
        page_title=APP_CONFIG['app_name'],
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        margin: 0;
        text-align: center;
    }
    .sidebar .sidebar-content {
        background-color: #f8fafc;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🏭 Electronics Manufacturing - Lead-to-Cash Agent</h1>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")

    # Navigation menu
    pages = {
        "📝 Lead Capture": show_lead_capture,
        "🛒 Product Selection": show_product_selection,
        "💰 Quote Management": show_quote_management,
        "📦 Order Tracking": show_order_tracking,
        "📊 Analytics Dashboard": show_analytics_dashboard
    }

    selected_page = st.sidebar.selectbox("Select Page", list(pages.keys()))

    # Show current session info
    # if 'lead_id' in st.session_state:
    #     st.sidebar.success(f"Lead ID: {st.session_state.lead_id}")

    # Execute selected page
    if selected_page in pages:
        pages[selected_page]()

    # Footer
    # st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #64748b;'>"
        "🤖 Powered by Autonomous AI Agents | Built with Streamlit & LangGraph"
        "</p>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
