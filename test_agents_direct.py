import sys
sys.path.insert(0, '.')

from tools.web_scraper import EastmoneyScraper
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.data_manager import DataManagerAgent
import json
import time

print("=" * 60)
print("使用200条研报数据测试三个智能体（直接调用）")
print("=" * 60)

# 1. 加载200条研报数据
print("\n1. 加载研报数据...")
with open('reports_200_final.json', 'r', encoding='utf-8') as f:
    reports = json.load(f)
print(f"✅ 加载了 {len(reports)} 条研报")

# 2. 测试策略分析师（分析1条研报）
print("\n" + "=" * 60)
print("2. 测试策略分析师智能体")
print("=" * 60)

report = reports[0]
print(f"\n研报标题: {report['title']}")
print(f"股票: {report['stock_name']} ({report['stock_code']})")

start_time = time.time()

strategy_analyst = StrategyAnalystAgent()

# 直接调用analyze方法
report_text = f"""
研报标题: {report['title']}
股票名称: {report['stock_name']}
股票代码: {report['stock_code']}
机构名称: {report['org_name']}
作者: {report['author']}
发布日期: {report['publish_date']}
评级: {report['rating']}
行业: {report['industry']}
目标价上限: {report.get('target_price', '')}
EPS本年度: {report.get('eps_this_year', '')}
EPS下年度: {report.get('eps_next_year', '')}
PE本年度: {report.get('pe_this_year', '')}
PE下年度: {report.get('pe_next_year', '')}
"""

strategy_result = strategy_analyst.analyze(report_text)

elapsed = time.time() - start_time
print(f"\n✅ 分析完成，耗时 {elapsed:.2f} 秒")
print(f"结果类型: {type(strategy_result)}")
print(f"结果内容:\n{json.dumps(strategy_result, ensure_ascii=False, indent=2)}")

# 3. 测试Alpha工程师
print("\n" + "=" * 60)
print("3. 测试Alpha工程师智能体")
print("=" * 60)

start_time = time.time()

alpha_engineer = AlphaEngineerAgent()
formula_result = alpha_engineer.generate_formula(strategy_result)

elapsed = time.time() - start_time
print(f"\n✅ 公式生成完成，耗时 {elapsed:.2f} 秒")
print(f"结果类型: {type(formula_result)}")
print(f"结果内容:\n{json.dumps(formula_result, ensure_ascii=False, indent=2)}")

# 4. 测试数据管理智能体
print("\n" + "=" * 60)
print("4. 测试数据管理智能体 - 获取数据字段")
print("=" * 60)

start_time = time.time()

data_manager = DataManagerAgent()
fields_result = data_manager.get_all_fields()

elapsed = time.time() - start_time
print(f"\n✅ 数据字段获取完成，耗时 {elapsed:.2f} 秒")
print(f"结果类型: {type(fields_result)}")
print(f"结果数量: {len(fields_result) if isinstance(fields_result, list) else 'N/A'}")

if isinstance(fields_result, list) and len(fields_result) > 0:
    print(f"前5个字段:")
    for field in fields_result[:5]:
        print(f"  - {field}")

# 5. 测试数据管理智能体 - 获取操作符
print("\n" + "=" * 60)
print("5. 测试数据管理智能体 - 获取操作符")
print("=" * 60)

start_time = time.time()

operators_result = data_manager.get_all_functions()

elapsed = time.time() - start_time
print(f"\n✅ 操作符获取完成，耗时 {elapsed:.2f} 秒")
print(f"结果类型: {type(operators_result)}")
print(f"结果数量: {len(operators_result) if isinstance(operators_result, list) else 'N/A'}")

if isinstance(operators_result, list) and len(operators_result) > 0:
    print(f"前5个操作符:")
    for op in operators_result[:5]:
        print(f"  - {op}")

# 保存测试结果
test_results = {
    "strategy_analysis": strategy_result,
    "alpha_formula": formula_result,
    "data_fields": fields_result,
    "operators": operators_result,
    "test_time": time.time(),
    "reports_used": len(reports)
}

with open('test_agents_results.json', 'w', encoding='utf-8') as f:
    json.dump(test_results, f, ensure_ascii=False, indent=2)

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("✅ 策略分析师: 成功分析研报")
print("✅ Alpha工程师: 成功生成公式")
print("✅ 数据管理: 成功获取数据字段和操作符")
print("\n测试结果已保存到 test_agents_results.json")
print("\n下一步: 测试WordQuant API登录和回测功能")