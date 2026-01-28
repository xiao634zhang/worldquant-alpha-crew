"""
展示WorldQuant平台的数据字段和操作符
"""

import json

# 加载数据
with open('worldquant_specs.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=" * 80)
print("WorldQuant平台数据字段和操作符展示")
print("=" * 80)

print(f"\n📊 统计信息:")
print(f"  - 获取时间: {data['fetch_time']}")
print(f"  - 数据集数量: {len(data['datasets'])}")
print(f"  - 数据字段总数: {data['summary']['total_fields']}")
print(f"  - 已使用字段: {data['summary']['used_fields']}")

# 统计字段类型
field_types = {}
for field in data['fields']:
    ft = field.get('type', 'UNKNOWN')
    field_types[ft] = field_types.get(ft, 0) + 1

print(f"\n📁 数据集列表:")
for i, ds in enumerate(data['datasets'], 1):
    print(f"  {i}. {ds['id']:15s} - {ds['name']}")
    print(f"     字段数: {ds['fieldCount']}, 覆盖率: {ds['coverage']:.2%}")

print(f"\n🔧 数据字段示例 (前30个):")
print(f"{'序号':<5} {'字段ID':<40} {'类型':<10} {'数据集':<15}")
print("-" * 80)
for i, field in enumerate(data['fields'][:30], 1):
    dataset_id = field.get('dataset', {}).get('id', 'N/A')
    print(f"{i:<5} {field['id']:<40} {field['type']:<10} {dataset_id:<15}")

print(f"\n📊 字段类型统计:")
for field_type, count in sorted(field_types.items(), key=lambda x: x[1], reverse=True):
    print(f"  - {field_type}: {count}")

print(f"\n🔍 按数据集统计字段数:")
dataset_counts = {}
for field in data['fields']:
    dataset_id = field.get('dataset', {}).get('id', 'unknown')
    dataset_counts[dataset_id] = dataset_counts.get(dataset_id, 0) + 1

for dataset_id, count in sorted(dataset_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  - {dataset_id}: {count} 个字段")

print("\n" + "=" * 80)
print("完成！")