# """
# Quote Generation Agent using LangGraph and Groq
# Autonomous Configure-Price-Quote (CPQ) system
# """
# from typing import Dict, List
# from datetime import datetime, timedelta
# from langchain_groq import ChatGroq
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG, PRICING_CONFIG
# from data.database_manager import DatabaseManager
# import json

# class QuoteState(TypedDict):
#     lead_id: str
#     selected_products: List[Dict]
#     pricing_analysis: Dict
#     quote_data: Dict
#     quote_id: str
#     messages: Annotated[list, add_messages]

# class QuoteGenerationAgent:
#     def __init__(self):
#         self.llm = ChatGroq(
#             groq_api_key=APP_CONFIG['groq_api_key'],
#             model_name="llama3-70b-8192",
#             temperature=0.1
#         )
#         self.db_manager = DatabaseManager()
#         self.graph = self._build_graph()

#     def _build_graph(self):
#         """Build the quote generation workflow graph"""
#         workflow = StateGraph(QuoteState)

#         # Add nodes
#         workflow.add_node("analyze_requirements", self._analyze_requirements)
#         workflow.add_node("calculate_pricing", self._calculate_pricing)
#         workflow.add_node("generate_quote", self._generate_quote)
#         workflow.add_node("save_quote", self._save_quote)

#         # Add edges
#         workflow.add_edge("analyze_requirements", "calculate_pricing")
#         workflow.add_edge("calculate_pricing", "generate_quote")
#         workflow.add_edge("generate_quote", "save_quote")
#         workflow.add_edge("save_quote", END)

#         # Set entry point
#         workflow.set_entry_point("analyze_requirements")

#         return workflow.compile()

#     def _analyze_requirements(self, state: QuoteState) -> QuoteState:
#         """Analyze customer requirements using AI"""
#         lead_id = state["lead_id"]
#         selected_products = state["selected_products"]

#         lead_data = self.db_manager.get_lead(lead_id)

#         # Prepare analysis prompt
#         products_info = "\n".join([
#             f"- {p['name']}: {p['quantity']} units at ${p['base_price']}/unit"
#             for p in selected_products
#         ])

#         prompt = f"""
#         You are an expert pricing analyst for an electronics manufacturing company.

#         Customer Profile:
#         - Company: {lead_data.get('company_name')}
#         - Budget: ${lead_data.get('estimated_budget'):,}
#         - Timeline: {lead_data.get('purchase_timeline')}

#         Selected Products:
#         {products_info}

#         Analyze this quote request and provide recommendations:
#         1. Volume discount eligibility
#         2. Customer segment classification (Enterprise/Mid-market/Small)
#         3. Competitive pricing strategy
#         4. Payment terms recommendation
#         5. Risk assessment

#         Consider:
#         - Current volume discounts: {json.dumps(PRICING_CONFIG['volume_discounts'])}
#         - Payment terms available: {json.dumps(PRICING_CONFIG['payment_terms'])}
#         - Tax rate: {PRICING_CONFIG['tax_rate']*100}%

#         Provide analysis in structured format:
#         CUSTOMER_SEGMENT: [Enterprise/Mid-market/Small]
#         VOLUME_DISCOUNT: [percentage as decimal, e.g., 0.10 for 10%]
#         RECOMMENDED_PAYMENT_TERMS: [immediate/30_days/60_days]
#         RISK_LEVEL: [Low/Medium/High]
#         PRICING_STRATEGY: [competitive/premium/value]
#         REASONING: [detailed reasoning]
#         """

#         response = self.llm.invoke(prompt)
#         analysis = response.content

#         # Parse the AI response
#         pricing_analysis = self._parse_pricing_analysis(analysis)

#         state["pricing_analysis"] = pricing_analysis
#         state["messages"] = [{"role": "assistant", "content": analysis}]

#         return state

