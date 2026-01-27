"""
基础智能体类
所有智能体的基类，提供通用的功能和接口
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from utils.logger import setup_logger
from utils.config_loader import get_config


class BaseAgent(ABC):
    """
    基础智能体抽象类
    """

    def __init__(self, name: str, config_path: str = "config.yaml"):
        """
        初始化智能体

        Args:
            name: 智能体名称
            config_path: 配置文件路径
        """
        self.name = name
        self.config = get_config(config_path)

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name=name,
            log_file=log_config.get("file", "logs/alpha_research.log"),
            level=log_config.get("level", "INFO"),
            max_size_mb=log_config.get("max_size_mb", 10),
            backup_count=log_config.get("backup_count", 5)
        )

        self.logger.info(f"智能体 {name} 初始化成功")

    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行智能体任务（抽象方法，子类必须实现）

        Args:
            input_data: 输入数据字典

        Returns:
            执行结果字典
        """
        pass

    def validate_input(self, input_data: Dict[str, Any], required_keys: list) -> bool:
        """
        验证输入数据是否包含必需的键

        Args:
            input_data: 输入数据字典
            required_keys: 必需的键列表

        Returns:
            验证是否通过
        """
        for key in required_keys:
            if key not in input_data:
                self.logger.error(f"输入数据缺少必需的键: {key}")
                return False
        return True

    def handle_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """
        统一错误处理

        Args:
            error: 异常对象
            context: 错误上下文描述

        Returns:
            错误结果字典
        """
        error_message = f"{context}: {str(error)}" if context else str(error)
        self.logger.error(error_message, exc_info=True)

        return {
            "success": False,
            "error": error_message,
            "error_type": type(error).__name__
        }

    def log_info(self, message: str) -> None:
        """
        记录INFO级别日志

        Args:
            message: 日志消息
        """
        self.logger.info(f"[{self.name}] {message}")

    def log_warning(self, message: str) -> None:
        """
        记录WARNING级别日志

        Args:
            message: 日志消息
        """
        self.logger.warning(f"[{self.name}] {message}")

    def log_error(self, message: str) -> None:
        """
        记录ERROR级别日志

        Args:
            message: 日志消息
        """
        self.logger.error(f"[{self.name}] {message}")

    def log_debug(self, message: str) -> None:
        """
        记录DEBUG级别日志

        Args:
            message: 日志消息
        """
        self.logger.debug(f"[{self.name}] {message}")

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"