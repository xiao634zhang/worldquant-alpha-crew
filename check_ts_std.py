# -*- coding: utf-8 -*-
"""Check ts_std operators"""

import json

with open('worldquant_operators.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

ops = [op for op in data['operators'] if 'ts_std' in op['name'].lower()]

print("All ts_std* operators:")
for i, op in enumerate(ops, 1):
    print(f"{i}. {op['name']:20s}: {op['definition']}")
    if op.get('description'):
        print(f"   {op['description']}")