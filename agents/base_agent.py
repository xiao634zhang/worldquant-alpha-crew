"""
基础智能体类
所有智能体的基类，提供通用的功能和接口
"""

import logging
from typing import Any, Dict, Optional
from crewai import Agent, Task
from utils.logger import setup_logger
from utils.config_loader import get_config


class BaseAgent:
    """
    基础智能体类，包装CrewAI的Agent
    """

    def __init__(
        self,
        name: str,
        role: str,
        goal: str,
        backstory: str,
        config_path: str = "config.yaml",
        verbose: bool = True
    ):
        """
        初始化智能体

        Args:
            name: 智能体名称
            role: 智能体角色
            goal: 智能体目标
            backstory: 智能体背景故事
            config_path: 配置文件路径
            verbose: 是否详细输出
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

        # 创建CrewAI Agent
        self.agent = Agent(
            role=role,
            goal=goal,
            backstory=backstory,
            verbose=verbose,
            allow_delegation=False
        )

        self.logger.info(f"智能体 {name} 初始化成功")

    def create_task(
        self,
        description: str,
        expected_output: str,
        context: Optional[Task] = None
    ) -> Task:
        """
        创建CrewAI任务

        Args:
            description: 任务描述
            expected_output: 期望输出
            context: 上下文任务

        Returns:
            CrewAI Task对象
        """
        task = Task(
            description=description,
            expected_output=expected_output,
            agent=self.agent,
            context=context
        )
        return task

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