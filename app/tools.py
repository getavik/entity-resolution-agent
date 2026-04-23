"""
Entity Resolution Agent
Simplified version for banking duplicate detection
"""
import pandas as pd
from rapidfuzz import fuzz

try:
    from langchain_ollama import ChatOllama
except ImportError:
    ChatOllama = None

class EntityResolutionAgent:
    def __init__(self, threshold=0.80, confidence=0.90):
        self.threshold = threshold
        self.confidence = confidence

    def get_likely_keys(self, df):
        cols = [str(c).lower() for c in df.columns]
        if "ssn" in cols:
            ssn = str(df.columns[cols.index("ssn")])
        else:
            ssn = None
        
        if "email" in cols:
            email = str(df.columns[cols.index("email")])
        else:
            email = None
        
        if ssn and email:
            return (ssn, email)
        elif ssn:
            return (ssn, str(df.columns[cols.index("name")] if "name" in cols else str(df.columns[1])))
        elif email:
            return (email, str(df.columns[cols.index("name")] if "name" in cols else str(df.columns[1])))
        elif len(df.columns) >= 2:
            return (df.columns[0], df.columns[1])
        return [(df.columns[0],)] if len(df.columns) > 0 else []

    def fuzzy_match(self, r1, r2, keys):
        score = 0.0
        details = {}
        
        for col in keys:
            if col not in r1 or col not in r2:
                continue
            v1, v2 = r1[col], r2[col]
            if v1 is None or pd.isna(v1) or v2 is None or pd.isna(v2):
                continue
            
            col_lower = str(col).lower()
            details[col_lower] = ""
            
            if col_lower == "ssn":
                s1 = str(v1).upper().strip().replace("-", "").replace("/", "")
                s2 = str(v2).upper().strip().replace("-", "").replace("/", "")
                match = 1.0 if s1 == s2 else 0.0
                score += match * 1.0
                details[col_lower] = "MATCH: " + s1 + " vs " + s2
            
            elif col_lower == "name":
                name_sim = fuzz.WRatio(str(v1), str(v2))
                is_similar = name_sim >= 0.6
                score += name_sim / 100 * (0.6 + is_similar * 0.4)
                details[col_lower] = "SIMILAR: " + str(v1)[:12] + " vs " + str(v2)[:12] + str(name_sim)
            
            elif col_lower == "email":
                try:
                    if "@" in v1 and "@" in v2:
                        domain1 = str(v1).lower().split("@")[1]
                        domain2 = str(v2).lower().split("@")[1]
                        if domain1 == domain2:
                            local_sim = fuzz.token_sort_ratio(str(v1).split("@")[0], str(v2).split("@")[0])
                            score += local_sim / 100 * 0.5
                            details[col_lower] = "SAME DOMAIN: " + domain1
                except Exception:
                    pass
            
            elif col_lower in ["phone", "phone number"]:
                try:
                    p1 = "".join(c for c in str(v1) if c.isdigit())
                    p2 = "".join(c for c in str(v2) if c.isdigit())
                    if p1 and p2:
                        phone_sim = fuzz.token_sort_ratio(p1, p2)
                        score += phone_sim / 100 * 0.3
                        details[col_lower] = "SIMILAR: " + str(phone_sim)
                except:
                    pass
            
            elif col_lower in ["address", "street address"]:
                try:
                    addr_sim = fuzz.token_sort_ratio(str(v1), str(v2))
                    if addr_sim >= 0.8:
                        score += addr_sim / 100 * 0.2
                        details[col_lower] = "SIMILAR: " + str(addr_sim)
                except:
                    pass
        
        base_score = score / max(len(keys), 1)
        if base_score < 0.5:
            base_score = 0.0
        
        return base_score, details

    def match(self, df, threshold=0.80):
        keys = self.get_likely_keys(df)
        sampled = df.head(200)
        duplicates = []
        
        print(f"Matching columns: {keys}")
        print(f"Sampled: {len(sampled)} rows")
        
        for i in range(len(sampled)):
            for j in range(i + 1, len(sampled)):
                idx1 = sampled.index[i]
                idx2 = sampled.index[j]
                r1 = sampled.iloc[i]
                r2 = sampled.iloc[j]
                
                if r1.get("_merged") or r2.get("_merged"):
                    continue
                
                score, details = self.fuzzy_match(r1, r2, keys)
                
                if score >= threshold:
                    duplicates.append({
                        "idx1": idx1,
                        "idx2": idx2,
                        "score": score,
                        "details": details
                    })
                    r1["_merged"] = 1
        
        print(f"Found {len(duplicates)} potential duplicates")
        return duplicates

    def merge(self, df, duplicates, min_confidence=0.90):
        original_len = len(df)
        merge_count = 0
        original_index = df.index.tolist()
        
        # Create set of indices to drop
        to_drop = set()
        
        for dup in duplicates:
            if dup["score"] >= min_confidence:
                idx1 = dup["idx1"]
                idx2 = dup["idx2"]
                to_drop.add(idx1)
                merge_count += 1
        
        # Drop to_drop indices and filter
        to_keep = [idx for idx in original_index if idx not in to_drop]
        df = df.loc[to_keep].reset_index(drop=True)
        
        print(f"Merged {merge_count} duplicates, {len(df)} unique records remain")
        return df

    def generate_sample_data(self, n=100):
        import random
        fnames = ["Jonathan", "Michael", "Jessica", "David", "Jennifer", "Robert", "Sarah"]
        lnames = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller"]
        cities = ["New York", "Los Angeles", "Chicago", "Houston"]
        rows = []
        
        for _ in range(n):
            fn = random.choice(fnames)
            ln = random.choice(lnames)
            
            if random.random() < 0.2:
                name = f"{ln[1:]} {fn}" if len(ln) > 1 else f"{ln}, {fn}"
            else:
                name = f"{ln}, {fn}"
            
            ssn = f"{random.randint(100,999)}-{random.randint(10,99)}-{random.randint(1000,9999)}" if random.random() < 0.8 else None
            email = f"{fn.lower()}..{ln.lower()}@gmail.com"
            
            rows.append({
                "name": name,
                "ssn": ssn,
                "email": email,
                "phone": f"+1 ({random.randint(200,999)}) {random.randint(1000,9999)}-{random.randint(1000,9999)}",
                "address": f"{random.randint(100,999)} Main St, {random.choice(cities)}",
                "account_number": f"ACC-{random.randint(10000,99999)}",
                "account_type": random.choice(["Checking", "Savings", "CD"]),
                "balance": f"${random.randint(100,50000)}"
            })
        
        return pd.DataFrame(rows)