# -*- coding: utf-8 -*-
"""Fetch all WorldQuant operators with full details"""

import json
from tools.worldquant_client import WorldQuantClient

print("=" * 80)
print("Fetching WorldQuant Operators")
print("=" * 80)

# Initialize client
client = WorldQuantClient('config.yaml')

# Login
print("\n1. Logging in to WorldQuant...")
login_result = client.login_sync()
if not login_result['success']:
    print(f"Login failed: {login_result['error']}")
    exit(1)

session = client.session

# Fetch operators
print("\n2. Fetching operators...")
url = "https://api.worldquantbrain.com/operators"
response = session.get(url)

if response.status_code == 200:
    operators = response.json()
    print(f"Success! Fetched {len(operators)} operators")
    
    # Group by category
    categories = {}
    for op in operators:
        category = op.get('category', 'Unknown')
        if category not in categories:
            categories[category] = []
        categories[category].append(op)
    
    print(f"\n3. Operator Categories:")
    for category, ops in sorted(categories.items()):
        print(f"  {category}: {len(ops)} operators")
    
    # Save to JSON
    output_data = {
        "fetch_time": json.dumps({"operators": operators}),
        "total_count": len(operators),
        "categories": {cat: len(ops) for cat, ops in categories.items()},
        "operators": operators
    }
    
    output_file = "worldquant_operators.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n4. Saved to {output_file}")
    
    # Show examples from each category
    print(f"\n5. Example Operators:")
    for category, ops in sorted(categories.items()):
        print(f"\n{category}:")
        for op in ops[:3]:  # Show first 3 from each category
            print(f"  - {op['name']}: {op['definition']}")
            if op['description']:
                print(f"    {op['description']}")
    
else:
    print(f"Failed to fetch operators: {response.status_code}")
    print(f"Error: {response.text}")

print("\n" + "=" * 80)
print("Completed")
print("=" * 80)