#     def _parse_pricing_analysis(self, analysis: str) -> Dict:
#         """Parse AI pricing analysis"""
#         result = {
#             'customer_segment': 'Mid-market',
#             'volume_discount': 0.0,
#             'payment_terms': '30_days',
#             'risk_level': 'Medium',
#             'pricing_strategy': 'competitive',
#             'reasoning': analysis
#         }

#         lines = analysis.split('\n')
#         for line in lines:
#             if 'CUSTOMER_SEGMENT:' in line:
#                 result['customer_segment'] = line.split(':')[1].strip()
#             elif 'VOLUME_DISCOUNT:' in line:
#                 try:
#                     result['volume_discount'] = float(line.split(':')[1].strip())
#                 except:
#                     result['volume_discount'] = 0.0
#             elif 'RECOMMENDED_PAYMENT_TERMS:' in line:
#                 result['payment_terms'] = line.split(':')[1].strip()
#             elif 'RISK_LEVEL:' in line:
#                 result['risk_level'] = line.split(':')[1].strip()
#             elif 'PRICING_STRATEGY:' in line:
#                 result['pricing_strategy'] = line.split(':')[1].strip()

#         return result

#     def _calculate_pricing(self, state: QuoteState) -> QuoteState:
#         """Calculate detailed pricing"""
#         selected_products = state["selected_products"]
#         pricing_analysis = state["pricing_analysis"]

#         # Calculate base pricing
#         line_items = []
#         subtotal = 0

#         for product in selected_products:
#             quantity = product['quantity']
#             unit_price = product['base_price']
#             line_total = quantity * unit_price

#             line_items.append({
#                 'product_id': product['product_id'],
#                 'name': product['name'],
#                 'quantity': quantity,
#                 'unit_price': unit_price,
#                 'line_total': line_total
#             })

#             subtotal += line_total

#         # Apply volume discounts
#         total_quantity = sum(p['quantity'] for p in selected_products)
#         volume_discount_rate = 0

#         for min_qty, discount_rate in sorted(PRICING_CONFIG['volume_discounts'].items()):
#             if total_quantity >= min_qty:
#                 volume_discount_rate = discount_rate

#         # Apply AI-recommended additional discount
#         ai_discount_rate = pricing_analysis.get('volume_discount', 0)
#         total_discount_rate = max(volume_discount_rate, ai_discount_rate)

#         # Calculate final pricing
#         discount_amount = subtotal * total_discount_rate
#         discounted_subtotal = subtotal - discount_amount
#         tax_amount = discounted_subtotal * PRICING_CONFIG['tax_rate']
#         total_amount = discounted_subtotal + tax_amount

#         # Payment terms adjustment
#         # payment_terms = pricing_analysis.get('payment_terms', '30_days')
#         # payment_adjustment = PRICING_CONFIG['payment_terms'][payment_terms]['discount']
#         # if payment_adjustment != 0:
#         #     payment_discount = total_amount * abs(payment_adjustment)
#         #     if payment_adjustment > 0:  # Early payment discount
#         #         total_amount -= payment_discount
#         #     else:  # Late payment penalty
#         #         total_amount += payment_discount

        

#         quote_data = {
#             'line_items': line_items,
#             'subtotal': subtotal,
#             'discount_rate': total_discount_rate,
#             'discount_amount': discount_amount,
#             'discounted_subtotal': discounted_subtotal,
#             'tax_rate': PRICING_CONFIG['tax_rate'],
#             'tax_amount': tax_amount,
#             'total_amount': total_amount,
#             'payment_terms': payment_terms,
#             'valid_until': datetime.now() + timedelta(days=30),
#             'volume_discount_applied': volume_discount_rate,
#             'ai_discount_applied': ai_discount_rate
#         }

#         state["quote_data"] = quote_data
#         return state

#     def _generate_quote(self, state: QuoteState) -> QuoteState:
#         """Generate final quote document"""
#         lead_id = state["lead_id"]
#         quote_data = state["quote_data"]

#         lead_data = self.db_manager.get_lead(lead_id)

