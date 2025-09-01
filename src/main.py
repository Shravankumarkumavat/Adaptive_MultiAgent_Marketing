import asyncio
import pandas as pd
import yaml
import sys
import os

# Add src directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.lead_triage_agent import LeadTriageAgent
from agents.engagement_agent import EngagementAgent
from agents.campaign_opt_agent import CampaignOptAgent
from comms.rpc_server import MCPServer
from comms.rpc_client import MCPClient
from utils.logger import MarketingLogger

import contextlib

class MarketingMultiAgentSystem:
    def __init__(self, config_path=None):
        # Use relative path if no config path provided
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), "utils", "config.yaml")
        
        try:
            with open(config_path, 'r') as f:
                self.config = yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Config file not found at {config_path}, using defaults")
            self.config = {
                'system': {'name': 'Purple Merit Marketing Multi-Agent System', 'version': '1.0.0'},
                'agents': {
                    'lead_triage': {'id': 'triage-001', 'score_threshold': 70},
                    'engagement': {'id': 'engage-001', 'max_outreach_per_day': 50},
                    'campaign_optimizer': {'id': 'optimize-001', 'performance_check_interval': 3600}
                },
                'memory': {'short_term_ttl': 1800, 'consolidation_threshold': 10, 'max_episodic_memories': 1000},
                'rpc': {'host': 'localhost', 'port': 8000, 'websocket_port': 8001},
                'database': {'connection_string': 'sqlite:///marketing_system.db'}
            }
        
        self.logger = MarketingLogger()
        self.triage_agent = LeadTriageAgent()
        self.engagement_agent = EngagementAgent()
        self.optimizer_agent = CampaignOptAgent()
        self.mcp_server = MCPServer()
    
    async def run_demo_workflow(self):
        """Run end-to-end demo of the marketing system"""
        print("🚀 Starting Purple Merit Marketing Multi-Agent System Demo")
        
        # Load sample data using relative paths
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
        leads_path = os.path.join(data_dir, "leads.csv")
        campaigns_path = os.path.join(data_dir, "campaigns.csv")
        
        try:
            leads_df = pd.read_csv(leads_path)
            campaigns_df = pd.read_csv(campaigns_path)
        except FileNotFoundError as e:
            print(f"❌ Error loading data: {e}")
            print(f"Expected data files at: {data_dir}")
            return

        # Demo with first few leads and campaigns
        sample_leads = leads_df.head(3)['lead_id'].tolist()
        sample_campaigns = campaigns_df.head(2)['campaign_id'].tolist()
        
        print(f"\n📋 Processing {len(sample_leads)} leads and {len(sample_campaigns)} campaigns")
        
        # Start MCP server in background
        print("\n🔧 Starting MCP Server...")
        server_task = asyncio.create_task(self._start_server())
        await asyncio.sleep(1)  # Let server start
        
        # Process leads through the pipeline
        async with MCPClient() as client:
            for lead_id in sample_leads:
                print(f"\n👤 Processing Lead: {lead_id}")
                
                # Step 1: Triage
                triage_result = self.triage_agent.categorize_lead(lead_id)
                print(f"   📊 Triage: {triage_result['category']} (Score: {triage_result['score']})")
                
                # Step 2: Handoff to Engagement
                handoff_result = self.triage_agent.handoff_to_engagement(
                    lead_id, triage_result
                )
                print(f"   🤝 Handoff: {handoff_result['status']}")
                
                # Step 3: Plan Outreach
                outreach_plan = self.engagement_agent.plan_outreach(
                    lead_id, triage_result
                )
                
                # Handle potential errors gracefully
                if 'error' in outreach_plan:
                    print(f"   ❌ Outreach Error: {outreach_plan['error']}")
                    continue
                
                print(f"   📨 Outreach Plan: {outreach_plan['strategy']['channels']}")
                
                # Step 4: Execute Outreach
                execution = self.engagement_agent.execute_outreach(outreach_plan)
                print(f"   ✅ Executed: {execution['status']}")
        
        # Optimize campaigns
        print(f"\n📈 Optimizing Campaigns:")
        for campaign_id in sample_campaigns:
            performance = self.optimizer_agent.analyze_performance(campaign_id)
            optimization = self.optimizer_agent.optimize_campaign(campaign_id)
            
            print(f"   Campaign {campaign_id}: Score {performance['performance_score']:.1f}")
            if optimization['escalate_to_manager']:
                print(f"   ⚠️  Escalated to manager")
            else:
                print(f"   ✨ {len(optimization['recommendations'])} recommendations")
        
        print("\n task completed")

        # Transport/MCP health summary
        from utils.transport_report import summarize_transport
        health = summarize_transport(data_dir)
        print("\n🩺 Transport/MCP Health Summary:")
        print(f"   RPC Calls: {health.get('rpc_calls')} | Error Rate: {health.get('rpc_error_rate')} | p95: {health.get('rpc_p95_ms')} ms")
        print(f"   HTTP Requests: {health.get('http_requests')} | 2xx Rate: {health.get('http_2xx_rate')}")
        print(f"   WS Sessions: {health.get('ws_sessions')} | Avg Msgs: {health.get('ws_avg_msgs')}")

        # Cleanup - give server a moment to finish, then cancel gracefully
        print("   🔧 MCP Server shutting down...")
        server_task.cancel()
        try:
            await asyncio.wait_for(server_task, timeout=1.0)
        except (asyncio.CancelledError, asyncio.TimeoutError):
            # Expected when server is cancelled or times out
            pass
        
        print("   ✅ Clean shutdown complete!")
        print("\n📝 Note: Any CancelledError traceback above is expected during server shutdown.")
    
    async def _start_server(self):
        """Start the MCP server"""
        import uvicorn
        config = uvicorn.Config(
            self.mcp_server.app, 
            host="localhost", 
            port=8000,
            log_level="error"  # Reduce log verbosity
        )
        server = uvicorn.Server(config)
        try:
            await server.serve()
        except asyncio.CancelledError:
            # Graceful shutdown - suppress the error
            pass

async def main():
    """Main entry point"""
    system = MarketingMultiAgentSystem()
    await system.run_demo_workflow()

if __name__ == "__main__":
    asyncio.run(main())