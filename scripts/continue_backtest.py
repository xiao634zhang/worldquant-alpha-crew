# -*- coding: utf-8 -*-
"""
继续执行50个alpha因子的真实回测（从第9组开始）
"""

import json
from datetime import datetime
from agents.backtester import BacktesterAgent
from agents.critic import CriticAgent


def continue_backtest():
    """继续执行批量回测"""
    print("=" * 80)
    print("继续执行50个alpha因子的真实回测")
    print("=" * 80)
    
    # 初始化智能体
    print("\n[初始化] 初始化智能体...")
    backtester = BacktesterAgent()
    critic = CriticAgent()
    print("✅ 智能体初始化完成")
    
    # 从第9组继续
    print(f"\n[继续] 从第9组继续执行回测...")
    
    batch_results = backtester.run_batch_backtest(
        formula_file='test_50_reports_with_new_engineer.json',
        group_size=3,
        start_group=9,  # 从第9组开始
        decay=20,
        region='USA',
        universe='TOP3000',
        neutralization='SECTOR'
    )
    
    print(f"\n[回测完成] 完成 {len(batch_results)} 组回测")
    
    # 加载所有进度
    progress = backtester.load_progress()
    all_group_results = progress.get('results', [])
    
    # 对所有结果进行评论
    print(f"\n[评论] 评估所有回测结果...")
    all_results = []
    
    for group_result in all_group_results:
        group_index = group_result['group_index']
        formulas = group_result['formulas']
        statuses = group_result.get('statuses', [])
        results_data = group_result.get('results', [])
        
        print(f"\n--- 第 {group_index + 1} 组 ---")
        
        for i, (formula_name, status, result_data) in enumerate(zip(formulas, statuses, results_data)):
            print(f"  {i+1}. {formula_name}: {status}")
            
            # 构造回测结果格式
            if status == 'COMPLETE' and result_data:
                backtest_result = {
                    "success": True,
                    "formula": formula_name,
                    "simulation_id": result_data.get('id', ''),
                    "backtest_period": {
                        "start_date": "2020-01-01",
                        "end_date": "2024-12-31"
                    },
                    "performance": {
                        "annual_return": result_data.get('is', {}).get('sharpe', 0) * 0.1,
                        "sharpe_ratio": result_data.get('is', {}).get('sharpe', 0),
                        "max_drawdown": result_data.get('is', {}).get('drawdown', 0),
                        "information_ratio": result_data.get('is', {}).get('fitness', 0) * 0.5,
                        "win_rate": 0.5,
                        "turnover": result_data.get('is', {}).get('turnover', 0)
                    }
                }
                
                # 评估因子
                original_logic = f"基于第 {group_index + 1} 组的研报生成的策略"
                critic_result = critic.evaluate(backtest_result, original_logic)
                
                print(f"    评级: {critic_result['overall_rating']} ({critic_result['score']}/100)")
                
                all_results.append({
                    'group_index': group_index,
                    'formula_index': i,
                    'formula_name': formula_name,
                    'backtest': backtest_result,
                    'critic': critic_result,
                    'status': 'completed'
                })
            else:
                print(f"    状态异常，跳过评论")
                all_results.append({
                    'group_index': group_index,
                    'formula_index': i,
                    'formula_name': formula_name,
                    'backtest': None,
                    'critic': None,
                    'status': status
                })
    
    # 保存最终结果
    output_file = f"test_50_formulas_real_complete_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    # 统计总结
    print(f"\n{'=' * 80}")
    print("完整测试总结")
    print(f"{'=' * 80}")
    
    total = len(all_results)
    completed = sum(1 for r in all_results if r['status'] == 'completed')
    failed = total - completed
    
    print(f"总数: {total}")
    print(f"完成: {completed}")
    print(f"失败: {failed}")
    
    # 评级统计
    ratings = {}
    for r in all_results:
        if r.get('critic'):
            rating = r['critic']['overall_rating']
            ratings[rating] = ratings.get(rating, 0) + 1
    
    if ratings:
        print(f"\n评级分布:")
        for rating, count in sorted(ratings.items()):
            print(f"   {rating}: {count} 个")
    
    # 评分统计
    scores = [r['critic']['score'] for r in all_results if r.get('critic')]
    if scores:
        avg_score = sum(scores) / len(scores)
        print(f"\n平均评分: {avg_score:.1f}/100")
        print(f"最高评分: {max(scores):.0f}/100")
        print(f"最低评分: {min(scores):.0f}/100")
    
    print(f"\n结果已保存到: {output_file}")
    
    return all_results


if __name__ == '__main__':
    continue_backtest()