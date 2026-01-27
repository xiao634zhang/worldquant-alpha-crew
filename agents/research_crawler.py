"""
研报爬取智能体
从金融数据源获取研报文本，提取策略观点和量化逻辑
"""

from typing import Dict, Any, Optional
from pathlib import Path
from agents.base_agent import BaseAgent


class ResearchCrawlerAgent(BaseAgent):
    """
    研报爬取智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化研报爬取智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__("ResearchCrawler", config_path)
        self.log_info("研报爬取智能体初始化完成")

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行研报爬取任务

        Args:
            input_data: 输入数据，可包含:
                - file_path: 研报文件路径（本地文件）
                - text: 研报文本（直接传入）
                - source: 数据源（可选，用于标识来源）

        Returns:
            执行结果，包含:
                - success: 是否成功
                - report_text: 研报文本
                - metadata: 元数据（来源、日期等）
                - error: 错误信息（如果失败）
        """
        try:
            self.log_info("开始执行研报爬取任务")

            # 验证输入
            if not self._validate_input(input_data):
                return {
                    "success": False,
                    "error": "输入数据无效，必须提供 file_path 或 text"
                }

            # 根据输入类型获取研报
            if "file_path" in input_data:
                report_data = self._load_from_file(input_data["file_path"])
            elif "text" in input_data:
                report_data = self._load_from_text(input_data["text"], input_data.get("source"))
            else:
                return {
                    "success": False,
                    "error": "未提供有效的输入数据"
                }

            if not report_data["success"]:
                return report_data

            # 提取关键信息
            report_data["metadata"] = self._extract_metadata(
                report_data["report_text"],
                input_data.get("source", "unknown")
            )

            self.log_info(f"成功获取研报，长度: {len(report_data['report_text'])} 字符")
            return report_data

        except Exception as e:
            return self.handle_error(e, "爬取研报时发生错误")

    def _validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        验证输入数据

        Args:
            input_data: 输入数据

        Returns:
            验证是否通过
        """
        has_file = "file_path" in input_data
        has_text = "text" in input_data

        if not (has_file or has_text):
            self.log_error("输入数据必须包含 file_path 或 text")
            return False

        return True

    def _load_from_file(self, file_path: str) -> Dict[str, Any]:
        """
        从本地文件加载研报

        Args:
            file_path: 文件路径

        Returns:
            研报数据字典
        """
        try:
            file = Path(file_path)
            if not file.exists():
                return {
                    "success": False,
                    "error": f"文件不存在: {file_path}"
                }

            with open(file, 'r', encoding='utf-8') as f:
                text = f.read()

            self.log_info(f"从文件加载研报: {file_path}")
            return {
                "success": True,
                "report_text": text,
                "source": "local_file",
                "file_path": str(file.absolute())
            }

        except Exception as e:
            error_msg = f"读取文件失败: {str(e)}"
            self.log_error(error_msg)
            return {
                "success": False,
                "error": error_msg
            }

    def _load_from_text(self, text: str, source: Optional[str] = None) -> Dict[str, Any]:
        """
        直接使用传入的文本

        Args:
            text: 研报文本
            source: 数据源

        Returns:
            研报数据字典
        """
        try:
            if not text or not text.strip():
                return {
                    "success": False,
                    "error": "研报文本为空"
                }

            self.log_info(f"使用传入的研报文本，长度: {len(text)} 字符")
            return {
                "success": True,
                "report_text": text,
                "source": source or "direct_input"
            }

        except Exception as e:
            error_msg = f"处理文本失败: {str(e)}"
            self.log_error(error_msg)
            return {
                "success": False,
                "error": error_msg
            }

    def _extract_metadata(self, text: str, source: str) -> Dict[str, Any]:
        """
        提取研报元数据（简单版本）

        Args:
            text: 研报文本
            source: 数据源

        Returns:
            元数据字典
        """
        return {
            "source": source,
            "length": len(text),
            "word_count": len(text.split()),
            "has_chinese": any('\u4e00' <= char <= '\u9fff' for char in text)
        }