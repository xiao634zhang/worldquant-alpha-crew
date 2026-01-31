"""
测试简单因子：验证系统是否正常工作
"""
from tools.worldquant_client import WorldQuantClient
from agents.data_manager import DataManagerAgent
from agents.backtester import BacktesterAgent

def test_simple_factor():
    print("=" * 80)
    print("简单因子测试")
    print("=" * 80)
    
    simple_factors = [
        {
            "name": "simple_momentum",
            "formula": "rank(close) - rank(ts_delay(close, 1))",
            "description": "简单动量：今日排名减去昨日排名"
        }
    ]
    
    print("\n初始化...")
    data_manager = DataManagerAgent()
    data_manager.load_data_from_api()
    backtester = BacktesterAgent()
    
    for factor in simple_factors:
        print(f"\n测试: {factor['name']}")
        print(f"公式: {factor['formula']}")
        print(f"说明: {factor['description']}")
        
        result = backtester.execute_backtest(
            formula=factor['formula'],
            backtest_config={
                "universe": "TOP1000",
                "start_date": "2022-01-01",
                "end_date": "2024-12-31",
                "region": "USA",
                "neutralization": "SECTOR",
                "decay": 5
            }
        )
        
        if result["success"]:
            perf = result["performance"]
            print(f"\n✓ 回测成功")
            print(f"📊 WorldQuant性能指标:")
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
            else:
                print(f"\n⚠️  该因子未达到提交条件，但系统功能正常")
            
            print(f"🔗 查看详情: https://platform.worldquantbrain.com/simulations/{result['simulation_id']}")
        else:
            print(f"\n✗ 回测失败: {result.get('error', '未知错误')}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")

if __name__ == "__main__":
    test_simple_factor()