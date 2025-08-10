# """
# Lead Qualification Agent using LangGraph and Groq
# Autonomous lead scoring and qualification
# """
# import os
# import json
# from typing import Dict, List
# from langchain_groq import ChatGroq
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG, QUALIFICATION_CRITERIA
# from data.database_manager import DatabaseManager

# class QualificationState(TypedDict):
#     lead_data: Dict
#     qualification_score: int
#     qualification_status: str
#     reasoning: str
#     next_actions: List[str]
#     messages: Annotated[list, add_messages]

# class LeadQualificationAgent:
#     def __init__(self):
#         self.llm = ChatGroq(
#             groq_api_key=APP_CONFIG['groq_api_key'],
#             model_name="llama3-70b-8192",
#             temperature=0.1
#         )
#         self.db_manager = DatabaseManager()
#         self.graph = self._build_graph()

#     def _build_graph(self):
#         """Build the qualification workflow graph"""
#         workflow = StateGraph(QualificationState)

#         # Add nodes
#         workflow.add_node("analyze_lead", self._analyze_lead)
#         workflow.add_node("score_lead", self._score_lead)
#         workflow.add_node("determine_actions", self._determine_actions)
#         workflow.add_node("update_database", self._update_database)

#         # Add edges
#         workflow.add_edge("analyze_lead", "score_lead")
#         workflow.add_edge("score_lead", "determine_actions")
#         workflow.add_edge("determine_actions", "update_database")
#         workflow.add_edge("update_database", END)

#         # Set entry point
#         workflow.set_entry_point("analyze_lead")

#         return workflow.compile()

#     def _analyze_lead(self, state: QualificationState) -> QualificationState:
#         """Analyze lead characteristics using AI"""
#         lead_data = state["lead_data"]

#         prompt = f"""
#         You are an expert lead qualification analyst for an electronics manufacturing company.

#         Analyze this lead and provide insights:

#         Lead Information:
#         - Company: {lead_data.get('company_name')}
#         - Industry: {lead_data.get('interest_category')}
#         - Role: {lead_data.get('role')}
#         - Budget: ${lead_data.get('estimated_budget'):,}
#         - Timeline: {lead_data.get('purchase_timeline')}

#         Qualification Criteria:
#         - Minimum Budget: ${QUALIFICATION_CRITERIA['min_budget']:,}
#         - Target Industries: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}
#         - Valid Timelines: {', '.join(QUALIFICATION_CRITERIA['valid_timelines'])}

#         Provide analysis on:
#         1. Budget fit (20-55 points)
#         2. Industry relevance (20-35 points)  
#         3. Decision maker authority (20-45 points)
#         4. Timeline urgency (20-45 points)

#         Return your analysis in this format:
#         BUDGET_SCORE: [score]
#         INDUSTRY_SCORE: [score]
#         AUTHORITY_SCORE: [score]
#         TIMELINE_SCORE: [score]
#         REASONING: [detailed reasoning for each score]
#         """

#         response = self.llm.invoke(prompt)
#         analysis = response.content

#         # Parse the AI response to extract scores
#         scores = self._parse_analysis(analysis)

#         state["messages"] = [{"role": "assistant", "content": analysis}]
#         state["analysis"] = scores

#         return state

#     def _parse_analysis(self, analysis: str) -> Dict:
#         """Parse AI analysis to extract scores"""
#         scores = {
#             'budget': 0,
#             'industry': 0,
#             'authority': 0,
#             'timeline': 0,
#             'reasoning': analysis
#         }

#         lines = analysis.split('\n')
#         for line in lines:
#             if 'BUDGET_SCORE:' in line:
#                 scores['budget'] = self._extract_score(line)
#             elif 'INDUSTRY_SCORE:' in line:
#                 scores['industry'] = self._extract_score(line)
#             elif 'AUTHORITY_SCORE:' in line:
#                 scores['authority'] = self._extract_score(line)
#             elif 'TIMELINE_SCORE:' in line:
#                 scores['timeline'] = self._extract_score(line)
#             elif 'REASONING:' in line:
#                 scores['reasoning'] = line.replace('REASONING:', '').strip()

#         return scores

#     def _extract_score(self, line: str) -> int:
#         """Extract numerical score from analysis line"""
#         try:
#             score = int(''.join(filter(str.isdigit, line)))
#             return min(max(score, 0), 50)  # Clamp between 0-25
#         except:
#             return 0

