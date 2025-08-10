"""
Notification components for Streamlit UI
"""
import streamlit as st
from typing import Dict, List, Optional, Union
from datetime import datetime, timedelta


def _safe_metric_value(value: Union[str, int, float, datetime, None]) -> str:
    """
    Utility to ensure st.metric gets only allowed value types.
    Converts datetime to string format.
    """
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    return str(value) if value is not None else "N/A"


def show_success_notification(message: str, details: Optional[str] = None):
    st.success(f"✅ {message}")
    if details:
        st.info(details)


def show_error_notification(message: str, details: Optional[str] = None):
    st.error(f"❌ {message}")
    if details:
        st.warning(details)


def show_info_notification(message: str, details: Optional[str] = None):
    st.info(f"ℹ️ {message}")
    if details:
        st.write(details)


def show_warning_notification(message: str, details: Optional[str] = None):
    st.warning(f"⚠️ {message}")
    if details:
        st.write(details)


def show_agent_activity(activity: str, agent_name: str, status: str = "running"):
    status_icons = {
        "running": "🤖",
        "completed": "✅",
        "error": "❌",
        "processing": "⚙️"
    }
    icon = status_icons.get(status, "🤖")

    if status == "running":
        st.info(f"{icon} **{agent_name}**: {activity}")
    elif status == "completed":
        st.success(f"{icon} **{agent_name}**: {activity}")
    elif status == "error":
        st.error(f"{icon} **{agent_name}**: {activity}")
    else:
        st.info(f"{icon} **{agent_name}**: {activity}")


def show_process_status(process_name: str, steps: List[Dict], current_step: int = 0):
    st.subheader(f"🔄 {process_name}")
    for i, step in enumerate(steps):
        step_name = step.get('name', f'Step {i+1}')
        step_status = step.get('status', 'pending')
        step_description = step.get('description', '')

        if i < current_step:
            st.success(f"✅ {step_name} - Completed")
        elif i == current_step:
            if step_status == 'running':
                st.info(f"🔄 {step_name} - In Progress")
            elif step_status == 'error':
                st.error(f"❌ {step_name} - Error")
            else:
                st.info(f"⚙️ {step_name} - Processing")
        else:
            st.write(f"⏳ {step_name} - Pending")

        if step_description and i <= current_step:
            st.caption(step_description)


# def show_quote_notification(quote_data: Dict):
#     st.balloons()
#     st.success("🎉 Quote Generated Successfully!")

#     col1, col2, col3 = st.columns(3)
#     with col1:
#         st.metric("Quote ID", _safe_metric_value(quote_data.get('quote_id', 'N/A')))
#     with col2:
#         st.metric("Total Amount", f"${quote_data.get('total', 0):,.2f}")
#     with col3:
#         st.metric("Valid Until", _safe_metric_value(quote_data.get('valid_until', 'N/A')))


def show_order_notification(order_data: Dict):
    st.balloons()
    st.success("🎉 Order Created Successfully!")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Order ID", _safe_metric_value(order_data.get('order_id', 'N/A')))
    with col2:
        st.metric("Total Amount", f"${order_data.get('total_amount', 0):,.2f}")
    with col3:
        st.metric("Status", _safe_metric_value(order_data.get('status', 'N/A')))


def show_qualification_result(result: Dict):
    score = result.get('qualification_score', 0)
    status = result.get('qualification_status', 'unknown')

    status_messages = {
        'qualified': "🎉 Great news! This lead is qualified and ready for engagement.",
        'nurture': "📚 This lead shows potential but needs nurturing before conversion.",
        'unqualified': "📋 This lead doesn't meet our current qualification criteria."
    }

    if status == 'qualified':
        st.success(status_messages[status])
    elif status == 'nurture':
        st.warning(status_messages[status])
    else:
        st.info(status_messages.get(status, "Lead has been processed."))

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Qualification Score", f"{score}/100")
    with col2:
        st.metric("Status", status.title())

    if result.get('reasoning'):
        with st.expander("🧠 AI Analysis Details"):
            st.write(result['reasoning'])


def show_automation_status():
    # st.sidebar.markdown("---")
    # st.sidebar.subheader("🤖 Agent Status")
    agents = [
        {"name": "Lead Qualification", "status": "✅ Active"},
        {"name": "Quote Generation", "status": "✅ Active"},
        {"name": "Order Processing", "status": "✅ Active"},
        {"name": "Invoice Generation", "status": "✅ Active"},
        {"name": "Payment Processing", "status": "✅ Active"},
    
        {"name": "Fulfillment", "status": "✅ Active"},
        {"name": "Analytics", "status": "✅ Active"},
        {"name": "Engagement", "status": "✅ Active"}
    ]
    # for agent in agents:
        # st.sidebar.write(f"{agent['status']} {agent['name']}")


def show_recent_activities(activities: List[Dict]):
    st.subheader("📈 Recent Activities")
    if not activities:
        st.info("No recent activities to show.")
        return

    for activity in activities[-5:]:
        timestamp = activity.get('timestamp', datetime.now())
        action = activity.get('action', 'Unknown action')
        agent = activity.get('agent', 'System')
        details = activity.get('details', '')

        with st.container():
            col1, col2, col3 = st.columns([2, 3, 1])
            with col1:
                st.write(f"**{agent}**")
            with col2:
                st.write(action)
                if details:
                    st.caption(details)
            with col3:
                if isinstance(timestamp, datetime):
                    st.caption(timestamp.strftime("%H:%M"))
                else:
                    st.caption(str(timestamp))
        st.divider()


def show_next_actions(actions: List[str]):
    if not actions:
        return
    st.subheader("🎯 Recommended Next Actions")
    for i, action in enumerate(actions, 1):
        st.write(f"{i}. {action}")


def show_progress_indicator(progress: float, message: str = "Processing..."):
    st.progress(progress, text=message)
