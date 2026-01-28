"""
测试Alpha工程师和回测师的公式验证功能
"""

import json
from agents.alpha_engineer import AlphaEngineerAgent
from agents.backtester import BacktesterAgent

print("=" * 60)
print("测试WorldQuant公式验证功能")
print("=" * 60)

# 1. 测试Alpha工程师
print("\n1. 测试Alpha工程师智能体")
print("-" * 60)

alpha_engineer = AlphaEngineerAgent('config.yaml')

# 创建一个测试策略
test_strategy = {
    "core_logic": "选择市值较小、市盈率较低的股票，预期会有超额收益",
    "involved_fields": ["market_cap", "pe_ratio"],
    "time_period": "daily",
    "expected_relation": "positive",
    "key_conditions": [
        {"field": "market_cap", "operator": "<", "value": "50000000000"},
        {"field": "pe_ratio", "operator": "<", "value": "20"}
    ]
}

print(f"策略分析: {test_strategy['core_logic']}")
print(f"策略中涉及的字段: {test_strategy['involved_fields']}")

# 生成公式
print("\n生成Alpha公式...")
result = alpha_engineer.generate_formula(test_strategy)

if result:
    print(f"\n✅ 公式生成成功:")
    print(f"  公式名称: {result.get('formula_name', 'N/A')}")
    print(f"  Alpha公式: {result.get('formula', 'N/A')}")
    print(f"  使用字段: {result.get('fields_used', [])}")
    print(f"  公式说明: {result.get('description', 'N/A')}")

    # 检查验证结果
    if 'validation_warning' in result:
        warning = result['validation_warning']
        print(f"\n⚠️  字段验证警告:")
        print(f"  匹配字段: {warning['matched_fields']}")
        print(f"  缺失字段: {warning['missing_fields']}")
        print(f"  匹配数量: {warning['matched_count']}/{warning['total_used']}")
    else:
        print(f"\n✅ 字段验证通过")

# 2. 测试回测师
print("\n" + "=" * 60)
print("2. 测试回测师智能体")
print("-" * 60)

backtester = BacktesterAgent('config.yaml')

# 测试公式
test_formulas = [
    "rank(cap)",  # 正确的字段
    "rank(close) * sign(returns)",  # 正确的字段
    "rank(market_cap)",  # 错误的字段（应该是cap）
    "rank(pe_ratio)",  # 错误的字段（应该是news_pe_ratio）
]

for formula in test_formulas:
    print(f"\n测试公式: {formula}")
    validation = backtester.validate_formula(formula)

    if validation['valid']:
        print(f"  ✅ 验证通过")
        print(f"     使用字段: {validation['matched_fields']}")
    else:
        print(f"  ❌ 验证失败")
        print(f"     匹配字段: {validation['matched_fields']}")
        print(f"     缺失字段: {validation['missing_fields']}")
        print(f"     匹配数量: {validation['matched_count']}/{validation['total_used']}")

# 3. 测试使用真实字段的公式
print("\n" + "=" * 60)
print("3. 测试使用真实WorldQuant字段的公式")
print("-" * 60)

good_formulas = [
    "rank(cap) * -1",  # 市值反转
    "rank(ts_mean(returns, 20))",  # 20日均值排名
    "rank(close) * sign(ts_delta(close, 5))",  # 价格动量
    "rank(news_pe_ratio) * -1",  # 低市盈率
    "rank(ts_stddev(returns, 20)) * -1",  # 低波动率
]

for formula in good_formulas:
    print(f"\n公式: {formula}")
    validation = backtester.validate_formula(formula)
    print(f"  结果: {'✅ 通过' if validation['valid'] else '❌ 失败'}")
    print(f"  字段: {validation['matched_fields']}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)