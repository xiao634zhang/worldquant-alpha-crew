# -*- coding: utf-8 -*-
"""Show operators details"""

import json

with open('worldquant_operators.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total operators: {data['total_count']}")

print(f"\nCategories:")
for cat, count in data['categories'].items():
    print(f"  {cat}: {count}")

print(f"\nAll operators:")
for i, op in enumerate(data['operators'], 1):
    print(f"{i:3d}. {op['name']:20s} ({op['category']:15s}): {op['definition'][:60]}")