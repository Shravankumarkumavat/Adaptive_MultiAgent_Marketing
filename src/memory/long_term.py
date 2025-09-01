import json
import pandas as pd
from typing import Dict, Any, List
from datetime import datetime
import os

class LongTermMemory:
    def __init__(self, data_path=None):
        if data_path is None:
            # Use relative path
            data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        
        self.data_path = data_path
        self.lead_profiles = {}
        self._load_lead_data()
    
    def _load_lead_data(self):
        """Load long-term lead preferences"""
        try:
            memory_file = os.path.join(self.data_path, "memory_long_term.csv")
            df = pd.read_csv(memory_file)
            for _, row in df.iterrows():
                self.lead_profiles[row['lead_id']] = {
                    'region': row['region'],
                    'industry': row['industry'],
                    'rfm_score': row['rfm_score'],
                    'preferences': json.loads(row['preferences_json']),
                    'last_updated': row['last_updated_at']
                }
        except FileNotFoundError:
            print("Long-term memory file not found, starting fresh")
        except Exception as e:
            print(f"Error loading long-term memory: {e}")
    
    def get_lead_profile(self, lead_id: str) -> Dict[str, Any]:
        """Get comprehensive lead profile"""
        return self.lead_profiles.get(lead_id, {
            'region': 'unknown',
            'industry': 'unknown',
            'rfm_score': 0.5,
            'preferences': {},
            'last_updated': None
        })
    
    def update_lead_preferences(self, lead_id: str, preferences: Dict[str, Any]):
        """Update lead preferences based on interactions"""
        if lead_id not in self.lead_profiles:
            self.lead_profiles[lead_id] = {'preferences': {}}
        
        self.lead_profiles[lead_id]['preferences'].update(preferences)
        self.lead_profiles[lead_id]['last_updated'] = datetime.now().isoformat()
