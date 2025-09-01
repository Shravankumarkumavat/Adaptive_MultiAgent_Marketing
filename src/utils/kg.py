import os
import pandas as pd
from typing import List, Dict, Any


def load_kg(data_dir: str) -> pd.DataFrame:
    path = os.path.join(data_dir, "semantic_kg_triples.csv")
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        return pd.DataFrame(columns=["subject", "predicate", "object", "weight", "source"])


def recommend_topics_and_channels(kg_df: pd.DataFrame, lead_industry: str | None) -> Dict[str, Any]:
    """Very simple heuristic: if KG has relations targeting the lead's industry, propose top subjects; also suggest channels with higher weights."""
    if kg_df.empty:
        return {"topics": [], "channels": []}

    topics: List[str] = []
    channels: List[str] = []

    try:
        if lead_industry:
            targeted = kg_df[(kg_df["predicate"] == "targets") & (kg_df["object"].str.contains(lead_industry, case=False, na=False))]
            topics = targeted.sort_values("weight", ascending=False)["subject"].head(3).tolist()
        # Channels preferences from KG (subjects or objects that are known channels)
        chan_candidates = kg_df[(kg_df["predicate"].isin(["preferred_channel", "related_to", "boosts"]))]
        # choose entries where subject/object matches channel names
        def is_channel(x: str) -> bool:
            return x in {"Email", "SMS", "Web", "Social", "Ads", "Call"}
        chan_rows = []
        for _, r in chan_candidates.iterrows():
            if is_channel(str(r.get("subject"))):
                chan_rows.append((r.get("subject"), r.get("weight", 0.0)))
            if is_channel(str(r.get("object"))):
                chan_rows.append((r.get("object"), r.get("weight", 0.0)))
        if chan_rows:
            # aggregate by channel and sort by weight
            agg: Dict[str, float] = {}
            for ch, w in chan_rows:
                agg[ch] = agg.get(ch, 0.0) + float(w or 0.0)
            channels = [ch for ch, _ in sorted(agg.items(), key=lambda kv: kv[1], reverse=True)][:3]
    except Exception:
        pass

    return {"topics": topics, "channels": channels}


