# -*- coding: utf-8 -*-
"""
优化历史记录管理器
记录Alpha因子的优化历史，支持回滚和趋势分析
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional


class OptimizationHistory:
    """
    优化历史记录管理器
    """

    def __init__(self, history_file: str = "optimization_history.json"):
        """
        初始化优化历史记录管理器

        Args:
            history_file: 历史记录文件路径
        """
        self.history_file = history_file
        self.history = self.load_history()

    def load_history(self) -> Dict[str, Any]:
        """
        加载历史记录

        Returns:
            历史记录字典
        """
        if not os.path.exists(self.history_file):
            return {
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_optimizations": 0,
                "strategies": {}
            }

        with open(self.history_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_history(self):
        """保存历史记录"""
        self.history["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.history["total_optimizations"] = sum(
            len(self.history["strategies"].get(strategy_key, {}).get("iterations", []))
            for strategy_key in self.history["strategies"]
        )

        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def start_optimization(
        self,
        strategy_key: str,
        original_logic: str,
        original_formula: str,
        fields_used: List[str]
    ) -> str:
        """
        开始一次新的优化

        Args:
            strategy_key: 策略唯一标识
            original_logic: 原始策略逻辑
            original_formula: 原始公式
            fields_used: 使用的字段

        Returns:
            优化ID
        """
        optimization_id = f"{strategy_key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        if strategy_key not in self.history["strategies"]:
            self.history["strategies"][strategy_key] = {
                "strategy_logic": original_logic,
                "original_formula": original_formula,
                "fields_used": fields_used,
                "optimizations": {},
                "current_version": 0
            }

        strategy = self.history["strategies"][strategy_key]
        strategy["optimizations"][optimization_id] = {
            "version": strategy["current_version"] + 1,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "iterations": []
        }

        strategy["current_version"] += 1
        self.save_history()

        return optimization_id

    def record_iteration(
        self,
        strategy_key: str,
        optimization_id: str,
        iteration: int,
        formula: str,
        formula_name: str,
        settings: Dict[str, Any],
        backtest_result: Dict[str, Any],
        evaluation: Dict[str, Any],
        optimization_reason: str = ""
    ):
        """
        记录一次优化迭代

        Args:
            strategy_key: 策略唯一标识
            optimization_id: 优化ID
            iteration: 迭代次数
            formula: 公式
            formula_name: 公式名称
            settings: 回测settings
            backtest_result: 回测结果
            evaluation: 评估结果
            optimization_reason: 优化原因
        """
        if strategy_key not in self.history["strategies"]:
            return

        optimization = self.history["strategies"][strategy_key]["optimizations"].get(optimization_id)
        if not optimization:
            return

        iteration_record = {
            "iteration": iteration,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "formula": formula,
            "formula_name": formula_name,
            "settings": settings,
            "performance": backtest_result.get("performance", {}),
            "backtest_success": backtest_result.get("success", False),
            "evaluation": evaluation,
            "optimization_reason": optimization_reason,
            "fitness_score": self._calculate_fitness_score(backtest_result.get("performance", {})),
            "is_valid": evaluation.get("is_valid", False)
        }

        optimization["iterations"].append(iteration_record)
        self.save_history()

    def _calculate_fitness_score(self, performance: Dict[str, Any]) -> float:
        """
        计算适配度分数（综合评分）

        Args:
            performance: 绩效指标

        Returns:
            适配度分数（0-100）
        """
        # WorldQuant提交条件权重
        sharpe_ratio = performance.get("sharpe_ratio", 0)
        turnover = performance.get("turnover", 0)
        annual_return = performance.get("annual_return", 0)
        max_drawdown = performance.get("max_drawdown", 0)

        score = 0

        # 夏普比率 (权重30%)
        if sharpe_ratio >= 1.25:
            score += 30
        else:
            score += (sharpe_ratio / 1.25) * 30

        # 换手率 (权重20%)，目标范围1%-70%
        if 0.01 <= turnover <= 0.70:
            score += 20
        else:
            score -= 10

        # 年化收益率 (权重25%)
        if annual_return >= 0.10:
            score += 25
        else:
            score += (annual_return / 0.10) * 25

        # 最大回撤 (权重25%)
        if max_drawdown <= 0.10:
            score += 25
        else:
            score += (0.10 / max_drawdown) * 25

        return min(100, max(0, score))

    def get_best_formula(
        self,
        strategy_key: str,
        optimization_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取最佳公式

        Args:
            strategy_key: 策略唯一标识
            optimization_id: 优化ID（如果为None，则返回所有优化中的最佳）

        Returns:
            最佳公式信息
        """
        if strategy_key not in self.history["strategies"]:
            return {}

        strategy = self.history["strategies"][strategy_key]
        all_iterations = []

        if optimization_id:
            # 返回指定优化的最佳公式
            optimization = strategy["optimizations"].get(optimization_id)
            if optimization:
                all_iterations = optimization["iterations"]
        else:
            # 返回所有优化中的最佳公式
            for opt in strategy["optimizations"].values():
                all_iterations.extend(opt["iterations"])

        if not all_iterations:
            return {}

        # 按适配度分数排序
        best = max(all_iterations, key=lambda x: x.get("fitness_score", 0))
        return best

    def get_optimization_trend(
        self,
        strategy_key: str,
        optimization_id: str
    ) -> List[Dict[str, Any]]:
        """
        获取优化趋势

        Args:
            strategy_key: 策略唯一标识
            optimization_id: 优化ID

        Returns:
            优化趋势列表
        """
        if strategy_key not in self.history["strategies"]:
            return []

        optimization = self.history["strategies"][strategy_key]["optimizations"].get(optimization_id)
        if not optimization:
            return []

        # 提取关键指标
        trend = []
        for iter_record in optimization["iterations"]:
            trend.append({
                "iteration": iter_record["iteration"],
                "timestamp": iter_record["timestamp"],
                "fitness_score": iter_record["fitness_score"],
                "sharpe_ratio": iter_record["performance"].get("sharpe_ratio", 0),
                "annual_return": iter_record["performance"].get("annual_return", 0),
                "max_drawdown": iter_record["performance"].get("max_drawdown", 0),
                "turnover": iter_record["performance"].get("turnover", 0),
                "is_valid": iter_record["is_valid"]
            })

        return trend

    def rollback_to_version(
        self,
        strategy_key: str,
        optimization_id: str,
        version: int
    ) -> Dict[str, Any]:
        """
        回滚到指定版本

        Args:
            strategy_key: 策略唯一标识
            optimization_id: 优化ID
            version: 版本号

        Returns:
            指定版本的信息
        """
        if strategy_key not in self.history["strategies"]:
            return {}

        optimization = self.history["strategies"][strategy_key]["optimizations"].get(optimization_id)
        if not optimization:
            return {}

        for iter_record in optimization["iterations"]:
            if iter_record["iteration"] == version:
                return iter_record

        return {}

    def export_report(self, output_file: str = "optimization_report.json"):
        """
        导出优化报告

        Args:
            output_file: 输出文件路径
        """
        report = {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_strategies": len(self.history["strategies"]),
            "total_optimizations": self.history["total_optimizations"],
            "strategies": []
        }

        for strategy_key, strategy_data in self.history["strategies"].items():
            best_formula = self.get_best_formula(strategy_key)
            strategy_report = {
                "strategy_key": strategy_key,
                "strategy_logic": strategy_data["strategy_logic"],
                "total_optimizations": len(strategy_data["optimizations"]),
                "current_version": strategy_data["current_version"],
                "best_formula": best_formula
            }
            report["strategies"].append(strategy_report)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        return report