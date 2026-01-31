"""
测试EPS增长策略 - 调整回测参数
尝试更保守的参数设置
"""
from tools.worldquant_client import WorldQuantClient
from agents.data_manager import DataManagerAgent
from agents.backtester import BacktesterAgent

def test_adjusted_parameters():
    print("=" * 80)
    print("EPS增长策略 - 调整回测参数测试")
    print("=" * 80)
    
    formula = "rank(ts_corr(ts_delta(eps, 252), sales_growth, 252))"
    
    print(f"\n策略公式: {formula}")
    print(f"说明: EPS增长与销售增长的相关性（一年期）")
    
    # 不同的参数组合
    configs = [
        {
            "name": "原始参数",
            "config": {
                "universe": "TOP1000",
                "start_date": "2020-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 20
            }
        },
        {
            "name": "减少股票池",
            "config": {
                "universe": "TOP500",
                "start_date": "2020-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 20
            }
        },
        {
            "name": "减少Decay",
            "config": {
                "universe": "TOP1000",
                "start_date": "2020-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 5
            }
        },
        {
            "name": "减少股票池+减少Decay",
            "config": {
                "universe": "TOP500",
                "start_date": "2020-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 5
            }
        },
        {
            "name": "延长回测期+减少股票池",
            "config": {
                "universe": "TOP500",
                "start_date": "2019-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 5
            }
        },
        {
            "name": "排除2024年+减少股票池",
            "config": {
                "universe": "TOP500",
                "start_date": "2019-01-01",
                "end_date": "2023-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 5
            }
        },
        {
            "name": "更细粒度中性化",
            "config": {
                "universe": "TOP500",
                "start_date": "2019-01-01",
                "end_date": "2023-12-31",
                "region": "USA",
                "neutralization": "SUBINDUSTRY",
                "decay": 5
            }
        }
    ]
    
    print("\n初始化...")
    data_manager = DataManagerAgent()
    data_manager.load_data_from_api()
    backtester = BacktesterAgent()
    
    results = []
    
    for i, test_config in enumerate(configs, 1):
        print(f"\n{'=' * 80}")
        print(f"测试 {i}/{len(configs)}: {test_config['name']}")
        print(f"{'=' * 80}")
        print(f"参数:")
        for key, value in test_config['config'].items():
            print(f"  {key}: {value}")
        
        print(f"\n执行回测...")
        result = backtester.execute_backtest(
            formula=formula,
            backtest_config=test_config['config']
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
                "name": test_config['name'],
                "config": test_config['config'],
                "fitness": perf.get('fitness', 0),
                "sharpe": perf.get('sharpe', 0),
                "turnover": perf.get('turnover', 0),
                "meets_criteria": meets_fitness and meets_sharpe and meets_turnover
            })
        else:
            print(f"\n✗ 回测失败: {result.get('error', '未知错误')}")
            results.append({
                "name": test_config['name'],
                "config": test_config['config'],
                "fitness": None,
                "sharpe": None,
                "turnover": None,
                "meets_criteria": False
            })
    
    # 总结结果
    print(f"\n{'=' * 80}")
    print("测试总结")
    print(f"{'=' * 80}")
    print(f"\n{'配置名称':<25} {'适配度':>10} {'夏普比率':>10} {'换手率':>10} {'达标':>6}")
    print("-" * 80)
    
    best_fitness = -999
    best_config = None
    
    for r in results:
        fitness_str = f"{r['fitness']:.2f}" if r['fitness'] is not None else "N/A"
        sharpe_str = f"{r['sharpe']:.2f}" if r['sharpe'] is not None else "N/A"
        turnover_str = f"{r['turnover']:.2%}" if r['turnover'] is not None else "N/A"
        meets_str = "✓" if r['meets_criteria'] else "✗"
        
        print(f"{r['name']:<25} {fitness_str:>10} {sharpe_str:>10} {turnover_str:>10} {meets_str:>6}")
        
        if r['fitness'] is not None and r['fitness'] > best_fitness:
            best_fitness = r['fitness']
            best_config = r
    
    if best_config:
        print(f"\n🏆 最佳配置: {best_config['name']}")
        print(f"   适配度: {best_config['fitness']:.2f}")
        print(f"   夏普比率: {best_config['sharpe']:.2f}")
        print(f"   参数: {best_config['config']}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")

if __name__ == "__main__":
    test_adjusted_parameters()
