import pandas as pd
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any, List
from memory.short_term import ShortTermMemory
from memory.episodic import EpisodicMemory
from utils.logger import MarketingLogger
from utils.segments import load_segments, match_lead_to_segments
from utils.kg import load_kg, recommend_topics_and_channels
from utils.output_logger import OutputLogger

class EngagementAgent:
    def __init__(self, agent_id="engage-001"):
        self.agent_id = agent_id
        self.short_memory = ShortTermMemory()
        self.episodic_memory = EpisodicMemory()
        self.logger = MarketingLogger()
        
        # Use relative paths for data files
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        interactions_path = os.path.join(data_dir, "interactions.csv")
        variants_path = os.path.join(data_dir, "ab_variants.csv")
        leads_path = os.path.join(data_dir, "leads.csv")
        
        try:
            self.interactions_df = pd.read_csv(interactions_path)
        except FileNotFoundError:
            print(f"Warning: interactions.csv not found at {interactions_path}")
            self.interactions_df = pd.DataFrame()
            
        try:
            self.variants_df = pd.read_csv(variants_path)
        except FileNotFoundError:
            print(f"Warning: ab_variants.csv not found at {variants_path}")
            self.variants_df = pd.DataFrame()
        
        try:
            self.leads_df = pd.read_csv(leads_path)
        except FileNotFoundError:
            print(f"Warning: leads.csv not found at {leads_path}")
            self.leads_df = pd.DataFrame()
        
        # Load segments
        self.segments_df = load_segments(data_dir)
        # Load knowledge graph
        self.kg_df = load_kg(data_dir)
        # Initialize output logger
        self.output_logger = OutputLogger(data_dir)

    def plan_outreach(self, lead_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Plan personalized outreach strategy"""
        # Get handoff context from short-term memory
        handoff_data = self.short_memory.retrieve(f"handoff_{lead_id}")
        
        # If no handoff context found, use the provided context directly
        if not handoff_data:
            print(f"   ⚠️  No handoff context found for {lead_id}, using provided context")
            triage_result = context
        else:
            triage_result = handoff_data['triage_result']
        
        # Ensure we have the required fields
        if not triage_result or "priority" not in triage_result:
            # fallback strategy
            return {
                "lead_id": lead_id,
                "strategy": {
                    "channels": ["Email"],
                    "frequency": "weekly",
                    "personalization": "low",
                    "variant_type": "Generic"
                },
                "variant_id": None,
                "expected_actions": [],
                "confidence": 0.5
            }
        
        priority = triage_result['priority']
        
        # Find lead attributes
        lead_row = None
        if not self.leads_df.empty and 'lead_id' in self.leads_df.columns:
            lead_match = self.leads_df[self.leads_df['lead_id'] == lead_id]
            if not lead_match.empty:
                lead_row = lead_match.iloc[0].to_dict()
        
        # Segment matching to influence channels and personalization
        matched_segments: List[Dict[str, Any]] = match_lead_to_segments(lead_row or {}, self.segments_df)
        segment_pref_channel = None
        if matched_segments:
            for seg in matched_segments:
                if seg.get("preferred_channel"):
                    segment_pref_channel = seg["preferred_channel"]
                    break
        
        # Select strategy based on priority
        if priority == "high":
            strategy = {
                'channels': ['Email', 'Call'],
                'frequency': 'daily',
                'personalization': 'high',
                'variant_type': 'SubjectLine'
            }
        elif priority == "medium":
            strategy = {
                'channels': ['Email', 'SMS'],
                'frequency': 'every_2_days',
                'personalization': 'medium',
                'variant_type': 'AdCopy'
            }
        else:
            strategy = {
                'channels': ['Email'],
                'frequency': 'weekly',
                'personalization': 'low',
                'variant_type': 'SMSCopy'
            }
        
        # Respect lead preferred channel + segment channel
        preferred_channel = (lead_row.get('preferred_channel') if isinstance(lead_row, dict) else None)
        # KG recommendations
        kg_rec = recommend_topics_and_channels(self.kg_df, (lead_row.get('industry') if isinstance(lead_row, dict) else None))
        kg_channels = kg_rec.get('channels') or []
        content_topics = kg_rec.get('topics') or []
        
        pref_candidates = [c for c in [segment_pref_channel, preferred_channel] if c]
        if pref_candidates or kg_channels:
            reorder_first = pref_candidates[0] if pref_candidates else (kg_channels[0] if kg_channels else None)
            if reorder_first:
                channels = [reorder_first] + [c for c in strategy['channels'] if c != reorder_first]
                # include other KG channels if not present already
                for ch in kg_channels:
                    if ch not in channels:
                        channels.append(ch)
                strategy['channels'] = channels
        
        # Get best performing variant using interactions
        best_variant = self._get_best_variant(strategy['variant_type'])
        
        # Find similar successful scenarios
        scenario = f"{priority}_priority_outreach"
        similar_episodes = self.episodic_memory.find_similar_scenarios(scenario)
        
        outreach_plan = {
            'lead_id': lead_id,
            'strategy': strategy,
            'variant_id': best_variant,
            'expected_actions': similar_episodes[0]['actions'] if similar_episodes else [],
            'confidence': similar_episodes[0]['score'] if similar_episodes else 0.5,
            'content_topics': content_topics
        }
        
        self.logger.log_agent_action(self.agent_id, "plan_outreach", outreach_plan)
        
        # Log outreach action
        self.output_logger.log_agent_action(
            action_type="outreach",
            source_agent=self.agent_id,
            source_agent_type="Engagement",
            dest_agent_type="Engagement",
            lead_id=lead_id,
            handoff_context=outreach_plan
        )
        
        return outreach_plan
    
    def _get_best_variant(self, creative_type: str) -> str:
        """Select best performing variant for creative type using interactions outcome rates."""
        if self.variants_df.empty:
            return "default_variant"
        variants = self.variants_df[self.variants_df['creative_type'] == creative_type]
        if variants.empty:
            return "default_variant"
        
        if self.interactions_df.empty:
            return variants.iloc[0]['variant_id']
        
        # Compute positive rate per variant within this creative type
        candidate_ids = set(variants['variant_id'].tolist())
        data = self.interactions_df[self.interactions_df['variant_id'].isin(candidate_ids)].copy()
        if data.empty:
            return variants.iloc[0]['variant_id']
        
        # Consider outcomes 'positive' as success
        data['is_positive'] = (data['outcome'] == 'positive')
        rates = data.groupby('variant_id')['is_positive'].mean().sort_values(ascending=False)
        if rates.empty:
            return variants.iloc[0]['variant_id']
        return rates.index[0]
    
    def execute_outreach(self, outreach_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the planned outreach"""
        lead_id = outreach_plan['lead_id']
        
        # Simulate outreach execution
        execution_result = {
            'lead_id': lead_id,
            'channels_used': outreach_plan['strategy']['channels'],
            'variant_id': outreach_plan['variant_id'],
            'execution_time': pd.Timestamp.now().isoformat(),
            'status': 'executed',
            'next_action': 'monitor_response'
        }
        
        # Store in short-term memory for monitoring
        self.short_memory.store(f"outreach_{lead_id}", execution_result)
        
        self.logger.log_agent_action(self.agent_id, "execute_outreach", execution_result)
        return execution_result