#     def _score_lead(self, state: QualificationState) -> QualificationState:
#         """Calculate total qualification score"""
#         analysis = state.get("analysis", {})

#         total_score = (
#             analysis.get('budget', 0) +
#             analysis.get('industry', 0) +
#             analysis.get('authority', 0) +
#             analysis.get('timeline', 0)
#         )

#         # Determine qualification status based on score
#         if total_score >= 50:
#             qualification_status = "qualified"
#         elif total_score >= 45:
#             qualification_status = "nurture"
#         else:
#             qualification_status = "unqualified"

#         state["qualification_score"] = total_score
#         state["qualification_status"] = qualification_status
#         state["reasoning"] = analysis.get('reasoning', '')

#         return state

#     def _determine_actions(self, state: QualificationState) -> QualificationState:
#         """Determine next actions based on qualification status"""
#         status = state["qualification_status"]

#         actions = []

#         if status == "qualified":
#             actions = [
#                 "send_welcome_email",
#                 "schedule_product_demo", 
#                 "provide_catalog_access",
#                 "assign_sales_rep"
#             ]
#         elif status == "nurture":
#             actions = [
#                 "add_to_nurture_campaign",
#                 "send_educational_content",
#                 "schedule_follow_up"
#             ]
#         else:  # unqualified
#             actions = [
#                 "send_thank_you_email",
#                 "add_to_long_term_nurture"
#             ]

#         state["next_actions"] = actions
#         return state

#     def _update_database(self, state: QualificationState) -> QualificationState:
#         """Update lead in database with qualification results"""
#         lead_data = state["lead_data"]
#         lead_id = lead_data["lead_id"]

#         self.db_manager.update_lead_status(
#             lead_id=lead_id,
#             status="qualified" if state["qualification_status"] == "qualified" else "nurture",
#             qualification_status=state["qualification_status"],
#             score=state["qualification_score"]
#         )

#         return state

#     def qualify_lead(self, lead_data: Dict) -> Dict:
#         """Main method to qualify a lead"""
#         initial_state = QualificationState(
#             lead_data=lead_data,
#             qualification_score=0,
#             qualification_status="pending",
#             reasoning="",
#             next_actions=[],
#             messages=[]
#         )

#         result = self.graph.invoke(initial_state)

#         return {
#             "lead_id": lead_data["lead_id"],
#             "qualification_score": result["qualification_score"],
#             "qualification_status": result["qualification_status"],
#             "reasoning": result["reasoning"],
#             "next_actions": result["next_actions"]
#         }

# # Initialize the agent
# lead_qualification_agent = LeadQualificationAgent()







# """
# Lead Qualification Agent using LangGraph and Groq
# Autonomous lead scoring and qualification (Fixed Parsing)
# """
# import os
# import json
# import re
# from typing import Dict, List
# from langchain_groq import ChatGroq
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG, QUALIFICATION_CRITERIA
# from data.database_manager import DatabaseManager


# class QualificationState(TypedDict):
#     lead_data: Dict
#     qualification_score: int
#     qualification_status: str
#     reasoning: str
#     next_actions: List[str]
#     messages: Annotated[list, add_messages]
#     analysis: Dict  # ← ADD THIS LINE - This was missing!


# class LeadQualificationAgent:
#     def __init__(self):
#         self.llm = ChatGroq(
#             groq_api_key=APP_CONFIG['groq_api_key'],
#             model_name="llama3-70b-8192",
#             temperature=0.1
#         )
#         self.db_manager = DatabaseManager()
#         self.graph = self._build_graph()

#     def _build_graph(self):
#         """Build the qualification workflow graph"""
#         workflow = StateGraph(QualificationState)

#         # Add nodes
#         workflow.add_node("analyze_lead", self._analyze_lead)
#         workflow.add_node("score_lead", self._score_lead)
#         workflow.add_node("determine_actions", self._determine_actions)
#         workflow.add_node("update_database", self._update_database)

#         # Add edges
#         workflow.add_edge("analyze_lead", "score_lead")
#         workflow.add_edge("score_lead", "determine_actions")
#         workflow.add_edge("determine_actions", "update_database")
#         workflow.add_edge("update_database", END)

#         # Set entry point
#         workflow.set_entry_point("analyze_lead")

#         return workflow.compile()

