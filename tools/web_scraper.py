"""
网页爬虫工具
从东方财富等免费网站爬取研报
"""

import time
import random
import json
from typing import Dict, Any, List, Optional
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from utils.logger import setup_logger
from utils.config_loader import get_config


class WebScraper:
    """
    网页爬虫基类
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化爬虫

        Args:
            config_path: 配置文件路径
        """
        self.config = get_config(config_path)
        crawler_config = self.config.get_section("crawler")

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name="WebScraper",
            log_file=log_config.get("file", "logs/alpha_research.log"),
            level=log_config.get("level", "INFO"),
            max_size_mb=log_config.get("max_size_mb", 10),
            backup_count=log_config.get("backup_count", 5)
        )

        # 爬虫配置
        self.timeout = crawler_config.get("timeout", 30)
        self.retry_times = crawler_config.get("retry_times", 3)
        self.user_agent = crawler_config.get(
            "user_agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        self.delay = crawler_config.get("delay_between_requests", 2)

        # 请求头
        self.headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Connection": "keep-alive"
        }

        self.logger.info("网页爬虫初始化完成")

    def _request(self, url: str) -> Optional[str]:
        """
        发送HTTP请求

        Args:
            url: 请求URL

        Returns:
            响应文本
        """
        for attempt in range(self.retry_times):
            try:
                self.logger.debug(f"请求URL: {url}，尝试 {attempt + 1}/{self.retry_times}")

                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout
                )
                response.raise_for_status()

                # 随机延迟，避免被封
                time.sleep(self.delay + random.uniform(0, 1))

                return response.text

            except Exception as e:
                self.logger.error(f"请求失败: {str(e)}")
                if attempt < self.retry_times - 1:
                    time.sleep(self.delay)
                    continue
                return None

        return None


