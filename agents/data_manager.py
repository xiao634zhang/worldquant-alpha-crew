"""
数据字段管理智能体
维护WordQuant平台的数据字段和操作符规范
"""

import json
import re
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
        self.fields_data = self._load_fields()
        self.operators_data = self._load_operators()

        # 构建字段和操作符集合
        self.all_fields = self._extract_all_fields()
        self.all_operators = self._extract_all_operators()
        self.all_functions = self._extract_all_functions()

        self.log_info(f"加载了 {len(self.all_fields)} 个字段，{len(self.all_operators)} 个操作符，{len(self.all_functions)} 个函数")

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
            with open(fields_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            self.log_warning("字段规范文件不存在，使用默认字段")
            return {}

    def _load_operators(self) -> Dict[str, Any]:
        """
        加载操作符规范

        Returns:
            操作符字典
        """
        operators_file = Path("schemas/wordquant_operators.json")
        if operators_file.exists():
            with open(operators_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            self.log_warning("操作符规范文件不存在，使用默认操作符")
            return {}

    def _extract_all_fields(self) -> List[str]:
        """
        提取所有字段名称

        Returns:
            字段名称列表
        """
        fields = []

        # 从field_mapping提取
        if "field_mapping" in self.fields_data:
            fields.extend(self.fields_data["field_mapping"].values())

        # 从categories提取
        if "fields" in self.fields_data:
            for category in self.fields_data["fields"].values():
                if isinstance(category, dict) and "fields" in category:
                    fields.extend(category["fields"].keys())

        return list(set(fields))  # 去重

    def _extract_all_operators(self) -> List[str]:
        """
        提取所有操作符

        Returns:
            操作符列表
        """
        operators = []

        if "operators" in self.operators_data:
            for category in self.operators_data["operators"].values():
                if isinstance(category, dict) and "operators" in category:
                    operators.extend(category["operators"].keys())

        return operators

    def _extract_all_functions(self) -> List[str]:
        """
        提取所有函数

        Returns:
            函数列表
        """
        functions = []

        if "operators" in self.operators_data:
            for category in self.operators_data["operators"].values():
                if isinstance(category, dict) and "functions" in category:
                    functions.extend(category["functions"].keys())

        return functions

    def validate_formula(self, formula: str) -> Dict[str, Any]:
        """
        验证公式

        Args:
            formula: Alpha因子公式

        Returns:
            验证结果
        """
        try:
            self.log_info(f"开始验证公式: {formula[:80]}...")

            errors = []
            warnings = []

            # 识别公式中使用的字段
            used_fields = self._identify_fields(formula)

            # 验证字段是否存在
            unknown_fields = [f for f in used_fields if f not in self.all_fields]
            if unknown_fields:
                errors.append(f"未知的数据字段: {', '.join(unknown_fields)}")

            # 识别公式中使用的函数
            used_functions = self._identify_functions(formula)

            # 验证函数是否存在
            unknown_functions = [f for f in used_functions if f not in self.all_functions]
            if unknown_functions:
                errors.append(f"未知的函数: {', '.join(unknown_functions)}")

            # 验证函数调用
            function_errors = self._validate_function_calls(formula, used_functions)
            errors.extend(function_errors)

            # 识别操作符
            used_operators = []
            for op in self.all_operators:
                if op in formula:
                    used_operators.append(op)

            # 基本语法检查
            if self._has_unmatched_parentheses(formula):
                errors.append("公式中括号不匹配")

            # 如果没有错误也没有字段，给出警告
            if not errors and not used_fields:
                warnings.append("公式中未识别到数据字段")

            result = {
                "is_valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "used_fields": used_fields,
                "used_operators": used_operators,
                "used_functions": used_functions
            }

            self.log_info(f"公式验证完成，是否有效: {result['is_valid']}，错误: {len(errors)}，警告: {len(warnings)}")
            return result

        except Exception as e:
            return self.handle_error(e, "验证公式时发生错误")

    def _identify_fields(self, formula: str) -> List[str]:
        """
        识别公式中使用的字段

        Args:
            formula: 公式字符串

        Returns:
            字段列表
        """
        # 匹配字段名（字母开头，后跟字母、数字、下划线）
        pattern = r'\b[a-z_][a-z0-9_]*\b'
        matches = re.findall(pattern, formula.lower())

        # 过滤掉关键字
        keywords = {'rank', 'mean', 'sum', 'delta', 'log', 'abs', 'sign', 'sqrt', 'exp',
                   'power', 'max', 'min', 'stddev', 'corr', 'cov', 'delay', 'decay',
                   'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null'}

        fields = [m for m in matches if m not in keywords]

        # 过滤出确实存在于我们的字段列表中的
        valid_fields = [f for f in fields if f in self.all_fields]

        return list(set(valid_fields))  # 去重

    def _identify_functions(self, formula: str) -> List[str]:
        """
        识别公式中使用的函数

        Args:
            formula: 公式字符串

        Returns:
            函数列表
        """
        # 匹配函数调用（函数名 + 左括号）
        pattern = r'\b([a-z_][a-z0-9_]*)\s*\('
        matches = re.findall(pattern, formula.lower())

        return list(set(matches))  # 去重

    def _validate_function_calls(self, formula: str, functions: List[str]) -> List[str]:
        """
        验证函数调用

        Args:
            formula: 公式字符串
            functions: 函数列表

        Returns:
            错误列表
        """
        errors = []

        for func in functions:
            # 检查每个函数的调用
            pattern = rf'{func}\s*\(([^)]*)\)'
            matches = re.findall(pattern, formula)

            for match in matches:
                args = [arg.strip() for arg in match.split(',') if arg.strip()]

                # 检查参数数量
                if func in ['ts_mean', 'ts_stddev', 'ts_sum', 'ts_max', 'ts_min']:
                    if len(args) != 2:
                        errors.append(f"{func}函数需要2个参数，实际提供{len(args)}个")

                elif func in ['delta', 'delay']:
                    if len(args) != 2:
                        errors.append(f"{func}函数需要2个参数，实际提供{len(args)}个")

                elif func in ['ts_corr', 'ts_covariance']:
                    if len(args) != 3:
                        errors.append(f"{func}函数需要3个参数，实际提供{len(args)}个")

        return errors

    def _has_unmatched_parentheses(self, formula: str) -> bool:
        """
        检查括号是否匹配

        Args:
            formula: 公式字符串

        Returns:
            是否有未匹配的括号
        """
        stack = []
        for char in formula:
            if char == '(':
                stack.append(char)
            elif char == ')':
                if not stack:
                    return True
                stack.pop()
        return len(stack) != 0

    def get_field_info(self, field_name: str) -> Dict[str, Any]:
        """
        获取字段信息

        Args:
            field_name: 字段名称

        Returns:
            字段信息
        """
        # 从field_mapping查找
        if "field_mapping" in self.fields_data:
            for cn_name, en_name in self.fields_data["field_mapping"].items():
                if en_name == field_name:
                    return {
                        "name": field_name,
                        "cn_name": cn_name,
                        "description": cn_name
                    }

        # 从categories查找
        if "fields" in self.fields_data:
            for category in self.fields_data["fields"].values():
                if isinstance(category, dict) and "fields" in category:
                    if field_name in category["fields"]:
                        return category["fields"][field_name]

        return None

    def get_operator_info(self, operator_name: str) -> Dict[str, Any]:
        """
        获取操作符信息

        Args:
            operator_name: 操作符名称

        Returns:
            操作符信息
        """
        if "operators" in self.operators_data:
            for category in self.operators_data["operators"].values():
                if isinstance(category, dict):
                    if "operators" in category and operator_name in category["operators"]:
                        return category["operators"][operator_name]
                    elif "functions" in category and operator_name in category["functions"]:
                        return category["functions"][operator_name]

        return None

    def get_all_fields(self) -> List[str]:
        """
        获取所有字段列表

        Returns:
            字段列表
        """
        return self.all_fields

    def get_all_functions(self) -> List[str]:
        """
        获取所有函数列表

        Returns:
            函数列表
        """
        return self.all_functions