#     def _analyze_lead(self, state: QualificationState) -> QualificationState:
#         """Analyze lead characteristics using AI"""
#         lead_data = state["lead_data"]

#         prompt = f"""
# You are an expert lead qualification analyst for an electronics manufacturing company.

# Analyze this lead and provide scores:

# Lead Information:
# - Company: {lead_data.get('company_name')}
# - Industry: {lead_data.get('interest_category')}
# - Role: {lead_data.get('role')}
# - Budget: ${lead_data.get('estimated_budget'):,}
# - Timeline: {lead_data.get('purchase_timeline')}

# Qualification Criteria:
# - Minimum Budget: ${QUALIFICATION_CRITERIA['min_budget']:,}
# - Target Industries: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}
# - Valid Timelines: {', '.join(QUALIFICATION_CRITERIA['valid_timelines'])}

# Score each category (provide only numbers):
# 1. Budget fit: Score 30 points
# 2. Industry relevance: Score 25 points  
# 3. Decision maker authority: Score 25 points
# 4. Timeline urgency: Score 20 points

# IMPORTANT: Return EXACTLY these lines with numbers only:
# BUDGET_SCORE: 23
# INDUSTRY_SCORE: 18
# AUTHORITY_SCORE: 7
# TIMELINE_SCORE: 16
# REASONING: Brief explanation of scores

# Replace the example numbers with actual scores for this lead.
# """

#         response = self.llm.invoke(prompt)
#         analysis = response.content
        
#         # Parse the AI response to extract scores
#         scores = self._parse_analysis(analysis)

#         # Store both the raw analysis AND the parsed scores
#         state["messages"] = [{"role": "assistant", "content": analysis}]
#         state["analysis"] = scores  # Now this will work because we added 'analysis' to TypedDict

#         return state

#     def _parse_analysis(self, analysis: str) -> Dict:
#         """Parse AI analysis to extract scores - ROBUST VERSION"""
#         scores = {
#             'budget': 0,
#             'industry': 0,
#             'authority': 0,
#             'timeline': 0,
#             'reasoning': analysis
#         }

#         # Split into lines and process each
#         lines = analysis.split('\n')
#         for line in lines:
#             line_clean = line.strip()
#             line_lower = line_clean.lower()
            
#             # Look for budget score - ONLY match the first occurrence
#             if 'budget_score:' in line_lower:
#                 scores['budget'] = self._extract_score(line_clean)
#                 print(f"Found budget line: '{line_clean}' -> score: {scores['budget']}")
                
#             # Look for industry score - ONLY match the first occurrence
#             elif 'industry_score:' in line_lower:
#                 scores['industry'] = self._extract_score(line_clean)
#                 print(f"Found industry line: '{line_clean}' -> score: {scores['industry']}")
                
#             # Look for authority score - ONLY match the first occurrence
#             elif 'authority_score:' in line_lower:
#                 scores['authority'] = self._extract_score(line_clean)
#                 print(f"Found authority line: '{line_clean}' -> score: {scores['authority']}")
                
#             # Look for timeline score - ONLY match the first occurrence
#             elif 'timeline_score:' in line_lower:
#                 scores['timeline'] = self._extract_score(line_clean)
#                 print(f"Found timeline line: '{line_clean}' -> score: {scores['timeline']}")
                
#             # Look for reasoning
#             elif 'reasoning:' in line_lower:
#                 reasoning_text = line_clean.split(':', 1)
#                 if len(reasoning_text) > 1:
#                     scores['reasoning'] = reasoning_text[1].strip()

#         return scores

#     def _extract_score(self, line: str) -> int:
#         """Extract numerical score from line using regex"""
#         try:
#             # Use regex to find the first number in the line
#             match = re.search(r'\b(\d+)\b', line)
#             if match:
#                 score = int(match.group(1))
#                 # Clamp between 0-50 as per your business rules
#                 clamped_score = min(max(score, 0), 50)
#                 print(f"Extracted score {score} from '{line}', clamped to {clamped_score}")
#                 return clamped_score
#             else:
#                 print(f"No number found in line: '{line}'")
#                 return 0
#         except Exception as e:
#             print(f"Error extracting score from '{line}': {e}")
#             return 0

#     def _score_lead(self, state: QualificationState) -> QualificationState:
#         analysis = state["analysis"]

#         # Raw scores
#         raw_budget    = analysis.get('budget',    0)
#         raw_industry  = analysis.get('industry',  0)
#         raw_authority = analysis.get('authority', 0)
#         raw_timeline  = analysis.get('timeline',  0)

