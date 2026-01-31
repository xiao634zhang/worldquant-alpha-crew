"""
Alpha工程师智能体
将量化逻辑转换为WorldQuant语法的Alpha公式
"""

import json
import os
from typing import Dict, Any, List, Tuple
from crewai import Task
from agents.base_agent import BaseAgent
from tools.ai_client import get_ai_client


class AlphaEngineerAgent(BaseAgent):
    """
    Alpha工程师智能体
    """

    def __init__(self, config_path: str = "config.yaml", ai_model: str = "deepseek"):
        """
        初始化Alpha工程师智能体

        Args:
            config_path: 配置文件路径
            ai_model: AI模型选择 (deepseek, qwen)
        """
        super().__init__(
            name="AlphaEngineer",
            role="Alpha因子工程师",
            goal="将量化策略逻辑转化为符合WorldQuant语法的Alpha因子公式",
            backstory="你是一位精通WorldQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。你能够将复杂的量化逻辑转化为高效、准确的Alpha公式。",
            config_path=config_path
        )
        self.ai_client = get_ai_client(ai_model, config_path)
        self.log_info(f"Alpha工程师智能体初始化完成，使用AI模型: {ai_model}")

        # 加载WorldQuant平台数据规范
        self.worldquant_fields = []
        self.worldquant_operators = []
        self.load_worldquant_specs()

    def load_worldquant_specs(self):
        """加载WorldQuant平台的数据字段和操作符"""
        specs_file = 'worldquant_specs.json'
        operators_file = 'worldquant_operators.json'

        try:
            # 加载完整的数据规范
            if os.path.exists(specs_file):
                with open(specs_file, 'r', encoding='utf-8') as f:
                    specs = json.load(f)
                    # specs是一个数组，直接提取id
                    if isinstance(specs, list):
                        self.worldquant_fields = [f['id'] for f in specs if isinstance(f, dict) and 'id' in f]
                    else:
                        self.worldquant_fields = [f['id'] for f in specs.get('fields', [])]
                    self.log_info(f"从WorldQuant平台加载了 {len(self.worldquant_fields)} 个数据字段")
            else:
                self.log_warning(f"未找到 {specs_file}，将使用通用字段列表")
                self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns', 'eps']

            # 加载操作符（从WorldQuant API爬取的完整列表）
            if os.path.exists(operators_file):
                with open(operators_file, 'r', encoding='utf-8') as f:
                    op_data = json.load(f)
                    self.worldquant_operators = op_data.get('operators', [])
                    self.log_info(f"从WorldQuant API加载了 {len(self.worldquant_operators)} 个操作符")
            else:
                self.worldquant_operators = [
                    {'name': 'rank', 'category': 'Ranking', 'definition': 'rank(x)'},
                    {'name': 'zscore', 'category': 'Normalization', 'definition': 'zscore(x)'},
                    {'name': 'ts_mean', 'category': 'Time Series', 'definition': 'ts_mean(x, d)'},
                    {'name': 'ts_stddev', 'category': 'Time Series', 'definition': 'ts_stddev(x, d)'},
                    {'name': 'ts_sum', 'category': 'Time Series', 'definition': 'ts_sum(x, d)'},
                    {'name': 'ts_max', 'category': 'Time Series', 'definition': 'ts_max(x, d)'},
                    {'name': 'ts_min', 'category': 'Time Series', 'definition': 'ts_min(x, d)'},
                    {'name': 'ts_rank', 'category': 'Time Series', 'definition': 'ts_rank(x, d)'},
                    {'name': 'ts_delta', 'category': 'Time Series', 'definition': 'ts_delta(x, d)'},
                    {'name': 'ts_corr', 'category': 'Time Series', 'definition': 'ts_corr(x, y, d)'},
                    {'name': 'delay', 'category': 'Time Series', 'definition': 'delay(x, d)'},
                    {'name': 'sign', 'category': 'Math', 'definition': 'sign(x)'},
                    {'name': 'abs', 'category': 'Math', 'definition': 'abs(x)'},
                    {'name': 'log', 'category': 'Math', 'definition': 'log(x)'},
                    {'name': 'exp', 'category': 'Math', 'definition': 'exp(x)'},
                    {'name': 'power', 'category': 'Math', 'definition': 'power(x, y)'},
                    {'name': 'sqrt', 'category': 'Math', 'definition': 'sqrt(x)'},
                    {'name': 'min', 'category': 'Cross-Sectional', 'definition': 'min(x, y)'},
                    {'name': 'max', 'category': 'Cross-Sectional', 'definition': 'max(x, y)'},
                    {'name': 'mean', 'category': 'Cross-Sectional', 'definition': 'mean(x)'},
                    {'name': 'stddev', 'category': 'Cross-Sectional', 'definition': 'stddev(x)'},
                    {'name': 'sum', 'category': 'Cross-Sectional', 'definition': 'sum(x)'}
                ]
                self.log_warning(f"未找到 {operators_file}，使用默认操作符列表")

        except Exception as e:
            self.log_error(f"加载WorldQuant数据规范失败: {str(e)}")
            # 使用默认值
            self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns']
            self.worldquant_operators = [
                {'name': 'rank', 'category': 'Ranking', 'definition': 'rank(x)'},
                {'name': 'zscore', 'category': 'Normalization', 'definition': 'zscore(x)'},
                {'name': 'ts_mean', 'category': 'Time Series', 'definition': 'ts_mean(x, d)'},
                {'name': 'ts_stddev', 'category': 'Time Series', 'definition': 'ts_stddev(x, d)'},
                {'name': 'delay', 'category': 'Time Series', 'definition': 'delay(x, d)'},
                {'name': 'sign', 'category': 'Math', 'definition': 'sign(x)'},
                {'name': 'abs', 'category': 'Math', 'definition': 'abs(x)'}
            ]
            self.worldquant_operators = ['rank', 'ts_mean', 'ts_stddev', 'ts_sum']

    def create_formula_task(
        self,
        strategy_analysis: Dict[str, Any]
    ) -> Task:
        """
        创建公式生成任务

        Args:
            strategy_analysis: 策略分析结果

        Returns:
            CrewAI Task对象
        """
        description = f"""
        根据以下策略分析结果，生成WorldQuant语法的Alpha因子公式：

        策略分析:
        {strategy_analysis}

        关键要求：
        1. **公式格式**：只输出纯公式字符串，不要包含任何参数设置
           - 正确示例：rank(ts_delta(close, 5)) * rank(ts_delta(volume, 5)) * inverse(cap)
           - 错误示例：scale(..., scale=1, longscale=1)  ← 不要这样

        2. **操作符输入数量**：严格遵循每个操作符的输入数量要求
           - scale(x) 只接受1个输入x
           - ts_mean(x, d) 接受2个输入
           - ts_delta(x, d) 接受2个输入
           - 不要随意添加额外的参数

        3. **操作符参数说明**：
           - 操作符的默认参数（如scale的scale=1, longscale=1）不要写在公式中
           - 这些参数是操作符的内部默认值，不需要在公式中显式指定
           - 例如：scale(x) 已经包含了默认参数，不要写成 scale(x, scale=1)

        4. **数据字段**：只使用WorldQuant平台支持的字段（如 close, volume, cap, returns 等）

        5. **公式结构**：清晰、简洁、易于理解和维护

        6. **单位兼容**：确保所有操作符的输入单位兼容（例如 log 函数需要无单位输入）

        返回完整的Alpha因子公式，包含公式名称和详细说明。
        """

        expected_output = """
        {
            "formula_name": "alpha_xxx",
            "formula": "完整的WorldQuant公式（纯公式字符串，不含参数）",
            "description": "公式描述",
            "fields_used": ["使用的字段列表"],
            "logic_explanation": "逻辑说明"
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def generate_formula(self, strategy_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成Alpha公式（使用真实AI）

        Args:
            strategy_analysis: 策略分析结果

        Returns:
            公式生成结果
        """
        try:
            self.log_info("开始使用AI生成Alpha因子公式")

            # 构建WorldQuant真实字段列表（发送所有字段）
            # 测试证明DeepSeek可以处理所有2645个字段（约31,846 tokens）
            available_fields_text = "\n".join([
                f"- {field}" for field in self.worldquant_fields
            ])

            # 构建操作符列表（包含详细定义和描述）
            operators_with_details = []
            for op in self.worldquant_operators:
                op_name = op.get('name', '')
                op_def = op.get('definition', '')
                op_desc = op.get('description', '')
                op_category = op.get('category', '')
                
                op_text = f"- {op_name} ({op_category}): {op_def}"
                if op_desc:
                    op_text += f"\n  {op_desc}"
                operators_with_details.append(op_text)
            
            operators_text = "\n".join(operators_with_details)

            # 构建AI提示
            system_prompt = f"""你是一位精通WorldQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。

请根据策略分析结果，生成符合WorldQuant语法的Alpha因子公式。

【重要】WorldQuant平台字段和操作符规范：

1. WorldQuant平台共有 {len(self.worldquant_fields)} 个数据字段（以下为完整列表）：
{available_fields_text}

2. WorldQuant平台支持的操作符和函数（共{len(self.worldquant_operators)}个，包含完整定义）：
{operators_text}

3. 常用字段使用说明：
   - 市值字段：使用 "cap" (不是market_cap)
   - 市盈率字段：使用 "news_pe_ratio" (不是pe_ratio)
   - 每股收益：使用 "eps"
   - 价格字段：使用 close, open, high, low
   - 成交量：使用 volume
   - 收益率：使用 returns
   - 股息率：使用 "news_dividend_yield"

4. 重要提醒：
   - 每个操作符都有详细的定义和使用说明（见上面列表）
   - 请严格按照操作符的定义格式使用（如ts_mean(x, d)中的d表示天数）
   - 时间序列操作符需要指定天数参数（如ts_mean(x, 20)表示20日均值）
   - 逻辑操作符用于条件判断（如and, or, if_else等）
   - 分组操作符需要指定分组变量（如group_zscore(x, industry)表示行业内归一化）
   - ⚠️ 【关键】公式中只能使用英文引号"，绝对禁止使用中文引号''或中文标点
   - ⚠️ 【关键】所有字符串字面量必须用英文双引号"包围，如"行业" → "industry" 或 "sector"
   - ⚠️ 【关键】绝对禁止使用中文引号、中文逗号、中文句号等中文标点符号
   - ⚠️ 【关键】字符串比较必须用英文双引号，如: industry == "Semiconductors"
   - ⚠️ 【关键】公式中的所有字段必须从上面的2645个WorldQuant字段列表中选择
   - ⚠️ 【关键】绝对禁止编造字段名（如revenue_growth、consumer、durables等）
   - ⚠️ 【关键】如果策略中提到的字段在WorldQuant中不存在，请使用相似的字段或用现有字段组合实现
   - ⚠️ 【关键】常用不存在的字段及替代方案：
     * revenue_growth → 使用 rank(ts_delta(close, 252)) 或 rank(ts_mean(returns, 252))
     * earnings_growth → 使用 rank(ts_delta(eps, 252))
     * market_cap → 使用 cap
     * pe_ratio → 使用 news_pe_ratio
     * roe、roa等财务指标 → 查找包含财务相关含义的字段，如 news_roe

返回格式要求（必须严格遵循）：
{{
    "formula_name": "alpha_xxx",
    "formula": "完整的WorldQuant公式（可以使用上面列表中的任何字段）",
    "description": "公式描述（1-2句话）",
    "fields_used": ["cap", "close", "returns", ...],  // 必须是上面列表中存在的真实字段
    "logic_explanation": "逻辑说明（1-2句话）"
}}

注意事项：
1. ⚠️ 公式必须使用WorldQuant平台真实存在的字段（从上面的2645个字段中选择）
2. ⚠️ 如果策略分析中提到的字段名称与WorldQuant不一致，请使用最相似的替代字段
3. ⚠️ 确保返回的fields_used中所有字段都在WorldQuant平台存在
4. ⚠️ 你可以使用上面列表中的任何字段，不限于示例字段
5. ⚠️ 充分利用rank、ts_mean等函数
6. ⚠️ 处理异常值和极端情况
7. ⚠️ 确保公式结构清晰、高效
8. ⚠️ 确保返回的是有效的JSON格式
9. ⚠️ 【关键】字符串比较必须用英文双引号，绝对禁止使用中文引号
10. ⚠️ 【关键】错误示例：industry == '厨电' → 正确示例：industry == "Chemicals"
11. ⚠️ 【关键】错误示例：equal(industry, '电网自动化设备') → 正确示例：equal(industry, "Automation")
12. ⚠️ 【关键】如果策略中提到中文行业名称，请使用英文翻译或使用行业代码
13. ⚠️ 【关键】绝对禁止编造字段名！如果不确定某个字段是否存在，请使用已确认存在的字段（如close, open, high, low, volume, cap, returns, eps等）
14. ⚠️ 【关键】错误示例：rank(ts_mean(revenue_growth, 20)) → 正确示例：rank(ts_delta(close, 252)) （使用价格变化率替代营收增长）
15. ⚠️ 【关键】错误示例：rank(consumer + durables) → 正确示例：rank(close + volume) （使用真实存在的字段）
"""

            user_prompt = f"""请根据以下策略分析生成Alpha因子公式：

策略核心逻辑：{strategy_analysis.get('core_logic', '')}
涉及字段：{strategy_analysis.get('involved_fields', [])}
时间周期：{strategy_analysis.get('time_period', 'daily')}
预期关系：{strategy_analysis.get('expected_relation', 'positive')}
关键条件：{strategy_analysis.get('key_conditions', [])}

请生成WorldQuant语法的Alpha因子公式。
你可以使用上面列出的任何WorldQuant字段（共{len(self.worldquant_fields)}个字段）。
如果策略分析中提到的字段名称不一致，请使用WorldQuant中最相似的字段。"""

            # 调用AI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = self.ai_client.chat_sync(messages)

            if not result["success"]:
                self.log_error(f"AI生成公式失败: {result['error']}")
                return self.handle_error(Exception(result['error']), "AI生成公式失败")

            # 解析AI返回的JSON
            try:
                # 提取JSON部分（AI可能返回额外的文本）
                content = result["content"]
                json_start = content.find("{")
                json_end = content.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    formula_result = json.loads(json_str)
                else:
                    # 如果找不到JSON，尝试直接解析
                    formula_result = json.loads(content)

                # 验证必要字段
                required_fields = ["formula_name", "formula", "description"]
                for field in required_fields:
                    if field not in formula_result:
                        formula_result[field] = ""

                if "fields_used" not in formula_result:
                    formula_result["fields_used"] = strategy_analysis.get("involved_fields", [])

                if "logic_explanation" not in formula_result:
                    formula_result["logic_explanation"] = formula_result["description"]

                # 验证字段是否都在WorldQuant平台存在
                validation_result = self.validate_formula_fields(formula_result)
                if not validation_result["valid"]:
                    self.log_warning(f"公式包含不存在的字段: {validation_result['missing_fields']}")
                    formula_result["validation_warning"] = validation_result

                self.log_info(f"AI生成Alpha公式完成: {formula_result['formula_name']}")
                return formula_result

            except json.JSONDecodeError as e:
                self.log_error(f"解析AI返回结果失败: {str(e)}")
                # 返回默认结果
                return {
                    "formula_name": "alpha_default",
                    "formula": "rank(close)",
                    "description": content[:200],
                    "fields_used": strategy_analysis.get("involved_fields", []),
                    "logic_explanation": "默认公式"
                }

        except Exception as e:
            return self.handle_error(e, "生成Alpha公式时发生错误")

    def validate_formula_fields(self, formula_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证公式中使用的字段是否都在WorldQuant平台存在

        Args:
            formula_result: AI生成的公式结果

        Returns:
            验证结果
        """
        used_fields = formula_result.get("fields_used", [])
        formula_str = formula_result.get("formula", "")

        # 从公式字符串中提取字段名
        import re
        pattern = r'\b[a-z_][a-z0-9_]*\b'
        all_words = set(re.findall(pattern, formula_str.lower()))

        # 从worldquant_operators中提取操作符名称（现在它包含字典）
        operator_names = [op.get('name', '') for op in self.worldquant_operators if isinstance(op, dict)]
        
        # 过滤掉操作符和关键字
        keywords = set(operator_names + [
            'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null',
            'x', 'n', 'y', 'abs', 'log', 'exp', 'sign', 'sqrt', 'power'
        ])

        # 获取公式中实际使用的字段
        formula_fields = list(all_words - keywords)

        # 合并fields_used和formula中提取的字段
        all_used_fields = set(used_fields + formula_fields)

        # 验证字段是否存在
        worldquant_field_set = set(self.worldquant_fields)
        missing_fields = [f for f in all_used_fields if f not in worldquant_field_set]
        matched_fields = [f for f in all_used_fields if f in worldquant_field_set]

        return {
            "valid": len(missing_fields) == 0,
            "matched_fields": matched_fields,
            "missing_fields": missing_fields,
            "total_used": len(all_used_fields),
            "matched_count": len(matched_fields),
            "missing_count": len(missing_fields)
        }

    def optimize_formula(
        self,
        original_formula: str,
        original_logic: str,
        critic_feedback: Dict[str, Any],
        backtest_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        根据评论员的反馈优化Alpha公式

        Args:
            original_formula: 原始公式
            original_logic: 原始策略逻辑
            critic_feedback: 评论员反馈
            backtest_result: 回测结果

        Returns:
            优化后的公式
        """
        try:
            self.log_info("开始根据评论员反馈优化Alpha公式")

            # 获取WorldQuant提交条件
            submission_criteria = self.config.get('backtest', {}).get('submission_criteria', {})

            # 构建WorldQuant真实字段列表（完整列表，确保AI能使用所有字段）
            available_fields_text = "\n".join([
                f"- {field}" for field in self.worldquant_fields
            ])

            # 构建操作符列表（完整列表，包含详细定义和参数说明）
            operators_text = "\n".join([
                f"- {op.get('name', '')} ({op.get('category', '')}): {op.get('definition', '')}"
                f"\n  {op.get('description', '')}"
                for op in self.worldquant_operators
            ])

            # 构建AI提示
            system_prompt = f"""你是一位精通WorldQuant平台的Alpha因子工程师，擅长根据回测结果优化因子公式。

【重要】WorldQuant平台提交条件：
✅ 适配度 ≥ {submission_criteria.get('fitness', 1.0)}
✅ 夏普比率 ≥ {submission_criteria.get('sharpe_ratio', 1.25)}
✅ 换手率在{submission_criteria.get('turnover_min', 0.01)*100:.0f}%-{submission_criteria.get('turnover_max', 0.70)*100:.0f}%之间
✅ 最大股票权重 < {submission_criteria.get('max_weight', 0.10)*100:.0f}%
✅ 通过子市场测试
✅ 与现有因子相关性 < {submission_criteria.get('correlation_threshold', 0.7)}
✅ 通过了样本外测试
✅ 有合理的投资逻辑解释

【核心优化策略】：
1. 提高夏普比率：使用rank、ts_mean等函数平滑信号，减少噪音
2. 控制换手率：增加decay参数，或使用更稳定的指标
3. 降低最大回撤：添加风险控制机制，使用截断或对冲
4. 提高适配度：综合优化多个指标，达到平衡

【WorldQuant字段列表（完整列表，共{len(self.worldquant_fields)}个字段）】：
{available_fields_text}

【字段使用规则】：
1. ⚠️ 只能使用上述列表中明确列出的字段名称
2. ⚠️ 绝对禁止使用列表中不存在的字段名（如market_cap→cap, market_value→cap, etc.）
3. ⚠️ 如果需要某个概念的字段，必须从列表中查找对应的准确字段名
4. ⚠️ 常见字段映射参考：市值→cap, 市盈率→news_pe_ratio, 每股收益→eps

【WorldQuant操作符列表（完整列表，共{len(self.worldquant_operators)}个操作符）】：
{operators_text}

【操作符使用规则】：
1. ⚠️ 只能使用上述列表中明确列出的操作符名称
2. ⚠️ 操作符名称必须完全匹配（包括大小写和下划线）
3. ⚠️ 常见错误示例：ts_stddev（错误）→ ts_std_dev（正确）
4. ⚠️ 所有时间序列操作符都带有ts_前缀
5. ⚠️ 操作符输入数量必须严格遵循definition中的定义
   - 例如：scale(x) 在definition中显示为 scale(x, scale=1, longscale=1, shortscale=1)
   - 这表示scale只接受1个输入x，其他参数(scale, longscale, shortscale)是默认参数
   - ⚠️ 不要在公式中显式写出这些参数（如 scale(x, scale=1) 是错误的）
   - 正确用法：scale(x)

【公式格式规则】：
1. ⚠️ 只输出纯公式字符串，不要包含任何参数设置
   - 正确示例：rank(ts_delta(close, 5)) * rank(ts_delta(volume, 5)) * inverse(cap)
   - 错误示例：scale(..., scale=1, longscale=1)  ← 不要这样
2. ⚠️ 操作符的默认参数（如scale的scale=1, longscale=1）不要写在公式中
3. ⚠️ 参数设置建议应通过 settings_adjustment 提供，而不是在公式字符串中

你的任务：
1. 根据评论员的反馈，分析原公式的问题
2. 提出具体的优化方案
3. 生成优化后的Alpha公式（必须使用上述字段和操作符列表中的名称）
4. 确保优化后的公式更接近WorldQuant提交条件

返回格式（必须严格遵循）：
{{
    "optimized_formula_name": "alpha_xxx_optimized",
    "optimized_formula": "优化后的WorldQuant公式",
    "optimization_description": "优化说明（1-2句话）",
    "fields_used": ["field1", "field2", ...],
    "optimization_rationale": "优化理由（详细说明）",
    "expected_improvement": "预期改进效果",
    "settings_adjustment": {{  // 建议的settings调整
        "decay": 20,  // 建议的decay值
        "neutralization": "SECTOR",  // 建议的中性化方式
        "truncation": 0.08  // 建议的截断值
    }}
}}

注意事项：
1. ⚠️ 优化后的公式必须使用WorldQuant平台真实存在的字段和操作符（从上述列表中选择）
2. ⚠️ 如果评论员提到某个指标不达标，针对性地优化该指标
3. ⚠️ 优化方案应该具体可行，不要泛泛而谈
4. ⚠️ 确保公式结构清晰、高效
5. ⚠️ 绝对禁止使用中文引号，必须使用英文双引号
6. ⚠️ 优先使用rank、zscore等归一化函数提高稳健性
7. ⚠️ 使用ts_mean、ts_std_dev等时间序列函数平滑信号（注意是ts_std_dev，不是ts_stddev）
8. ⚠️ 考虑添加group_neutralize进行行业中性化
"""

            user_prompt = f"""请根据以下信息优化Alpha因子：

【原始策略逻辑】
{original_logic}

【原始公式】
{original_formula}

【回测结果】
年化收益率: {backtest_result.get('performance', {}).get('annual_return', 0):.2%}
夏普比率: {backtest_result.get('performance', {}).get('sharpe_ratio', 0):.2f}
最大回撤: {backtest_result.get('performance', {}).get('max_drawdown', 0):.2%}
信息比率: {backtest_result.get('performance', {}).get('information_ratio', 0):.2f}
胜率: {backtest_result.get('performance', {}).get('win_rate', 0):.2%}
换手率: {backtest_result.get('performance', {}).get('turnover', 0):.2%}

【评论员反馈】
评级: {critic_feedback.get('overall_rating', 'N/A')}
评分: {critic_feedback.get('score', 0)}
是否满足提交条件: {critic_feedback.get('is_valid', False)}
建议: {critic_feedback.get('recommendation', 'N/A')}
优点: {', '.join(critic_feedback.get('strengths', []))}
缺点: {', '.join(critic_feedback.get('weaknesses', []))}
优化建议: {', '.join([s.get('suggestion', '') for s in critic_feedback.get('optimization_suggestions', [])])}

详细反馈: {critic_feedback.get('feedback_to_engineer', '无详细反馈')}

请基于以上信息，生成优化后的Alpha公式。"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = self.ai_client.chat_sync(messages)

            if not result["success"]:
                self.log_error(f"AI调用失败: {result['error']}")
                return {
                    "success": False,
                    "error": result['error'],
                    "optimized_formula": original_formula  # 返回原公式
                }

            # 解析AI返回的JSON
            try:
                content = result["content"]
                json_start = content.find("{")
                json_end = content.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    optimized_result = json.loads(json_str)
                else:
                    optimized_result = json.loads(content)

                self.log_info(f"AI优化完成: {optimized_result.get('optimized_formula_name', 'N/A')}")
                return {
                    "success": True,
                    "optimized_formula": optimized_result.get('optimized_formula', ''),
                    "optimized_formula_name": optimized_result.get('optimized_formula_name', ''),
                    "optimization_description": optimized_result.get('optimization_description', ''),
                    "fields_used": optimized_result.get('fields_used', []),
                    "optimization_rationale": optimized_result.get('optimization_rationale', ''),
                    "expected_improvement": optimized_result.get('expected_improvement', '')
                }

            except json.JSONDecodeError as e:
                self.log_error(f"解析AI返回结果失败: {str(e)}")
                return {
                    "success": False,
                    "error": f"JSON解析失败: {str(e)}",
                    "optimized_formula": original_formula
                }

        except Exception as e:
            return self.handle_error(e, "优化Alpha公式时发生错误")

    def optimize_with_feedback(
        self,
        strategy_analysis: Dict[str, Any],
        feedback: List[Dict[str, Any]],
        previous_formula: str = None,
        previous_backtest: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        根据反馈优化公式（简化版）

        Args:
            strategy_analysis: 策略分析结果
            feedback: 优化建议列表
            previous_formula: 之前的公式（可选）
            previous_backtest: 之前的回测结果（可选）

        Returns:
            优化后的公式结果
        """
        try:
            self.log_info("开始根据反馈优化Alpha公式")

            # 如果没有之前的公式，先生成一个基础公式
            if not previous_formula:
                base_result = self.generate_formula(strategy_analysis)
                return base_result

            # 如果没有之前的回测结果，使用默认值
            if not previous_backtest:
                previous_backtest = {
                    "performance": {
                        "annual_return": 0,
                        "sharpe_ratio": 0,
                        "max_drawdown": 0,
                        "information_ratio": 0,
                        "win_rate": 0,
                        "turnover": 0
                    }
                }

            # 构建critic反馈字典
            critic_feedback = {
                "suggestions": feedback,
                "summary": f"根据{len(feedback)}条优化建议进行改进"
            }

            # 调用完整的优化方法
            result = self.optimize_formula(
                original_formula=previous_formula,
                original_logic=strategy_analysis.get('core_logic', ''),
                critic_feedback=critic_feedback,
                backtest_result=previous_backtest
            )

            # 转换返回格式以匹配generate_formula
            if result.get('success'):
                return {
                    "formula": result.get('optimized_formula', ''),
                    "formula_name": result.get('optimized_formula_name', 'optimized_alpha'),
                    "description": result.get('optimization_description', ''),
                    "fields_used": result.get('fields_used', []),
                    "rationale": result.get('optimization_rationale', ''),
                    "expected_improvement": result.get('expected_improvement', ''),
                    "settings_adjustment": result.get('settings_adjustment', {})
                }
            else:
                return {
                    "formula": previous_formula,
                    "formula_name": "optimized_alpha",
                    "description": "优化失败，使用原公式",
                    "fields_used": [],
                    "rationale": result.get('error', ''),
                    "expected_improvement": "",
                    "settings_adjustment": {}
                }

        except Exception as e:
            self.log_error(f"根据反馈优化公式时发生错误: {str(e)}")
            # 如果优化失败，返回原公式
            return {
                "formula": previous_formula,
                "formula_name": "optimized_alpha",
                "description": "优化失败，使用原公式",
                "fields_used": [],
                "rationale": str(e),
                "expected_improvement": "",
                "settings_adjustment": {}
            }

    # ==================== 网格搜索功能 ====================

    def search_best_settings(
        self,
        formula: str,
        original_logic: str,
        strategy_key: str,
        base_settings: Dict[str, Any] = None,
        custom_ranges: Dict[str, List[Any]] = None,
        max_iterations: int = None
    ) -> Dict[str, Any]:
        """
        搜索最优settings

        Args:
            formula: Alpha因子公式
            original_logic: 原始策略逻辑
            strategy_key: 策略唯一标识
            base_settings: 基础settings
            custom_ranges: 自定义参数范围
            max_iterations: 最大迭代次数

        Returns:
            最优settings和结果
        """
        import itertools
        import time
        from agents.backtester import BacktesterAgent
        from agents.critic import CriticAgent
        from utils.optimization_history import OptimizationHistory

        self.log_info("开始网格搜索最优settings")

        # 初始化其他智能体
        backtester = BacktesterAgent(self.config_path)
        critic = CriticAgent(self.config_path)
        history = OptimizationHistory()

        # 加载网格搜索配置
        grid_search_config = self.config.get('backtest', {}).get('grid_search', {})
        enabled = grid_search_config.get('enabled', False)

        if not enabled:
            self.log_warning("网格搜索未启用，使用默认settings")
            return {
                "success": False,
                "message": "网格搜索未启用",
                "best_settings": base_settings,
                "best_result": None
            }

        # 使用基础settings或配置文件中的settings
        if base_settings is None:
            base_settings = self.config.get('backtest', {}).get('settings', {}).copy()

        # 生成参数网格
        search_ranges = {
            'decay': custom_ranges.get('decay') if custom_ranges else grid_search_config.get('decay', [20]),
            'neutralization': custom_ranges.get('neutralization') if custom_ranges else grid_search_config.get('neutralization', ['SECTOR']),
            'truncation': custom_ranges.get('truncation') if custom_ranges else grid_search_config.get('truncation', [0.08])
        }

        # 生成所有组合
        param_names = list(search_ranges.keys())
        param_values = list(search_ranges.values())
        combinations = list(itertools.product(*param_values))

        # 构建完整的settings列表
        settings_list = []
        for combo in combinations:
            settings = base_settings.copy()
            for name, value in zip(param_names, combo):
                settings[name] = value
            settings_list.append(settings)

        self.log_info(f"生成了 {len(settings_list)} 组参数组合")

        # 限制最大迭代次数
        if max_iterations is None:
            max_iterations = grid_search_config.get('max_iterations', 10)

        if len(settings_list) > max_iterations:
            self.log_info(f"参数组合数量 ({len(settings_list)}) 超过最大迭代次数 ({max_iterations})，随机选择 {max_iterations} 组")
            import random
            settings_list = random.sample(settings_list, max_iterations)

        # 开始优化
        optimization_id = history.start_optimization(
            strategy_key=strategy_key,
            original_logic=original_logic,
            original_formula=formula,
            fields_used=[]
        )

        best_result = None
        best_settings = None
        best_fitness_score = -1
        improvement_threshold = grid_search_config.get('improvement_threshold', 0.05)

        # 遍历所有参数组合
        for iteration, settings in enumerate(settings_list, 1):
            self.log_info(f"[迭代 {iteration}/{len(settings_list)}] 测试参数组合")
            self.log_info(f"Decay: {settings.get('decay')}, Neutralization: {settings.get('neutralization')}, Truncation: {settings.get('truncation')}")

            # 执行回测
            backtest_result = backtester.execute_backtest(
                formula=formula,
                backtest_config=settings
            )

            if not backtest_result.get("success"):
                self.log_error(f"回测失败: {backtest_result.get('error')}")
                continue

            # 评估结果
            evaluation = critic.evaluate(
                backtest_result=backtest_result,
                original_logic=original_logic,
                formula=formula
            )

            # 记录迭代
            history.record_iteration(
                strategy_key=strategy_key,
                optimization_id=optimization_id,
                iteration=iteration,
                formula=formula,
                formula_name=f"grid_search_iter_{iteration}",
                settings=settings,
                backtest_result=backtest_result,
                evaluation=evaluation,
                optimization_reason=f"网格搜索迭代: Decay={settings.get('decay')}, Neutralization={settings.get('neutralization')}, Truncation={settings.get('truncation')}"
            )

            # 更新最佳结果
            fitness_score = evaluation.get('score', 0) / 100  # 归一化到0-1

            if fitness_score > best_fitness_score:
                improvement = fitness_score - best_fitness_score if best_fitness_score > 0 else fitness_score

                self.log_info(f"✅ 发现更好的参数组合！")
                self.log_info(f"   适配度: {fitness_score:.2%} (改进: {improvement:.2%})")
                self.log_info(f"   夏普比率: {backtest_result.get('performance', {}).get('sharpe_ratio', 0):.2f}")
                self.log_info(f"   年化收益率: {backtest_result.get('performance', {}).get('annual_return', 0):.2%}")

                best_fitness_score = fitness_score
                best_result = backtest_result
                best_settings = settings.copy()

            # 如果改进不明显，提前终止
            if best_fitness_score > 0.8 and iteration > 5:
                self.log_info(f"适配度已达到 {best_fitness_score:.2%}，提前终止搜索")
                break

            # 组间延迟
            if iteration < len(settings_list):
                time.sleep(5)

        # 返回结果
        result = {
            "success": True,
            "optimization_id": optimization_id,
            "total_iterations": iteration,
            "best_settings": best_settings,
            "best_result": best_result,
            "best_fitness_score": best_fitness_score,
            "search_completed": True
        }

        self.log_info(f"网格搜索完成，总迭代次数: {iteration}")
        self.log_info(f"最佳适配度: {best_fitness_score:.2%}")
        self.log_info(f"最佳settings: Decay={best_settings.get('decay')}, Neutralization={best_settings.get('neutralization')}, Truncation={best_settings.get('truncation')}")

        return result