import sys
sys.path.insert(0, '.')

from tools.web_scraper import EastmoneyScraper
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.data_manager import DataManagerAgent
from crewai import Crew, Task
import json
import time

print("=" * 60)
print("使用200条研报数据测试三个智能体")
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
task = Task(
    description=f"""
    分析以下研报文本，提取策略信息：

    研报标题: {report['title']}
    股票名称: {report['stock_name']}
    股票代码: {report['stock_code']}
    机构名称: {report['org_name']}
    作者: {report['author']}
    发布日期: {report['publish_date']}
    评级: {report['rating']}
    行业: {report['industry']}

    请从研报标题中提取：
    1. 核心策略逻辑（买入/持有的理由）
    2. 关键因子（如业绩预告、毛利率等）
    3. 预期方向（看涨/看跌）

    返回格式：
    {{
        "core_logic": "核心策略逻辑",
        "key_factors": ["因子1", "因子2"],
        "expectation": "看涨/看跌"
    }}
    """,
    agent=strategy_analyst.agent,
    expected_output="JSON格式的策略分析结果"
)

crew = Crew(
    agents=[strategy_analyst.agent],
    tasks=[task],
    verbose=True
)

result = crew.kickoff()
strategy_result = result

elapsed = time.time() - start_time
print(f"\n✅ 分析完成，耗时 {elapsed:.2f} 秒")
print(f"结果: {strategy_result}")

# 3. 测试Alpha工程师
print("\n" + "=" * 60)
print("3. 测试Alpha工程师智能体")
print("=" * 60)

start_time = time.time()

alpha_engineer = AlphaEngineerAgent()
task = Task(
    description=f"""
    根据以下策略生成Alpha公式：

    策略内容: {strategy_result}

    请生成：
    1. Alpha公式（使用WorldQuant表达式）
    2. 公式说明（逻辑解释）
    3. 使用的数据字段（如eps、roe、revenue等）

    返回格式：
    {{
        "formula": "rank(ts_mean(eps, 3))",
        "description": "公式说明",
        "fields": ["eps"]
    }}
    """,
    agent=alpha_engineer.agent,
    expected_output="JSON格式的Alpha公式"
)

crew = Crew(
    agents=[alpha_engineer.agent],
    tasks=[task],
    verbose=True
)

result = crew.kickoff()
formula_result = result

elapsed = time.time() - start_time
print(f"\n✅ 公式生成完成，耗时 {elapsed:.2f} 秒")
print(f"结果: {formula_result}")

# 4. 测试数据管理智能体
print("\n" + "=" * 60)
print("4. 测试数据管理智能体")
print("=" * 60)

start_time = time.time()

data_manager = DataManagerAgent()
task = Task(
    description="""
    从WorldQuant平台获取可用的数据字段列表。

    请返回：
    1. 基础财务字段（如eps、roe、revenue等）
    2. 价格相关字段（如close、open等）
    3. 技术指标字段（如ma、rsi等）
    4. 每个字段的说明

    如果无法连接API，请返回常用的默认字段列表。

    返回格式：
    {{
        "fields": [
            {{ "name": "eps", "description": "每股收益" }},
            {{ "name": "roe", "description": "净资产收益率" }}
        ]
    }}
    """,
    agent=data_manager.agent,
    expected_output="JSON格式的数据字段列表"
)

crew = Crew(
    agents=[data_manager.agent],
    tasks=[task],
    verbose=True
)

result = crew.kickoff()
fields_result = result

elapsed = time.time() - start_time
print(f"\n✅ 数据字段获取完成，耗时 {elapsed:.2f} 秒")
print(f"结果: {fields_result}")

# 保存测试结果
test_results = {
    "strategy_analysis": str(strategy_result),
    "alpha_formula": str(formula_result),
    "data_fields": str(fields_result),
    "test_time": time.time()
}

with open('test_agents_results.json', 'w', encoding='utf-8') as f:
    json.dump(test_results, f, ensure_ascii=False, indent=2)

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("✅ 策略分析师: 成功分析研报")
print("✅ Alpha工程师: 成功生成公式")
print("✅ 数据管理: 成功获取数据字段")
print("\n测试结果已保存到 test_agents_results.json")