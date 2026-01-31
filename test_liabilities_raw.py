"""
测试 liabilities/assets 原始因子
不做任何变形，直接使用原始比率
"""
from tools.worldquant_client import WorldQuantClient
from agents.data_manager import DataManagerAgent
from agents.backtester import BacktesterAgent

def test_liabilities_assets_raw():
    print("=" * 80)
    print("测试 liabilities/assets 原始因子（无变形）")
    print("=" * 80)
    
    # 直接使用原始比率，不做任何变形
    strategies = [
        {
            "name": "liabilities_div_assets",
            "formula": "liabilities/assets",
            "description": "直接使用负债/资产比率"
        },
        {
            "name": "negative_liabilities_div_assets",
            "formula": "-liabilities/assets",
            "description": "直接使用负债/资产比率的负数"
        }
    ]
    
    print("\n初始化...")
    data_manager = DataManagerAgent()
    data_manager.load_data_from_api()
    backtester = BacktesterAgent()
    
    results = []
    
    for i, strat in enumerate(strategies, 1):
        print(f"\n{'=' * 80}")
        print(f"策略 {i}/{len(strategies)}: {strat['name']}")
        print(f"{'=' * 80}")
        print(f"公式: {strat['formula']}")
        print(f"说明: {strat['description']}")
        
        print(f"\n执行回测...")
        result = backtester.execute_backtest(
            formula=strat['formula'],
            backtest_config={
                "universe": "TOP1000",
                "start_date": "2020-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 20
            }
        )
        
        if result["success"]:
            perf = result["performance"]
            print(f"\n✓ 回测成功")
            print(f"📊 性能指标:")
            print(f"   🎯 适配度: {perf.get('fitness', 0):.2f}")
            print(f"   ⚡ 夏普比率: {perf.get('sharpe', 0):.2f}")
            print(f"   🔄 换手率: {perf.get('turnover', 0):.2%}")
            print(f"   💰 保证金: {perf.get('margin', 0):.2%}")
            print(f"   📈 做多数量: {perf.get('longCount', 0)}")
            print(f"   📉 做空数量: {perf.get('shortCount', 0)}")
            
            meets_fitness = perf.get('fitness', 0) >= 1.0
            meets_sharpe = perf.get('sharpe', 0) >= 1.25
            meets_turnover = 0.01 <= perf.get('turnover', 0) <= 0.7
            
            if meets_fitness and meets_sharpe and meets_turnover:
                print(f"\n🎉 达到提交条件！")
                print(f"🔗 详情: https://platform.worldquantbrain.com/simulations/{result['simulation_id']}")
            elif meets_fitness or meets_sharpe:
                print(f"\n⚠️  部分达标")
            
            results.append({
                "name": strat['name'],
                "formula": strat['formula'],
                "fitness": perf.get('fitness', 0),
                "sharpe": perf.get('sharpe', 0),
                "turnover": perf.get('turnover', 0),
                "meets_criteria": meets_fitness and meets_sharpe and meets_turnover
            })
        else:
            print(f"\n✗ 回测失败: {result.get('error', '未知错误')}")
            results.append({
                "name": strat['name'],
                "formula": strat['formula'],
                "fitness": None,
                "sharpe": None,
                "turnover": None,
                "meets_criteria": False
            })
    
    # 总结结果
    print(f"\n{'=' * 80}")
    print("测试总结")
    print(f"{'=' * 80}")
    print(f"\n{'策略名称':<30} {'适配度':>10} {'夏普比率':>10} {'换手率':>10} {'达标':>6}")
    print("-" * 80)
    
    best_fitness = -999
    best_strategy = None
    
    for r in results:
        fitness_str = f"{r['fitness']:.2f}" if r['fitness'] is not None else "N/A"
        sharpe_str = f"{r['sharpe']:.2f}" if r['sharpe'] is not None else "N/A"
        turnover_str = f"{r['turnover']:.2%}" if r['turnover'] is not None else "N/A"
        meets_str = "✓" if r['meets_criteria'] else "✗"
        
        print(f"{r['name']:<30} {fitness_str:>10} {sharpe_str:>10} {turnover_str:>10} {meets_str:>6}")
        
        if r['fitness'] is not None and r['fitness'] > best_fitness:
            best_fitness = r['fitness']
            best_strategy = r
    
    if best_strategy:
        print(f"\n🏆 最佳策略: {best_strategy['name']}")
        print(f"   适配度: {best_strategy['fitness']:.2f}")
        print(f"   夏普比率: {best_strategy['sharpe']:.2f}")
        print(f"   公式: {best_strategy['formula']}")
    
    # 与之前测试的zscore版本对比
    print(f"\n{'=' * 80}")
    print("与变形版本对比")
    print(f"{'=' * 80}")
    print(f"\n{'策略名称':<35} {'适配度':>10} {'夏普比率':>10}")
    print("-" * 80)
    print(f"{'原始: liabilities/assets':<35} {results[0]['fitness']:>10.2f} {results[0]['sharpe']:>10.2f}")
    print(f"{'原始: -liabilities/assets':<35} {results[1]['fitness']:>10.2f} {results[1]['sharpe']:>10.2f}")
    print(f"{'Z-score: rank(-ts_zscore(liabilities/assets, 252))':<35} -0.01      -0.04")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")

if __name__ == "__main__":
    test_liabilities_assets_raw()