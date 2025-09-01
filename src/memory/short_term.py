import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import pandas as pd

class ShortTermMemory:
    def __init__(self, ttl_seconds=1800):
        self.memory = {}
        self.ttl = ttl_seconds
    
    def store(self, conversation_id: str, context: Dict[str, Any]):
        """Store conversation context with TTL"""
        expires_at = datetime.now() + timedelta(seconds=self.ttl)
        self.memory[conversation_id] = {
            'context': context,
            'expires_at': expires_at,
            'last_updated': datetime.now()
        }
    
    def retrieve(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get conversation context if not expired"""
        if conversation_id not in self.memory:
            return None
        
        entry = self.memory[conversation_id]
        if datetime.now() > entry['expires_at']:
            del self.memory[conversation_id]
            return None
        
        return entry['context']
    
    def cleanup_expired(self):
        """Remove expired entries"""
        now = datetime.now()
        expired = [cid for cid, entry in self.memory.items() 
                  if now > entry['expires_at']]
        for cid in expired:
            del self.memory[cid]