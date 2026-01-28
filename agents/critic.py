"""
评审员智能体
评估回测结果并提出优化建议
"""

import json
from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent
from tools.ai_client import get_ai_client


class CriticAgent(BaseAgent):
    """
    评审员智能体
    """

    def __init__(self, config_path: str = "config.yaml", ai_model: str = "deepseek"):
        """
        初始化评审员智能体

        Args:
            config_path: 配置文件路径
            ai_model: AI模型选择 (deepseek, qwen)
        """
        super().__init__(
            name="Critic",
            role="Alpha因子评审专家",
            goal="评估Alpha因子的有效性并提出优化建议",
            backstory="你是一位经验丰富的Alpha因子评审专家，擅长分析回测结果，评估因子的有效性和稳健性。你能够识别因子的问题并提出切实可行的优化建议。",
            config_path=config_path
        )
        self.ai_client = get_ai_client(ai_model, config_path)
        self.log_info(f"评审员智能体初始化完成，使用AI模型: {ai_model}")

    def create_evaluation_task(
        self,
        backtest_result: Dict[str, Any],
        original_logic: str
    ) -> Task:
        """
        创建评估任务

        Args:
            backtest_result: 回测结果
            original_logic: 原始策略逻辑

        Returns:
            CrewAI Task对象
        """
        description = f"""
        评估以下Alpha因子的回测结果：

        原始策略逻辑:
        {original_logic}

        回测结果:
        {backtest_result}

        请从以下方面进行评估：
        1. 收益表现：年化收益率是否达标
        2. 风险控制：最大回撤是否可接受
        3. 风险调整收益：夏普比率是否合理
        4. 逻辑一致性：回测结果是否符合原始逻辑预期
        5. 稳健性：因子是否过度拟合

        提供评估结论和优化建议（如果需要）。
        """

        expected_output = """
        {
            "overall_rating": "优秀/良好/一般/较差",
            "score": 综合评分(0-100),
            "strengths": ["优点列表"],
            "weaknesses": ["缺点列表"],
            "is_valid": true/false,
            "recommendation": "继续使用/优化/终止",
            "optimization_suggestions": ["优化建议列表"]
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def evaluate(
        self,
        backtest_result: Dict[str, Any],
        original_logic: str,
        formula: str = ""
    ) -> Dict[str, Any]:
        """
        评估回测结果（使用AI深度分析）

        Args:
            backtest_result: 回测结果
            original_logic: 原始策略逻辑
            formula: Alpha因子公式（可选）

        Returns:
            评估结果
        """
        try:
            self.log_info("开始使用AI评估Alpha因子")

            perf = backtest_result.get("performance", {})

            # 使用AI进行深度评估
            ai_result = self._evaluate_with_ai(
                backtest_result=backtest_result,
                original_logic=original_logic,
                formula=formula
            )

            if ai_result.get("success"):
                self.log_info(f"AI评估完成，评级: {ai_result.get('overall_rating', 'N/A')}")
                return ai_result.get("evaluation", {})
            else:
                # 如果AI失败，回退到规则评估
                self.log_warning("AI评估失败，使用规则评估")
                return self._evaluate_with_rules(perf)

        except Exception as e:
            self.log_error(f"评估因子时发生错误: {str(e)}")
            return self.handle_error(e, "评估因子时发生错误")

    def _evaluate_with_ai(
        self,
        backtest_result: Dict[str, Any],
        original_logic: str,
        formula: str
    ) -> Dict[str, Any]:
        """
        使用AI进行深度评估

        Args:
            backtest_result: 回测结果
            original_logic: 原始策略逻辑
            formula: Alpha因子公式

        Returns:
            AI评估结果
        """
        try:
            # 获取WorldQuant提交条件
            submission_criteria = self.config.get('backtest', {}).get('submission_criteria', {})

            system_prompt = f"""你是一位资深的Alpha因子评审专家，擅长分析回测结果，评估因子的有效性和稳健性。

你的任务是：
1. 分析回测结果，评估因子的表现
2. 识别因子的优点和缺点
3. 如果因子不满足WorldQuant提交条件，提供具体的优化建议
4. 返回JSON格式的评估结果

【WorldQuant平台提交条件】：
✅ 适配度 ≥ {submission_criteria.get('fitness', 1.0)}
✅ 夏普比率 ≥ {submission_criteria.get('sharpe_ratio', 1.25)}
✅ 换手率在{submission_criteria.get('turnover_min', 0.01)*100:.0f}%-{submission_criteria.get('turnover_max', 0.70)*100:.0f}%之间
✅ 最大股票权重 < {submission_criteria.get('max_weight', 0.10)*100:.0f}%
✅ 通过子市场测试
✅ 与现有因子相关性 < {submission_criteria.get('correlation_threshold', 0.7)}
✅ 通过了样本外测试
✅ 有合理的投资逻辑解释

