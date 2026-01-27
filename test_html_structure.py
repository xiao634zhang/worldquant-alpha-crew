"""
测试HTML结构
查看东方财富网的实际HTML结构
"""

import requests
from bs4 import BeautifulSoup


def test_eastmoney_structure():
    """
    测试东方财富网的HTML结构
    """
    print("=" * 80)
    print("测试东方财富网HTML结构")
    print("=" * 80)

    url = "https://data.eastmoney.com/report/stock_list.html"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        print(f"请求URL: {url}\n")
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}\n")

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # 打印页面标题
            print(f"页面标题: {soup.title.string if soup.title else 'N/A'}\n")

            # 查找所有div和a标签
            print("查找所有div标签:")
            divs = soup.find_all('div')
            print(f"找到 {len(divs)} 个div标签")

            # 查找有class的div
            class_divs = [div for div in divs if div.get('class')]
            print(f"其中有class的div: {len(class_divs)} 个")

            # 打印前10个有class的div的class名称
            print("\n前10个有class的div:")
            for i, div in enumerate(class_divs[:10], 1):
                print(f"  {i}. class: {div.get('class')}")

            # 查找所有a标签
            print(f"\n找到 {len(soup.find_all('a'))} 个a标签")

            # 查找包含'研报'或'report'的元素
            print("\n查找包含'研报'的元素:")
            elements_with_report = soup.find_all(text=lambda text: '研报' in str(text))
            print(f"找到 {len(elements_with_report)} 个包含'研报'的文本")

            # 打印前5个
            for i, elem in enumerate(elements_with_report[:5], 1):
                print(f"  {i}. {elem.strip()[:100]}")

            # 保存HTML到文件用于分析
            with open('eastmoney_html.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("\n✓ HTML已保存到 eastmoney_html.html")

        else:
            print(f"请求失败: {response.status_code}")

    except Exception as e:
        print(f"错误: {str(e)}")
        import traceback
        traceback.print_exc()


def test_alternative_eastmoney():
    """
    测试东方财富网的API接口
    """
    print("\n" + "=" * 80)
    print("测试东方财富网API接口")
    print("=" * 80)

    # 尝试API接口
    api_url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "NOTICE_DATE,SECURITY_CODE",
        "sortTypes": "-1,-1",
        "pageSize": "10",
        "pageNumber": "1",
        "reportName": "RPT_LICO_FN_COG",
        "columns": "ALL",
        "filter": "(REPORT_DATE='2024-12-01')"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://data.eastmoney.com/report/"
    }

    try:
        print(f"请求API: {api_url}\n")
        response = requests.get(api_url, params=params, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}\n")

        if response.status_code == 200:
            data = response.json()
            print("✓ API调用成功")
            print(f"响应结构: {list(data.keys())}")
            print(f"\n完整响应: {data}\n")

            if 'result' in data and data['result']:
                result = data['result']
                if 'data' in result:
                    reports = result['data']
                    print(f"获取到 {len(reports)} 条数据")

                    if reports:
                        print("\n第一条数据:")
                        print(reports[0])
            else:
                print("result为空或不存在")
        else:
            print(f"请求失败: {response.status_code}")
            print(response.text[:500])

    except Exception as e:
        print(f"错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_eastmoney_structure()
    test_alternative_eastmoney()