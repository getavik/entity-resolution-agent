"""Test tools.py syntax"""
import ast
import sys

filepath = r"B:\AI R&D\Projects\entity-resolution-agent\app\tools.py"

with open(filepath, 'r', encoding='utf-8') as f:
    source = f.read()

try:
    ast.parse(source)
    print("✅ tools.py syntax is valid!")
    print("File is ready to import by main.py")
except SyntaxError as e:
    print(f"❌ Syntax error in tools.py: {e}")
    sys.exit(1)