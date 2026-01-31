"""
测试EPS增长和销售增长策略
基于研报：买入销售和EPS同时增长的股票
"""
from tools.worldquant_client import WorldQuantClient
from agents.data_manager import DataManagerAgent
from agents.backtester import BacktesterAgent

def test_eps_growth_strategy():
    print("=" * 80)
    print("EPS增长和销售增长策略测试")
    print("=" * 80)
    
    # 根据研报实现的不同版本
    strategies = [
        {
            "name": "eps_growth_1",
            "formula": "rank(ts_corr(ts_delta(eps, 252), sales_growth, 252))",
            "description": "EPS增长与销售增长的相关性（一年期）"
        },
        {
            "name": "eps_growth_2",
            "formula": "rank(ts_avg_diff(ts_delta(eps, 252), 252))",
            "description": "当前EPS增长与过去一年平均值的比较"
        },
        {
            "name": "eps_growth_3",
            "formula": "rank(ts_corr(ts_delta(eps, 252), sales_growth, 252)) * rank(ts_delta(eps, 252))",
            "description": "结合相关性和EPS增长趋势"
        }
    ]
    
    # 测试不同的中性化设置
    neutralizations = ["SECTOR", "SUBINDUSTRY", "INDUSTRY"]
    
    print("\n初始化...")
    data_manager = DataManagerAgent()
    data_manager.load_data_from_api()
    backtester = BacktesterAgent()
    
    for strat in strategies:
        print(f"\n{'=' * 80}")
        print(f"策略: {strat['name']}")
        print(f"公式: {strat['formula']}")
        print(f"说明: {strat['description']}")
        print(f"{'=' * 80}")
        
        for neutralization in neutralizations:
            print(f"\n  测试中性化: {neutralization}")
            
            result = backtester.execute_backtest(
                formula=strat['formula'],
                backtest_config={
                    "universe": "TOP1000",
                    "start_date": "2020-01-01",
                    "end_date": "2024-12-31",
                    "region": "USA",
                    "neutralization": neutralization,
                    "decay": 5
                }
            )
            
            if result["success"]:
                perf = result["performance"]
                print(f"    ✓ 回测成功")
                print(f"    📊 性能指标:")
                print(f"       🎯 适配度: {perf.get('fitness', 0):.2f}")
                print(f"       ⚡ 夏普比率: {perf.get('sharpe', 0):.2f}")
                print(f"       🔄 换手率: {perf.get('turnover', 0):.2%}")
                print(f"       💰 保证金: {perf.get('margin', 0):.2%}")
                print(f"       📈 做多数量: {perf.get('longCount', 0)}")
                print(f"       📉 做空数量: {perf.get('shortCount', 0)}")
                
                meets_fitness = perf.get('fitness', 0) >= 1.0
                meets_sharpe = perf.get('sharpe', 0) >= 1.25
                meets_turnover = 0.01 <= perf.get('turnover', 0) <= 0.7
                
                if meets_fitness and meets_sharpe and meets_turnover:
                    print(f"    🎉 达到提交条件！")
                    print(f"    🔗 详情: https://platform.worldquantbrain.com/simulations/{result['simulation_id']}")
                elif meets_fitness or meets_sharpe:
                    print(f"    ⚠️  部分达标，有潜力")
                else:
                    print(f"    ❌ 未达标")
            else:
                print(f"    ✗ 回测失败: {result.get('error', '未知错误')}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")
    print("\n总结:")
    print("- 如果某个策略在某种中性化设置下表现较好")
    print("- 可以进一步优化该策略的参数")
    print("- 如果所有策略都很差，可能需要调整策略方向")

if __name__ == "__main__":
    test_eps_growth_strategy()