class EastmoneyScraper(WebScraper):
    """
    东方财富网研报爬虫
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化东方财富爬虫

        Args:
            config_path: 配置文件路径
        """
        super().__init__(config_path)
        self.base_url = "https://data.eastmoney.com/report"
        self.logger.info("东方财富研报爬虫初始化完成")

    def get_report_list(
        self,
        industry: Optional[str] = None,
        page: int = 1,
        limit: int = 10,
        use_selenium: bool = False
    ) -> List[Dict[str, Any]]:
        """
        获取研报列表

        Args:
            industry: 行业（可选）
            page: 页码
            limit: 数量限制
            use_selenium: 是否使用Selenium（模拟浏览器）

        Returns:
            研报列表
        """
        if use_selenium:
            return self._get_report_list_selenium(page, limit)
        else:
            return self._get_report_list_requests(page, limit)

    def _get_report_list_requests(self, page: int = 1, limit: int = 10) -> List[Dict[str, Any]]:
        """
        使用requests获取研报列表（原始方法）

        Args:
            page: 页码
            limit: 数量限制

        Returns:
            研报列表
        """
        url = f"{self.base_url}/stock.jshtml"
        
        try:
            self.logger.info(f"获取研报列表（requests方法），页码: {page}")

            # 发送请求
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            # 直接从HTML中提取initdata_stock变量
            reports = self._extract_initdata_from_html(response.text, limit)

            self.logger.info(f"成功获取 {len(reports)} 篇研报")
            return reports

        except Exception as e:
            self.logger.error(f"获取研报列表失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    def _get_report_list_selenium(self, page: int = 1, limit: int = 10) -> List[Dict[str, Any]]:
        """
        使用Selenium（模拟浏览器）获取研报列表

        Args:
            page: 页码
            limit: 数量限制

        Returns:
            研报列表
        """
        try:
            self.logger.info(f"获取研报列表（Selenium方法），页码: {page}")

            # 配置Chrome选项
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # 无头模式
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument(f'--user-agent={self.user_agent}')

            # 初始化WebDriver
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)

            try:
                # 访问页面
                url = f"{self.base_url}/stock.jshtml"
                self.logger.info(f"访问URL: {url}")
                driver.get(url)

                # 等待页面加载完成
                WebDriverWait(driver, 30).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )

                # 等待JavaScript执行完成（等待initdata_stock变量出现）
                self.logger.info("等待JavaScript加载...")
                time.sleep(5)  # 给JavaScript额外时间执行

                # 获取页面HTML
                html_content = driver.page_source

                # 从HTML中提取initdata_stock变量
                reports = self._extract_initdata_from_html(html_content, limit)

                self.logger.info(f"成功获取 {len(reports)} 篇研报")
                return reports

            finally:
                driver.quit()

        except Exception as e:
            self.logger.error(f"获取研报列表失败（Selenium方法）: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    def _extract_initdata_from_html(self, html_content: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        从HTML中提取initdata_stock变量数据

        Args:
            html_content: HTML内容
            limit: 数量限制

        Returns:
            研报列表
        """
        try:
            import re
            import json

            # 查找initdata_stock变量
            # 注意：实际格式是 var initdata_stock= {...}，等号后可能没有空格
            # 使用更灵活的匹配方式
            start_marker = 'var initdata_stock='
            if start_marker not in html_content:
                self.logger.warning("未找到initdata_stock变量")
                return []

            # 找到起始位置
            start_pos = html_content.find(start_marker)
            if start_pos == -1:
                self.logger.warning("未找到initdata_stock变量起始位置")
                return []

            # 从等号后开始查找JSON
            json_start = start_pos + len(start_marker)

            # 查找JSON的结束位置（找到匹配的右大括号）
            brace_count = 0
            json_end = json_start
            for i, char in enumerate(html_content[json_start:], json_start):
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break

            if brace_count != 0:
                self.logger.warning("无法找到完整的JSON数据")
                return []

            # 提取JSON字符串
            json_str = html_content[json_start:json_end]
            data = json.loads(json_str)

            # 提取数据列表
            reports_data = data.get('data', [])

            # 限制返回数量
            if limit > 0:
                reports_data = reports_data[:limit]

            # 转换为标准格式
            reports = []
            for item in reports_data:
                report = {
                    "title": item.get("title", ""),
                    "stock_code": item.get("stockCode", ""),
                    "stock_name": item.get("stockName", ""),
                    "org_name": item.get("orgName", ""),
                    "org_short_name": item.get("orgSName", ""),
                    "author": item.get("researcher", ""),
                    "publish_date": item.get("publishDate", ""),
                    "rating": item.get("emRatingName", ""),
                    "rating_change": item.get("ratingChange", ""),
                    "industry": item.get("indvInduName", ""),
                    "info_code": item.get("infoCode", ""),
                    "encode_url": item.get("encodeUrl", ""),
                    "target_price": item.get("indvAimPriceT", ""),
                    "eps_this_year": item.get("predictThisYearEps", ""),
                    "eps_next_year": item.get("predictNextYearEps", ""),
                    "pe_this_year": item.get("predictThisYearPe", ""),
                    "pe_next_year": item.get("predictNextYearPe", ""),
                }

                if report["title"]:
                    reports.append(report)

            self.logger.info(f"从HTML中提取到 {len(reports)} 条研报")
            return reports

        except Exception as e:
            self.logger.error(f"提取initdata数据失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    def get_report_detail(self, report_url: str) -> Dict[str, Any]:
        """
        获取研报详情

        Args:
            report_url: 研报URL

        Returns:
            研报详情
        """
        try:
            self.logger.info(f"获取研报详情: {report_url}")

            # 处理相对URL
            if not report_url.startswith('http'):
                if report_url.startswith('/'):
                    report_url = 'https://data.eastmoney.com' + report_url
                else:
                    report_url = f"{self.base_url}/{report_url}"

            html = self._request(report_url)
            if not html:
                return {
                    "success": False,
                    "error": "获取研报内容失败"
                }

            soup = BeautifulSoup(html, 'html.parser')

            # 解析研报内容（需要根据实际HTML结构调整）
            content_div = soup.find('div', class_='report_content')
            if not content_div:
                content_div = soup.find('div', class_='content')

            content = ""
            if content_div:
                # 提取文本内容
                paragraphs = content_div.find_all('p')
                content = '\n'.join([p.get_text(strip=True) for p in paragraphs])

            return {
                "success": True,
                "content": content,
                "url": report_url
            }

        except Exception as e:
            self.logger.error(f"获取研报详情失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    def _extract_text(
        self,
        element,
        tag: str,
        class_: Optional[str] = None
    ) -> str:
        """
        提取元素文本

        Args:
            element: 父元素
            tag: 标签名
            class_: 类名

        Returns:
            文本内容
        """
        try:
            if class_:
                found = element.find(tag, class_=class_)
            else:
                found = element.find(tag)

            if found:
                return found.get_text(strip=True)
            return ""
        except Exception:
            return ""

    def _extract_attr(
        self,
        element,
        tag: str,
        class_: Optional[str] = None,
        attr: str = "href"
    ) -> str:
        """
        提取元素属性

        Args:
            element: 父元素
            tag: 标签名
            class_: 类名
            attr: 属性名

        Returns:
            属性值
        """
        try:
            if class_:
                found = element.find(tag, class_=class_)
            else:
                found = element.find(tag)

            if found:
                return found.get(attr, "")
            return ""
        except Exception:
            return ""


class CninfoScraper(WebScraper):
    """
    巨潮资讯网爬虫
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化巨潮资讯爬虫

        Args:
            config_path: 配置文件路径
        """
        super().__init__(config_path)
        self.base_url = "http://www.cninfo.com.cn"
        self.logger.info("巨潮资讯爬虫初始化完成")

    def search_reports(
        self,
        keyword: str,
        page: int = 1,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        搜索研报

        Args:
            keyword: 搜索关键词
            page: 页码
            limit: 数量限制

        Returns:
            研报列表
        """
        # 巨潮资讯网的搜索API需要根据实际情况调整
        url = f"{self.base_url}/new/hisAnnouncement/query"
        params = {
            "keyword": keyword,
            "pageNum": page,
            "pageSize": limit
        }

        try:
            self.logger.info(f"搜索研报，关键词: {keyword}")

            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            data = response.json()

            reports = []

            if "announcements" in data:
                for item in data["announcements"]:
                    report = {
                        "title": item.get("announcementTitle", ""),
                        "date": item.get("announcementTime", ""),
                        "code": item.get("secCode", ""),
                        "name": item.get("secName", ""),
                        "url": f"{self.base_url}{item.get('adjunctUrl', '')}"
                    }

                    if report["title"]:
                        reports.append(report)

            self.logger.info(f"成功获取 {len(reports)} 篇研报")
            return reports

        except Exception as e:
            self.logger.error(f"搜索研报失败: {str(e)}")
            return []

    def get_report_detail(self, report_url: str) -> Dict[str, Any]:
        """
        获取研报详情（通常是PDF文件）

        Args:
            report_url: 研报URL

        Returns:
            研报详情
        """
        try:
            self.logger.info(f"获取研报详情: {report_url}")

            # 处理相对URL
            if not report_url.startswith('http'):
                if report_url.startswith('/'):
                    report_url = self.base_url + report_url

            # 巨潮资讯通常提供PDF文件，这里简化处理
            return {
                "success": True,
                "content": "PDF文件下载链接",
                "url": report_url,
                "is_pdf": True
            }

        except Exception as e:
            self.logger.error(f"获取研报详情失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }


def get_scraper(source: str = "eastmoney", config_path: str = "config.yaml"):
    """
    获取爬虫工厂函数

    Args:
        source: 数据源 (eastmoney, cninfo)
        config_path: 配置文件路径

    Returns:
        爬虫实例
    """
    if source == "eastmoney":
        return EastmoneyScraper(config_path)
    elif source == "cninfo":
        return CninfoScraper(config_path)
    else:
        raise ValueError(f"不支持的数据源: {source}")
