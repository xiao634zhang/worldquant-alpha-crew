"""
数据字段管理智能体
维护WordQuant平台的数据字段和操作符规范
"""

from typing import Dict, Any, List
from pathlib import Path
from crewai import Task
from agents.base_agent import BaseAgent


class DataManagerAgent(BaseAgent):
    """
    数据字段管理智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化数据字段管理智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__(
            name="DataManager",
            role="WordQuant数据字段管理专家",
            goal="维护和管理WordQuant平台的数据字段、操作符和函数规范",
            backstory="你是WordQuant平台的数据字段管理专家，熟悉平台的所有数据字段、操作符和函数，能够验证Alpha公式的语法正确性，并提供准确的字段使用建议。",
            config_path=config_path
        )
        self.log_info("数据字段管理智能体初始化完成")

        # 加载数据字段和操作符规范
        self.fields = self._load_fields()
        self.operators = self._load_operators()

    def create_validation_task(
        self,
        formula: str
    ) -> Task:
        """
        创建公式验证任务

        Args:
            formula: Alpha因子公式

        Returns:
            CrewAI Task对象
        """
        description = f"""
        验证以下Alpha因子公式的语法正确性：

        公式: {formula}

        请检查：
        1. 数据字段是否存在于WordQuant平台
        2. 操作符使用是否正确
        3. 函数参数是否符合规范
        4. 公式结构是否完整

        返回详细的验证结果，包括任何错误或警告。
        """

        expected_output = """
        {
            "is_valid": true/false,
            "errors": ["错误信息列表"],
            "warnings": ["警告信息列表"],
            "used_fields": ["使用的字段列表"],
            "used_operators": ["使用的操作符列表"]
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def _load_fields(self) -> Dict[str, Any]:
        """
        加载数据字段规范

        Returns:
            数据字段字典
        """
        fields_file = Path("schemas/wordquant_fields.json")
        if fields_file.exists():
            import json
            with open(fields_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 返回默认字段列表
            return {
                "market_cap": {"name": "市值", "type": "float"},
                "pe_ratio": {"name": "市盈率", "type": "float"},
                "close": {"name": "收盘价", "type": "float"},
                "open": {"name": "开盘价", "type": "float"},
                "high": {"name": "最高价", "type": "float"},
                "low": {"name": "最低价", "type": "float"},
                "volume": {"name": "成交量", "type": "float"},
                "returns_1m": {"name": "月收益率", "type": "float"}
            }

    def _load_operators(self) -> Dict[str, Any]:
        """
        加载操作符规范

        Returns:
            操作符字典
        """
        operators_file = Path("schemas/wordquant_operators.json")
        if operators_file.exists():
            import json
            with open(operators_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 返回默认操作符列表
            return {
                "rank": {"name": "排名", "description": "计算数值的排名"},
                "ts_mean": {"name": "时间序列均值", "description": "计算指定窗口的均值"},
                "delta": {"name": "差值", "description": "计算当前值与之前值的差值"},
                "log": {"name": "对数", "description": "计算自然对数"},
                "corr": {"name": "相关系数", "description": "计算两个序列的相关系数"},
                "+": {"name": "加法", "description": "加法运算"},
                "-": {"name": "减法", "description": "减法运算"},
                "*": {"name": "乘法", "description": "乘法运算"},
                "/": {"name": "除法", "description": "除法运算"},
                ">": {"name": "大于", "description": "大于比较"},
                "<": {"name": "小于", "description": "小于比较"}
            }

    def validate_formula(self, formula: str) -> Dict[str, Any]:
        """
        验证公式（向后兼容的方法）

        Args:
            formula: Alpha因子公式

        Returns:
            验证结果
        """
        try:
            self.log_info(f"开始验证公式: {formula[:50]}...")

            # 简单的验证逻辑（后续可以使用AI增强）
            errors = []
            warnings = []

            # 检查是否使用了已知字段
            used_fields = []
            for field_name in self.fields.keys():
                if field_name in formula:
                    used_fields.append(field_name)

            # 检查是否使用了已知操作符
            used_operators = []
            for op_name in self.operators.keys():
                if op_name in formula:
                    used_operators.append(op_name)

            # 简单的语法检查
            if not used_fields and any(c.isalpha() for c in formula):
                warnings.append("公式中未识别到已知的数据字段")

            result = {
                "is_valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "used_fields": used_fields,
                "used_operators": used_operators
            }

            self.log_info(f"公式验证完成，是否有效: {result['is_valid']}")
            return result

        except Exception as e:
            return self.handle_error(e, "验证公式时发生错误")

    def get_field_info(self, field_name: str) -> Dict[str, Any]:
        """
        获取字段信息

        Args:
            field_name: 字段名称

        Returns:
            字段信息
        """
        return self.fields.get(field_name, None)

    def get_operator_info(self, operator_name: str) -> Dict[str, Any]:
        """
        获取操作符信息

        Args:
            operator_name: 操作符名称

        Returns:
            操作符信息
        """
        return self.operators.get(operator_name, None)