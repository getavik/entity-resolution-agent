"""
Entity Resolution Agent - LLM Orchestrator
Uses qwen3.5:9b for intelligent deduplication reasoning
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import os
from datetime import datetime
from pathlib import Path

try:
    from langchain_ollama import ChatOllama
    from langchain_core.prompts import ChatPromptTemplate
except ImportError:
    print("Please install: pip install langchain-ollama")

class EntityResolutionAgent:
    def __init__(self, threshold: float = 0.85, min_confidence: float = 0.90,
                 llm_url: str = "http://localhost:11434", model_name: str = "qwen:0.5b"):
        self.threshold = threshold
        self.min_confidence = min_confidence
        self.llm_url = llm_url
        self.model_name = model_name

    def get_likely_keys(self, df: pd.DataFrame) -> List[Tuple[str, str]]:
        if len(df.columns) >= 2:
            return (df.columns[0], df.columns[1])
        return (df.columns[0],)

    def fuzzy_match_single(self, record1, record2, keys) -> float:
        score = 0.0
        for colname in keys[:3]:
            v1 = record1[colname]
            v2 = record2[colname]
            if pd.isna(v1) or pd.isna(v2):
                score += 0.3
            elif colname.lower() == "ssn":
                s1 = str(v1).upper()
                s2 = str(v2).upper()
                score += 1.0 if s1 == s2 else 0.1
            elif colname.lower() == "email":
                score += 0.8
            elif colname.lower() == "name":
                score += 0.1
            elif colname.lower() == "phone":
                score += 0.05
            else:
                score += 0.01
        return score

    def match_entities(self, df: pd.DataFrame, threshold: float = 0.85) -> List[Dict]:
        pairs = []
        likely_keys = self.get_likely_keys(df)
        limit = min(1000, len(df))
        sampled = df.head(limit)
        
        for idx1, rec1 in sampled.iterrows():
            for idx2, rec2 in sampled.iterrows():
                if idx1 < idx2:
                    score = self.fuzzy_match_single(rec1, rec2, likely_keys)
                    if score >= threshold:
                        pairs.append({"record1_id": idx1, "record2_id": idx2, "score": score})
        return pairs

    def merge_records(self, df: pd.DataFrame, pairs: List[Dict]) -> pd.DataFrame:
        result_records = {}
        for pair in pairs:
            if pair["score"] >= self.min_confidence:
                idx1, idx2 = pair["record1_id"], pair["record2_id"]
                rec1, rec2 = df.loc[idx1], df.loc[idx2]
                merged = {col: rec2[col] if pd.notna(rec2[col]) else rec1[col] for col in df.columns}
                merged["_auto_merged"] = True
                result_records[idx2] = merged
        return pd.DataFrame(list(result_records.values()), index=result_records.keys()) if result_records else pd.DataFrame()

    def generate_sample_data(self, n_rows: int = 100):
        import random
        data = []
        for i in range(n_rows):
            fn, ln = random.choice(["John","Jane","Bob","Alice"]), random.choice(["Smith","Jones","Brown","Davis"])
            data.append({
                "name": f"{ln}, {fn}",
                "ssn": f"{random.randint(100,999)}-{random.randint(10,99)}-{random.randint(1000,9999)}",
                "email": f"{fn.lower()}{random.randint(1,99)}@gmail.com",
                "phone": f"+1 ({random.randint(200,999)}) {random.randint(1000,9999)}-{random.randint(1000,9999)}",
                "address": f"{random.randint(100,999)} Main St, City",
                "account_number": f"ACC-{random.randint(10000,99999)}",
                "balance": f"${random.randint(100,50000):,.2f}"
            })
        return pd.DataFrame(data)
