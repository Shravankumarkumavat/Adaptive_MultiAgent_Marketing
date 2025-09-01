import os
import json
import pandas as pd
from typing import Dict, Any, List


def load_segments(data_dir: str) -> pd.DataFrame:
    """Load segments dataset from data/raw/segments.csv"""
    segments_path = os.path.join(data_dir, "segments.csv")
    try:
        return pd.read_csv(segments_path)
    except FileNotFoundError:
        return pd.DataFrame(columns=["segment_id", "name", "rules_json", "description"]) 


def match_lead_to_segments(lead: Dict[str, Any], segments_df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Return list of matching segment dicts for a given lead dict using simple rule evaluation."""
    if segments_df.empty:
        return []

    matches: List[Dict[str, Any]] = []
    for _, row in segments_df.iterrows():
        try:
            rules = json.loads(row.get("rules_json", "{}")) if isinstance(row.get("rules_json"), str) else {}
        except json.JSONDecodeError:
            rules = {}

        industry_ok = True
        if rules.get("industry") is not None:
            industry_ok = str(lead.get("industry", "")).strip() == str(rules["industry"]).strip()

        score_ok = True
        if rules.get("min_lead_score") is not None:
            try:
                score_ok = float(lead.get("lead_score", 0)) >= float(rules["min_lead_score"])
            except Exception:
                score_ok = False

        region_ok = True
        if rules.get("regions"):
            region_ok = str(lead.get("region", "")).strip() in set(rules["regions"]) 

        if industry_ok and score_ok and region_ok:
            matches.append({
                "segment_id": row.get("segment_id"),
                "name": row.get("name"),
                "preferred_channel": (rules.get("preferred_channel") if isinstance(rules, dict) else None),
                "rules": rules,
            })

    return matches


