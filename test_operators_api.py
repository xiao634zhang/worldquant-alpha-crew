# -*- coding: utf-8 -*-
"""Test WorldQuant API for operators and functions"""

import json
from tools.worldquant_client import WorldQuantClient

print("=" * 80)
print("Testing WorldQuant API for Operators and Functions")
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

# Test different endpoints
endpoints_to_test = [
    '/operators',
    '/functions',
    '/data-operators',
    '/data-functions',
    '/expr-functions',
    '/alpha-functions',
    '/builtin-functions'
]

print("\n2. Testing different endpoints...")
for endpoint in endpoints_to_test:
    url = f"https://api.worldquantbrain.com{endpoint}"
    print(f"\nTesting: {endpoint}")
    
    try:
        response = session.get(url)
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"  Success! Response:")
            try:
                data = response.json()
                print(f"  Data type: {type(data)}")
                if isinstance(data, dict):
                    print(f"  Keys: {list(data.keys())}")
                    if 'count' in data:
                        print(f"  Count: {data['count']}")
                    if 'results' in data:
                        print(f"  Results count: {len(data['results'])}")
                        print(f"  First 5 results: {data['results'][:5]}")
                elif isinstance(data, list):
                    print(f"  List length: {len(data)}")
                    print(f"  First 5 items: {data[:5]}")
            except Exception as e:
                print(f"  JSON parse error: {e}")
                print(f"  Response text (first 200 chars): {response.text[:200]}")
        else:
            print(f"  Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"  Exception: {str(e)}")

print("\n" + "=" * 80)
print("Test completed")
print("=" * 80)