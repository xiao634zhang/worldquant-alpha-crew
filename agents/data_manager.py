"""
数据字段管理智能体
维护WorldQuant平台的数据字段和操作符规范
"""

import os
import json
import re
from typing import Dict, Any, List
from crewai import Task
from agents.base_agent import BaseAgent
from tools.worldquant_client import WorldQuantClient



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
            role="WorldQuant数据字段管理专家",
            goal="维护和管理WorldQuant平台的数据字段、操作符和函数规范",
            backstory="你是WorldQuant平台的数据字段管理专家，熟悉平台的所有数据字段、操作符和函数，能够验证Alpha公式的语法正确性，并提供准确的字段使用建议。",
            config_path=config_path
        )
        self.log_info("数据字段管理智能体初始化完成")

        # 初始化WorldQuant客户端
        self.wq_client = WorldQuantClient(config_path)

        # 数据字段和操作符集合
        self.all_fields = set()
        self.all_functions = set()
        self.all_operators = set()  # 操作符名称集合
        self.all_operators_dict = []  # 操作符详细信息列表

        # 标记是否已加载
        self.loaded = False

    def load_data_from_api(self) -> float:
        """
        从WorldQuant API加载数据规范（优先使用本地文件）

        Returns:
            加载耗时（秒）
        """
        import time
        start_time = time.time()

        try:
            # 优先检查本地文件
            specs_file = 'worldquant_specs.json'
            operators_file = 'worldquant_operators.json'

            # 检查本地文件是否存在且不为空
            specs_exists = os.path.exists(specs_file) and os.path.getsize(specs_file) > 0
            operators_exists = os.path.exists(operators_file) and os.path.getsize(operators_file) > 0

            if specs_exists and operators_exists:
                self.log_info("发现本地数据文件，优先使用本地数据")

                # 从specs.json加载字段
                try:
                    with open(specs_file, 'r', encoding='utf-8') as f:
                        specs = json.load(f)
                        self._parse_fields_data(specs)
                        self.log_info(f"从本地文件加载 {len(self.all_fields)} 个数据字段")
                except Exception as e:
                    self.log_error(f"加载本地字段文件失败: {str(e)}")
                    specs_exists = False

                # 从operators.json加载操作符
                try:
                    with open(operators_file, 'r', encoding='utf-8') as f:
                        op_data = json.load(f)
                        operators = op_data.get('operators', [])
                        for op in operators:
                            if isinstance(op, dict) and 'name' in op:
                                self.all_operators.add(op['name'])
                        self.all_operators_dict = operators  # 保存完整的操作符信息
                        self.log_info(f"从本地文件加载 {len(self.all_operators)} 个操作符")
                except Exception as e:
                    self.log_error(f"加载本地操作符文件失败: {str(e)}")
                    operators_exists = False

                # 如果两个文件都成功加载，标记为已加载
                if specs_exists and operators_exists:
                    self.loaded = True
                    return time.time() - start_time

            # 如果本地文件不存在或加载失败，从API加载
            self.log_info("本地数据文件不存在或加载失败，从API获取...")

            # 登录
            login_result = self.wq_client.login_sync()
            if not login_result["success"]:
                self.log_error(f"登录失败: {login_result['error']}")
                return 0.0

            # 获取数据字段
            fields_result = self.wq_client.get_data_fields_sync(
                instrument_type='EQUITY',
                region='USA',
                delay=1,
                universe='TOP3000'
            )
            if fields_result["success"]:
                fields_data = fields_result["data"]
                self._parse_fields_data(fields_data)
                self.log_info(f"成功从API加载 {len(self.all_fields)} 个数据字段")
                
                # 保存到本地文件
                try:
                    with open(specs_file, 'w', encoding='utf-8') as f:
                        json.dump(fields_data, f, ensure_ascii=False, indent=2)
                    self.log_info(f"已保存数据字段到本地文件: {specs_file}")
                except Exception as e:
                    self.log_warning(f"保存本地字段文件失败: {str(e)}")
            else:
                self.log_warning(f"获取数据字段失败: {fields_result['error']}")

            # 获取数据集（可能包含操作符信息）
            datasets_result = self.wq_client.get_data_sets_sync()
            if datasets_result["success"]:
                datasets_data = datasets_result["data"]
                self._parse_datasets_data(datasets_data)

            self.loaded = True
            return time.time() - start_time

        except Exception as e:
            self.log_error(f"加载数据规范失败: {str(e)}")
            return 0.0

    def _parse_fields_data(self, fields_data: Any) -> None:
        """
        解析数据字段数据

        Args:
            fields_data: API返回的字段数据
        """
        # 处理WorldQuant API返回的格式
        if isinstance(fields_data, dict):
            # 如果是单个字段字典
            if "id" in fields_data or "name" in fields_data:
                field_id = fields_data.get("id", fields_data.get("name", ""))
                if field_id:
                    self.all_fields.add(field_id)
            # 如果包含results字段（WorldQuant API返回格式）
            elif "results" in fields_data:
                results = fields_data["results"]
                if isinstance(results, list):
                    for field in results:
                        if isinstance(field, dict) and "id" in field:
                            self.all_fields.add(field["id"])
            # 如果包含data字段（嵌套格式）
            elif "data" in fields_data:
                self._parse_fields_data(fields_data["data"])
            # 如果包含fields字段
            elif "fields" in fields_data:
                self._parse_fields_data(fields_data["fields"])
        elif isinstance(fields_data, list):
            # 如果是字段列表
            for field in fields_data:
                self._parse_fields_data(field)

    def _parse_datasets_data(self, datasets_data: Any) -> None:
        """
        解析数据集数据

        Args:
            datasets_data: API返回的数据集数据
        """
        # 这里可以解析数据集相关的信息
        pass

    def _ensure_loaded(self) -> None:
        """
        确保数据已加载
        """
        if not self.loaded:
            self.load_data_from_api()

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
        1. 数据字段是否存在于WorldQuant平台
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

            # 确保数据已加载
            self._ensure_loaded()

            errors = []
            warnings = []

            # 识别公式中使用的字段
            used_fields = self._identify_fields(formula)

            # 验证字段是否存在
            if self.all_fields:
                unknown_fields = [f for f in used_fields if f not in self.all_fields]
                if unknown_fields:
                    errors.append(f"未知的数据字段: {', '.join(unknown_fields)}")
            else:
                warnings.append("数据字段未加载，无法验证字段")

            # 识别公式中使用的函数
            used_functions = self._identify_functions(formula)

            # 验证函数是否存在
            if self.all_functions:
                unknown_functions = [f for f in used_functions if f not in self.all_functions]
                if unknown_functions:
                    warnings.append(f"未知的函数: {', '.join(unknown_functions)}")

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

        # 过滤掉关键字和函数名
        keywords = {'rank', 'mean', 'sum', 'delta', 'log', 'abs', 'sign', 'sqrt', 'exp',
                   'power', 'max', 'min', 'stddev', 'corr', 'cov', 'delay', 'decay',
                   'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null',
                   'ts_mean', 'ts_stddev', 'ts_sum', 'ts_max', 'ts_min', 'ts_corr'}

        fields = [m for m in matches if m not in keywords]

        # 过滤出确实存在于我们的字段列表中的
        if self.all_fields:
            valid_fields = [f for f in fields if f in self.all_fields]
        else:
            valid_fields = fields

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
        self._ensure_loaded()

        if field_name in self.all_fields:
            return {"name": field_name, "exists": True}

        return None

    def get_all_fields(self) -> List[str]:
        """
        获取所有字段列表

        Returns:
            字段列表
        """
        self._ensure_loaded()
        return list(self.all_fields)

    def get_all_functions(self) -> List[str]:
        """
        获取所有函数列表

        Returns:
            函数列表
        """
        return list(self.all_functions)

    def get_all_operators(self) -> List[str]:
        """
        获取所有操作符名称列表

        Returns:
            操作符名称列表
        """
        self._ensure_loaded()
        return list(self.all_operators)

    def get_all_operators_dict(self) -> List[Dict[str, Any]]:
        """
        获取所有操作符详细信息列表

        Returns:
            操作符详细信息列表
        """
        self._ensure_loaded()
        return self.all_operators_dict