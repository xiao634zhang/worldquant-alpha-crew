# -*- coding: utf-8 -*-
"""Test DeepSeek token limit"""

import json
from tools.ai_client import get_ai_client

# Load WorldQuant data
with open('worldquant_specs.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Get all fields
all_fields = [field['id'] for field in data['fields']]

# Get operators
worldquant_operators = [
    'rank', 'zscore', 'quantile', 'normalize', 'reverse', 'inverse',
    'ts_rank', 'ts_zscore', 'ts_delta', 'ts_sum', 'ts_delay',
    'ts_std_dev', 'ts_mean', 'ts_arg_min', 'ts_arg_max', 'ts_scale', 'ts_quantile',
    'sign', 'abs', 'log', 'exp', 'sqrt', 'power', 'max', 'min',
    'stddev', 'corr', 'cov', 'if', 'and', 'or', 'not'
]

# Build complete field list
all_fields_text = "\n".join([f"- {field}" for field in all_fields])

operators_text = ", ".join(worldquant_operators)

system_prompt = f"""You are a WorldQuant Alpha engineer.

Here are ALL WorldQuant data fields ({len(all_fields)} fields):

{all_fields_text}

Here are WorldQuant operators:
{operators_text}

Question: How many fields did you receive?"""

print("=" * 80)
print("Testing DeepSeek Token Limit")
print("=" * 80)

print(f"\nStatistics:")
print(f"  - Total fields: {len(all_fields)}")
print(f"  - Total operators: {len(worldquant_operators)}")
print(f"  - Field text length: {len(all_fields_text)} chars")
print(f"  - Estimated tokens: ~{len(all_fields_text)//2}")

print(f"\nSending to DeepSeek...")

# Initialize AI client
ai_client = get_ai_client('deepseek', 'config.yaml')

# Send request
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Confirm you received all fields and tell me how many."}
]

try:
    print(f"Calling DeepSeek API...")
    result = ai_client.chat_sync(messages)

    if result["success"]:
        print(f"\nSuccess! DeepSeek responded:")
        print(f"  Response length: {len(result['content'])} chars")
        print(f"  Response: {result['content']}")
    else:
        print(f"\nFailed! DeepSeek error:")
        print(f"  Error: {result['error']}")

except Exception as e:
    print(f"\nException: {str(e)}")

print("\n" + "=" * 80)
print("Test completed")
print("=" * 80)