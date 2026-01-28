# -*- coding: utf-8 -*-
"""
监控回测进度
"""

import json
from agents.backtester import BacktesterAgent


def monitor_progress():
    """监控回测进度"""
    print("=" * 80)
    print("回测进度监控")
    print("=" * 80)
    
    backtester = BacktesterAgent()
    progress = backtester.load_progress()
    
    print(f"\n当前组: {progress['current_group']}")
    print(f"已完成组: {len(progress['completed_groups'])}")
    print(f"已完成组列表: {progress['completed_groups']}")
    
    results = progress.get('results', [])
    
    print(f"\n结果统计:")
    total_formulas = 0
    complete_count = 0
    error_count = 0
    
    for group_result in results:
        formulas = group_result.get('formulas', [])
        statuses = group_result.get('statuses', [])
        
        total_formulas += len(formulas)
        complete_count += statuses.count('COMPLETE')
        error_count += statuses.count('ERROR')
    
    print(f"   总公式数: {total_formulas}")
    print(f"   完成数: {complete_count}")
    print(f"   错误数: {error_count}")
    print(f"   成功率: {(complete_count/total_formulas*100):.1f}%" if total_formulas > 0 else "   成功率: N/A")
    
    # 显示最近的几个组
    print(f"\n最近的组:")
    for group_result in results[-3:]:
        group_index = group_result['group_index']
        formulas = group_result.get('formulas', [])
        statuses = group_result.get('statuses', [])
        
        print(f"\n第 {group_index + 1} 组:")
        for i, (formula, status) in enumerate(zip(formulas, statuses)):
            status_icon = "✅" if status == "COMPLETE" else "❌"
            print(f"   {status_icon} {formula}: {status}")


if __name__ == '__main__':
    monitor_progress()