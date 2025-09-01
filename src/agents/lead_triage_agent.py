import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory
from utils.logger import MarketingLogger
from utils.output_logger import OutputLogger

class LeadTriageAgent:
    def __init__(self, agent_id="triage-001"):
        self.agent_id = agent_id
        self.short_memory = ShortTermMemory()
        self.long_memory = LongTermMemory()
        self.logger = MarketingLogger()
        
        # Use relative path for data file
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        leads_path = os.path.join(data_dir, "leads.csv")
        try:
            self.leads_df = pd.read_csv(leads_path)
        except FileNotFoundError:
            print(f"Warning: leads.csv not found at {leads_path}")
            # Create empty DataFrame with expected columns
            self.leads_df = pd.DataFrame(columns=['lead_id', 'lead_score', 'industry'])
        
        # Initialize output logger
        self.output_logger = OutputLogger(data_dir)
    
    def categorize_lead(self, lead_id: str) -> Dict[str, Any]:
        """Categorize lead based on score and profile"""
        try:
            lead = self.leads_df[self.leads_df['lead_id'] == lead_id].iloc[0]
        except (IndexError, KeyError):
            # Handle case where lead_id is not found
            return {
                'lead_id': lead_id,
                'category': 'Unknown',
                'priority': 'low',
                'score': 0,
                'recommended_agent': 'engage-001',
                'reasoning': 'Lead not found in database'
            }
        
        profile = self.long_memory.get_lead_profile(lead_id)
        
        # Simple scoring logic
        if lead['lead_score'] >= 80:
            category = "Campaign Qualified"
            priority = "high"
        elif lead['lead_score'] >= 50:
            category = "Cold Lead" 
            priority = "medium"
        else:
            category = "General Inquiry"
            priority = "low"
        
        result = {
            'lead_id': lead_id,
            'category': category,
            'priority': priority,
            'score': lead['lead_score'],
            'recommended_agent': 'engage-001',
            'reasoning': f"Score: {lead['lead_score']}, Industry: {lead.get('industry', 'Unknown')}"
        }
        
        self.logger.log_agent_action(self.agent_id, "categorize_lead", result)
        
        # Log to agent_actions.csv
        self.output_logger.log_agent_action(
            action_type="triage",
            source_agent=self.agent_id,
            source_agent_type="LeadTriage",
            dest_agent_type="Engagement",
            lead_id=lead_id,
            handoff_context=result
        )
        
        return result
    
    def handoff_to_engagement(self, lead_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Hand off categorized lead to engagement agent"""
        handoff_context = {
            'lead_id': lead_id,
            'triage_result': self.categorize_lead(lead_id),
            'conversation_context': context,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        self.short_memory.store(f"handoff_{lead_id}", handoff_context)
        
        # Log handoff action
        self.output_logger.log_agent_action(
            action_type="handoff",
            source_agent=self.agent_id,
            source_agent_type="LeadTriage",
            dest_agent_type="Engagement",
            lead_id=lead_id,
            handoff_context=handoff_context
        )
        
        return {
            'status': 'handoff_complete',
            'target_agent': 'engagement',
            'context_id': f"handoff_{lead_id}"
        }
