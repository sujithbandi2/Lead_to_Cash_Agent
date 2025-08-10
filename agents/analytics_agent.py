"""
Analytics Agent using LangGraph and Groq
Autonomous analytics and insights generation
"""
from typing import Dict, List
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG
from data.database_manager import DatabaseManager
import pandas as pd

class AnalyticsState(TypedDict):
    analysis_type: str
    data_summary: Dict
    insights: List[str]
    recommendations: List[str]
    metrics: Dict
    messages: Annotated[list, add_messages]

class AnalyticsAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the analytics workflow graph"""
        workflow = StateGraph(AnalyticsState)

        workflow.add_node("collect_data", self._collect_data)
        workflow.add_node("analyze_patterns", self._analyze_patterns)
        workflow.add_node("generate_insights", self._generate_insights)
        workflow.add_node("create_recommendations", self._create_recommendations)

        workflow.add_edge("collect_data", "analyze_patterns")
        workflow.add_edge("analyze_patterns", "generate_insights")
        workflow.add_edge("generate_insights", "create_recommendations")
        workflow.add_edge("create_recommendations", END)

        workflow.set_entry_point("collect_data")
        return workflow.compile()

    def _collect_data(self, state: AnalyticsState) -> AnalyticsState:
        """Collect data from all sources"""
        # Get data from all tables
        leads_df = self.db_manager._read_excel('leads')
        quotes_df = self.db_manager._read_excel('quotes')
        orders_df = self.db_manager._read_excel('orders')
        invoices_df = self.db_manager._read_excel('invoices')
        payments_df = self.db_manager._read_excel('payments')

        # Calculate key metrics
        total_leads = len(leads_df)
        qualified_leads = len(leads_df[leads_df['qualification_status'] == 'qualified']) if not leads_df.empty else 0
        total_quotes = len(quotes_df)
        total_orders = len(orders_df)
        total_revenue = orders_df['total_amount'].sum() if not orders_df.empty else 0

        conversion_rates = {
            'lead_to_qualified': (qualified_leads / total_leads * 100) if total_leads > 0 else 0,
            'qualified_to_quote': (total_quotes / qualified_leads * 100) if qualified_leads > 0 else 0,
            'quote_to_order': (total_orders / total_quotes * 100) if total_quotes > 0 else 0,
            'overall_conversion': (total_orders / total_leads * 100) if total_leads > 0 else 0
        }

        data_summary = {
            'total_leads': total_leads,
            'qualified_leads': qualified_leads,
            'total_quotes': total_quotes,
            'total_orders': total_orders,
            'total_revenue': total_revenue,
            'conversion_rates': conversion_rates,
            'average_deal_size': total_revenue / total_orders if total_orders > 0 else 0
        }

        state["data_summary"] = data_summary
        return state

    def _analyze_patterns(self, state: AnalyticsState) -> AnalyticsState:
        """Analyze patterns in the data"""
        data_summary = state["data_summary"]

        # Get additional data for pattern analysis
        leads_df = self.db_manager._read_excel('leads')

        patterns = {}

        if not leads_df.empty:
            # Industry analysis
            industry_counts = leads_df['interest_category'].value_counts().to_dict()
            patterns['top_industries'] = list(industry_counts.keys())[:3]

            # Budget analysis
            avg_budget = leads_df['estimated_budget'].mean()
            patterns['average_budget'] = avg_budget

            # Timeline analysis
            timeline_counts = leads_df['purchase_timeline'].value_counts().to_dict()
            patterns['common_timelines'] = list(timeline_counts.keys())[:2]

        state["patterns"] = patterns
        return state

    def _generate_insights(self, state: AnalyticsState) -> AnalyticsState:
        """Generate AI-powered insights"""
        data_summary = state["data_summary"]
        patterns = state.get("patterns", {})

        prompt = f"""
        You are a business analyst for an electronics manufacturing company.

        Current Performance Data:
        - Total Leads: {data_summary['total_leads']}
        - Qualified Leads: {data_summary['qualified_leads']}
        - Total Revenue: ${data_summary['total_revenue']:,.2f}
        - Overall Conversion Rate: {data_summary['conversion_rates']['overall_conversion']:.1f}%
        - Average Deal Size: ${data_summary['average_deal_size']:,.2f}

        Lead-to-Qualified Rate: {data_summary['conversion_rates']['lead_to_qualified']:.1f}%
        Quote-to-Order Rate: {data_summary['conversion_rates']['quote_to_order']:.1f}%

        Top Industries: {patterns.get('top_industries', [])}
        Common Timelines: {patterns.get('common_timelines', [])}

        Generate 5 key business insights based on this data.
        Focus on:
        1. Conversion rate performance
        2. Revenue opportunities  
        3. Lead quality trends
        4. Industry preferences
        5. Process efficiency

        Return insights as a numbered list.
        """

        response = self.llm.invoke(prompt)
        insights_text = response.content

        # Parse insights
        insights = []
        for line in insights_text.split('\n'):
            if line.strip() and (line.strip()[0].isdigit() or line.startswith('-')):
                insights.append(line.strip())

        state["insights"] = insights[:5]  # Take first 5 insights
        return state

    def _create_recommendations(self, state: AnalyticsState) -> AnalyticsState:
        """Create actionable recommendations"""
        data_summary = state["data_summary"]
        insights = state["insights"]

        prompt = f"""
        Based on the business insights and performance data, create 5 specific, actionable recommendations to improve the lead-to-cash process.

        Current Challenges:
        - Overall conversion rate: {data_summary['conversion_rates']['overall_conversion']:.1f}%
        - Average deal size: ${data_summary['average_deal_size']:,.2f}

        Key Insights:
        {chr(10).join(insights)}

        Provide recommendations that address:
        1. Lead qualification improvement
        2. Conversion rate optimization
        3. Revenue growth strategies
        4. Process automation opportunities
        5. Customer engagement enhancement

        Make each recommendation specific and measurable.
        Return as a numbered list.
        """

        response = self.llm.invoke(prompt)
        recommendations_text = response.content

        # Parse recommendations
        recommendations = []
        for line in recommendations_text.split('\n'):
            if line.strip() and (line.strip()[0].isdigit() or line.startswith('-')):
                recommendations.append(line.strip())

        state["recommendations"] = recommendations[:5]  # Take first 5 recommendations
        return state

    def generate_analytics(self, analysis_type: str = "overall") -> Dict:
        """Main method to generate analytics"""
        initial_state = AnalyticsState(
            analysis_type=analysis_type,
            data_summary={},
            insights=[],
            recommendations=[],
            metrics={},
            messages=[]
        )

        result = self.graph.invoke(initial_state)

        return {
            "data_summary": result["data_summary"],
            "insights": result["insights"],
            "recommendations": result["recommendations"],
            "patterns": result.get("patterns", {})
        }

    def get_kpi_metrics(self) -> Dict:
        """Get key performance indicators"""
        return self.db_manager.get_analytics_data()

analytics_agent = AnalyticsAgent()







# """
# Analytics Agent using LangGraph and Azure OpenAI
# Autonomous analytics and insights generation
# """

