"""
Lead Capture Page - Manual lead entry and automatic qualification
"""
import streamlit as st
from ui.components.forms import render_lead_capture_form
from ui.components.notifications import (
    show_success_notification, show_qualification_result, 
    show_agent_activity, show_automation_status
)
from data.database_manager import DatabaseManager
from agents.lead_qualification_agent import lead_qualification_agent
from agents.engagement_agent import engagement_agent
import time

def show_lead_capture():
    """Main lead capture page"""
    st.title("📝 Lead Capture & Qualification")
    st.markdown("Enter lead information below. Our AI agents will automatically qualify and engage the lead.")

    # Show automation status
    # show_automation_status()

    # Initialize database manager
    db_manager = DatabaseManager()

    # Render lead capture form
    lead_data = render_lead_capture_form()

    if lead_data:
        # Store lead in session state
        st.session_state['current_lead'] = lead_data

        # Show processing steps
        steps = [
            {"name": "Capture Lead Info", "status": "completed", "description": "Lead information captured successfully"},
            {"name": "Save to Database", "status": "running", "description": "Storing lead data"},
            {"name": "AI Qualification", "status": "pending", "description": "Analyzing lead with AI agents"},
            {"name": "Engagement", "status": "pending", "description": "Automatic email engagement"},
        ]

        # Step 1: Save to database
        show_agent_activity("Saving lead information to database...", "Database Manager", "running")

        with st.spinner("Saving lead data..."):
            lead_id = db_manager.create_lead(lead_data)
            lead_data['lead_id'] = lead_id
            st.session_state['lead_id'] = lead_id
            time.sleep(1)  # Simulate processing

        show_agent_activity("Lead data saved successfully", "Database Manager", "completed")

        # Step 2: AI Qualification
        show_agent_activity("Analyzing lead with AI qualification agent...", "Lead Qualification Agent", "running")

        with st.spinner("AI agents analyzing lead..."):
            qualification_result = lead_qualification_agent.qualify_lead(lead_data)
            time.sleep(2)  # Simulate AI processing

        show_agent_activity("Lead qualification completed", "Lead Qualification Agent", "completed")

        # Show qualification results
        show_qualification_result(qualification_result)

        # Step 3: Automatic Engagement
        show_agent_activity("Sending personalized engagement email...", "Engagement Agent", "running")

        with st.spinner("Preparing personalized email..."):
            engagement_result = engagement_agent.auto_engage_lead(lead_id, qualification_result)
            time.sleep(1)  # Simulate email processing

        show_agent_activity("Engagement email sent successfully", "Engagement Agent", "completed")

        # Show engagement results
        if engagement_result and engagement_result.get('email_sent'):
            st.success("📧 Personalized email sent to lead!")

            with st.expander("📋 Email Preview"):
                st.write(f"**Subject:** {engagement_result.get('subject', 'N/A')}")
                st.write("**Content:**")
                st.write(engagement_result.get('content', 'No content available'))

        # Show next steps based on qualification
        status = qualification_result.get('qualification_status', 'unknown')

        if status == 'qualified':
            st.balloons()
            st.success("🎉 Lead is qualified! They can now proceed to product selection.")

            # Add navigation button
            # if st.button("➡️ Go to Product Selection", type="primary"):
            #     st.switch_page("pages/product_selection.py")

        elif status == 'nurture':
            st.info("📚 Lead added to nurture campaign. They will receive educational content over time.")

        else:
            st.info("📋 Lead information stored for future reference.")

        # Show summary
        st.subheader("📊 Lead Summary")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Lead ID", lead_id)

        with col2:
            st.metric("Qualification Score", f"{qualification_result.get('qualification_score', 0)}/100")

        with col3:
            st.metric("Status", status.title())

        with col4:
            st.metric("Email Sent", "✅" if engagement_result.get('email_sent') else "❌")

    # Show recent leads
    # st.markdown("---")
    # st.subheader("📈 Recent Leads")

    # recent_leads = db_manager.get_all_leads()
    # if recent_leads:
    #     # Show last 5 leads
    #     for lead in recent_leads[-5:]:
    #         with st.expander(f"Lead: {lead.get('full_name', 'Unknown')} - {lead.get('company_name', 'Unknown')}"):
    #             col1, col2 = st.columns(2)

    #             with col1:
    #                 st.write(f"**Email:** {lead.get('email', 'N/A')}")
    #                 st.write(f"**Phone:** {lead.get('phone', 'N/A')}")
    #                 st.write(f"**Role:** {lead.get('role', 'N/A')}")

    #             with col2:
    #                 st.write(f"**Budget:** ${lead.get('estimated_budget', 0):,.0f}")
    #                 st.write(f"**Timeline:** {lead.get('purchase_timeline', 'N/A')}")
    #                 st.write(f"**Status:** {lead.get('qualification_status', 'Pending')}")
    #                 st.write(f"**Score:** {lead.get('qualification_score', 0)}/100")
    # else:
    #     st.info("No leads captured yet. Use the form above to capture your first lead!")

    # Help section
    # with st.sidebar:
        # st.markdown("---")
        # st.subheader("💡 How It Works")
        # st.write("""
        # 1. **Enter Lead Info**: Fill out the lead capture form
        # 2. **Automatic Qualification**: AI analyzes the lead using BANT criteria
        # 3. **Smart Engagement**: Personalized emails sent based on qualification
        # 4. **Next Steps**: Qualified leads can proceed to product selection
        # """)

        # st.markdown("---")
        # st.subheader("🎯 Qualification Criteria")
        # st.write("""
        # - **Budget**: Minimum $10,000
        # - **Authority**: Decision maker or influencer
        # - **Need**: Clear business requirement
        # - **Timeline**: Defined purchase timeline
        # """)
