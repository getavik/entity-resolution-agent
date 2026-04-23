import sys
sys.path.insert(0, '.')
from tools import EntityResolutionAgent

agent = EntityResolutionAgent(threshold=0.80)
print("✅ EntityResolutionAgent imported successfully!")
print("Testing match() function...")
df = agent.generate_sample_data(n=10)
print(f"Created sample data with {len(df)} rows")

keys = agent.get_likely_keys(df)
print(f"Using keys: {keys}")

duplicates = agent.match(df, threshold=0.80)
print(f"Found {len(duplicates)} potential duplicates")

merged = agent.merge(df, duplicates)
print(f"Merged {len(df) - len(merged)} duplicates, {len(merged)} unique remain")

print("\n✅ All tests passed! App should work now.")