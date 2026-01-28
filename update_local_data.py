# -*- coding: utf-8 -*-
"""
更新WorldQuant本地数据文件

用于定期更新worldquant_specs.json和worldquant_operators.json
不需要频繁运行，只在以下情况运行：
1. 首次初始化项目
2. WorldQuant平台更新了数据字段或操作符
3. 本地文件损坏或丢失
"""

import json
import os
import time
from datetime import datetime
from tools.worldquant_client import WorldQuantClient


def update_local_data():
    """更新本地数据文件"""
    print("=" * 80)
    print("更新WorldQuant本地数据文件")
    print("=" * 80)
    print()
    
    # 创建WorldQuant客户端
    print("1. 初始化WorldQuant客户端...")
    wq_client = WorldQuantClient("config.yaml")
    
    specs_file = 'worldquant_specs.json'
    operators_file = 'worldquant_operators.json'
    
    # 备份现有文件
    if os.path.exists(specs_file):
        backup_file = f"{specs_file}.backup"
        print(f"2. 备份现有文件: {specs_file} -> {backup_file}")
        os.rename(specs_file, backup_file)
    
    if os.path.exists(operators_file):
        backup_file = f"{operators_file}.backup"
        print(f"   备份现有文件: {operators_file} -> {backup_file}")
        os.rename(operators_file, backup_file)
    
    print()
    
    # 获取数据字段
    print("3. 从API获取数据字段...")
    start_time = time.time()
    
    try:
        fields_result = wq_client.get_data_fields_sync(
            instrument_type='EQUITY',
            region='USA',
            delay=1,
            universe='TOP3000'
        )
        
        if fields_result['success']:
            fields_data = fields_result['data']
            
            # 保存到本地文件
            with open(specs_file, 'w', encoding='utf-8') as f:
                json.dump(fields_data, f, ensure_ascii=False, indent=2)
            
            field_count = 0
            if 'results' in fields_data:
                field_count = len(fields_data['results'])
            
            elapsed = time.time() - start_time
            print(f"   ✅ 成功获取 {field_count} 个数据字段，耗时: {elapsed:.1f}秒")
            print(f"   ✅ 已保存到: {specs_file}")
        else:
            print(f"   ❌ 获取数据字段失败: {fields_result['error']}")
            return False
            
    except Exception as e:
        print(f"   ❌ 获取数据字段异常: {str(e)}")
        # 恢复备份
        if os.path.exists(f"{specs_file}.backup"):
            os.rename(f"{specs_file}.backup", specs_file)
        return False
    
    print()
    
    # 获取操作符
    print("4. 从API获取操作符...")
    start_time = time.time()
    
    try:
        operators_result = wq_client.get_operators_sync()
        
        if operators_result['success']:
            operators_data = operators_result['data']
            
            # 保存到本地文件
            with open(operators_file, 'w', encoding='utf-8') as f:
                json.dump(operators_data, f, ensure_ascii=False, indent=2)
            
            op_count = len(operators_data.get('operators', []))
            elapsed = time.time() - start_time
            print(f"   ✅ 成功获取 {op_count} 个操作符，耗时: {elapsed:.1f}秒")
            print(f"   ✅ 已保存到: {operators_file}")
        else:
            print(f"   ❌ 获取操作符失败: {operators_result['error']}")
            return False
            
    except Exception as e:
        print(f"   ❌ 获取操作符异常: {str(e)}")
        # 恢复备份
        if os.path.exists(f"{operators_file}.backup"):
            os.rename(f"{operators_file}.backup", operators_file)
        return False
    
    print()
    print("=" * 80)
    print("✅ 数据文件更新完成")
    print("=" * 80)
    print()
    print("本地数据文件:")
    print(f"  - {specs_file}")
    print(f"  - {operators_file}")
    print()
    print("提示:")
    print("  - 数据管理智能体现在会优先使用本地文件，无需每次调用API")
    print("  - 建议定期运行此脚本更新数据（如每月一次）")
    print("  - 或在WorldQuant平台更新后运行此脚本")
    print()
    
    return True


if __name__ == '__main__':
    success = update_local_data()
    exit(0 if success else 1)