#         # Scale to 0–25 each
#         budget_score    = (min(raw_budget,    20) / 45) * 25
#         industry_score  = (min(raw_industry,  10) / 30) * 25
#         authority_score = (min(raw_authority, 10) / 40) * 25
#         timeline_score  = (min(raw_timeline,  10) / 45) * 25

#         total_score = int(budget_score + industry_score + authority_score + timeline_score)

#         # Determine status (example thresholds on 0–100 scale)
#         if total_score >= 65:
#             qualification_status = "qualified"
#         elif total_score >= 50:
#             qualification_status = "nurture"
#         else:
#             qualification_status = "unqualified"

#         # Update state
#         state["qualification_score"]  = total_score
#         state["qualification_status"] = qualification_status
#         state["reasoning"] = analysis.get('reasoning', '')

#         return state



#     def _determine_actions(self, state: QualificationState) -> QualificationState:
#         """Determine next actions based on qualification status"""
#         status = state["qualification_status"]

#         actions = []

#         if status == "qualified":
#             actions = [
#                 "send_welcome_email",
#                 "schedule_product_demo", 
#                 "provide_catalog_access",
#                 "assign_sales_rep"
#             ]
#         elif status == "nurture":
#             actions = [
#                 "add_to_nurture_campaign",
#                 "send_educational_content",
#                 "schedule_follow_up"
#             ]
#         else:  # unqualified
#             actions = [
#                 "send_thank_you_email",
#                 "add_to_long_term_nurture"
#             ]

#         state["next_actions"] = actions
#         return state

#     def _update_database(self, state: QualificationState) -> QualificationState:
#         """Update lead in database with qualification results"""
#         lead_data = state["lead_data"]
#         lead_id = lead_data["lead_id"]

#         self.db_manager.update_lead_status(
#             lead_id=lead_id,
#             status="qualified" if state["qualification_status"] == "qualified" else "nurture",
#             qualification_status=state["qualification_status"],
#             score=state["qualification_score"]
#         )

#         return state

#     def qualify_lead(self, lead_data: Dict) -> Dict:
#         """Main method to qualify a lead"""
#         initial_state = QualificationState(
#             lead_data=lead_data,
#             qualification_score=0,
#             qualification_status="pending",
#             reasoning="",
#             next_actions=[],
#             messages=[],
#             analysis={}  # ← ADD THIS LINE - Initialize the analysis field
#         )

#         result = self.graph.invoke(initial_state)

#         return {
#             "lead_id": lead_data["lead_id"],
#             "qualification_score": result["qualification_score"],
#             "qualification_status": result["qualification_status"],
#             "reasoning": result["reasoning"],
#             "next_actions": result["next_actions"]
#         }


# # Initialize the agent
# lead_qualification_agent = LeadQualificationAgent()











"""
Lead Qualification Agent using LangGraph and Groq
Autonomous lead scoring and qualification (100-Point Model Output)
"""
import os
import re
from typing import Dict, List
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
from config.settings import APP_CONFIG, QUALIFICATION_CRITERIA
from data.database_manager import DatabaseManager


class QualificationState(TypedDict):
    lead_data: Dict
    qualification_score: int
    qualification_status: str
    reasoning: str
    next_actions: List[str]
    messages: Annotated[list, add_messages]
    analysis: Dict


