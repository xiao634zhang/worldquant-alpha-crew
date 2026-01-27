"""
Alpha因子研究与回测系统 - 主程序入口
使用CrewAI框架
"""

import sys
from pathlib import Path
from crew import AlphaResearchCrew
import json


def test_full_workflow():
    """
    测试完整的工作流程
    """
    print("=" * 60)
    print("测试完整的工作流程")
    print("=" * 60)

    # 初始化研究团队
    crew = AlphaResearchCrew()

    # 测试用例：使用示例研报文本
    sample_report = """根据近期市场表现，小市值股票在牛市中表现优于大市值股票。
特别是市值在50亿以下、市盈率低于30倍、且最近一个月涨幅低于10%的股票，
在未来一个月内有较高的超额收益概率。建议关注成交量放大且价格突破20日均线的个股。
"""

    print("\n执行完整工作流程")
    print("-" * 60)

    input_data = {
        "text": sample_report,
        "source": "test_sample"
    }

    backtest_config = {
        "universe": "all",
        "start_date": "2020-01-01",
        "end_date": "2024-12-31",
        "frequency": "daily",
        "benchmark": "000300.SH"
    }

    result = crew.execute_full_workflow(input_data, backtest_config)

    if result["success"]:
        print(f"✓ 工作流程执行成功")
        print(f"\n摘要信息:")
        summary = result["summary"]
        print(f"  Alpha公式: {summary['formula']}")
        print(f"  年化收益率: {summary['annual_return']:.2%}")
        print(f"  夏普比率: {summary['sharpe_ratio']:.2f}")
        print(f"  最大回撤: {summary['max_drawdown']:.2%}")
        print(f"  综合评级: {summary['overall_rating']}")
        print(f"  建议: {summary['recommendation']}")

        # 保存结果到文件
        results_dir = Path("results")
        results_dir.mkdir(exist_ok=True)

        result_file = results_dir / f"backtest_result_{sys.argv[1] if len(sys.argv) > 1 else 'test'}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"\n结果已保存到: {result_file}")
    else:
        print(f"✗ 工作流程执行失败: {result.get('error', '未知错误')}")

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


def test_individual_agents():
    """
    测试各个智能体（向后兼容）
    """
    print("=" * 60)
    print("测试各个智能体")
    print("=" * 60)

    from agents.research_crawler import ResearchCrawlerAgent
    from agents.data_manager import DataManagerAgent
    from agents.strategy_analyst import StrategyAnalystAgent
    from agents.alpha_engineer import AlphaEngineerAgent
    from agents.backtester import BacktesterAgent
    from agents.critic import CriticAgent

    # 测试研报爬取
    print("\n1. 测试研报爬取智能体")
    print("-" * 60)
    crawler = ResearchCrawlerAgent()
    sample_report = """小市值股票表现优于大市值股票。市值在50亿以下、市盈率低于30倍的股票未来一个月有较高超额收益。"""
    crawl_result = crawler.execute({"text": sample_report, "source": "test"})
    print(f"  结果: {'✓ 成功' if crawl_result['success'] else '✗ 失败'}")

    if not crawl_result["success"]:
        return

    # 测试策略分析
    print("\n2. 测试策略分析师智能体")
    print("-" * 60)
    analyst = StrategyAnalystAgent()
    analysis_result = analyst.analyze(crawl_result["report_text"])
    print(f"  结果: ✓ 成功")
    print(f"  识别字段: {analysis_result['involved_fields']}")

    # 测试公式生成
    print("\n3. 测试Alpha工程师智能体")
    print("-" * 60)
    engineer = AlphaEngineerAgent()
    formula_result = engineer.generate_formula(analysis_result)
    print(f"  结果: ✓ 成功")
    print(f"  生成公式: {formula_result['formula']}")

    # 测试公式验证
    print("\n4. 测试数据管理智能体")
    print("-" * 60)
    data_manager = DataManagerAgent()
    validation_result = data_manager.validate_formula(formula_result["formula"])
    print(f"  结果: {'✓ 有效' if validation_result['is_valid'] else '✗ 无效'}")

    # 测试回测
    print("\n5. 测试回测师智能体")
    print("-" * 60)
    backtester = BacktesterAgent()
    backtest_result = backtester.execute_backtest(formula_result["formula"])
    print(f"  结果: {'✓ 成功' if backtest_result['success'] else '✗ 失败'}")
    if backtest_result["success"]:
        perf = backtest_result["performance"]
        print(f"  年化收益: {perf['annual_return']:.2%}")
        print(f"  夏普比率: {perf['sharpe_ratio']:.2f}")

    # 测试评审
    print("\n6. 测试评审员智能体")
    print("-" * 60)
    critic = CriticAgent()
    evaluation_result = critic.evaluate(
        backtest_result,
        analysis_result.get("core_logic", "")
    )
    print(f"  结果: ✓ 成功")
    print(f"  综合评级: {evaluation_result['overall_rating']}")
    print(f"  建议: {evaluation_result['recommendation']}")

    print("\n" + "=" * 60)
    print("所有智能体测试完成！")
    print("=" * 60)


def main():
    """
    主函数
    """
    print("\n" + "=" * 60)
    print("Alpha因子研究与回测系统")
    print("Version 2.0.0 - CrewAI框架")
    print("=" * 60)

    try:
        # 解析命令行参数
        if len(sys.argv) > 1 and sys.argv[1] == "--test-agents":
            # 测试各个智能体
            test_individual_agents()
        else:
            # 测试完整工作流程（默认）
            test_full_workflow()

        print("\n" + "=" * 60)
        print("程序执行完成！")
        print("=" * 60)
        return 0

    except Exception as e:
        print(f"\n✗ 程序运行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())