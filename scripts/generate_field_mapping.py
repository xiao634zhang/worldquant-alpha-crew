import json

print("=" * 60)
print("WorldQuant字段映射分析")
print("=" * 60)

# 加载数据
with open('worldquant_specs.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

fields = data['fields']
used_fields = data['used_fields']
formulas = data['formulas']

# 创建字段字典
field_dict = {f['id']: f for f in fields}

print(f"\n统计:")
print(f"  - WorldQuant总字段数: {len(fields)}")
print(f"  - 已使用字段数: {len(used_fields)}")

# 分类字段
matched = []
missing = []
suggestions = {}

for field in used_fields:
    if field in field_dict:
        d = field_dict[field].get('dataset', '')
        if isinstance(d, dict):
            d = d.get('id', '')
        matched.append({
            'id': field,
            'type': field_dict[field]['type'],
            'dataset': d
        })
    else:
        missing.append(field)
        # 查找相似字段
        similar = [f for f in fields if field.lower() in f['id'].lower()]
        if similar:
            suggestions[field] = [f['id'] for f in similar[:3]]

print(f"\n匹配情况:")
print(f"  - 匹配成功: {len(matched)}")
print(f"  - 缺失字段: {len(missing)}")

if matched:
    print(f"\n✅ 匹配成功的字段:")
    for i, f in enumerate(matched):
        print(f"  {i+1}. {f['id']} (类型: {f['type']}, 数据集: {f['dataset']})")

if missing:
    print(f"\n❌ 缺失的字段:")
    for i, f in enumerate(missing):
        print(f"  {i+1}. {f}")
        if f in suggestions:
            print(f"     建议替换为: {', '.join(suggestions[f])}")

# 显示字段类型分布
print(f"\n\n字段类型分布:")
type_counts = {}
for f in fields:
    t = f['type']
    type_counts[t] = type_counts.get(t, 0) + 1

for t, count in sorted(type_counts.items(), key=lambda x: -x[1]):
    print(f"  {t}: {count}")

# 显示数据集分布
print(f"\n\n数据集分布:")
dataset_counts = {}
for f in fields:
    d = f.get('dataset', 'unknown')
    # dataset可能是字典
    if isinstance(d, dict):
        d = d.get('id', 'unknown')
    dataset_counts[d] = dataset_counts.get(d, 0) + 1

for d, count in sorted(dataset_counts.items(), key=lambda x: -x[1])[:10]:
    print(f"  {d}: {count}")

# 生成字段映射建议
print(f"\n\n" + "=" * 60)
print("字段映射建议")
print("=" * 60)

mapping_report = []
for field in missing:
    if field in suggestions:
        mapping_report.append({
            'old_field': field,
            'suggested_fields': suggestions[field]
        })

if mapping_report:
    print(f"\n建议将以下字段映射到WorldQuant字段:")
    for i, m in enumerate(mapping_report):
        print(f"\n{i+1}. {m['old_field']} -> {', '.join(m['suggested_fields'])}")
else:
    print("\n没有可用的映射建议")

# 保存映射建议
output = {
    'matched_fields': matched,
    'missing_fields': missing,
    'suggestions': suggestions,
    'mapping_report': mapping_report
}

with open('field_mapping_report.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n\n详细报告已保存到: field_mapping_report.json")