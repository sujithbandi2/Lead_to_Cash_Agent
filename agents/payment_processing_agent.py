"""
Payment Processing Agent using LangGraph and Groq
Autonomous payment tracking and processing
"""
from typing import Dict
from datetime import datetime
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG
from data.database_manager import DatabaseManager
import pandas as pd
import uuid

class PaymentState(TypedDict):
    invoice_id: str
    payment_data: Dict
    payment_id: str
    processing_status: str
    messages: Annotated[list, add_messages]

class PaymentProcessingAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the payment processing workflow graph"""
        workflow = StateGraph(PaymentState)

        workflow.add_node("validate_payment", self._validate_payment)
        workflow.add_node("process_payment", self._process_payment)
        workflow.add_node("update_records", self._update_records)
        workflow.add_node("send_confirmation", self._send_confirmation)

        workflow.add_edge("validate_payment", "process_payment")
        workflow.add_edge("process_payment", "update_records")
        workflow.add_edge("update_records", "send_confirmation")
        workflow.add_edge("send_confirmation", END)

        workflow.set_entry_point("validate_payment")
        return workflow.compile()

    def _validate_payment(self, state: PaymentState) -> PaymentState:
        """Validate payment request"""
        # In real system, would validate with payment processor
        state["processing_status"] = "validated"
        return state

    def _process_payment(self, state: PaymentState) -> PaymentState:
        """Process the payment"""
        payment_data = state["payment_data"]

        # Simulate payment processing
        payment_id = str(uuid.uuid4())[:12]
        transaction_id = f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}"

        state["payment_id"] = payment_id
        state["payment_data"]["transaction_id"] = transaction_id
        state["processing_status"] = "processed"

        return state

    def _update_records(self, state: PaymentState) -> PaymentState:
        """Update payment records"""
        payment_data = state["payment_data"]

        # Save payment record
        df = self.db_manager._read_excel('payments')
        new_row = {
            'payment_id': state["payment_id"],
            'invoice_id': state["invoice_id"],
            'payment_date': datetime.now(),
            'amount': payment_data['amount'],
            'method': payment_data['method'],
            'status': 'completed',
            'transaction_id': payment_data['transaction_id']
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        self.db_manager._write_excel('payments', df)

        # Update invoice status
        invoices_df = self.db_manager._read_excel('invoices')
        mask = invoices_df['invoice_id'] == state["invoice_id"]
        if mask.any():
            invoices_df.loc[mask, 'status'] = 'paid'
            self.db_manager._write_excel('invoices', invoices_df)

        return state

    def _send_confirmation(self, state: PaymentState) -> PaymentState:
        """Send payment confirmation"""
        print(f"Payment confirmation sent for {state['payment_id']}")
        return state

    def process_payment(self, invoice_id: str, payment_data: Dict) -> Dict:
        """Main method to process payment"""
        initial_state = PaymentState(
            invoice_id=invoice_id,
            payment_data=payment_data,
            payment_id="",
            processing_status="pending",
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "payment_id": result["payment_id"],
            "status": result["processing_status"]
        }

payment_processing_agent = PaymentProcessingAgent()









# """
# Payment Processing Agent using LangGraph and Azure OpenAI
# Autonomous payment tracking and processing
# """

# from typing import Dict
# from datetime import datetime
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG
# from data.database_manager import DatabaseManager
# import pandas as pd
# import uuid

# class PaymentState(TypedDict):
#     invoice_id: str
#     payment_data: Dict
#     payment_id: str
#     processing_status: str
#     messages: Annotated[list, add_messages]

# class PaymentProcessingAgent:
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
#         """Build the payment processing workflow graph"""
#         workflow = StateGraph(PaymentState)
#         workflow.add_node("validate_payment", self._validate_payment)
#         workflow.add_node("process_payment", self._process_payment)
#         workflow.add_node("update_records", self._update_records)
#         workflow.add_node("send_confirmation", self._send_confirmation)
#         workflow.add_edge("validate_payment", "process_payment")
#         workflow.add_edge("process_payment", "update_records")
#         workflow.add_edge("update_records", "send_confirmation")
#         workflow.add_edge("send_confirmation", END)
#         workflow.set_entry_point("validate_payment")
#         return workflow.compile()

#     def _validate_payment(self, state: PaymentState) -> PaymentState:
#         """Validate payment request"""
#         # In real system, would validate with payment processor
#         state["processing_status"] = "validated"
#         return state

#     def _process_payment(self, state: PaymentState) -> PaymentState:
#         """Process the payment"""
#         payment_data = state["payment_data"]
#         # Simulate payment processing
#         payment_id = str(uuid.uuid4())[:12]
#         transaction_id = f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}"
#         state["payment_id"] = payment_id
#         state["payment_data"]["transaction_id"] = transaction_id
#         state["processing_status"] = "processed"
#         return state

#     def _update_records(self, state: PaymentState) -> PaymentState:
#         """Update payment records"""
#         payment_data = state["payment_data"]
#         # Save payment record
#         df = self.db_manager._read_excel('payments')
#         new_row = {
#             'payment_id': state["payment_id"],
#             'invoice_id': state["invoice_id"],
#             'payment_date': datetime.now(),
#             'amount': payment_data['amount'],
#             'method': payment_data['method'],
#             'status': 'completed',
#             'transaction_id': payment_data['transaction_id']
#         }
#         df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
#         self.db_manager._write_excel('payments', df)
#         # Update invoice status
#         invoices_df = self.db_manager._read_excel('invoices')
#         mask = invoices_df['invoice_id'] == state["invoice_id"]
#         if mask.any():
#             invoices_df.loc[mask, 'status'] = 'paid'
#             self.db_manager._write_excel('invoices', invoices_df)
#         return state

#     def _send_confirmation(self, state: PaymentState) -> PaymentState:
#         """Send payment confirmation"""
#         print(f"Payment confirmation sent for {state['payment_id']}")
#         return state

#     def process_payment(self, invoice_id: str, payment_data: Dict) -> Dict:
#         """Main method to process payment"""
#         initial_state = PaymentState(
#             invoice_id=invoice_id,
#             payment_data=payment_data,
#             payment_id="",
#             processing_status="pending",
#             messages=[]
#         )
#         result = self.graph.invoke(initial_state)
#         return {
#             "payment_id": result["payment_id"],
#             "status": result["processing_status"]
#         }

# payment_processing_agent = PaymentProcessingAgent()
