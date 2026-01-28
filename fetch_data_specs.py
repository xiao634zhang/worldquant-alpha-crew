import json
import re
from datetime import datetime
from tools.worldquant_client import WorldQuantClient


def fetch_all_data_fields():
    print("=" * 60)
    print("1. 获取所有数据字段")
    print("=" * 60)

    client = WorldQuantClient('config.yaml')

    print("\n登录WorldQuant平台...")
    login_result = client.login_sync()
    if not login_result['success']:
        print(f"失败: {login_result['error']}")
        return None

    print("登录成功")

    print("\n获取数据字段...")
    result = client.get_data_fields_sync(
        instrument_type='EQUITY',
        region='USA',
        delay=1,
        universe='TOP3000'
    )

    if not result['success']:
        print(f"失败: {result['error']}")
        return None

    fields = result['data']
    print(f"成功: 获取到 {len(fields)} 个数据字段")

    return fields


def fetch_all_datasets():
    print("\n" + "=" * 60)
    print("2. 获取所有数据集")
    print("=" * 60)

    client = WorldQuantClient('config.yaml')

    print("\n获取数据集...")
    result = client.get_data_sets_sync(
        instrument_type='EQUITY',
        region='USA',
        delay=1,
        universe='TOP3000'
    )

    if not result['success']:
        print(f"失败: {result['error']}")
        return None

    datasets = result['data']
    print(f"成功: 获取到 {len(datasets)} 个数据集")

    return datasets


def analyze_formulas():
    print("\n" + "=" * 60)
    print("3. 分析已有公式")
    print("=" * 60)

    try:
        with open('test_agents_results.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        used_fields = set()
        formulas = []

        for item in data.get('multi_test', []):
            formula_data = item.get('formula', {})
            if formula_data:
                formula_str = formula_data.get('formula', '')
                formulas.append({
                    'name': formula_data.get('formula_name', ''),
                    'formula': formula_str,
                    'fields': formula_data.get('fields_used', [])
                })
                used_fields.update(formula_data.get('fields_used', []))

        print(f"成功: 从 {len(formulas)} 个公式中收集到 {len(used_fields)} 个字段")

        return list(used_fields), formulas

    except Exception as e:
        print(f"失败: {str(e)}")
        return None, None


def save_data(fields, datasets, used_fields, formulas, filename='worldquant_specs.json'):
    print("\n" + "=" * 60)
    print("4. 保存数据")
    print("=" * 60)

    data = {
        'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'summary': {
            'total_fields': len(fields) if fields else 0,
            'total_datasets': len(datasets) if datasets else 0,
            'used_fields': len(used_fields) if used_fields else 0,
            'formulas_count': len(formulas) if formulas else 0
        },
        'datasets': datasets,
        'fields': fields,
        'used_fields': used_fields,
        'formulas': formulas
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"成功: 保存到 {filename}")
    print(f"  - 数据集: {data['summary']['total_datasets']}")
    print(f"  - 数据字段: {data['summary']['total_fields']}")
    print(f"  - 已使用字段: {data['summary']['used_fields']}")
    print(f"  - 公式数量: {data['summary']['formulas_count']}")


def verify_fields(fields, used_fields):
    print("\n" + "=" * 60)
    print("5. 验证字段")
    print("=" * 60)

    if not fields or not used_fields:
        print("跳过: 数据不完整")
        return

    field_ids = {f['id'] for f in fields}

    matched = [f for f in used_fields if f in field_ids]
    missing = [f for f in used_fields if f not in field_ids]

    print(f"结果:")
    print(f"  - 匹配: {len(matched)}")
    print(f"  - 缺失: {len(missing)}")

    if missing:
        print(f"\n缺失字段:")
        for f in missing[:10]:
            print(f"    - {f}")


def main():
    print("\n" + "=" * 60)
    print("WorldQuant数据规范获取")
    print("=" * 60)

    fields = fetch_all_data_fields()
    datasets = fetch_all_datasets()
    used_fields, formulas = analyze_formulas()

    if fields and used_fields:
        verify_fields(fields, used_fields)

    save_data(fields, datasets, used_fields, formulas)

    print("\n" + "=" * 60)
    print("完成!")
    print("=" * 60)


if __name__ == '__main__':
    main()