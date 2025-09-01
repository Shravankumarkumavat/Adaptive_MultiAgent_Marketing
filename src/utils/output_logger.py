import os
import pandas as pd
from datetime import datetime
from typing import Dict, Any
import uuid


class OutputLogger:
    """Logs agent actions and RPC calls back to CSV files as expected by assessment"""
    
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.agent_actions_path = os.path.join(data_dir, "agent_actions.csv")
        self.rpc_calls_path = os.path.join(data_dir, "mcp_jsonrpc_calls.csv")
    
    def log_agent_action(self, action_type: str, source_agent: str, source_agent_type: str, 
                        dest_agent_type: str, lead_id: str = None, conversation_id: str = None,
                        handoff_context: Dict[str, Any] = None, escalation_reason: str = "none"):
        """Log an agent action to agent_actions.csv"""
        try:
            action_id = f"ACT{str(uuid.uuid4().int)[:7]}"
            timestamp = datetime.now().isoformat()
            
            # Create the row
            row = {
                'action_id': action_id,
                'timestamp': timestamp,
                'conversation_id': conversation_id or f"C{str(uuid.uuid4().int)[:7]}",
                'lead_id': lead_id,
                'action_type': action_type,
                'source_agent': source_agent,
                'source_agent_type': source_agent_type,
                'dest_agent_type': dest_agent_type,
                'handoff_context_json': str(handoff_context) if handoff_context else '{"summary": "demo action"}',
                'escalation_reason': escalation_reason
            }
            
            # Append to CSV
            df = pd.DataFrame([row])
            if os.path.exists(self.agent_actions_path):
                df.to_csv(self.agent_actions_path, mode='a', header=False, index=False)
            else:
                df.to_csv(self.agent_actions_path, mode='w', header=True, index=False)
                
        except Exception as e:
            print(f"Warning: Could not log agent action: {e}")
    
    def log_rpc_call(self, method: str, transport: str, source_agent_type: str, 
                    target_resource: str, duration_ms: int, status_code: int = 200,
                    params_bytes: int = 1000):
        """Log an RPC call to mcp_jsonrpc_calls.csv"""
        try:
            rpc_id = f"RPC{str(uuid.uuid4().int)[:6]}"
            timestamp = datetime.now().isoformat()
            
            row = {
                'rpc_id': rpc_id,
                'timestamp': timestamp,
                'transport': transport,
                'method': method,
                'params_bytes': params_bytes,
                'duration_ms': duration_ms,
                'status_code': status_code,
                'source_agent_type': source_agent_type,
                'target_resource': target_resource
            }
            
            # Append to CSV
            df = pd.DataFrame([row])
            if os.path.exists(self.rpc_calls_path):
                df.to_csv(self.rpc_calls_path, mode='a', header=False, index=False)
            else:
                df.to_csv(self.rpc_calls_path, mode='w', header=True, index=False)
                
        except Exception as e:
            print(f"Warning: Could not log RPC call: {e}")
