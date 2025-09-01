import pandas as pd
import networkx as nx
from typing import List, Tuple, Any

class SemanticMemory:
    def __init__(self, data_path="data/raw/"):
        self.graph = nx.DiGraph()
        self._load_knowledge_graph(data_path)
    
    def _load_knowledge_graph(self, data_path):
        """Load domain knowledge graph"""
        try:
            df = pd.read_csv(f"{data_path}semantic_kg_triples.csv")
            for _, row in df.iterrows():
                self.graph.add_edge(
                    row['subject'], row['object'],
                    predicate=row['predicate'],
                    weight=row['weight'],
                    source=row['source']
                )
        except FileNotFoundError:
            print("Semantic KG file not found")
    
    def find_related_concepts(self, concept: str, max_depth=2) -> List[str]:
        """Find related marketing concepts"""
        if concept not in self.graph:
            return []
        
        related = []
        for path_length in range(1, max_depth + 1):
            paths = nx.single_source_shortest_path(
                self.graph, concept, cutoff=path_length
            )
            for target, path in paths.items():
                if len(path) == path_length + 1:
                    related.append(target)
        
        return related
    
    def get_concept_score(self, concept1: str, concept2: str) -> float:
        """Calculate semantic similarity between concepts"""
        try:
            return nx.shortest_path_length(self.graph, concept1, concept2)
        except:
            return 0.0
