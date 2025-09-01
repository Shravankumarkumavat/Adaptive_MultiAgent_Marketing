#!/usr/bin/env python3
"""
Simple test script for the Marketing Multi-Agent System
"""

import sys
import os
import pandas as pd

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from agents.lead_triage_agent import LeadTriageAgent
from agents.engagement_agent import EngagementAgent
from agents.campaign_opt_agent import CampaignOptAgent

def test_lead_triage():
    """Test the lead triage agent"""
    print("🧪 Testing Lead Triage Agent...")
    
    agent = LeadTriageAgent()
    
    # Test with a sample lead ID
    test_lead_id = "L0000001"
    result = agent.categorize_lead(test_lead_id)
    
    print(f"   Lead ID: {result['lead_id']}")
    print(f"   Category: {result['category']}")
    print(f"   Priority: {result['priority']}")
    print(f"   Score: {result['score']}")
    print(f"   Reasoning: {result['reasoning']}")
    
    return result

def test_engagement():
    """Test the engagement agent"""
    print("\n🧪 Testing Engagement Agent...")
    
    triage_agent = LeadTriageAgent()
    engagement_agent = EngagementAgent()
    
    # Create a mock triage result
    triage_result = {
        'lead_id': 'L0000001',
        'category': 'Cold Lead',
        'priority': 'medium',
        'score': 69
    }
    
    # Perform proper handoff
    handoff_result = triage_agent.handoff_to_engagement('L0000001', triage_result)
    print(f"   Handoff Status: {handoff_result['status']}")
    
    # Test outreach planning
    outreach_plan = engagement_agent.plan_outreach('L0000001', triage_result)
    
    if 'error' in outreach_plan:
        print(f"   ❌ Error: {outreach_plan['error']}")
        return None
    
    print(f"   Strategy: {outreach_plan['strategy']}")
    print(f"   Variant ID: {outreach_plan['variant_id']}")
    print(f"   Confidence: {outreach_plan['confidence']}")
    
    # Test execution
    execution = engagement_agent.execute_outreach(outreach_plan)
    print(f"   Execution Status: {execution['status']}")
    
    return outreach_plan

def test_campaign_optimization():
    """Test the campaign optimization agent"""
    print("\n🧪 Testing Campaign Optimization Agent...")
    
    agent = CampaignOptAgent()
    
    # Test with a sample campaign ID
    test_campaign_id = "CMP0001"
    
    # Analyze performance
    performance = agent.analyze_performance(test_campaign_id)
    
    if 'error' in performance:
        print(f"   ❌ Error: {performance['error']}")
        return None
    
    print(f"   Campaign ID: {performance['campaign_id']}")
    print(f"   Performance Score: {performance['performance_score']:.1f}")
    print(f"   Total Cost: ${performance['total_cost']:.2f}")
    print(f"   Total Revenue: ${performance['total_revenue']:.2f}")
    
    # Test optimization
    optimization = agent.optimize_campaign(test_campaign_id)
    
    if 'error' in optimization:
        print(f"   ❌ Error: {optimization['error']}")
        return None
    
    print(f"   Recommendations: {len(optimization['recommendations'])}")
    for i, rec in enumerate(optimization['recommendations'], 1):
        print(f"     {i}. {rec}")
    
    print(f"   Escalate to Manager: {optimization['escalate_to_manager']}")
    
    return optimization

def main():
    """Run all tests"""
    print("🚀 Marketing Multi-Agent System Test Suite")
    print("=" * 50)
    
    try:
        # Test lead triage
        triage_result = test_lead_triage()
        
        # Test engagement
        engagement_result = test_engagement()
        
        # Test campaign optimization
        optimization_result = test_campaign_optimization()
        
        print("\n✅ All tests completed successfully!")
        
        # Summary
        print("\n📊 Test Summary:")
        print(f"   Lead Triage: {'✅' if triage_result else '❌'}")
        print(f"   Engagement: {'✅' if engagement_result else '❌'}")
        print(f"   Campaign Optimization: {'✅' if optimization_result else '❌'}")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