class LeadQualificationAgent:
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=APP_CONFIG['groq_api_key'],
            model_name="llama3-70b-8192",
            temperature=0.1
        )
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(QualificationState)
        workflow.add_node("analyze_lead", self._analyze_lead)
        workflow.add_node("score_lead", self._score_lead)
        workflow.add_node("determine_actions", self._determine_actions)
        workflow.add_node("update_database", self._update_database)
        workflow.add_edge("analyze_lead", "score_lead")
        workflow.add_edge("score_lead", "determine_actions")
        workflow.add_edge("determine_actions", "update_database")
        workflow.add_edge("update_database", END)
        workflow.set_entry_point("analyze_lead")
        return workflow.compile()

    def _analyze_lead(self, state: QualificationState) -> QualificationState:
        """Ask model for category scores that sum to 100"""
        lead_data = state["lead_data"]

        prompt = f"""
You are an expert lead qualification analyst for an electronics manufacturing company.

Analyze the following lead and assign category scores that add up to 100 total points.

Lead Information:
- Company: {lead_data.get('company_name')}
- Industry: {lead_data.get('interest_category')}
- Role: {lead_data.get('role')}
- Budget: ${lead_data.get('estimated_budget'):,}
- Timeline: {lead_data.get('purchase_timeline')}

Qualification Criteria:
- Minimum Budget: ${QUALIFICATION_CRITERIA['min_budget']:,}
- Target Industries: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}
- Valid Timelines: {', '.join(QUALIFICATION_CRITERIA['valid_timelines'])}

Scoring instructions (max points per category—scores MUST sum to 100 or less):

1. BUDGET_SCORE (0–30):
- Assign 30 points if the budget is much greater than the minimum (e.g., over ${QUALIFICATION_CRITERIA['min_budget']*3:,}),
- Assign 20–25 points if the budget is moderately above the minimum,
- Assign 10–18 points if the budget just meets or is slightly above minimum,
- Assign fewer than 10 points if the budget is below minimum or not provided.

2. INDUSTRY_SCORE (0–25): 
- Assign 25 points if the industry exactly matches any of: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}.
- Assign 15–20 if the industry is related.
- Assign less than 10 if the industry is unrelated or missing.

3. AUTHORITY_SCORE (0–25): 
- Assign 25 points if the contact's role (e.g., CEO, Director, Decision-maker) suggests full buying authority,
- 15–20 points for mid-level (Manager, Team Lead),
- 5–10 points for junior roles or if decision-making authority is unclear.

4. TIMELINE_SCORE (0–20):
- Assign 20 if the buy timeline is “immediate” or within 1 month.
- 13–18 if within the next quarter (e.g., 1–3 months).
- 5–12 for longer-term (6 months+),
- 0 for vague or unspecified timelines.

IMPORTANT: Return EXACTLY these lines in this order with numbers only:
BUDGET_SCORE: <0-30>
INDUSTRY_SCORE: <0-25>
AUTHORITY_SCORE: <0-25>
TIMELINE_SCORE: <0-20>
REASONING: <short reasoning explaining your assigned scores>

Make sure your numbers are justified and the sum does not exceed 100.

Example output:
BUDGET_SCORE: 25
INDUSTRY_SCORE: 20
AUTHORITY_SCORE: 20
TIMELINE_SCORE: 15
REASONING: Budget and industry match targets, role is mid-level authority, timeline is medium urgency.
"""


        response = self.llm.invoke(prompt)
        analysis = response.content
        scores = self._parse_analysis(analysis)
        state["messages"] = [{"role": "assistant", "content": analysis}]
        state["analysis"] = scores
        return state

    def _parse_analysis(self, analysis: str) -> Dict:
        """Extract category scores and reasoning from AI output"""
        scores = {
            'budget': 0,
            'industry': 0,
            'authority': 0,
            'timeline': 0,
            'reasoning': ""
        }

        for line in analysis.split("\n"):
            line_clean = line.strip()
            low = line_clean.lower()

            if low.startswith("budget_score:"):
                scores['budget'] = min(self._extract_score(line_clean), 30)
            elif low.startswith("industry_score:"):
                scores['industry'] = min(self._extract_score(line_clean), 25)
            elif low.startswith("authority_score:"):
                scores['authority'] = min(self._extract_score(line_clean), 25)
            elif low.startswith("timeline_score:"):
                scores['timeline'] = min(self._extract_score(line_clean), 20)
            elif low.startswith("reasoning:"):
                scores['reasoning'] = line_clean.split(":", 1)[-1].strip()

        return scores

    def _extract_score(self, line: str) -> int:
        """Find first number in a string"""
        match = re.search(r"\b(\d+)\b", line)
        if match:
            return int(match.group(1))
        return 0

    def _score_lead(self, state: QualificationState) -> QualificationState:
        """Sum AI-provided scores directly"""
        analysis = state["analysis"]

        budget = analysis['budget']
        industry = analysis['industry']
        authority = analysis['authority']
        timeline = analysis['timeline']

        total_score = budget + industry + authority + timeline
        total_score = max(0, min(total_score, 100))  # Clamp to 0–100

        if total_score >= 65:
            status = "qualified"
        elif total_score >= 50:
            status = "nurture"
        else:
            status = "unqualified"

        state["qualification_score"] = total_score
        state["qualification_status"] = status
        state["reasoning"] = analysis['reasoning']
        return state

    def _determine_actions(self, state: QualificationState) -> QualificationState:
        status = state["qualification_status"]
        if status == "qualified":
            actions = ["send_welcome_email", "schedule_product_demo", "provide_catalog_access", "assign_sales_rep"]
        elif status == "nurture":
            actions = ["add_to_nurture_campaign", "send_educational_content", "schedule_follow_up"]
        else:
            actions = ["send_thank_you_email", "add_to_long_term_nurture"]
        state["next_actions"] = actions
        return state

    def _update_database(self, state: QualificationState) -> QualificationState:
        lead_id = state["lead_data"]["lead_id"]
        self.db_manager.update_lead_status(
            lead_id=lead_id,
            status="qualified" if state["qualification_status"] == "qualified" else "nurture",
            qualification_status=state["qualification_status"],
            score=state["qualification_score"]
        )
        return state

    def qualify_lead(self, lead_data: Dict) -> Dict:
        initial_state = QualificationState(
            lead_data=lead_data,
            qualification_score=0,
            qualification_status="pending",
            reasoning="",
            next_actions=[],
            messages=[],
            analysis={}
        )
        result = self.graph.invoke(initial_state)
        return {
            "lead_id": lead_data["lead_id"],
            "qualification_score": result["qualification_score"],
            "qualification_status": result["qualification_status"],
            "reasoning": result["reasoning"],
            "next_actions": result["next_actions"]
        }