#         # Generate quote using AI for professional formatting
#         prompt = f"""
#         Generate a professional quote document for an electronics manufacturing company.

#         Customer Information:
#         - Company: {lead_data.get('company_name')}
#         - Contact: {lead_data.get('full_name')}
#         - Email: {lead_data.get('email')}

#         Quote Details:
#         - Subtotal: ${quote_data['subtotal']:,.2f}
#         - Discount: ${quote_data['discount_amount']:,.2f} ({quote_data['discount_rate']*100:.1f}%)
#         - Tax: ${quote_data['tax_amount']:,.2f} ({quote_data['tax_rate']*100:.1f}%)
#         - Total: ${quote_data['total_amount']:,.2f}
#         - Payment Terms: {quote_data['payment_terms'].replace('_', ' ').title()}
#         - Valid Until: {quote_data['valid_until'].strftime('%Y-%m-%d')}

#         Line Items:
#         {chr(10).join([f"- {item['name']}: {item['quantity']} units × ${item['unit_price']:,.2f} = ${item['line_total']:,.2f}" for item in quote_data['line_items']])}

#         Generate a professional quote summary that includes:
#         1. Executive summary
#         2. Value proposition
#         3. Next steps
#         4. Contact information

#         Keep it concise and professional.
#         """

#         response = self.llm.invoke(prompt)
#         quote_summary = response.content

#         # Add the summary to quote data
#         state["quote_data"]["summary"] = quote_summary

#         return state

#     def _save_quote(self, state: QuoteState) -> QuoteState:
#         """Save quote to database"""
#         lead_id = state["lead_id"]
#         quote_data = state["quote_data"]

#         # Prepare data for database
#         db_quote_data = {
#             'lead_id': lead_id,
#             'products': json.dumps(quote_data['line_items']),
#             'subtotal': quote_data['subtotal'],
#             'discount': quote_data['discount_amount'],
#             'tax': quote_data['tax_amount'],
#             'total': quote_data['total_amount'],
#             'valid_until': quote_data['valid_until']
#         }

#         quote_id = self.db_manager.create_quote(db_quote_data)
#         state["quote_id"] = quote_id

#         return state

#     def generate_quote(self, lead_id: str, selected_products: List[Dict]) -> Dict:
#         """Main method to generate a quote"""
#         initial_state = QuoteState(
#             lead_id=lead_id,
#             selected_products=selected_products,
#             pricing_analysis={},
#             quote_data={},
#             quote_id="",
#             messages=[]
#         )

#         result = self.graph.invoke(initial_state)

#         return {
#             "quote_id": result["quote_id"],
#             "quote_data": result["quote_data"],
#             "pricing_analysis": result["pricing_analysis"]
#         }

#     def get_quote_by_id(self, quote_id: str) -> Dict:
#         """Get quote details by ID"""
#         return self.db_manager.get_quote(quote_id)

# # Initialize the agent
# quote_generation_agent = QuoteGenerationAgent()









from typing import Dict, List
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG, PRICING_CONFIG
from data.database_manager import DatabaseManager
import json


class QuoteState(TypedDict):
    lead_id: str
    selected_products: List[Dict]
    pricing_analysis: Dict
    quote_data: Dict
    quote_id: str
    messages: Annotated[list, add_messages]


class QuoteGenerationAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the quote generation workflow graph"""
        workflow = StateGraph(QuoteState)

        # Add nodes
        workflow.add_node("analyze_requirements", self._analyze_requirements)
        workflow.add_node("calculate_pricing", self._calculate_pricing)
        workflow.add_node("generate_quote", self._generate_quote)
        workflow.add_node("save_quote", self._save_quote)

        # Add edges
        workflow.add_edge("analyze_requirements", "calculate_pricing")
        workflow.add_edge("calculate_pricing", "generate_quote")
        workflow.add_edge("generate_quote", "save_quote")
        workflow.add_edge("save_quote", END)

        # Set entry point
        workflow.set_entry_point("analyze_requirements")

        return workflow.compile()

    def _analyze_requirements(self, state: QuoteState) -> QuoteState:
        """Analyze customer requirements using AI"""
        lead_id = state["lead_id"]
        selected_products = state["selected_products"]

        lead_data = self.db_manager.get_lead(lead_id)

        # Prepare analysis prompt
        products_info = "\n".join([
            f"- {p['name']}: {p['quantity']} units at ${p['base_price']}/unit"
            for p in selected_products
        ])

        prompt = f"""
        You are an expert pricing analyst for an electronics manufacturing company.

        Customer Profile:
        - Company: {lead_data.get('company_name')}
        - Budget: ${lead_data.get('estimated_budget'):,}
        - Timeline: {lead_data.get('purchase_timeline')}

        Selected Products:
        {products_info}

        Analyze this quote request and provide recommendations:
        1. Volume discount eligibility
        2. Customer segment classification (Enterprise/Mid-market/Small)
        3. Competitive pricing strategy
        4. Payment terms recommendation
        5. Risk assessment

        Consider:
        - Current volume discounts: {json.dumps(PRICING_CONFIG['volume_discounts'])}
        - Payment terms available: {json.dumps(PRICING_CONFIG['payment_terms'])}
        - Tax rate: {PRICING_CONFIG['tax_rate']*100}%

        Provide analysis in structured format:
        CUSTOMER_SEGMENT: [Enterprise/Mid-market/Small]
        VOLUME_DISCOUNT: [percentage as decimal, e.g., 0.10 for 10%]
        RECOMMENDED_PAYMENT_TERMS: [immediate/30_days/60_days]
        RISK_LEVEL: [Low/Medium/High]
        PRICING_STRATEGY: [competitive/premium/value]
        REASONING: [detailed reasoning]
        """

        response = self.llm.invoke(prompt)
        analysis = response.content

        # Parse the AI response
        pricing_analysis = self._parse_pricing_analysis(analysis)

        state["pricing_analysis"] = pricing_analysis
        state["messages"] = [{"role": "assistant", "content": analysis}]

        return state

    def _parse_pricing_analysis(self, analysis: str) -> Dict:
        """Parse AI pricing analysis"""
        result = {
            'customer_segment': 'Mid-market',
            'volume_discount': 0.0,
            'payment_terms': '30_days',
            'risk_level': 'Medium',
            'pricing_strategy': 'competitive',
            'reasoning': analysis
        }

        lines = analysis.split('\n')
        for line in lines:
            if 'CUSTOMER_SEGMENT:' in line:
                result['customer_segment'] = line.split(':')[1].strip()
            elif 'VOLUME_DISCOUNT:' in line:
                try:
                    result['volume_discount'] = float(line.split(':')[1].strip())
                except:
                    result['volume_discount'] = 0.0
            elif 'RECOMMENDED_PAYMENT_TERMS:' in line:
                result['payment_terms'] = line.split(':')[1].strip()
            elif 'RISK_LEVEL:' in line:
                result['risk_level'] = line.split(':')[1].strip()
            elif 'PRICING_STRATEGY:' in line:
                result['pricing_strategy'] = line.split(':')[1].strip()

        return result

    def _calculate_pricing(self, state: QuoteState) -> QuoteState:
        """Calculate detailed pricing"""
        selected_products = state["selected_products"]
        pricing_analysis = state["pricing_analysis"]

        # Calculate base pricing
        line_items = []
        subtotal = 0

        for product in selected_products:
            quantity = product['quantity']
            unit_price = product['base_price']
            line_total = quantity * unit_price

            line_items.append({
                'product_id': product['product_id'],
                'name': product['name'],
                'quantity': quantity,
                'unit_price': unit_price,
                'line_total': line_total
            })

            subtotal += line_total

        # Apply volume discounts
        total_quantity = sum(p['quantity'] for p in selected_products)
        volume_discount_rate = 0

        for min_qty, discount_rate in sorted(PRICING_CONFIG['volume_discounts'].items()):
            if total_quantity >= min_qty:
                volume_discount_rate = discount_rate

        # Apply AI-recommended additional discount
        ai_discount_rate = pricing_analysis.get('volume_discount', 0)
        total_discount_rate = max(volume_discount_rate, ai_discount_rate)

        # Calculate final pricing
        discount_amount = subtotal * total_discount_rate
        discounted_subtotal = subtotal - discount_amount
        tax_amount = discounted_subtotal * PRICING_CONFIG['tax_rate']
        total_amount = discounted_subtotal + tax_amount

        # --- Robust Payment Terms Adjustment ---
        raw_payment_terms = pricing_analysis.get('payment_terms', '30_days')

        def normalize_payment_terms(term):
            # Remove asterisks, spaces, lowercase, convert ' ' to '_'
            if not term:
                return '30_days'
            return str(term).strip().replace('*', '').replace(' ', '_').lower()

        payment_terms = normalize_payment_terms(raw_payment_terms)
        if payment_terms not in PRICING_CONFIG['payment_terms']:
            payment_terms = '30_days'  # safe default

        payment_adjustment = PRICING_CONFIG['payment_terms'][payment_terms]['discount']
        if payment_adjustment != 0:
            payment_discount = total_amount * abs(payment_adjustment)
            if payment_adjustment > 0:  # Early payment discount
                total_amount -= payment_discount
            else:  # Late payment penalty
                total_amount += payment_discount
        # --- End Patch ---

        quote_data = {
            'line_items': line_items,
            'subtotal': subtotal,
            'discount_rate': total_discount_rate,
            'discount_amount': discount_amount,
            'discounted_subtotal': discounted_subtotal,
            'tax_rate': PRICING_CONFIG['tax_rate'],
            'tax_amount': tax_amount,
            'total_amount': total_amount,
            'payment_terms': payment_terms,
            'valid_until': datetime.now() + timedelta(days=30),
            'volume_discount_applied': volume_discount_rate,
            'ai_discount_applied': ai_discount_rate
        }

        state["quote_data"] = quote_data
        return state

    def _generate_quote(self, state: QuoteState) -> QuoteState:
        """Generate final quote document"""
        lead_id = state["lead_id"]
        quote_data = state["quote_data"]

        lead_data = self.db_manager.get_lead(lead_id)

        # Generate quote using AI for professional formatting
        prompt = f"""
        Generate a professional quote document for an electronics manufacturing company.

        Customer Information:
        - Company: {lead_data.get('company_name')}
        - Contact: {lead_data.get('full_name')}
        - Email: {lead_data.get('email')}

        Quote Details:
        - Subtotal: ${quote_data['subtotal']:,.2f}
        - Discount: ${quote_data['discount_amount']:,.2f} ({quote_data['discount_rate']*100:.1f}%)
        - Tax: ${quote_data['tax_amount']:,.2f} ({quote_data['tax_rate']*100:.1f}%)
        - Total: ${quote_data['total_amount']:,.2f}
        - Payment Terms: {quote_data['payment_terms'].replace('_', ' ').title()}
        - Valid Until: {quote_data['valid_until'].strftime('%Y-%m-%d')}

        Line Items:
        {chr(10).join([f"- {item['name']}: {item['quantity']} units × ${item['unit_price']:,.2f} = ${item['line_total']:,.2f}" for item in quote_data['line_items']])}

        Generate a professional quote summary that includes:
        1. Executive summary
        2. Value proposition
        3. Next steps
        4. Contact information

        Keep it concise and professional.
        """

        response = self.llm.invoke(prompt)
        quote_summary = response.content

        # Add the summary to quote data
        state["quote_data"]["summary"] = quote_summary

        return state

    def _save_quote(self, state: QuoteState) -> QuoteState:
        """Save quote to database"""
        lead_id = state["lead_id"]
        quote_data = state["quote_data"]

        # Prepare data for database
        db_quote_data = {
            'lead_id': lead_id,
            'products': json.dumps(quote_data['line_items']),
            'subtotal': quote_data['subtotal'],
            'discount': quote_data['discount_amount'],
            'tax': quote_data['tax_amount'],
            'total': quote_data['total_amount'],
            'valid_until': quote_data['valid_until']
        }

        quote_id = self.db_manager.create_quote(db_quote_data)
        state["quote_id"] = quote_id

        return state

    def generate_quote(self, lead_id: str, selected_products: List[Dict]) -> Dict:
        """Main method to generate a quote"""
        initial_state = QuoteState(
            lead_id=lead_id,
            selected_products=selected_products,
            pricing_analysis={},
            quote_data={},
            quote_id="",
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "quote_id": result["quote_id"],
            "quote_data": result["quote_data"],
            "pricing_analysis": result["pricing_analysis"]
        }

    def get_quote_by_id(self, quote_id: str) -> Dict:
        """Get quote details by ID"""
        return self.db_manager.get_quote(quote_id)

# Initialize the agent
quote_generation_agent = QuoteGenerationAgent()












# """
# Quote Generation Agent using LangGraph and Azure OpenAI
# Autonomous Configure-Price-Quote (CPQ) system
# """

