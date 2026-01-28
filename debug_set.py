# -*- coding: utf-8 -*-
"""Debug set operation"""

import re
import json

formula = "rank(ts_stddev(returns, 20)) * -1"

# Extract all words
pattern = r'\b[a-z_][a-z0-9_]*\b'
all_words = set(re.findall(pattern, formula.lower()))

print("all_words:", all_words)

# Load operators
with open('worldquant_operators.json', 'r', encoding='utf-8') as f:
    op_data = json.load(f)
    operators = [op.get('name', '') for op in op_data.get('operators', [])]

print("\noperators:", operators[:10], "...")

# Keywords
keywords = set(operators + ['if', 'else', 'and', 'or', 'not', 'true', 'false', 'null', 'x', 'n', 'y'])

print("\nkeywords (first 10):", list(keywords)[:10], "...")

# Check if ts_std_dev is in keywords
print(f"\n'ts_std_dev' in keywords:", 'ts_std_dev' in keywords)

# Extract fields
formula_fields = list(all_words - keywords)

print("\nall_words - keywords:", all_words - keywords)
print("\nextracted fields:", formula_fields)