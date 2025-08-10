"""
Lead Engagement Agent using LangGraph and Groq
Autonomous email engagement based on lead status
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG
from data.database_manager import DatabaseManager
import json

class EngagementState(TypedDict):
    lead_data: Dict
    email_type: str
    email_content: str
    email_subject: str
    sent_status: bool
    messages: Annotated[list, add_messages]

class EngagementAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.3
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the engagement workflow graph"""
        workflow = StateGraph(EngagementState)

        # Add nodes
        workflow.add_node("generate_email", self._generate_email)
        workflow.add_node("send_email", self._send_email)
        workflow.add_node("log_engagement", self._log_engagement)

        # Add edges
        workflow.add_edge("generate_email", "send_email")
        workflow.add_edge("send_email", "log_engagement")
        workflow.add_edge("log_engagement", END)

        # Set entry point
        workflow.set_entry_point("generate_email")

        return workflow.compile()

    def _generate_email(self, state: EngagementState) -> EngagementState:
        """Generate personalized email content using AI"""
        lead_data = state["lead_data"]
        email_type = state["email_type"]

        # Email templates and prompts
        email_prompts = {
            "welcome_qualified": f"""
            Write a professional welcome email for a qualified lead in electronics manufacturing.

            Lead Information:
            - Name: {lead_data.get('full_name')}
            - Company: {lead_data.get('company_name')}
            - Interest: {lead_data.get('interest_category')}
            - Budget: ${lead_data.get('estimated_budget'):,}

            The email should:
            1. Welcome them personally
            2. Acknowledge their interest in {lead_data.get('interest_category')}
            3. Provide a link to our product catalog
            4. Invite them to schedule a consultation
            5. Be professional yet warm

            Include these action items:
            - Link to product catalog: [CATALOG_LINK]
            - Schedule consultation: [CONSULTATION_LINK]
            - Direct contact: sales@electronicsmanufacturing.com

            Subject line should be engaging and personal.
            """,

            "nurture": f"""
            Write a nurturing email for a lead that needs more time.

            Lead Information:
            - Name: {lead_data.get('full_name')}
            - Company: {lead_data.get('company_name')}
            - Timeline: {lead_data.get('purchase_timeline')}

            The email should:
            1. Thank them for their interest
            2. Provide educational content about electronics manufacturing
            3. Offer to stay in touch for their timeline
            4. Include valuable resources
            5. Be helpful, not pushy

            Include:
            - Educational resources
            - Industry insights
            - Future consultation option
            """,

            "unqualified_thankyou": f"""
            Write a polite thank you email for an unqualified lead.

            Lead Information:
            - Name: {lead_data.get('full_name')}
            - Company: {lead_data.get('company_name')}

            The email should:
            1. Thank them for their inquiry
            2. Let them know we'll keep their information for future opportunities
            3. Provide general contact information
            4. Be courteous and professional
            5. Leave door open for future contact
            """,

            "quote_ready": f"""
            Write an email notifying that their quote is ready.

            Lead Information:
            - Name: {lead_data.get('full_name')}
            - Company: {lead_data.get('company_name')}

            The email should:
            1. Inform them their quote is ready
            2. Provide quote access link
            3. Highlight key benefits
            4. Include next steps
            5. Offer to discuss the quote

            Include:
            - Quote access link: [QUOTE_LINK]
            - Contact for questions
            - Validity period
            """
        }

        prompt = email_prompts.get(email_type, email_prompts["welcome_qualified"])

        response = self.llm.invoke(f"""
        {prompt}

        Return the response in this format:
        SUBJECT: [email subject line]
        BODY: [email body content]
        """)

        content = response.content

        # Parse subject and body
        lines = content.split('\n')
        subject = ""
        body = ""
        body_started = False

        for line in lines:
            if line.startswith('SUBJECT:'):
                subject = line.replace('SUBJECT:', '').strip()
            elif line.startswith('BODY:'):
                body_started = True
                body = line.replace('BODY:', '').strip()
            elif body_started:
                body += '\n' + line

        state["email_subject"] = subject
        state["email_content"] = body
        state["messages"] = [{"role": "assistant", "content": content}]

        return state

    def _send_email(self, state: EngagementState) -> EngagementState:
        """Send email to the lead"""
        lead_data = state["lead_data"]

        try:
            # Email configuration
            smtp_server = APP_CONFIG['email_settings']['smtp_server']
            smtp_port = APP_CONFIG['email_settings']['smtp_port']
            sender_email = APP_CONFIG['email_settings']['email']
            sender_password = APP_CONFIG['email_settings']['password']

            # Create message
            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = lead_data.get('email')
            message["Subject"] = state["email_subject"]

            # Add body to email
            body = state["email_content"]
            # Replace placeholders with actual links (in real implementation)
            body = body.replace('[CATALOG_LINK]', 'http://localhost:8501/Product_Selection')
            body = body.replace('[CONSULTATION_LINK]', 'http://localhost:8501/Quote_Management')
            body = body.replace('[QUOTE_LINK]', 'http://localhost:8501/Quote_Management')

            message.attach(MIMEText(body, "plain"))

            # Send email (in demo mode, we'll just log it)
            if sender_email and sender_password:
                try:
                    server = smtplib.SMTP(smtp_server, smtp_port)
                    server.starttls()
                    server.login(sender_email, sender_password)
                    text = message.as_string()
                    server.sendmail(sender_email, lead_data.get('email'), text)
                    server.quit()
                    state["sent_status"] = True
                except Exception as e:
                    print(f"Email sending failed: {e}")
                    state["sent_status"] = False
            else:
                # Demo mode - just log the email
                print(f"\n=== EMAIL SENT (DEMO MODE) ===")
                print(f"To: {lead_data.get('email')}")
                print(f"Subject: {state['email_subject']}")
                print(f"Body:\n{body}")
                print("===============================\n")
                state["sent_status"] = True

        except Exception as e:
            print(f"Error sending email: {e}")
            state["sent_status"] = False

        return state

    def _log_engagement(self, state: EngagementState) -> EngagementState:
        """Log the engagement activity"""
        # In a real system, you would log this to a database
        lead_data = state["lead_data"]

        engagement_log = {
            "lead_id": lead_data["lead_id"],
            "email_type": state["email_type"],
            "sent_status": state["sent_status"],
            "timestamp": "now",  # Would use actual timestamp
            "subject": state["email_subject"]
        }

        # For demo, just print the log
        print(f"Engagement logged: {engagement_log}")

        return state

    def send_engagement_email(self, lead_data: Dict, email_type: str) -> Dict:
        """Main method to send engagement email"""
        initial_state = EngagementState(
            lead_data=lead_data,
            email_type=email_type,
            email_content="",
            email_subject="",
            sent_status=False,
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "email_sent": result["sent_status"],
            "subject": result["email_subject"],
            "content": result["email_content"]
        }

    def auto_engage_lead(self, lead_id: str, qualification_result: Dict):
        """Automatically engage lead based on qualification results"""
        lead_data = self.db_manager.get_lead(lead_id)
        if not lead_data:
            return

        lead_data["lead_id"] = lead_id
        status = qualification_result["qualification_status"]

        # Determine email type based on status
        email_type_mapping = {
            "qualified": "welcome_qualified",
            "nurture": "nurture", 
            "unqualified": "unqualified_thankyou"
        }

        email_type = email_type_mapping.get(status, "nurture")

        return self.send_engagement_email(lead_data, email_type)