# from typing import Dict, List
# from datetime import datetime, timedelta
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG
# from data.database_manager import DatabaseManager
# import pandas as pd

# class AnalyticsState(TypedDict):
#     analysis_type: str
#     data_summary: Dict
#     insights: List[str]
#     recommendations: List[str]
#     metrics: Dict
#     messages: Annotated[list, add_messages]

# class AnalyticsAgent:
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
#         """Build the analytics workflow graph"""
#         workflow = StateGraph(AnalyticsState)
        
#         workflow.add_node("collect_data", self._collect_data)
#         workflow.add_node("analyze_patterns", self._analyze_patterns)
#         workflow.add_node("generate_insights", self._generate_insights)
#         workflow.add_node("create_recommendations", self._create_recommendations)
        
#         workflow.add_edge("collect_data", "analyze_patterns")
#         workflow.add_edge("analyze_patterns", "generate_insights")
#         workflow.add_edge("generate_insights", "create_recommendations")
#         workflow.add_edge("create_recommendations", END)
        
#         workflow.set_entry_point("collect_data")
        
#         return workflow.compile()

#     def _collect_data(self, state: AnalyticsState) -> AnalyticsState:
#         """Collect data from all sources"""
#         # Get data from all tables
#         leads_df = self.db_manager._read_excel('leads')
#         quotes_df = self.db_manager._read_excel('quotes')
#         orders_df = self.db_manager._read_excel('orders')
#         invoices_df = self.db_manager._read_excel('invoices')
#         payments_df = self.db_manager._read_excel('payments')
        
#         # Calculate key metrics
#         total_leads = len(leads_df)
#         qualified_leads = len(leads_df[leads_df['qualification_status'] == 'qualified']) if not leads_df.empty else 0
#         total_quotes = len(quotes_df)
#         total_orders = len(orders_df)
#         total_revenue = orders_df['total_amount'].sum() if not orders_df.empty else 0
        
#         conversion_rates = {
#             'lead_to_qualified': (qualified_leads / total_leads * 100) if total_leads > 0 else 0,
#             'qualified_to_quote': (total_quotes / qualified_leads * 100) if qualified_leads > 0 else 0,
#             'quote_to_order': (total_orders / total_quotes * 100) if total_quotes > 0 else 0,
#             'overall_conversion': (total_orders / total_leads * 100) if total_leads > 0 else 0
#         }
        
