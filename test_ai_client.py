"""
测试AI客户端
验证DeepSeek和Qwen API连接
"""

from tools.ai_client import DeepSeekClient, QwenVLClient, get_ai_client


def test_deepseek_client():
    """测试DeepSeek客户端"""
    print("=" * 60)
    print("测试DeepSeek客户端")
    print("=" * 60)

    try:
        client = DeepSeekClient()

        # 测试简单对话
        messages = [
            {"role": "system", "content": "你是一个专业的量化策略分析师。"},
            {"role": "user", "content": "请简单介绍一下什么是Alpha因子。"}
        ]

        print("\n发送测试请求...")
        result = client.chat_sync(messages)

        if result["success"]:
            print("✓ DeepSeek API调用成功")
            print(f"\n响应内容:")
            print(result["content"])
            print(f"\nToken使用: {result['usage']}")
            return True
        else:
            print(f"✗ DeepSeek API调用失败: {result['error']}")
            return False

    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_qwen_client():
    """测试Qwen客户端"""
    print("\n" + "=" * 60)
    print("测试Qwen3-vl-plus客户端")
    print("=" * 60)

    try:
        client = QwenVLClient()

        # 测试简单对话
        messages = [
            {"role": "system", "content": "你是一个专业的量化策略分析师。"},
            {"role": "user", "content": "请简单介绍一下什么是Alpha因子。"}
        ]

        print("\n发送测试请求...")
        result = client.chat_sync(messages)

        if result["success"]:
            print("✓ Qwen API调用成功")
            print(f"\n响应内容:")
            print(result["content"])
            print(f"\nToken使用: {result['usage']}")
            return True
        else:
            print(f"✗ Qwen API调用失败: {result['error']}")
            return False

    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("AI客户端连接测试")
    print("=" * 60)

    results = []

    # 测试DeepSeek
    results.append(("DeepSeek", test_deepseek_client()))

    # 测试Qwen
    results.append(("Qwen", test_qwen_client()))

    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)

    for name, success in results:
        status = "✓ 成功" if success else "✗ 失败"
        print(f"{name}: {status}")

    all_success = all(success for _, success in results)

    if all_success:
        print("\n🎉 所有API测试通过！")
        return 0
    else:
        print("\n⚠️  部分API测试失败，请检查配置")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())