# Initialize the agent
engagement_agent = EngagementAgent()












# """
# Lead Engagement Agent using LangGraph and Azure OpenAI
# Autonomous email engagement based on lead status
# """

# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from typing import Dict, List
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG
# from data.database_manager import DatabaseManager
# import json

# class EngagementState(TypedDict):
#     lead_data: Dict
#     email_type: str
#     email_content: str
#     email_subject: str
#     sent_status: bool
#     messages: Annotated[list, add_messages]

# class EngagementAgent:
#     def __init__(self):
#         self.llm = AzureOpenAI(
#             api_key=APP_CONFIG['azure_openai_api_key'],
#             azure_endpoint=APP_CONFIG['azure_openai_endpoint'],
#             api_version="2024-10-21"
#         )
#         self.deployment_name = APP_CONFIG['azure_openai_deployment_name']
#         self.db_manager = DatabaseManager()
#         self.graph = self._build_graph()

#     def _build_graph(self):
#         """Build the engagement workflow graph"""
#         workflow = StateGraph(EngagementState)
        
#         # Add nodes
#         workflow.add_node("generate_email", self._generate_email)
#         workflow.add_node("send_email", self._send_email)
#         workflow.add_node("log_engagement", self._log_engagement)
        
#         # Add edges
#         workflow.add_edge("generate_email", "send_email")
#         workflow.add_edge("send_email", "log_engagement")
#         workflow.add_edge("log_engagement", END)
        
