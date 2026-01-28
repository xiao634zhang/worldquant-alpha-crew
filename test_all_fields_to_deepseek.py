测试将所有WorldQuant字段和操作符发送给DeepSeek
检查是否会超过token限制
"""

import json
from tools.ai_client import get_ai_client

# 加载WorldQuant数据
with open('worldquant_specs.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 获取所有字段
all_fields = [field['id'] for field in data['fields']]

# 获取操作符（从BacktesterAgent中）
worldquant_operators = [
    # 基础操作符
    'rank', 'zscore', 'quantile', 'normalize', 'reverse', 'inverse',
    # 时间序列操作符
    'ts_rank', 'ts_zscore', 'ts_delta', 'ts_sum', 'ts_delay',
    'ts_std_dev', 'ts_mean', 'ts_arg_min', 'ts_arg_max', 'ts_scale', 'ts_quantile',
    # 其他操作符
    'sign', 'abs', 'log', 'exp', 'sqrt', 'power', 'max', 'min',
    'stddev', 'corr', 'cov', 'if', 'and', 'or', 'not'
]

# 构建包含所有字段的prompt
all_fields_text = "\n".join([f"- {field}" for field in all_fields])

operators_text = ", ".join(worldquant_operators)

system_prompt = f"""你是一位精通WorldQuant平台的Alpha因子工程师。

以下是WorldQuant平台的所有数据字段（共{len(all_fields)}个）：

{all_fields_text}

以下是WorldQuant平台支持的操作符和函数：
{operators_text}

请回答：你收到了多少个数据字段？"""

print("=" * 80)
print("测试DeepSeek token限制")
print("=" * 80)

print(f"\n📊 发送内容统计:")
print(f"  - 数据字段数量: {len(all_fields)}")
print(f"  - 操作符数量: {len(worldquant_operators)}")
print(f"  - 总字符数: {len(all_fields_text) + len(operators_text)}")
print(f"  - 预估token数: {(len(all_fields_text) + len(operators_text)) // 2}")  # 粗略估算

print(f"\n📝 发送完整prompt给DeepSeek...")

# 初始化AI客户端
ai_client = get_ai_client('deepseek', 'config.yaml')

# 发送请求
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "请确认你收到了所有字段，并告诉我有多少个字段。"}
]

try:
    print(f"正在调用DeepSeek API...")
    result = ai_client.chat_sync(messages)

    if result["success"]:
        print(f"\n✅ 成功！DeepSeek返回了响应:")
        print(f"  响应长度: {len(result['content'])} 字符")
        print(f"  响应内容: {result['content']}")
    else:
        print(f"\n❌ 失败！DeepSeek返回错误:")
        print(f"  错误信息: {result['error']}")

except Exception as e:
    print(f"\n❌ 异常: {str(e)}")

print("\n" + "=" * 80)
print("测试完成")
print("=" * 80)