【重要说明】：
- 适配度是综合评分指标，通常包括夏普比率、换手率、风险等多个维度
- 夏普比率是最重要的指标之一，必须达到1.25以上
- 换手率需要在合理范围内（1%-70%），过高表示交易频繁，过低表示缺乏流动性
- 最大股票权重限制单只股票的持仓比例，防止风险集中
- 子市场测试验证因子在不同子市场中的稳健性
- 与现有因子相关性检查避免因子重复
- 样本外测试确保因子没有过拟合
- 投资逻辑解释需要清晰说明因子的经济学原理

返回格式（必须严格遵循）：
{{
    "overall_rating": "优秀/良好/一般/较差",
    "score": 综合评分(0-100),
    "strengths": ["优点1", "优点2", ...],
    "weaknesses": ["缺点1", "缺点2", ...],
    "is_valid": true/false,  // 是否满足WorldQuant提交条件
    "recommendation": "继续使用/优化/终止",
    "optimization_suggestions": [
        {{
            "aspect": "具体方面（如'收益率'/'夏普比率'/'风险控制'/'换手率'）",
            "suggestion": "具体优化建议",
            "priority": "high/medium/low"
        }}
    ],
    "feedback_to_engineer": "给Alpha工程师的详细反馈，包含如何优化公式",
    "submission_check": {{
        "fitness": {{ "meets": true/false, "value": 适配度值 }},
        "sharpe_ratio": {{ "meets": true/false, "value": 夏普比率值 }},
        "turnover": {{ "meets": true/false, "value": 换手率值 }},
        "max_weight": {{ "meets": true/false, "value": 最大权重值 }}
    }}
}}"""

            user_prompt = f"""请评估以下Alpha因子的回测结果：

【原始策略逻辑】
{original_logic}

【Alpha因子公式】
{formula}

【回测结果】
年化收益率: {backtest_result.get('performance', {}).get('annual_return', 0):.2%}
夏普比率: {backtest_result.get('performance', {}).get('sharpe_ratio', 0):.2f}
最大回撤: {backtest_result.get('performance', {}).get('max_drawdown', 0):.2%}
信息比率: {backtest_result.get('performance', {}).get('information_ratio', 0):.2f}
胜率: {backtest_result.get('performance', {}).get('win_rate', 0):.2%}
换手率: {backtest_result.get('performance', {}).get('turnover', 0):.2%}

【完整回测数据】
{backtest_result}

