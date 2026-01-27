"""
Alpha因子研究与回测系统 - 主程序入口
"""

import sys
from pathlib import Path
from agents.research_crawler import ResearchCrawlerAgent


def test_research_crawler():
    """
    测试研报爬取智能体
    """
    print("=" * 60)
    print("测试研报爬取智能体")
    print("=" * 60)

    # 初始化智能体
    crawler = ResearchCrawlerAgent()

    # 测试用例：使用示例研报文本
    sample_report = """根据近期市场表现，小市值股票在牛市中表现优于大市值股票。
特别是市值在50亿以下、市盈率低于30倍、且最近一个月涨幅低于10%的股票，
在未来一个月内有较高的超额收益概率。建议关注成交量放大且价格突破20日均线的个股。
"""

    print("\n测试1: 直接传入研报文本")
    print("-" * 60)

    input_data = {
        "text": sample_report,
        "source": "test_sample"
    }

    result = crawler.execute(input_data)

    if result["success"]:
        print(f"✓ 成功获取研报")
        print(f"  研报长度: {result['metadata']['length']} 字符")
        print(f"  字数: {result['metadata']['word_count']} 字")
        print(f"  包含中文: {result['metadata']['has_chinese']}")
        print(f"\n研报内容预览:")
        print(result['report_text'][:100] + "...")
    else:
        print(f"✗ 失败: {result.get('error', '未知错误')}")

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


def test_file_loading():
    """
    测试从文件加载研报
    """
    print("\n" + "=" * 60)
    print("测试从文件加载研报")
    print("=" * 60)

    # 初始化智能体
    crawler = ResearchCrawlerAgent()

    # 创建测试文件
    test_file = Path("test_report.txt")
    sample_report = """测试研报文件内容

这是一个用于测试文件读取功能的研报示例。
主要测试点：
1. 文件读取
2. 编码处理
3. 内容解析
"""

    try:
        # 写入测试文件
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(sample_report)

        print("\n测试2: 从文件读取研报")
        print("-" * 60)

        input_data = {
            "file_path": str(test_file)
        }

        result = crawler.execute(input_data)

        if result["success"]:
            print(f"✓ 成功从文件读取研报")
            print(f"  文件路径: {result['file_path']}")
            print(f"  研报长度: {result['metadata']['length']} 字符")
            print(f"  字数: {result['metadata']['word_count']} 字")
        else:
            print(f"✗ 失败: {result.get('error', '未知错误')}")

    finally:
        # 清理测试文件
        if test_file.exists():
            test_file.unlink()
            print(f"\n已清理测试文件: {test_file}")

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


def main():
    """
    主函数
    """
    print("\n" + "=" * 60)
    print("Alpha因子研究与回测系统")
    print("Version 1.0.0 - 基础框架")
    print("=" * 60)

    try:
        # 测试研报爬取智能体
        test_research_crawler()

        # 测试文件加载
        test_file_loading()

        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        return 0

    except Exception as e:
        print(f"\n✗ 程序运行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())