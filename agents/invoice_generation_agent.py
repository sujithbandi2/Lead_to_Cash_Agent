"""
Invoice Generation Agent using LangGraph and Groq
Autonomous invoice creation and PDF generation
"""
from typing import Dict
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG
from data.database_manager import DatabaseManager
from utils.pdf_utils import generate_invoice_pdf
import pandas as pd

class InvoiceState(TypedDict):
    order_id: str
    invoice_data: Dict
    invoice_id: str
    pdf_path: str
    messages: Annotated[list, add_messages]

class InvoiceGenerationAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the invoice generation workflow graph"""
        workflow = StateGraph(InvoiceState)

        workflow.add_node("prepare_invoice_data", self._prepare_invoice_data)
        workflow.add_node("generate_pdf", self._generate_pdf)
        workflow.add_node("save_invoice", self._save_invoice)
        workflow.add_node("send_notification", self._send_notification)

        workflow.add_edge("prepare_invoice_data", "generate_pdf")
        workflow.add_edge("generate_pdf", "save_invoice")
        workflow.add_edge("save_invoice", "send_notification")
        workflow.add_edge("send_notification", END)

        workflow.set_entry_point("prepare_invoice_data")
        return workflow.compile()

    def _prepare_invoice_data(self, state: InvoiceState) -> InvoiceState:
        """Prepare invoice data from order"""
        order_id = state["order_id"]
        order = self.db_manager.get_order(order_id)

        if not order:
            return state

        # Get quote details
        quote = self.db_manager.get_quote(order['quote_id'])
        lead = self.db_manager.get_lead(order['lead_id'])

        invoice_data = {
            'order_id': order_id,
            'customer': {
                'name': lead['full_name'],
                'company': lead['company_name'],
                'email': lead['email']
            },
            'items': quote['products'],
            'subtotal': quote['subtotal'],
            'discount': quote['discount'],
            'tax': quote['tax'],
            'total': quote['total'],
            'invoice_date': datetime.now(),
            'due_date': datetime.now() + timedelta(days=30)
        }

        state["invoice_data"] = invoice_data
        return state

    def _generate_pdf(self, state: InvoiceState) -> InvoiceState:
        """Generate PDF invoice"""
        invoice_data = state["invoice_data"]

        # Generate invoice number
        invoice_id = f"INV{datetime.now().strftime('%Y%m%d')}{len(self.db_manager._read_excel('invoices'))+1:03d}"

        # Generate PDF (using utility function)
        pdf_path = generate_invoice_pdf(invoice_id, invoice_data)

        state["invoice_id"] = invoice_id
        state["pdf_path"] = pdf_path
        return state

    def _save_invoice(self, state: InvoiceState) -> InvoiceState:
        """Save invoice to database"""
        invoice_data = state["invoice_data"]

        # Save to database
        df = self.db_manager._read_excel('invoices')
        new_row = {
            'invoice_id': state["invoice_id"],
            'order_id': state["order_id"],
            'invoice_date': invoice_data['invoice_date'],
            'due_date': invoice_data['due_date'],
            'amount': invoice_data['total'],
            'status': 'pending',
            'pdf_path': state["pdf_path"]
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        self.db_manager._write_excel('invoices', df)

        return state

    def _send_notification(self, state: InvoiceState) -> InvoiceState:
        """Send invoice notification"""
        # In real implementation, would send email with PDF attachment
        print(f"Invoice {state['invoice_id']} generated and sent to customer")
        return state

    def generate_invoice(self, order_id: str) -> Dict:
        """Main method to generate invoice"""
        initial_state = InvoiceState(
            order_id=order_id,
            invoice_data={},
            invoice_id="",
            pdf_path="",
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "invoice_id": result["invoice_id"],
            "pdf_path": result["pdf_path"]
        }

invoice_generation_agent = InvoiceGenerationAgent()










# """
# Invoice Generation Agent using LangGraph and Azure OpenAI
# Autonomous invoice creation and PDF generation
# """