#         # Set entry point
#         workflow.set_entry_point("generate_email")
        
#         return workflow.compile()

#     def _generate_email(self, state: EngagementState) -> EngagementState:
#         """Generate personalized email content using AI"""
#         lead_data = state["lead_data"]
#         email_type = state["email_type"]
        
#         # Email templates and prompts
#         email_prompts = {
#             "welcome_qualified": f"""
# Write a professional welcome email for a qualified lead in electronics manufacturing.

# Lead Information:
# - Name: {lead_data.get('full_name')}
# - Company: {lead_data.get('company_name')}
# - Interest: {lead_data.get('interest_category')}
# - Budget: ${lead_data.get('estimated_budget'):,}

# The email should:
# 1. Welcome them personally
# 2. Acknowledge their interest in {lead_data.get('interest_category')}
# 3. Provide a link to our product catalog
# 4. Invite them to schedule a consultation
# 5. Be professional yet warm

# Include these action items:
# - Link to product catalog: [CATALOG_LINK]
# - Schedule consultation: [CONSULTATION_LINK]
# - Direct contact: sales@electronicsmanufacturing.com

# Subject line should be engaging and personal.
# """,
            
#             "nurture": f"""
# Write a nurturing email for a lead that needs more time.

# Lead Information:
# - Name: {lead_data.get('full_name')}
# - Company: {lead_data.get('company_name')}
# - Timeline: {lead_data.get('purchase_timeline')}

# The email should:
# 1. Thank them for their interest
# 2. Provide educational content about electronics manufacturing
# 3. Offer to stay in touch for their timeline
# 4. Include valuable resources
# 5. Be helpful, not pushy

# Include:
# - Educational resources
# - Industry insights
# - Future consultation option
# """,
            
#             "unqualified_thankyou": f"""
# Write a polite thank you email for an unqualified lead.

# Lead Information:
# - Name: {lead_data.get('full_name')}
# - Company: {lead_data.get('company_name')}

# The email should:
# 1. Thank them for their inquiry
# 2. Let them know we'll keep their information for future opportunities
# 3. Provide general contact information
# 4. Be courteous and professional
# 5. Leave door open for future contact
# """,
            
#             "quote_ready": f"""
# Write an email notifying that their quote is ready.

# Lead Information:
# - Name: {lead_data.get('full_name')}
# - Company: {lead_data.get('company_name')}

# The email should:
# 1. Inform them their quote is ready
# 2. Provide quote access link
# 3. Highlight key benefits
# 4. Include next steps
# 5. Offer to discuss the quote

# Include:
# - Quote access link: [QUOTE_LINK]
# - Contact for questions
# - Validity period
# """
#         }
        
#         prompt = email_prompts.get(email_type, email_prompts["welcome_qualified"])
        
#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": f"""
# {prompt}

# Return the response in this format:
# SUBJECT: [email subject line]
# BODY: [email body content]
# """}],
#             temperature=0.3
#         )
        
#         content = response.choices[0].message.content
        
#         # Parse subject and body
#         lines = content.split('\n')
#         subject = ""
#         body = ""
#         body_started = False
        
#         for line in lines:
#             if line.startswith('SUBJECT:'):
#                 subject = line.replace('SUBJECT:', '').strip()
#             elif line.startswith('BODY:'):
#                 body_started = True
#                 body = line.replace('BODY:', '').strip()
#             elif body_started:
#                 body += '\n' + line
        
