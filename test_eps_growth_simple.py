"""
测试EPS增长和销售增长策略（简化版）
只测试最接近研报的版本
"""
from tools.worldquant_client import WorldQuantClient
from agents.data_manager import DataManagerAgent
from agents.backtester import BacktesterAgent

def test_eps_growth_strategy_simple():
    print("=" * 80)
    print("EPS增长和销售增长策略测试（简化版）")
    print("=" * 80)
    
    # 根据研报实现：使用ts_corr识别同时具有高EPS增长和销售增长的股票
    formula = "rank(ts_corr(ts_delta(eps, 252), sales_growth, 252))"
    
    print(f"\n策略说明:")
    print(f"- 使用 ts_corr 计算EPS增长和销售增长的相关性")
    print(f"- 252天约为一年（252个交易日）")
    print(f"- 选择相关性高的股票")
    print(f"\n公式: {formula}")
    
    print("\n初始化...")
    data_manager = DataManagerAgent()
    data_manager.load_data_from_api()
    backtester = BacktesterAgent()
    
    print("\n执行回测...")
    result = backtester.execute_backtest(
        formula=formula,
        backtest_config={
            "universe": "TOP1000",
            "start_date": "2020-01-01",
            "end_date": "2024-12-31",
            "region": "USA",
            "neutralization": "SECTOR",
            "decay": 5
        }
    )
    
    if result["success"]:
        perf = result["performance"]
        print(f"\n✓ 回测成功")
        print(f"\n📊 WorldQuant性能指标:")
        print(f"   🎯 适配度: {perf.get('fitness', 0):.2f}")
        print(f"   ⚡ 夏普比率: {perf.get('sharpe', 0):.2f}")
        print(f"   🔄 换手率: {perf.get('turnover', 0):.2%}")
        print(f"   💰 保证金: {perf.get('margin', 0):.2%}")
        print(f"   📈 做多数量: {perf.get('longCount', 0)}")
        print(f"   📉 做空数量: {perf.get('shortCount', 0)}")
        
        meets_fitness = perf.get('fitness', 0) >= 1.0
        meets_sharpe = perf.get('sharpe', 0) >= 1.25
        meets_turnover = 0.01 <= perf.get('turnover', 0) <= 0.7
        
        print(f"\n✅ 提交条件检查:")
        print(f"   适配度 (≥1.0): {'✓' if meets_fitness else '✗'} ({perf.get('fitness', 0):.2f})")
        print(f"   夏普比率 (≥1.25): {'✓' if meets_sharpe else '✗'} ({perf.get('sharpe', 0):.2f})")
        print(f"   换手率 (1%-70%): {'✓' if meets_turnover else '✗'} ({perf.get('turnover', 0):.2%})")
        
        if meets_fitness and meets_sharpe and meets_turnover:
            print(f"\n🎉 恭喜！该因子达到基本提交条件！")
            print(f"🔗 查看详情: https://platform.worldquantbrain.com/simulations/{result['simulation_id']}")
        elif meets_fitness or meets_sharpe:
            print(f"\n⚠️  该因子部分达标，有优化潜力")
        else:
            print(f"\n❌ 该因子未达到提交条件")
        
        print(f"\n🔗 查看详情: https://platform.worldquantbrain.com/simulations/{result['simulation_id']}")
    else:
        print(f"\n✗ 回测失败: {result.get('error', '未知错误')}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")

if __name__ == "__main__":
    test_eps_growth_strategy_simple()