import pandas as pd
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any, List
from memory.episodic import EpisodicMemory
from utils.logger import MarketingLogger
from utils.output_logger import OutputLogger

class CampaignOptAgent:
    def __init__(self, agent_id="optimize-001"):
        self.agent_id = agent_id
        self.episodic_memory = EpisodicMemory()
        self.logger = MarketingLogger()
        
        # Use relative paths for data files
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        campaign_daily_path = os.path.join(data_dir, "campaign_daily.csv")
        conversions_path = os.path.join(data_dir, "conversions.csv")
        
        try:
            self.campaign_daily_df = pd.read_csv(campaign_daily_path)
        except FileNotFoundError:
            print(f"Warning: campaign_daily.csv not found at {campaign_daily_path}")
            self.campaign_daily_df = pd.DataFrame()
            
        try:
            self.conversions_df = pd.read_csv(conversions_path)
        except FileNotFoundError:
            print(f"Warning: conversions.csv not found at {conversions_path}")
            self.conversions_df = pd.DataFrame()
        
        # Initialize output logger
        self.output_logger = OutputLogger(data_dir)

    def analyze_performance(self, campaign_id: str) -> Dict[str, Any]:
        """Analyze campaign performance metrics"""
        if self.campaign_daily_df.empty:
            return {'error': 'No campaign data available'}
            
        campaign_data = self.campaign_daily_df[
            self.campaign_daily_df['campaign_id'] == campaign_id
        ]
        
        if campaign_data.empty:
            return {'error': 'Campaign not found'}
        
        # Calculate key metrics
        total_cost = campaign_data['cost_usd'].sum()
        total_revenue = campaign_data['revenue_usd'].sum()
        avg_ctr = campaign_data['ctr'].mean()
        avg_roas = campaign_data['roas'].mean()
        total_conversions = campaign_data['conversions'].sum()
        
        performance = {
            'campaign_id': campaign_id,
            'total_cost': total_cost,
            'total_revenue': total_revenue,
            'avg_ctr': avg_ctr,
            'avg_roas': avg_roas,
            'total_conversions': total_conversions,
            'performance_score': min(avg_roas * avg_ctr * 100, 100)
        }
        
        self.logger.log_agent_action(self.agent_id, "analyze_performance", performance)
        return performance
    
    def optimize_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """Provide optimization recommendations with escalation reasons"""
        performance = self.analyze_performance(campaign_id)
        
        if 'error' in performance:
            return performance
        
        recommendations: List[str] = []
        escalation_reasons: List[str] = []
        
        # Performance-based recommendations & escalation logic
        if performance['avg_roas'] < 2.0:
            recommendations.append("Increase budget allocation to higher-performing variants")
            escalation_reasons.append("low_roas")
        
        if performance['avg_ctr'] < 0.02:
            recommendations.append("Test new creative variants to improve engagement")
            escalation_reasons.append("low_ctr")
        
        if performance['total_conversions'] < 10:
            recommendations.append("Adjust targeting to reach more qualified leads")
            escalation_reasons.append("low_conversions")
        
        # Check if escalation needed
        escalate = performance['performance_score'] < 30 or bool(escalation_reasons)
        
        optimization_result = {
            'campaign_id': campaign_id,
            'recommendations': recommendations,
            'escalate_to_manager': escalate,
            'escalation_reasons': escalation_reasons,
            'confidence': 0.8,
            'expected_improvement': '15-25%' if recommendations else 'minimal'
        }
        
        # Record successful optimization episode
        if recommendations:
            self.episodic_memory.record_episode(
                f"campaign_optimization_{campaign_id}",
                recommendations,
                performance['performance_score'] / 100,
                f"ROAS: {performance['avg_roas']}, CTR: {performance['avg_ctr']}"
            )
        
        self.logger.log_agent_action(self.agent_id, "optimize_campaign", optimization_result)
        
        # Log optimization action
        self.output_logger.log_agent_action(
            action_type="optimize",
            source_agent=self.agent_id,
            source_agent_type="Optimizer",
            dest_agent_type="Manager" if escalate else "Optimizer",
            lead_id=None,
            handoff_context=optimization_result,
            escalation_reason=",".join(escalation_reasons) if escalation_reasons else "none"
        )
        
        return optimization_result
    
    def escalate_to_manager(self, campaign_id: str, reason: str) -> Dict[str, Any]:
        """Escalate complex decisions to human managers"""
        escalation = {
            'campaign_id': campaign_id,
            'escalation_reason': reason,
            'escalated_at': pd.Timestamp.now().isoformat(),
            'agent_id': self.agent_id,
            'status': 'pending_manager_review'
        }
        
        self.logger.log_agent_action(self.agent_id, "escalate_to_manager", escalation)
        
        # Log escalation action
        self.output_logger.log_agent_action(
            action_type="escalate",
            source_agent=self.agent_id,
            source_agent_type="Optimizer",
            dest_agent_type="Manager",
            lead_id=None,
            handoff_context=escalation,
            escalation_reason=reason
        )
        
        return escalation