lead_qualification_agent = LeadQualificationAgent()












# """
# Lead Qualification Agent using LangGraph and Azure OpenAI
# Autonomous lead scoring and qualification (100-Point Model Output)
# """

# import os
# import re
# from typing import Dict, List
# from openai import AzureOpenAI
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from typing_extensions import Annotated, TypedDict
# from config.settings import APP_CONFIG, QUALIFICATION_CRITERIA
# from data.database_manager import DatabaseManager

# class QualificationState(TypedDict):
#     lead_data: Dict
#     qualification_score: int
#     qualification_status: str
#     reasoning: str
#     next_actions: List[str]
#     messages: Annotated[list, add_messages]
#     analysis: Dict

# class LeadQualificationAgent:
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
#         workflow = StateGraph(QualificationState)
#         workflow.add_node("analyze_lead", self._analyze_lead)
#         workflow.add_node("score_lead", self._score_lead)
#         workflow.add_node("determine_actions", self._determine_actions)
#         workflow.add_node("update_database", self._update_database)
#         workflow.add_edge("analyze_lead", "score_lead")
#         workflow.add_edge("score_lead", "determine_actions")
#         workflow.add_edge("determine_actions", "update_database")
#         workflow.add_edge("update_database", END)
#         workflow.set_entry_point("analyze_lead")
#         return workflow.compile()

#     def _analyze_lead(self, state: QualificationState) -> QualificationState:
#         """Ask model for category scores that sum to 100"""
#         lead_data = state["lead_data"]
#         prompt = f"""
# You are an expert lead qualification analyst for an electronics manufacturing company.
# Analyze the following lead and assign category scores that add up to 100 total points.

# Lead Information:
# - Company: {lead_data.get('company_name')}
# - Industry: {lead_data.get('interest_category')}
# - Role: {lead_data.get('role')}
# - Budget: ${lead_data.get('estimated_budget'):,}
# - Timeline: {lead_data.get('purchase_timeline')}

# Qualification Criteria:
# - Minimum Budget: ${QUALIFICATION_CRITERIA['min_budget']:,}
# - Target Industries: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}
# - Valid Timelines: {', '.join(QUALIFICATION_CRITERIA['valid_timelines'])}

# Scoring instructions (max points per category—scores MUST sum to 100 or less):
# 1. BUDGET_SCORE (0–30):
#    - Assign 30 points if the budget is much greater than the minimum (e.g., over ${QUALIFICATION_CRITERIA['min_budget']*3:,}),
#    - Assign 20–25 points if the budget is moderately above the minimum,
#    - Assign 10–18 points if the budget just meets or is slightly above minimum,
#    - Assign fewer than 10 points if the budget is below minimum or not provided.
# 2. INDUSTRY_SCORE (0–25):
#    - Assign 25 points if the industry exactly matches any of: {', '.join(QUALIFICATION_CRITERIA['target_industries'])}.
#    - Assign 15–20 if the industry is related.
#    - Assign less than 10 if the industry is unrelated or missing.
# 3. AUTHORITY_SCORE (0–25):
#    - Assign 25 points if the contact's role suggests full buying authority,
#    - 15–20 points for mid-level roles,
#    - 5–10 points for junior roles or if authority is unclear.
# 4. TIMELINE_SCORE (0–20):
#    - Assign 20 if the timeline is “immediate” or within 1 month.
#    - 13–18 if within the next quarter.
#    - 5–12 for longer-term (6+ months),
#    - 0 for vague or unspecified timelines.

