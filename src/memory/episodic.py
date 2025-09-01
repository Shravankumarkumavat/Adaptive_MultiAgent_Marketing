import json
import pandas as pd
from typing import List, Dict, Any
import os

class EpisodicMemory:
    def __init__(self, data_path=None):
        if data_path is None:
            # Use relative path
            data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        
        self.episodes = []
        self._load_episodes(data_path)
    
    def _load_episodes(self, data_path):
        """Load successful interaction patterns"""
        try:
            memory_file = os.path.join(data_path, "memory_episodic.csv")
            df = pd.read_csv(memory_file)
            for _, row in df.iterrows():
                self.episodes.append({
                    'scenario': row['scenario'],
                    'actions': json.loads(row['action_sequence_json']),
                    'score': row['outcome_score'],
                    'notes': row['notes']
                })
        except FileNotFoundError:
            print("Episodic memory file not found")
        except Exception as e:
            print(f"Error loading episodic memory: {e}")
    
    def find_similar_scenarios(self, scenario: str, min_score=0.7) -> List[Dict[str, Any]]:
        """Find successful patterns for similar scenarios"""
        relevant = []
        for episode in self.episodes:
            if (scenario.lower() in episode['scenario'].lower() and 
                episode['score'] >= min_score):
                relevant.append(episode)
        
        return sorted(relevant, key=lambda x: x['score'], reverse=True)
    
    def record_episode(self, scenario: str, actions: List[str], score: float, notes=""):
        """Store new successful interaction pattern"""
        self.episodes.append({
            'scenario': scenario,
            'actions': actions,
            'score': score,
            'notes': notes
        })
