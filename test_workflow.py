"""
测试完整工作流程
测试AI分析、公式生成、公式验证等功能
"""

import json
from pathlib import Path
from agents.research_crawler import ResearchCrawlerAgent
from agents.data_manager import DataManagerAgent
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.backtester import BacktesterAgent
from agents.critic import CriticAgent


def test_full_workflow():
    """
    测试完整工作流程
    """
    print("=" * 80)
    print("测试完整工作流程（AI分析 + 公式生成 + 公式验证 + 模拟回测）")
    print("=" * 80)

    # 测试研报
    sample_report = """
    根据近期市场研究，小市值股票在牛市阶段表现优于大市值股票。具体策略如下：

    1. 筛选市值在50亿以下的股票
    2. 市盈率（PE）低于30倍
    3. 股价突破20日均线
    4. 成交量较5日均量放大1倍以上

    预期该策略在未来一个月内能够获得超额收益。
    """

    print(f"\n测试研报:\n{sample_report}\n")

    # 步骤1: 研报爬取
    print("=" * 80)
    print("步骤1: 研报爬取")
    print("=" * 80)
    crawler = ResearchCrawlerAgent()
    crawl_result = crawler.execute({"text": sample_report, "source": "test"})

    if not crawl_result["success"]:
        print(f"✗ 研报爬取失败: {crawl_result['error']}")
        return False

    print(f"✓ 研报爬取成功")
    print(f"  长度: {crawl_result['metadata']['length']} 字符")
    print(f"  字数: {crawl_result['metadata']['word_count']} 字\n")

    # 步骤2: 策略分析（使用AI）
    print("=" * 80)
    print("步骤2: 策略分析（使用AI）")
    print("=" * 80)
    analyst = StrategyAnalystAgent()
    analysis_result = analyst.analyze(crawl_result["report_text"])

    if not analysis_result:
        print("✗ 策略分析失败")
        return False

    print("✓ 策略分析成功")
    print(f"  核心逻辑: {analysis_result.get('core_logic', 'N/A')}")
    print(f"  涉及字段: {analysis_result.get('involved_fields', [])}")
    print(f"  时间周期: {analysis_result.get('time_period', 'N/A')}")
    print(f"  预期关系: {analysis_result.get('expected_relation', 'N/A')}")
    print(f"  关键条件: {analysis_result.get('key_conditions', [])}\n")

    # 步骤3: 生成Alpha公式（使用AI）
    print("=" * 80)
    print("步骤3: 生成Alpha公式（使用AI）")
    print("=" * 80)
    engineer = AlphaEngineerAgent()
    formula_result = engineer.generate_formula(analysis_result)

    if not formula_result:
        print("✗ 公式生成失败")
        return False

    print("✓ 公式生成成功")
    print(f"  公式名称: {formula_result.get('formula_name', 'N/A')}")
    print(f"  Alpha公式: {formula_result.get('formula', 'N/A')}")
    print(f"  公式描述: {formula_result.get('description', 'N/A')}")
    print(f"  使用字段: {formula_result.get('fields_used', [])}\n")

    # 步骤4: 验证公式
    print("=" * 80)
    print("步骤4: 验证公式")
    print("=" * 80)
    data_manager = DataManagerAgent()
    validation_result = data_manager.validate_formula(formula_result["formula"])

    print(f"✓ 公式验证完成")
    print(f"  是否有效: {validation_result['is_valid']}")
    print(f"  使用字段: {validation_result.get('used_fields', [])}")
    print(f"  使用函数: {validation_result.get('used_functions', [])}")
    if validation_result['errors']:
        print(f"  错误: {validation_result['errors']}")
    if validation_result['warnings']:
        print(f"  警告: {validation_result['warnings']}\n")

    # 步骤5: 执行回测（模拟）
    print("=" * 80)
    print("步骤5: 执行回测（模拟）")
    print("=" * 80)
    backtester = BacktesterAgent()
    backtest_config = {
        "universe": "all",
        "start_date": "2020-01-01",
        "end_date": "2024-12-31",
        "frequency": "daily",
        "benchmark": "000300.SH"
    }
    backtest_result = backtester.execute_backtest(formula_result["formula"], backtest_config)

    if not backtest_result.get("success"):
        print(f"✗ 回测失败: {backtest_result.get('error', '未知错误')}")
        return False

    print("✓ 回测成功")
    perf = backtest_result["performance"]
    print(f"  年化收益率: {perf['annual_return']:.2%}")
    print(f"  夏普比率: {perf['sharpe_ratio']:.2f}")
    print(f"  最大回撤: {perf['max_drawdown']:.2%}")
    print(f"  信息比率: {perf['information_ratio']:.2f}")
    print(f"  胜率: {perf['win_rate']:.2%}")
    print(f"  换手率: {perf['turnover']:.2f}\n")

    # 步骤6: 评估因子
    print("=" * 80)
    print("步骤6: 评估因子")
    print("=" * 80)
    critic = CriticAgent()
    evaluation_result = critic.evaluate(
        backtest_result,
        analysis_result.get("core_logic", "")
    )

    print("✓ 因子评估完成")
    print(f"  综合评级: {evaluation_result['overall_rating']}")
    print(f"  评分: {evaluation_result['score']}")
    print(f"  建议: {evaluation_result['recommendation']}")
    print(f"  优点: {evaluation_result['strengths']}")
    print(f"  缺点: {evaluation_result['weaknesses']}")
    print(f"  优化建议: {evaluation_result['optimization_suggestions']}\n")

    # 保存结果
    print("=" * 80)
    print("保存结果")
    print("=" * 80)

    final_result = {
        "success": True,
        "workflow": {
            "step1_crawl": crawl_result,
            "step2_analysis": analysis_result,
            "step3_formula": formula_result,
            "step4_validation": validation_result,
            "step5_backtest": backtest_result,
            "step6_evaluation": evaluation_result
        },
        "summary": {
            "formula": formula_result["formula"],
            "annual_return": backtest_result["performance"]["annual_return"],
            "sharpe_ratio": backtest_result["performance"]["sharpe_ratio"],
            "max_drawdown": backtest_result["performance"]["max_drawdown"],
            "overall_rating": evaluation_result["overall_rating"],
            "recommendation": evaluation_result["recommendation"]
        }
    }

    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    result_file = results_dir / f"workflow_test_{json.dumps(crawl_result['metadata'])}.json"
    result_file = results_dir / "workflow_test.json"

    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump(final_result, f, ensure_ascii=False, indent=2)

    print(f"✓ 结果已保存到: {result_file}\n")

    # 总结
    print("=" * 80)
    print("工作流程测试完成！")
    print("=" * 80)
    print(f"\n摘要:")
    print(f"  公式: {formula_result['formula']}")
    print(f"  年化收益: {perf['annual_return']:.2%}")
    print(f"  夏普比率: {perf['sharpe_ratio']:.2f}")
    print(f"  最大回撤: {perf['max_drawdown']:.2%}")
    print(f"  综合评级: {evaluation_result['overall_rating']}")
    print(f"  建议: {evaluation_result['recommendation']}\n")

    return True


def main():
    """
    主函数
    """
    try:
        success = test_full_workflow()
        return 0 if success else 1
    except Exception as e:
        print(f"\n✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