#         data_summary = {
#             'total_leads': total_leads,
#             'qualified_leads': qualified_leads,
#             'total_quotes': total_quotes,
#             'total_orders': total_orders,
#             'total_revenue': total_revenue,
#             'conversion_rates': conversion_rates,
#             'average_deal_size': total_revenue / total_orders if total_orders > 0 else 0
#         }
        
#         state["data_summary"] = data_summary
#         return state

#     def _analyze_patterns(self, state: AnalyticsState) -> AnalyticsState:
#         """Analyze patterns in the data"""
#         data_summary = state["data_summary"]
        
#         # Get additional data for pattern analysis
#         leads_df = self.db_manager._read_excel('leads')
#         patterns = {}
        
#         if not leads_df.empty:
#             # Industry analysis
#             industry_counts = leads_df['interest_category'].value_counts().to_dict()
#             patterns['top_industries'] = list(industry_counts.keys())[:3]
            
#             # Budget analysis
#             avg_budget = leads_df['estimated_budget'].mean()
#             patterns['average_budget'] = avg_budget
            
#             # Timeline analysis
#             timeline_counts = leads_df['purchase_timeline'].value_counts().to_dict()
#             patterns['common_timelines'] = list(timeline_counts.keys())[:2]
        
#         state["patterns"] = patterns
#         return state

#     def _generate_insights(self, state: AnalyticsState) -> AnalyticsState:
#         """Generate AI-powered insights"""
#         data_summary = state["data_summary"]
#         patterns = state.get("patterns", {})
        
#         prompt = f"""
# You are a business analyst for an electronics manufacturing company.

# Current Performance Data:
# - Total Leads: {data_summary['total_leads']}
# - Qualified Leads: {data_summary['qualified_leads']}
# - Total Revenue: ${data_summary['total_revenue']:,.2f}
# - Overall Conversion Rate: {data_summary['conversion_rates']['overall_conversion']:.1f}%
# - Average Deal Size: ${data_summary['average_deal_size']:,.2f}

# Lead-to-Qualified Rate: {data_summary['conversion_rates']['lead_to_qualified']:.1f}%
# Quote-to-Order Rate: {data_summary['conversion_rates']['quote_to_order']:.1f}%

# Top Industries: {patterns.get('top_industries', [])}
# Common Timelines: {patterns.get('common_timelines', [])}

# Generate 5 key business insights based on this data.
# Focus on:
# 1. Conversion rate performance
# 2. Revenue opportunities
# 3. Lead quality trends
# 4. Industry preferences
# 5. Process efficiency

# Return insights as a numbered list.
# """

#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
        
#         insights_text = response.choices[0].message.content
        
#         # Parse insights
#         insights = []
#         for line in insights_text.split('\n'):
#             if line.strip() and (line.strip()[0].isdigit() or line.startswith('-')):
#                 insights.append(line.strip())
        
#         state["insights"] = insights[:5]  # Take first 5 insights
#         return state

#     def _create_recommendations(self, state: AnalyticsState) -> AnalyticsState:
#         """Create actionable recommendations"""
#         data_summary = state["data_summary"]
#         insights = state["insights"]
        
#         prompt = f"""
# Based on the business insights and performance data, create 5 specific, actionable recommendations to improve the lead-to-cash process.

# Current Challenges:
# - Overall conversion rate: {data_summary['conversion_rates']['overall_conversion']:.1f}%
# - Average deal size: ${data_summary['average_deal_size']:,.2f}

# Key Insights:
# {chr(10).join(insights)}

# Provide recommendations that address:
# 1. Lead qualification improvement
# 2. Conversion rate optimization
# 3. Revenue growth strategies
# 4. Process automation opportunities
# 5. Customer engagement enhancement

# Make each recommendation specific and measurable.
# Return as a numbered list.
# """

#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
        
#         recommendations_text = response.choices[0].message.content
        
#         # Parse recommendations
#         recommendations = []
#         for line in recommendations_text.split('\n'):
#             if line.strip() and (line.strip()[0].isdigit() or line.startswith('-')):
#                 recommendations.append(line.strip())
        
#         state["recommendations"] = recommendations[:5]  # Take first 5 recommendations
#         return state

#     def generate_analytics(self, analysis_type: str = "overall") -> Dict:
#         """Main method to generate analytics"""
#         initial_state = AnalyticsState(
#             analysis_type=analysis_type,
#             data_summary={},
#             insights=[],
#             recommendations=[],
#             metrics={},
#             messages=[]
#         )
        
#         result = self.graph.invoke(initial_state)
        
#         return {
#             "data_summary": result["data_summary"],
#             "insights": result["insights"],
#             "recommendations": result["recommendations"],
#             "patterns": result.get("patterns", {})
#         }

#     def get_kpi_metrics(self) -> Dict:
#         """Get key performance indicators"""
#         return self.db_manager.get_analytics_data()

# analytics_agent = AnalyticsAgent()