# from typing import Dict, List
# from datetime import datetime, timedelta
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG, PRICING_CONFIG
# from data.database_manager import DatabaseManager
# import json

# class QuoteState(TypedDict):
#     lead_id: str
#     selected_products: List[Dict]
#     pricing_analysis: Dict
#     quote_data: Dict
#     quote_id: str
#     messages: Annotated[list, add_messages]

# class QuoteGenerationAgent:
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
#         """Build the quote generation workflow graph"""
#         workflow = StateGraph(QuoteState)
#         # Add nodes
#         workflow.add_node("analyze_requirements", self._analyze_requirements)
#         workflow.add_node("calculate_pricing", self._calculate_pricing)
#         workflow.add_node("generate_quote", self._generate_quote)
#         workflow.add_node("save_quote", self._save_quote)
#         # Add edges
#         workflow.add_edge("analyze_requirements", "calculate_pricing")
#         workflow.add_edge("calculate_pricing", "generate_quote")
#         workflow.add_edge("generate_quote", "save_quote")
#         workflow.add_edge("save_quote", END)
#         # Set entry point
#         workflow.set_entry_point("analyze_requirements")
#         return workflow.compile()

#     def _analyze_requirements(self, state: QuoteState) -> QuoteState:
#         """Analyze customer requirements using AI"""
#         lead_id = state["lead_id"]
#         selected_products = state["selected_products"]
#         lead_data = self.db_manager.get_lead(lead_id)
#         # Prepare analysis prompt
#         products_info = "\n".join([
#             f"- {p['name']}: {p['quantity']} units at ${p['base_price']}/unit"
#             for p in selected_products
#         ])
#         prompt = f"""
# You are an expert pricing analyst for an electronics manufacturing company.