#         state["email_subject"] = subject
#         state["email_content"] = body
#         state["messages"] = [{"role": "assistant", "content": content}]
        
#         return state

#     def _send_email(self, state: EngagementState) -> EngagementState:
#         """Send email to the lead"""
#         lead_data = state["lead_data"]
        
#         try:
#             # Email configuration
#             smtp_server = APP_CONFIG['email_settings']['smtp_server']
#             smtp_port = APP_CONFIG['email_settings']['smtp_port']
#             sender_email = APP_CONFIG['email_settings']['email']
#             sender_password = APP_CONFIG['email_settings']['password']
            
#             # Create message
#             message = MIMEMultipart()
#             message["From"] = sender_email
#             message["To"] = lead_data.get('email')
#             message["Subject"] = state["email_subject"]
            
#             # Add body to email
#             body = state["email_content"]
            
#             # Replace placeholders with actual links (in real implementation)
#             body = body.replace('[CATALOG_LINK]', 'http://localhost:8501/Product_Selection')
#             body = body.replace('[CONSULTATION_LINK]', 'http://localhost:8501/Quote_Management')
#             body = body.replace('[QUOTE_LINK]', 'http://localhost:8501/Quote_Management')
            
#             message.attach(MIMEText(body, "plain"))
            
#             # Send email (in demo mode, we'll just log it)
#             if sender_email and sender_password:
#                 try:
#                     server = smtplib.SMTP(smtp_server, smtp_port)
#                     server.starttls()
#                     server.login(sender_email, sender_password)
#                     text = message.as_string()
#                     server.sendmail(sender_email, lead_data.get('email'), text)
#                     server.quit()
#                     state["sent_status"] = True
#                 except Exception as e:
#                     print(f"Email sending failed: {e}")
#                     state["sent_status"] = False
#             else:
#                 # Demo mode - just log the email
#                 print(f"\n=== EMAIL SENT (DEMO MODE) ===")
#                 print(f"To: {lead_data.get('email')}")
#                 print(f"Subject: {state['email_subject']}")
#                 print(f"Body:\n{body}")
#                 print("===============================\n")
#                 state["sent_status"] = True
                
#         except Exception as e:
#             print(f"Error sending email: {e}")
#             state["sent_status"] = False
        
#         return state

#     def _log_engagement(self, state: EngagementState) -> EngagementState:
#         """Log the engagement activity"""
#         # In a real system, you would log this to a database
#         lead_data = state["lead_data"]
        
#         engagement_log = {
#             "lead_id": lead_data["lead_id"],
#             "email_type": state["email_type"],
#             "sent_status": state["sent_status"],
#             "timestamp": "now",  # Would use actual timestamp
#             "subject": state["email_subject"]
#         }
        
#         # For demo, just print the log
#         print(f"Engagement logged: {engagement_log}")
        
#         return state

#     def send_engagement_email(self, lead_data: Dict, email_type: str) -> Dict:
#         """Main method to send engagement email"""
#         initial_state = EngagementState(
#             lead_data=lead_data,
#             email_type=email_type,
#             email_content="",
#             email_subject="",
#             sent_status=False,
#             messages=[]
#         )
        
#         result = self.graph.invoke(initial_state)
        
#         return {
#             "email_sent": result["sent_status"],
#             "subject": result["email_subject"],
#             "content": result["email_content"]
#         }

#     def auto_engage_lead(self, lead_id: str, qualification_result: Dict):
#         """Automatically engage lead based on qualification results"""
#         lead_data = self.db_manager.get_lead(lead_id)
#         if not lead_data:
#             return
        
#         lead_data["lead_id"] = lead_id
#         status = qualification_result["qualification_status"]
        
#         # Determine email type based on status
#         email_type_mapping = {
#             "qualified": "welcome_qualified",
#             "nurture": "nurture",
#             "unqualified": "unqualified_thankyou"
#         }
        
#         email_type = email_type_mapping.get(status, "nurture")
#         return self.send_engagement_email(lead_data, email_type)

# # Initialize the agent
# engagement_agent = EngagementAgent()