# from typing import Dict
# from datetime import datetime, timedelta
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG
# from data.database_manager import DatabaseManager
# from utils.pdf_utils import generate_invoice_pdf
# import pandas as pd

# class InvoiceState(TypedDict):
#     order_id: str
#     invoice_data: Dict
#     invoice_id: str
#     pdf_path: str
#     messages: Annotated[list, add_messages]

# class InvoiceGenerationAgent:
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
#         """Build the invoice generation workflow graph"""
#         workflow = StateGraph(InvoiceState)
        
#         workflow.add_node("prepare_invoice_data", self._prepare_invoice_data)
#         workflow.add_node("generate_pdf", self._generate_pdf)
#         workflow.add_node("save_invoice", self._save_invoice)
#         workflow.add_node("send_notification", self._send_notification)
        
#         workflow.add_edge("prepare_invoice_data", "generate_pdf")
#         workflow.add_edge("generate_pdf", "save_invoice")
#         workflow.add_edge("save_invoice", "send_notification")
#         workflow.add_edge("send_notification", END)
        
#         workflow.set_entry_point("prepare_invoice_data")
        
#         return workflow.compile()

#     def _prepare_invoice_data(self, state: InvoiceState) -> InvoiceState:
#         """Prepare invoice data from order"""
#         order_id = state["order_id"]
#         order = self.db_manager.get_order(order_id)
        
#         if not order:
#             return state
        
#         # Get quote details
#         quote = self.db_manager.get_quote(order['quote_id'])
#         lead = self.db_manager.get_lead(order['lead_id'])
        
#         invoice_data = {
#             'order_id': order_id,
#             'customer': {
#                 'name': lead['full_name'],
#                 'company': lead['company_name'],
#                 'email': lead['email']
#             },
#             'items': quote['products'],
#             'subtotal': quote['subtotal'],
#             'discount': quote['discount'],
#             'tax': quote['tax'],
#             'total': quote['total'],
#             'invoice_date': datetime.now(),
#             'due_date': datetime.now() + timedelta(days=30)
#         }
        
#         state["invoice_data"] = invoice_data
#         return state

#     def _generate_pdf(self, state: InvoiceState) -> InvoiceState:
#         """Generate PDF invoice"""
#         invoice_data = state["invoice_data"]
        
#         # Generate invoice number
#         invoice_id = f"INV{datetime.now().strftime('%Y%m%d')}{len(self.db_manager._read_excel('invoices'))+1:03d}"
        
#         # Generate PDF (using utility function)
#         pdf_path = generate_invoice_pdf(invoice_id, invoice_data)
        
#         state["invoice_id"] = invoice_id
#         state["pdf_path"] = pdf_path
        
#         return state

#     def _save_invoice(self, state: InvoiceState) -> InvoiceState:
#         """Save invoice to database"""
#         invoice_data = state["invoice_data"]
        
#         # Save to database
#         df = self.db_manager._read_excel('invoices')
#         new_row = {
#             'invoice_id': state["invoice_id"],
#             'order_id': state["order_id"],
#             'invoice_date': invoice_data['invoice_date'],
#             'due_date': invoice_data['due_date'],
#             'amount': invoice_data['total'],
#             'status': 'pending',
#             'pdf_path': state["pdf_path"]
#         }
        
#         df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
#         self.db_manager._write_excel('invoices', df)
        
#         return state

#     def _send_notification(self, state: InvoiceState) -> InvoiceState:
#         """Send invoice notification"""
#         # In real implementation, would send email with PDF attachment
#         print(f"Invoice {state['invoice_id']} generated and sent to customer")
        
#         return state

#     def generate_invoice(self, order_id: str) -> Dict:
#         """Main method to generate invoice"""
#         initial_state = InvoiceState(
#             order_id=order_id,
#             invoice_data={},
#             invoice_id="",
#             pdf_path="",
#             messages=[]
#         )
        
#         result = self.graph.invoke(initial_state)
        
#         return {
#             "invoice_id": result["invoice_id"],
#             "pdf_path": result["pdf_path"]
#         }

# invoice_generation_agent = InvoiceGenerationAgent()