# Customer Profile:
# - Company: {lead_data.get('company_name')}
# - Budget: ${lead_data.get('estimated_budget'):,}
# - Timeline: {lead_data.get('purchase_timeline')}

# Selected Products:
# {products_info}

# Analyze this quote request and provide recommendations:
# 1. Volume discount eligibility
# 2. Customer segment classification (Enterprise/Mid-market/Small)
# 3. Competitive pricing strategy
# 4. Payment terms recommendation
# 5. Risk assessment

# Consider:
# - Current volume discounts: {json.dumps(PRICING_CONFIG['volume_discounts'])}
# - Payment terms available: {json.dumps(PRICING_CONFIG['payment_terms'])}
# - Tax rate: {PRICING_CONFIG['tax_rate']*100}%

# Provide analysis in structured format:
# CUSTOMER_SEGMENT: [Enterprise/Mid-market/Small]
# VOLUME_DISCOUNT: [percentage as decimal, e.g., 0.10 for 10%]
# RECOMMENDED_PAYMENT_TERMS: [immediate/30_days/60_days]
# RISK_LEVEL: [Low/Medium/High]
# PRICING_STRATEGY: [competitive/premium/value]
# REASONING: [detailed reasoning]
# """
#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
#         analysis = response.choices[0].message.content
#         pricing_analysis = self._parse_pricing_analysis(analysis)
#         state["pricing_analysis"] = pricing_analysis
#         state["messages"] = [{"role": "assistant", "content": analysis}]
#         return state

