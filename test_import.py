"""测试导入"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("测试1: 直接导入")
try:
    from tools.worldquant_client import WorldQuantClient
    print(f"✅ 成功导入: {WorldQuantClient}")
except Exception as e:
    print(f"❌ 导入失败: {e}")

print("\n测试2: 通过__init__.py导入")
try:
    from tools import WorldQuantClient
    print(f"✅ 成功导入: {WorldQuantClient}")
except Exception as e:
    print(f"❌ 导入失败: {e}")

print("\n测试3: 检查tools.worldquant_client模块")
try:
    import tools.worldquant_client
    print(f"✅ 模块存在")
    print(f"模块中的类: {[name for name in dir(tools.worldquant_client) if 'Client' in name]}")
except Exception as e:
    print(f"❌ 模块不存在: {e}")