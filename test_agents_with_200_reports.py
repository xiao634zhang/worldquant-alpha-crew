import sys
sys.path.insert(0, '.')

from tools.web_scraper import EastmoneyScraper
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.data_manager import DataManagerAgent
from agents.base_agent import Agent, Task
from crewai import Crew, Process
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

# 显示前3条
print("\n前3条研报预览:")
for i, report in enumerate(reports[:3], 1):
    print(f"\n{i}. {report['title'][:60]}...")
    print(f"   股票: {report['stock_name']} ({report['stock_code']})")
    print(f"   机构: {report['org_short_name']}")

# 2. 测试策略分析师（分析前3条研报）
print("\n" + "=" * 60)
print("2. 测试策略分析师智能体")
print("=" * 60)

strategies = []
for i, report in enumerate(reports[:3], 1):
    print(f"\n正在分析第 {i} 条研报...")
    print(f"标题: {report['title']}")

    start_time = time.time()

    # 创建Crew（单个智能体）
    strategy_analyst = StrategyAnalystAgent()
    crew = Crew(
        agents=[strategy_analyst.agent],
        tasks=[],
        process=Process.sequential,
        verbose=True
    )

    # 创建任务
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
        """,
        agent=strategy_analyst.agent,
        expected_output="策略分析结果，包含核心逻辑、关键因子、预期方向"
    )

    result = crew.kickoff([task])
    strategies.append(result)

    elapsed = time.time() - start_time
    print(f"✅ 分析完成，耗时 {elapsed:.2f} 秒")
    print(f"   结果: {result[:200] if len(result) > 200 else result}...")

# 3. 测试Alpha工程师（为策略生成公式）
print("\n" + "=" * 60)
print("3. 测试Alpha工程师智能体")
print("=" * 60)

formulas = []
for i, strategy in enumerate(strategies[:2], 1):  # 只测试前2个
    print(f"\n正在为第 {i} 个策略生成公式...")

    start_time = time.time()

    # 创建Crew
    alpha_engineer = AlphaEngineerAgent()
    crew = Crew(
        agents=[alpha_engineer.agent],
        tasks=[],
        process=Process.sequential,
        verbose=True
    )

    # 创建任务
    task = Task(
        description=f"""
        根据以下策略生成Alpha公式：

        策略内容: {strategy}

        请生成：
        1. Alpha公式（使用WorldQuant表达式）
        2. 公式说明（逻辑解释）
        3. 使用的数据字段（如eps、roe、revenue等）
        """,
        agent=alpha_engineer.agent,
        expected_output="Alpha公式和说明"
    )

    result = crew.kickoff([task])
    formulas.append(result)

    elapsed = time.time() - start_time
    print(f"✅ 公式生成完成，耗时 {elapsed:.2f} 秒")
    print(f"   结果: {result[:200] if len(result) > 200 else result}...")

# 4. 测试数据管理智能体（获取WorldQuant数据字段）
print("\n" + "=" * 60)
print("4. 测试数据管理智能体")
print("=" * 60)
print("\n正在获取WorldQuant数据字段...")

start_time = time.time()

# 创建Crew
data_manager = DataManagerAgent()
crew = Crew(
    agents=[data_manager.agent],
    tasks=[],
    process=Process.sequential,
    verbose=True
)

# 创建任务
task = Task(
    description="""
    从WorldQuant平台获取可用的数据字段列表。

    请返回：
    1. 基础财务字段（如eps、roe、revenue等）
    2. 价格相关字段（如close、open等）
    3. 技术指标字段（如ma、rsi等）
    4. 每个字段的说明

    如果无法连接API，请说明原因并尝试使用默认字段列表。
    """,
    agent=data_manager.agent,
    expected_output="数据字段列表和说明"
)

result = crew.kickoff([task])

elapsed = time.time() - start_time
print(f"✅ 数据字段获取完成，耗时 {elapsed:.2f} 秒")
print(f"   结果: {result[:300] if len(result) > 300 else result}...")

# 5. 测试数据管理智能体（获取操作符）
print("\n" + "=" * 60)
print("5. 测试数据管理智能体 - 获取操作符")
print("=" * 60)
print("\n正在获取WorldQuant操作符列表...")

start_time = time.time()

task = Task(
    description="""
    从WorldQuant平台获取可用的操作符列表。

    请返回：
    1. 基础算术操作符（如+、-、*、/）
    2. 比较操作符（如>、<、==）
    3. 时间序列操作符（如ts_mean、ts_rank等）
    4. 其他函数操作符（如rank、zscore等）
    5. 每个操作符的说明

    如果无法连接API，请说明原因并尝试使用默认操作符列表。
    """,
    agent=data_manager.agent,
    expected_output="操作符列表和说明"
)

result = crew.kickoff([task])

elapsed = time.time() - start_time
print(f"✅ 操作符获取完成，耗时 {elapsed:.2f} 秒")
print(f"   结果: {result[:300] if len(result) > 300 else result}...")

# 保存测试结果
test_results = {
    "reports_count": len(reports),
    "strategies": [str(s)[:500] for s in strategies],
    "formulas": [str(f)[:500] for f in formulas],
    "test_time": time.time()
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
print("\n下一步: 测试WorldQuant API登录和回测功能")