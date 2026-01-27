from tools.worldquant_client import WorldQuantClient
import requests

print("测试修复后的数据字段获取...")
print("步骤1: 创建客户端")
client = WorldQuantClient('config.yaml')

print("\n步骤2: 登录WorldQuant平台")
login_result = client.login_sync()
print(f"登录成功: {login_result['success']}")
if not login_result['success']:
    print(f"登录错误: {login_result.get('error', '未知错误')}")
    exit(1)

print("\n步骤3: 获取数据字段（只获取前50个）")
try:
    # 手动构建URL测试
    url = f"{client.base_url}/data-fields?instrumentType=EQUITY&region=USA&delay=1&universe=TOP3000&limit=50&offset=0"
    print(f"请求URL: {url}")

    response = client.session.get(url, timeout=30)
    print(f"响应状态码: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        count = data.get('count', 0)
        results = data.get('results', [])

        print(f"总数量: {count}")
        print(f"获取到: {len(results)} 个数据字段")

        if len(results) > 0:
            print(f"\n前3个数据字段:")
            for i, field in enumerate(results[:3]):
                field_id = field.get('id', 'N/A')
                field_name = field.get('name', 'N/A')
                field_type = field.get('type', 'N/A')
                print(f"{i+1}. ID={field_id}, Name={field_name}, Type={field_type}")

        print("\n✅ 数据字段获取成功！")
    else:
        print(f"❌ 错误: {response.status_code}")
        print(f"响应内容: {response.text[:500]}")

except Exception as e:
    print(f"❌ 异常: {str(e)}")
    import traceback
    traceback.print_exc()