"""
配置加载模块
从YAML文件加载配置，支持环境变量覆盖
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigLoader:
    """配置加载器类"""

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化配置加载器

        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """从YAML文件加载配置"""
        try:
            config_file = Path(self.config_path)
            if not config_file.exists():
                raise FileNotFoundError(f"配置文件不存在: {self.config_path}")

            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}

            # 应用环境变量覆盖
            self._apply_env_overrides()

        except yaml.YAMLError as e:
            raise ValueError(f"配置文件解析错误: {e}")
        except Exception as e:
            raise RuntimeError(f"加载配置文件失败: {e}")

    def _apply_env_overrides(self) -> None:
        """应用环境变量覆盖配置"""
        # WorldQuant API密钥
        if "WORLDQUANT_API_KEY" in os.environ:
            self.config.setdefault("worldquant", {})["api_key"] = os.environ["WORLDQUANT_API_KEY"]

        # DeepSeek API密钥
        if "DEEPSEEK_API_KEY" in os.environ:
            self.config.setdefault("ai", {})["api_key"] = os.environ["DEEPSEEK_API_KEY"]

        # 日志级别
        if "LOG_LEVEL" in os.environ:
            self.config.setdefault("logging", {})["level"] = os.environ["LOG_LEVEL"]

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项（支持嵌套键，如 "worldquant.api_key"）

        Args:
            key: 配置键，支持点号分隔的嵌套键
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split(".")
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取整个配置段

        Args:
            section: 配置段名称

        Returns:
            配置段字典
        """
        return self.config.get(section, {})

    def validate(self) -> bool:
        """
        验证配置的完整性

        Returns:
            验证是否通过
        """
        required_sections = ["worldquant", "ai", "logging"]
        for section in required_sections:
            if section not in self.config:
                return False

        # 检查必需的配置项
        worldquant = self.config.get("worldquant", {})
        if "api_key" not in worldquant or worldquant["api_key"] == "YOUR_API_KEY":
            return False

        ai = self.config.get("ai", {})
        if "api_key" not in ai or ai["api_key"] == "YOUR_DEEPSEEK_KEY":
            return False

        return True

    def __repr__(self) -> str:
        return f"ConfigLoader(config_path='{self.config_path}')"


# 全局配置实例
_config_instance: Optional[ConfigLoader] = None


def get_config(config_path: str = "config.yaml") -> ConfigLoader:
    """
    获取全局配置实例（单例模式）

    Args:
        config_path: 配置文件路径

    Returns:
        配置加载器实例
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader(config_path)
    return _config_instance