# IMPORTANT: Return EXACTLY these lines in this order with numbers only:
# BUDGET_SCORE: <0-30>
# INDUSTRY_SCORE: <0-25>
# AUTHORITY_SCORE: <0-25>
# TIMELINE_SCORE: <0-20>
# REASONING:

# Make sure your numbers are justified and the sum does not exceed 100.
# """
#         response = self.llm.chat.completions.create(
#             model=self.deployment_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
#         analysis = response.choices[0].message.content
#         scores = self._parse_analysis(analysis)
#         state["messages"] = [{"role": "assistant", "content": analysis}]
#         state["analysis"] = scores
#         return state

#     def _parse_analysis(self, analysis: str) -> Dict:
#         """Extract category scores and reasoning from AI output"""
#         scores = {'budget': 0, 'industry': 0, 'authority': 0, 'timeline': 0, 'reasoning': ""}
#         for line in analysis.split("\n"):
#             clean = line.strip()
#             low = clean.lower()
#             if low.startswith("budget_score:"):
#                 scores['budget'] = min(self._extract_score(clean), 30)
#             elif low.startswith("industry_score:"):
#                 scores['industry'] = min(self._extract_score(clean), 25)
#             elif low.startswith("authority_score:"):
#                 scores['authority'] = min(self._extract_score(clean), 25)
#             elif low.startswith("timeline_score:"):
#                 scores['timeline'] = min(self._extract_score(clean), 20)
#             elif low.startswith("reasoning:"):
#                 scores['reasoning'] = clean.split(":", 1)[1].strip()
#         return scores

#     def _extract_score(self, line: str) -> int:
#         """Find first number in a string"""
#         match = re.search(r"\b(\d+)\b", line)
#         return int(match.group(1)) if match else 0

#     def _score_lead(self, state: QualificationState) -> QualificationState:
#         """Sum AI-provided scores directly"""
#         analysis = state["analysis"]
#         total = sum([analysis[k] for k in ('budget','industry','authority','timeline')])
#         total = max(0, min(total, 100))
#         status = "qualified" if total >= 65 else "nurture" if total >= 50 else "unqualified"
#         state["qualification_score"] = total
#         state["qualification_status"] = status
#         state["reasoning"] = analysis['reasoning']
#         return state

#     def _determine_actions(self, state: QualificationState) -> QualificationState:
#         status = state["qualification_status"]
#         if status == "qualified":
#             actions = ["send_welcome_email","schedule_product_demo","provide_catalog_access","assign_sales_rep"]
#         elif status == "nurture":
#             actions = ["add_to_nurture_campaign","send_educational_content","schedule_follow_up"]
#         else:
#             actions = ["send_thank_you_email","add_to_long_term_nurture"]
#         state["next_actions"] = actions
#         return state

#     def _update_database(self, state: QualificationState) -> QualificationState:
#         lead_id = state["lead_data"]["lead_id"]
#         self.db_manager.update_lead_status(
#             lead_id=lead_id,
#             status="qualified" if state["qualification_status"] == "qualified" else "nurture",
#             qualification_status=state["qualification_status"],
#             score=state["qualification_score"]
#         )
#         return state

#     def qualify_lead(self, lead_data: Dict) -> Dict:
#         initial_state = QualificationState(
#             lead_data=lead_data,
#             qualification_score=0,
#             qualification_status="pending",
#             reasoning="",
#             next_actions=[],
#             messages=[],
#             analysis={}
#         )
#         result = self.graph.invoke(initial_state)
#         return {
#             "lead_id": lead_data["lead_id"],
#             "qualification_score": result["qualification_score"],
#             "qualification_status": result["qualification_status"],
#             "reasoning": result["reasoning"],
#             "next_actions": result["next_actions"]
#         }

# lead_qualification_agent = LeadQualificationAgent()
