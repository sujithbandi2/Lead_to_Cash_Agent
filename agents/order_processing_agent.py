"""
Order Processing Agent using LangGraph and Groq
Autonomous order management and processing
"""
from typing import Dict, List
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG
from data.database_manager import DatabaseManager

class OrderState(TypedDict):
    quote_id: str
    order_data: Dict
    order_id: str
    processing_status: str
    messages: Annotated[list, add_messages]

class OrderProcessingAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the order processing workflow graph"""
        workflow = StateGraph(OrderState)

        workflow.add_node("validate_quote", self._validate_quote)
        workflow.add_node("create_order", self._create_order)
        workflow.add_node("schedule_production", self._schedule_production)
        workflow.add_node("update_status", self._update_status)

        workflow.add_edge("validate_quote", "create_order")
        workflow.add_edge("create_order", "schedule_production")
        workflow.add_edge("schedule_production", "update_status")
        workflow.add_edge("update_status", END)

        workflow.set_entry_point("validate_quote")
        return workflow.compile()

    def _validate_quote(self, state: OrderState) -> OrderState:
        """Validate quote before order creation"""
        quote_id = state["quote_id"]
        quote = self.db_manager.get_quote(quote_id)

        if not quote:
            state["processing_status"] = "error"
            return state

        # Check if quote is still valid
        if datetime.now() > quote['valid_until']:
            state["processing_status"] = "expired"
            return state

        state["order_data"] = quote
        state["processing_status"] = "validated"
        return state

    def _create_order(self, state: OrderState) -> OrderState:
        """Create order from validated quote"""
        quote_data = state["order_data"]

        order_data = {
            'quote_id': state["quote_id"],
            'lead_id': quote_data['lead_id'],
            'total_amount': quote_data['total']
        }

        order_id = self.db_manager.create_order(order_data)
        state["order_id"] = order_id
        state["processing_status"] = "created"

        return state

    def _schedule_production(self, state: OrderState) -> OrderState:
        """Schedule production based on order requirements"""
        # In a real system, this would integrate with production planning
        order_data = state["order_data"]

        # AI-assisted production scheduling
        prompt = f"""
        You are a production scheduler for an electronics manufacturing company.

        Order Details:
        - Products: {order_data.get('products', [])}
        - Total Value: ${order_data.get('total', 0):,.2f}

        Determine:
        1. Estimated production time (in days)
        2. Priority level (High/Medium/Low)
        3. Resource requirements
        4. Potential bottlenecks

        Return in format:
        PRODUCTION_DAYS: [number]
        PRIORITY: [High/Medium/Low]
        RESOURCE_NOTES: [brief notes]
        """

        response = self.llm.invoke(prompt)

        # Update order with production schedule
        self.db_manager.update_order_status(
            order_id=state["order_id"],
            status="in_production"
        )

        state["processing_status"] = "scheduled"
        return state

    def _update_status(self, state: OrderState) -> OrderState:
        """Update final order status"""
        state["processing_status"] = "completed"
        return state

    def process_order(self, quote_id: str) -> Dict:
        """Main method to process an order"""
        initial_state = OrderState(
            quote_id=quote_id,
            order_data={},
            order_id="",
            processing_status="pending",
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "order_id": result["order_id"],
            "status": result["processing_status"]
        }

order_processing_agent = OrderProcessingAgent()









# """
# Order Processing Agent using LangGraph and Azure OpenAI
# Autonomous order management and processing
# """

# from typing import Dict, List
# from datetime import datetime, timedelta
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG
# from data.database_manager import DatabaseManager

# class OrderState(TypedDict):
#     quote_id: str
#     order_data: Dict
#     order_id: str
#     processing_status: str
#     messages: Annotated[list, add_messages]

# class OrderProcessingAgent:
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
#         """Build the order processing workflow graph"""
#         workflow = StateGraph(OrderState)
#         workflow.add_node("validate_quote", self._validate_quote)
#         workflow.add_node("create_order", self._create_order)
#         workflow.add_node("schedule_production", self._schedule_production)
#         workflow.add_node("update_status", self._update_status)
#         workflow.add_edge("validate_quote", "create_order")
#         workflow.add_edge("create_order", "schedule_production")
#         workflow.add_edge("schedule_production", "update_status")
#         workflow.add_edge("update_status", END)
#         workflow.set_entry_point("validate_quote")
#         return workflow.compile()

#     def _validate_quote(self, state: OrderState) -> OrderState:
#         """Validate quote before order creation"""
#         quote_id = state["quote_id"]
#         quote = self.db_manager.get_quote(quote_id)
#         if not quote:
#             state["processing_status"] = "error"
#             return state
#         # Check if quote is still valid
#         if datetime.now() > quote['valid_until']:
#             state["processing_status"] = "expired"
#             return state
#         state["order_data"] = quote
#         state["processing_status"] = "validated"
#         return state

#     def _create_order(self, state: OrderState) -> OrderState:
#         """Create order from validated quote"""
#         quote_data = state["order_data"]
#         order_data = {
#             'quote_id': state["quote_id"],
#             'lead_id': quote_data['lead_id'],
#             'total_amount': quote_data['total']
#         }
#         order_id = self.db_manager.create_order(order_data)
#         state["order_id"] = order_id
#         state["processing_status"] = "created"
#         return state

#     def _schedule_production(self, state: OrderState) -> OrderState:
#         """Schedule production based on order requirements"""
#         order_data = state["order_data"]
#         # AI-assisted production scheduling
#         prompt = f"""
# You are a production scheduler for an electronics manufacturing company.

# Order Details:
# - Products: {order_data.get('products', [])}
# - Total Value: ${order_data.get('total', 0):,.2f}

# Determine:
# 1. Estimated production time (in days)
# 2. Priority level (High/Medium/Low)
# 3. Resource requirements
# 4. Potential bottlenecks

# Return in format:
# PRODUCTION_DAYS: [number]
# PRIORITY: [High/Medium/Low]
# RESOURCE_NOTES: [brief notes]
# """
#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
#         # (Optionally parse response here if needed)
#         self.db_manager.update_order_status(
#             order_id=state["order_id"],
#             status="in_production"
#         )
#         state["processing_status"] = "scheduled"
#         return state

#     def _update_status(self, state: OrderState) -> OrderState:
#         """Update final order status"""
#         state["processing_status"] = "completed"
#         return state

#     def process_order(self, quote_id: str) -> Dict:
#         """Main method to process an order"""
#         initial_state = OrderState(
#             quote_id=quote_id,
#             order_data={},
#             order_id="",
#             processing_status="pending",
#             messages=[]
#         )
#         result = self.graph.invoke(initial_state)
#         return {
#             "order_id": result["order_id"],
#             "status": result["processing_status"]
#         }

# order_processing_agent = OrderProcessingAgent()