#     def _parse_pricing_analysis(self, analysis: str) -> Dict:
#         """Parse AI pricing analysis"""
#         result = {
#             'customer_segment': 'Mid-market',
#             'volume_discount': 0.0,
#             'payment_terms': '30_days',
#             'risk_level': 'Medium',
#             'pricing_strategy': 'competitive',
#             'reasoning': analysis
#         }
#         lines = analysis.split('\n')
#         for line in lines:
#             if 'CUSTOMER_SEGMENT:' in line:
#                 result['customer_segment'] = line.split(':', 1)[1].strip()
#             elif 'VOLUME_DISCOUNT:' in line:
#                 try:
#                     result['volume_discount'] = float(line.split(':', 1)[1].strip())
#                 except:
#                     result['volume_discount'] = 0.0
#             elif 'RECOMMENDED_PAYMENT_TERMS:' in line:
#                 result['payment_terms'] = line.split(':', 1)[1].strip()
#             elif 'RISK_LEVEL:' in line:
#                 result['risk_level'] = line.split(':', 1)[1].strip()
#             elif 'PRICING_STRATEGY:' in line:
#                 result['pricing_strategy'] = line.split(':', 1)[1].strip()
#         return result

#     def _calculate_pricing(self, state: QuoteState) -> QuoteState:
#         """Calculate detailed pricing"""
#         selected_products = state["selected_products"]
#         pricing_analysis = state["pricing_analysis"]
#         # Calculate base pricing
#         line_items = []
#         subtotal = 0
#         for product in selected_products:
#             quantity = product['quantity']
#             unit_price = product['base_price']
#             line_total = quantity * unit_price
#             line_items.append({
#                 'product_id': product['product_id'],
#                 'name': product['name'],
#                 'quantity': quantity,
#                 'unit_price': unit_price,
#                 'line_total': line_total
#             })
#             subtotal += line_total
#         # Apply volume discounts
#         total_quantity = sum(p['quantity'] for p in selected_products)
#         volume_discount_rate = 0
#         for min_qty, discount_rate in sorted(PRICING_CONFIG['volume_discounts'].items()):
#             if total_quantity >= min_qty:
#                 volume_discount_rate = discount_rate
#         # Apply AI-recommended additional discount
#         ai_discount_rate = pricing_analysis.get('volume_discount', 0)
#         total_discount_rate = max(volume_discount_rate, ai_discount_rate)
#         # Calculate final pricing
#         discount_amount = subtotal * total_discount_rate
#         discounted_subtotal = subtotal - discount_amount
#         tax_amount = discounted_subtotal * PRICING_CONFIG['tax_rate']
#         total_amount = discounted_subtotal + tax_amount
#         # --- Robust Payment Terms Adjustment ---
#         raw_payment_terms = pricing_analysis.get('payment_terms', '30_days')
#         def normalize_payment_terms(term):
#             if not term:
#                 return '30_days'
#             return str(term).strip().replace('*', '').replace(' ', '_').lower()
#         payment_terms = normalize_payment_terms(raw_payment_terms)
#         if payment_terms not in PRICING_CONFIG['payment_terms']:
#             payment_terms = '30_days'
#         payment_adjustment = PRICING_CONFIG['payment_terms'][payment_terms]['discount']
#         if payment_adjustment != 0:
#             payment_discount = total_amount * abs(payment_adjustment)
#             if payment_adjustment > 0:
#                 total_amount -= payment_discount
#             else:
#                 total_amount += payment_discount
#         # --- End Patch ---
#         quote_data = {
#             'line_items': line_items,
#             'subtotal': subtotal,
#             'discount_rate': total_discount_rate,
#             'discount_amount': discount_amount,
#             'discounted_subtotal': discounted_subtotal,
#             'tax_rate': PRICING_CONFIG['tax_rate'],
#             'tax_amount': tax_amount,
#             'total_amount': total_amount,
#             'payment_terms': payment_terms,
#             'valid_until': datetime.now() + timedelta(days=30),
#             'volume_discount_applied': volume_discount_rate,
#             'ai_discount_applied': ai_discount_rate
#         }
#         state["quote_data"] = quote_data
#         return state

