import logging
import json
import numpy as np
from datetime import datetime

class MarketingLogger:
    def __init__(self, name="marketing_system"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _serialize_safe(self, obj):
        """Convert numpy types to Python types for JSON serialization"""
        if isinstance(obj, (np.integer, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64)):
            return float(obj)
        elif isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        elif isinstance(obj, dict):
            return {k: self._serialize_safe(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._serialize_safe(item) for item in obj]
        return obj
    
    def log_agent_action(self, agent_id, action, context):
        safe_context = self._serialize_safe(context)
        self.logger.info(f"Agent {agent_id}: {action} - {json.dumps(safe_context)}")
    
    def log_memory_operation(self, operation, details):
        safe_details = self._serialize_safe(details)
        self.logger.info(f"Memory {operation}: {safe_details}")
    
    def log_rpc_call(self, method, duration_ms):
        self.logger.info(f"RPC {method} completed in {duration_ms}ms")