请基于以上信息进行深度评估，并返回JSON格式的评估结果。"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = self.ai_client.chat_sync(messages)

            if not result["success"]:
                self.log_error(f"AI调用失败: {result['error']}")
                return {"success": False, "error": result['error']}

            # 解析AI返回的JSON
            try:
                content = result["content"]
                json_start = content.find("{")
                json_end = content.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    evaluation = json.loads(json_str)
                else:
                    evaluation = json.loads(content)

                return {
                    "success": True,
                    "evaluation": evaluation
                }

            except json.JSONDecodeError as e:
                self.log_error(f"解析AI返回结果失败: {str(e)}")
                return {"success": False, "error": f"JSON解析失败: {str(e)}"}

        except Exception as e:
            self.log_error(f"AI评估异常: {str(e)}")
            return {"success": False, "error": str(e)}

    def _evaluate_with_rules(self, perf: Dict[str, Any]) -> Dict[str, Any]:
        """
        使用规则评估（AI失败时的回退方案）
        使用WorldQuant平台提交标准

        Args:
            perf: 绩效指标

        Returns:
            评估结果
        """
        try:
            self.log_info("使用规则评估Alpha因子（WorldQuant提交标准）")

            # 获取WorldQuant提交条件
            submission_criteria = self.config.get('backtest', {}).get('submission_criteria', {
                'fitness': 1.0,
                'sharpe_ratio': 1.25,
                'turnover_min': 0.01,
                'turnover_max': 0.70,
                'max_weight': 0.10,
                'correlation_threshold': 0.7
            })

            # 计算评分（基于WorldQuant提交标准）
            score = 0
            criteria_results = {}
            strengths = []
            weaknesses = []

            # 1. 适配度评估 (≥1.0)
            fitness = perf.get("fitness", 0)
            criteria_results['fitness'] = {
                'value': fitness,
                'threshold': submission_criteria['fitness'],
                'passed': fitness >= submission_criteria['fitness']
            }
            if fitness >= submission_criteria['fitness']:
                score += 20
                strengths.append(f"✅ 适配度达标: {fitness:.2f}")
            else:
                weaknesses.append(f"❌ 适配度不达标: {fitness:.2f} < {submission_criteria['fitness']}")

            # 2. 夏普比率评估 (≥1.25)
            sharpe_ratio = perf.get("sharpe_ratio", 0)
            criteria_results['sharpe_ratio'] = {
                'value': sharpe_ratio,
                'threshold': submission_criteria['sharpe_ratio'],
                'passed': sharpe_ratio >= submission_criteria['sharpe_ratio']
            }
            if sharpe_ratio >= submission_criteria['sharpe_ratio']:
                score += 20
                strengths.append(f"✅ 夏普比率达标: {sharpe_ratio:.2f}")
            else:
                weaknesses.append(f"❌ 夏普比率不达标: {sharpe_ratio:.2f}")

            # 3. 换手率评估 (1%-70%)
            turnover = perf.get("turnover", 0)
            turnover_min = submission_criteria['turnover_min']
            turnover_max = submission_criteria['turnover_max']
            criteria_results['turnover'] = {
                'value': turnover,
                'threshold': f"{turnover_min*100:.0f}%-{turnover_max*100:.0f}%",
                'passed': turnover_min <= turnover <= turnover_max
            }
            if turnover_min <= turnover <= turnover_max:
                score += 15
                strengths.append(f"✅ 换手率达标: {turnover:.2%}")
            else:
                weaknesses.append(f"❌ 换手率不达标: {turnover:.2%}")

            # 4. 最大股票权重评估 (<10%)
            max_weight = perf.get("max_weight", 0)
            criteria_results['max_weight'] = {
                'value': max_weight,
                'threshold': submission_criteria['max_weight'],
                'passed': max_weight < submission_criteria['max_weight']
            }
            if max_weight < submission_criteria['max_weight']:
                score += 10
                strengths.append(f"✅ 最大权重达标: {max_weight:.2%}")
            else:
                weaknesses.append(f"❌ 最大权重不达标: {max_weight:.2%}")

            # 5-7. 子市场测试、相关性、样本外测试（需要从平台获取，这里用默认值）
            submarket_test = perf.get("submarket_test", False)
            correlation = perf.get("correlation", 0.5)
            out_of_sample_test = perf.get("out_of_sample_test", False)

            criteria_results['submarket_test'] = {'value': submarket_test, 'passed': submarket_test}
            criteria_results['correlation'] = {
                'value': correlation,
                'passed': correlation < submission_criteria['correlation_threshold']
            }
            criteria_results['out_of_sample_test'] = {'value': out_of_sample_test, 'passed': out_of_sample_test}

            if submarket_test:
                score += 10
                strengths.append(f"✅ 通过子市场测试")
            if correlation < submission_criteria['correlation_threshold']:
                score += 10
                strengths.append(f"✅ 相关性达标")
            if out_of_sample_test:
                score += 10
                strengths.append(f"✅ 通过样本外测试")

            # 综合评级
            passed_count = sum(1 for result in criteria_results.values() if result['passed'])
            total_criteria = len(criteria_results)

            if score >= 80 and passed_count >= 6:
                overall_rating = "优秀"
                recommendation = "满足提交条件"
            elif score >= 60 and passed_count >= 5:
                overall_rating = "良好"
                recommendation = "接近提交条件"
            elif score >= 40 and passed_count >= 3:
                overall_rating = "一般"
                recommendation = "需要优化"
            else:
                overall_rating = "较差"
                recommendation = "不满足条件"

            result = {
                "overall_rating": overall_rating,
                "score": score,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "is_valid": score >= 60 and passed_count >= 5,
                "recommendation": recommendation,
                "criteria_results": criteria_results,
                "passed_count": passed_count,
                "total_criteria": total_criteria
            }

            self.log_info(f"规则评估完成，评级: {overall_rating}，评分: {score}，通过: {passed_count}/{total_criteria}")
            return result

        except Exception as e:
            return self.handle_error(e, "规则评估时发生错误")

    def _generate_suggestions(self, weaknesses: list) -> list:
        """
        根据弱点生成优化建议

        Args:
            weaknesses: 弱点列表

        Returns:
            优化建议列表
        """
        suggestions = []

        for weakness in weaknesses:
            if "年化收益率" in weakness:
                suggestions.append("考虑添加更多有效因子，提高因子暴露度")
            elif "夏普比率" in weakness:
                suggestions.append("优化风险调整收益，降低因子波动性")
            elif "最大回撤" in weakness:
                suggestions.append("增加风险控制机制，如止损或仓位管理")
            elif "胜率" in weakness:
                suggestions.append("优化因子逻辑，提高预测准确性")

        return suggestions