#     def _generate_quote(self, state: QuoteState) -> QuoteState:
#         """Generate final quote document"""
#         lead_id = state["lead_id"]
#         quote_data = state["quote_data"]
#         lead_data = self.db_manager.get_lead(lead_id)
#         # Generate quote using AI for professional formatting
#         prompt = f"""
# Generate a professional quote document for an electronics manufacturing company.

# Customer Information:
# - Company: {lead_data.get('company_name')}
# - Contact: {lead_data.get('full_name')}
# - Email: {lead_data.get('email')}

# Quote Details:
# - Subtotal: ${quote_data['subtotal']:,.2f}
# - Discount: ${quote_data['discount_amount']:,.2f} ({quote_data['discount_rate']*100:.1f}%)
# - Tax: ${quote_data['tax_amount']:,.2f} ({quote_data['tax_rate']*100:.1f}%)
# - Total: ${quote_data['total_amount']:,.2f}
# - Payment Terms: {quote_data['payment_terms'].replace('_', ' ').title()}
# - Valid Until: {quote_data['valid_until'].strftime('%Y-%m-%d')}

# Line Items:
# {chr(10).join([f"- {item['name']}: {item['quantity']} units × ${item['unit_price']:,.2f} = ${item['line_total']:,.2f}" for item in quote_data['line_items']])}

# Generate a professional quote summary that includes:
# 1. Executive summary
# 2. Value proposition
# 3. Next steps
# 4. Contact information

# Keep it concise and professional.
# """
#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
#         quote_summary = response.choices[0].message.content
#         state["quote_data"]["summary"] = quote_summary
#         return state

#     def _save_quote(self, state: QuoteState) -> QuoteState:
#         """Save quote to database"""
#         lead_id = state["lead_id"]
#         quote_data = state["quote_data"]
#         # Prepare data for database
#         db_quote_data = {
#             'lead_id': lead_id,
#             'products': json.dumps(quote_data['line_items']),
#             'subtotal': quote_data['subtotal'],
#             'discount': quote_data['discount_amount'],
#             'tax': quote_data['tax_amount'],
#             'total': quote_data['total_amount'],
#             'valid_until': quote_data['valid_until']
#         }
#         quote_id = self.db_manager.create_quote(db_quote_data)
#         state["quote_id"] = quote_id
#         return state

#     def generate_quote(self, lead_id: str, selected_products: List[Dict]) -> Dict:
#         """Main method to generate a quote"""
#         initial_state = QuoteState(
#             lead_id=lead_id,
#             selected_products=selected_products,
#             pricing_analysis={},
#             quote_data={},
#             quote_id="",
#             messages=[]
#         )
#         result = self.graph.invoke(initial_state)
#         return {
#             "quote_id": result["quote_id"],
#             "quote_data": result["quote_data"],
#             "pricing_analysis": result["pricing_analysis"]
#         }

#     def get_quote_by_id(self, quote_id: str) -> Dict:
#         """Get quote details by ID"""
#         return self.db_manager.get_quote(quote_id)

# # Initialize the agent
# quote_generation_agent = QuoteGenerationAgent()
