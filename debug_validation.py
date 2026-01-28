# -*- coding: utf-8 -*-
"""Debug formula validation"""

import re
import json

formula = "rank(ts_stddev(returns, 20)) * -1"

# Extract all words
pattern = r'\b[a-z_][a-z0-9_]*\b'
all_words = set(re.findall(pattern, formula.lower()))

print("All words in formula:", all_words)

# Load operators
with open('worldquant_operators.json', 'r', encoding='utf-8') as f:
    op_data = json.load(f)
    operators = [op.get('name', '') for op in op_data.get('operators', [])]

print("\nOperators:", operators)

# Load fields
with open('worldquant_specs.json', 'r', encoding='utf-8') as f:
    specs = json.load(f)
    fields = [f['id'] for f in specs.get('fields', [])]

print("\nFields count:", len(fields))
print("returns in fields:", 'returns' in fields)
print("ts_std_dev in operators:", 'ts_std_dev' in operators)

# Keywords
keywords = set(operators + ['if', 'else', 'and', 'or', 'not', 'true', 'false', 'null', 'x', 'n', 'y'])

print("\nKeywords:", keywords)

# Extract fields
formula_fields = list(all_words - keywords)

print("\nExtracted fields:", formula_fields)

# Validate
worldquant_field_set = set(fields)
missing_fields = [f for f in formula_fields if f not in worldquant_field_set]
matched_fields = [f for f in formula_fields if f in worldquant_field_set]

print("\nMatched:", matched_fields)
print("Missing:", missing_fields)