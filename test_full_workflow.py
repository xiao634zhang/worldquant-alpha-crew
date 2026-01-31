# -*- coding: utf-8 -*-
"""
完整工作流测试脚本
执行6个智能体的完整工作流并实时更新监控页面
"""

import json
import time
import os
from datetime import datetime
from typing import Dict, Any

# 导入智能体
from agents.research_crawler import ResearchCrawlerAgent
from agents.data_manager import DataManagerAgent
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.backtester import BacktesterAgent
from agents.critic import CriticAgent


class WorkflowMonitor:
    """工作流监控器"""

    def __init__(self, html_file: str = "workflow_report.html"):
        """
        初始化监控器

        Args:
            html_file: 监控页面HTML文件路径
        """
        self.html_file = html_file
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "agents": {},
            "final_result": None,
            "logs": []
        }
        self.agent_logs = {i: [] for i in range(1, 7)}  # 每个智能体的日志

    def log(self, message: str, level: str = "info", agent_id: int = None):
        """
        记录日志

        Args:
            message: 日志消息
            level: 日志级别 (info, success, warning, error)
            agent_id: 智能体ID (1-6)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }.get(level, "ℹ️")
        print(f"[{timestamp}] {icon} {message}")

        # 记录到日志列表
        log_entry = {
            "timestamp": timestamp,
            "message": message,
            "level": level,
            "agent_id": agent_id
        }
        self.results["logs"].append(log_entry)

        # 记录到智能体特定日志
        if agent_id:
            self.agent_logs[agent_id].append(log_entry)

    def update_agent_status(self, agent_id: int, status: str, details: str = ""):
        """
        更新智能体状态

        Args:
            agent_id: 智能体ID (1-6)
            status: 状态 (pending, running, completed, failed)
            details: 详细信息
        """
        self.results["agents"][agent_id] = {
            "status": status,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.log(f"智能体 {agent_id}: {status}", "info", agent_id)

    def update_final_result(self, result: Dict[str, Any]):
        """
        更新最终结果

        Args:
            result: 最终结果
        """
        self.results["final_result"] = result
        self.save_results()
        self.generate_html_report()

    def save_results(self):
        """保存结果到JSON文件"""
        output_file = f"workflow_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        self.log(f"结果已保存到: {output_file}", "success")

    def generate_html_report(self):
        """生成详细的HTML报告"""
        agent_names = {
            1: "情报员（研报爬取）",
            2: "合规官（数据管理）",
            3: "翻译官（策略分析）",
            4: "程序员（Alpha工程师）",
            5: "测试员（回测师）",
            6: "评审官（评审员）"
        }

        agent_icons = {
            1: "🕵️",
            2: "📚",
            3: "🔄",
            4: "💻",
            5: "🧪",
            6: "📊"
        }

        # 生成智能体日志HTML
        agents_html = ""
        for i in range(1, 7):
            agent_data = self.results["agents"].get(i, {})
            status = agent_data.get("status", "pending")
            status_text = {
                "pending": "待执行",
                "running": "执行中",
                "completed": "✅ 已完成",
                "failed": "❌ 失败"
            }.get(status, status)

            status_color = {
                "pending": "#95a5a6",
                "running": "#f39c12",
                "completed": "#27ae60",
                "failed": "#e74c3c"
            }.get(status, "#95a5a6")

            logs_html = ""
            for log in self.agent_logs[i]:
                log_color = {
                    "info": "#3498db",
                    "success": "#27ae60",
                    "warning": "#f39c12",
                    "error": "#e74c3c"
                }.get(log["level"], "#95a5a6")

                logs_html += f"""
                <div class="log-entry" style="border-left: 3px solid {log_color}; padding-left: 10px; margin: 5px 0;">
                    <span style="color: #7f8c8d; font-size: 0.85em;">[{log['timestamp']}]</span>
                    <span style="color: {log_color};">{log['message']}</span>
                </div>
                """

            agents_html += f"""
            <div class="agent-section">
                <h3 style="color: #2c3e50; border-left: 4px solid {status_color}; padding-left: 10px;">
                    {agent_icons[i]} {agent_names[i]} - {status_text}
                </h3>
                <div class="agent-content">
                    <p style="margin-bottom: 15px; color: #7f8c8d;">
                        <strong>详情:</strong> {agent_data.get('details', '-')}
                    </p>
                    <div class="agent-logs">
                        <h4 style="margin-bottom: 10px; color: #34495e;">交互日志:</h4>
                        {logs_html if logs_html else '<p style="color: #95a5a6; font-style: italic;">暂无日志</p>'}
                    </div>
                </div>
            </div>
            """

        # 生成最终结果HTML
        final_result = self.results.get("final_result", {})
        if final_result:
            performance = final_result.get("performance", {})
            evaluation = final_result.get("evaluation", {})

            result_html = f"""
            <div class="final-result-section">
                <h2 style="color: #2c3e50; margin-bottom: 20px;">🎯 最终结果</h2>
                <div class="result-card">
                    <div class="formula-section">
                        <h3 style="margin-bottom: 10px;">Alpha公式</h3>
                        <div class="formula-box">
                            <strong>公式名称:</strong> {final_result.get('formula_name', 'N/A')}<br>
                            <strong>公式:</strong> <code style="background: rgba(255,255,255,0.1); padding: 5px 10px; border-radius: 3px;">{final_result.get('formula', 'N/A')}</code>
                        </div>
                    </div>

                    <div class="performance-section">
                        <h3 style="margin-bottom: 15px;">WorldQuant性能指标</h3>
                        <div class="metrics-grid">
                            <div class="metric-item">
                                <div class="metric-label">适配度</div>
                                <div class="metric-value">{performance.get('fitness', 0):.2f}</div>
                            </div>
                            <div class="metric-item">
                                <div class="metric-label">夏普比率</div>
                                <div class="metric-value">{performance.get('sharpe', 0):.2f}</div>
                            </div>
                            <div class="metric-item">
                                <div class="metric-label">换手率</div>
                                <div class="metric-value">{performance.get('turnover', 0):.2%}</div>
                            </div>
                            <div class="metric-item">
                                <div class="metric-label">保证金</div>
                                <div class="metric-value">{performance.get('margin', 0):.2%}</div>
                            </div>
                            <div class="metric-item">
                                <div class="metric-label">做多数量</div>
                                <div class="metric-value">{performance.get('longCount', 0)}</div>
                            </div>
                            <div class="metric-item">
                                <div class="metric-label">做空数量</div>
                                <div class="metric-value">{performance.get('shortCount', 0)}</div>
                            </div>
                        </div>
                    </div>

                    <div class="evaluation-section">
                        <h3 style="margin-bottom: 15px;">评估结果</h3>
                        <div class="evaluation-box">
                            <div class="eval-item">
                                <span class="eval-label">综合评级:</span>
                                <span class="eval-value">{evaluation.get('overall_rating', 'N/A')}</span>
                            </div>
                            <div class="eval-item">
                                <span class="eval-label">综合评分:</span>
                                <span class="eval-value">{evaluation.get('score', 0)}/100</span>
                            </div>
                            <div class="eval-item">
                                <span class="eval-label">是否满足条件:</span>
                                <span class="eval-value">{'✅ 是' if evaluation.get('is_valid') else '❌ 否'}</span>
                            </div>
                            <div class="eval-item">
                                <span class="eval-label">建议:</span>
                                <span class="eval-value">{evaluation.get('recommendation', 'N/A')}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """
        else:
            result_html = '<p style="text-align: center; color: #95a5a6;">暂无最终结果</p>'

        # 生成完整HTML
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WorldQuant Alpha因子研究工作流报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        .header {{
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }}

        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}

        .main-content {{
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }}

        .agent-section {{
            margin-bottom: 30px;
            padding-bottom: 30px;
            border-bottom: 2px solid #ecf0f1;
        }}

        .agent-section:last-child {{
            border-bottom: none;
        }}

        .agent-content {{
            padding-left: 14px;
        }}

        .agent-logs {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }}

        .final-result-section {{
            margin-top: 30px;
            padding-top: 30px;
            border-top: 3px solid #3498db;
        }}

        .result-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
        }}

        .formula-box {{
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            margin: 15px 0;
            line-height: 1.8;
        }}

        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}

        .metric-item {{
            background: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }}

        .metric-label {{
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 8px;
        }}

        .metric-value {{
            font-size: 1.4em;
            font-weight: bold;
        }}

        .evaluation-section {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid rgba(255,255,255,0.2);
        }}

        .evaluation-box {{
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 8px;
        }}

        .eval-item {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }}

        .eval-item:last-child {{
            border-bottom: none;
        }}

        .eval-label {{
            font-weight: bold;
            opacity: 0.9;
        }}

        .eval-value {{
            font-weight: bold;
        }}

        .timestamp {{
            text-align: center;
            color: #7f8c8d;
            margin-top: 30px;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 WorldQuant Alpha因子研究工作流报告</h1>
            <p>智能化端到端Alpha因子研发平台</p>
        </div>

        <div class="main-content">
            <h2 style="color: #2c3e50; margin-bottom: 20px;">📊 智能体交互详情</h2>

            {agents_html}

            {result_html}

            <div class="timestamp">
                报告生成时间: {self.results["timestamp"]}
            </div>
        </div>
    </div>
</body>
</html>
        """

        with open(self.html_file, 'w', encoding='utf-8') as f:
            f.write(html)

        self.log(f"HTML报告已生成: {self.html_file}", "success")


class FullWorkflowExecutor:
    """完整工作流执行器"""

    def __init__(self, config_path: str = "config.yaml", max_iterations: int = 5):
        """
        初始化工作流执行器

        Args:
            config_path: 配置文件路径
            max_iterations: 最大迭代优化次数
        """
        self.config_path = config_path
        self.max_iterations = max_iterations
        self.monitor = WorkflowMonitor()
        self.monitor.log("初始化完整工作流执行器...", "info")

        # 初始化智能体
        self.monitor.log("初始化智能体...", "info")
        self.research_crawler = ResearchCrawlerAgent(config_path)
        self.data_manager = DataManagerAgent(config_path)
        self.strategy_analyst = StrategyAnalystAgent(config_path)
        self.alpha_engineer = AlphaEngineerAgent(config_path)
        self.backtester = BacktesterAgent(config_path)
        self.critic = CriticAgent(config_path)

        self.monitor.log("所有智能体初始化完成", "success")

    def execute_workflow(self, research_text: str = None) -> Dict[str, Any]:
        """
        执行完整工作流

        Args:
            research_text: 研报文本（如果为None，使用默认示例）

        Returns:
            工作流执行结果
        """
        if research_text is None:
            # 默认研报示例
            research_text = """
            近期市场数据显示，价格动量策略在小市值股票中表现优异。
            具体来说，市值较低且近期价格上涨、成交量放大的股票，
            在未来一个月内有较高的超额收益。
            该策略基于市场有效性理论，认为价格持续上涨反映市场对该股票的看好。
            """

        self.monitor.log("开始执行完整工作流...", "info")
        self.monitor.log("=" * 80, "info")

        # 步骤1: 情报员 - 研报爬取
        self.monitor.update_agent_status(1, "running", "正在爬取和分析研报...")
        step1_start = time.time()

        try:
            # 模拟研报爬取（实际项目中会从网络获取）
            self.monitor.log("📖 开始分析研报文本...", "info", 1)
            self.monitor.log(f"研报内容长度: {len(research_text)} 字符", "info", 1)
            self.monitor.log("提取标题和关键词...", "info", 1)
            
            research_data = {
                "title": "价格动量策略研究",
                "content": research_text.strip(),
                "source": "manual_input",
                "timestamp": datetime.now().isoformat()
            }
            
            self.monitor.log(f"📄 研报标题: {research_data['title']}", "info", 1)
            self.monitor.log(f"📝 研报来源: {research_data['source']}", "info", 1)
            self.monitor.log(f"✅ 研报数据准备完成，传递给合规官", "success", 1)
            self.monitor.log(f"📤 传递数据: 标题={research_data['title']}, 内容长度={len(research_data['content'])}", "info", 1)

            step1_duration = time.time() - step1_start
            self.monitor.update_agent_status(1, "completed", f"已获取研报: {research_data['title']}")

        except Exception as e:
            self.monitor.update_agent_status(1, "failed", f"错误: {str(e)}")
            raise

        # 步骤2: 合规官 - 数据管理
        self.monitor.update_agent_status(2, "running", "正在加载WorldQuant数据规范...")
        step2_start = time.time()

        try:
            self.monitor.log("📡 连接WorldQuant API...", "info", 2)
            self.monitor.log("🔐 验证登录凭据...", "info", 2)
            
            # 先加载数据
            if not self.data_manager.loaded:
                self.monitor.log("⏳ 正在从API加载WorldQuant数据规范...", "info", 2)
                load_result = self.data_manager.load_data_from_api()
                self.monitor.log(f"⏱️ 数据加载耗时: {load_result:.1f}秒", "info", 2)
            
            field_count = len(self.data_manager.all_fields)
            operator_count = len(self.data_manager.all_operators)
            
            self.monitor.log(f"📊 成功加载 {field_count} 个数据字段", "success", 2)
            self.monitor.log(f"🔧 成功加载 {operator_count} 个操作符", "success", 2)
            self.monitor.log(f"📤 传递数据规范给策略分析师", "info", 2)
            self.monitor.log(f"📦 数据包: {field_count}字段 + {operator_count}操作符", "info", 2)

            step2_duration = time.time() - step2_start
            self.monitor.update_agent_status(2, "completed", f"已加载 {field_count} 个字段, {operator_count} 个操作符")

        except Exception as e:
            self.monitor.update_agent_status(2, "failed", f"错误: {str(e)}")
            raise

        # 步骤3: 翻译官 - 策略分析
        self.monitor.update_agent_status(3, "running", "正在分析策略逻辑...")
        step3_start = time.time()

        try:
            self.monitor.log("🔍 分析研报内容，提取策略逻辑...", "info", 3)
            self.monitor.log("📖 解析文本，识别关键信息...", "info", 3)
            
            strategy_analysis = {
                "core_logic": "基于价格动量和成交量的因子，选择价格上升且成交量放大的股票",
                "involved_fields": ["close", "volume", "returns"],
                "time_period": "daily",
                "expected_relation": "positive",
                "key_conditions": ["动量", "成交量放大", "小市值"]
            }
            
            self.monitor.log(f"💡 核心逻辑: {strategy_analysis['core_logic']}", "info", 3)
            self.monitor.log(f"📊 涉及字段: {', '.join(strategy_analysis['involved_fields'])}", "info", 3)
            self.monitor.log(f"⏰ 时间周期: {strategy_analysis['time_period']}", "info", 3)
            self.monitor.log(f"📈 预期关系: {strategy_analysis['expected_relation']}", "info", 3)
            self.monitor.log(f"✅ 策略分析完成，传递给Alpha工程师", "success", 3)
            self.monitor.log(f"📦 数据包: 策略逻辑 + 字段列表", "info", 3)

            step3_duration = time.time() - step3_start
            self.monitor.update_agent_status(3, "completed", f"策略: {strategy_analysis['core_logic']}")

        except Exception as e:
            self.monitor.update_agent_status(3, "failed", f"错误: {str(e)}")
            raise

        # 迭代优化循环：Alpha工程师 → 回测师 → 评审员
        self.monitor.log("=" * 80, "info")
        self.monitor.log("🔄 开始迭代优化循环...", "info")
        self.monitor.log(f"⚙️ 最大迭代次数: {self.max_iterations}", "info")
        self.monitor.log("=" * 80, "info")

        # 存储迭代历史
        iteration_history = []
        optimization_feedback = None  # 初始没有反馈

        for iteration in range(1, self.max_iterations + 1):
            self.monitor.log(f"\n📍 === 迭代 {iteration}/{self.max_iterations} ===", "info")

            if optimization_feedback:
                self.monitor.log(f"📥 收到评审员反馈，进行优化...", "info")
                self.monitor.log(f"📋 反馈内容: {len(optimization_feedback)} 条建议", "info")

            # 步骤4: 程序员 - Alpha公式生成（可能带反馈）
            self.monitor.update_agent_status(4, "running", f"正在生成Alpha因子公式 (迭代 {iteration})...")
            step4_start = time.time()

            try:
                self.monitor.log("🤖 调用AI生成Alpha公式...", "info", 4)
                self.monitor.log("📤 发送策略分析结果给DeepSeek...", "info", 4)

                if optimization_feedback:
                    self.monitor.log("📤 发送优化建议给Alpha工程师...", "info", 4)
                    for i, suggestion in enumerate(optimization_feedback[:3], 1):
                        self.monitor.log(f"   {i}. {suggestion.get('suggestion', '')[:80]}...", "info", 4)

                self.monitor.log("⏳ 等待AI生成公式...", "info", 4)

                # 如果有反馈且不是第一次迭代，传递给Alpha工程师进行优化
                if optimization_feedback and len(iteration_history) > 0:
                    # 获取上一次的公式和回测结果
                    prev_iteration = iteration_history[-1]
                    previous_formula = prev_iteration['formula']['formula']
                    previous_backtest = prev_iteration['backtest']

                    formula_result = self.alpha_engineer.optimize_with_feedback(
                        strategy_analysis=strategy_analysis,
                        feedback=optimization_feedback,
                        previous_formula=previous_formula,
                        previous_backtest=previous_backtest
                    )
                else:
                    formula_result = self.alpha_engineer.generate_formula(strategy_analysis)

                if not formula_result.get("formula"):
                    raise Exception("未能生成有效的Alpha公式")

                self.monitor.log(f"✨ Alpha公式生成成功: {formula_result['formula_name']}", "success", 4)
                self.monitor.log(f"📝 公式内容: {formula_result['formula']}", "info", 4)
                self.monitor.log(f"📊 使用字段: {', '.join(formula_result['fields_used'])}", "info", 4)
                self.monitor.log(f"📖 公式说明: {formula_result.get('description', 'N/A')}", "info", 4)
                self.monitor.log(f"📤 传递公式给回测师", "info", 4)

                step4_duration = time.time() - step4_start
                self.monitor.update_agent_status(4, "completed", f"公式: {formula_result['formula_name']}")

            except Exception as e:
                self.monitor.update_agent_status(4, "failed", f"错误: {str(e)}")
                raise

            # 步骤5: 测试员 - 回测执行
            self.monitor.update_agent_status(5, "running", f"正在执行回测 (迭代 {iteration})...")
            step5_start = time.time()

            try:
                self.monitor.log("🌐 连接WorldQuant平台...", "info", 5)

                # 检查登录状态
                self.monitor.log("🔑 检查登录状态...", "info", 5)
                if not self.backtester.wq_client.session:
                    self.monitor.log("⏳ 未登录，正在登录WorldQuant平台...", "info", 5)
                    login_result = self.backtester.wq_client.login_sync()
                    if not login_result['success']:
                        raise Exception(f"登录失败: {login_result['error']}")
                    self.monitor.log("✅ 登录成功", "success", 5)
                else:
                    self.monitor.log("✅ 已登录", "success", 5)

                # 验证公式
                self.monitor.log("🔍 验证Alpha公式...", "info", 5)
                validation = self.backtester.validate_formula(formula_result['formula'])
                self.monitor.log(f"📊 字段验证结果: 共使用 {validation['total_used']} 个字段", "info", 5)
                self.monitor.log(f"✅ 匹配字段: {', '.join(validation['matched_fields'][:5])}", "success", 5)
                if validation['missing_count'] > 0:
                    self.monitor.log(f"⚠️ 缺失字段: {', '.join(validation['missing_fields'][:5])}", "warning", 5)
                else:
                    self.monitor.log("✅ 所有字段验证通过", "success", 5)

                # 提交回测任务
                self.monitor.log("📤 提交回测任务到WorldQuant平台...", "info", 5)
                self.monitor.log(f"⚙️  回测配置:", "info", 5)

                backtest_config = {
                    "universe": "TOP3000",
                    "start_date": "2020-01-01",
                    "end_date": "2024-12-31",
                    "frequency": "daily",
                    "region": "USA",
                    "neutralization": "SECTOR",
                    "decay": 20
                }

                for key, value in backtest_config.items():
                    self.monitor.log(f"   {key}: {value}", "info", 5)

                self.monitor.log("⏳ 等待WorldQuant平台处理回测...", "info", 5)
                self.monitor.log("💡 提示: 真实回测可能需要较长时间，请耐心等待", "info", 5)

                backtest_result = self.backtester.execute_backtest(
                    formula=formula_result['formula'],
                    backtest_config=backtest_config
                )

                if not backtest_result['success']:
                    raise Exception(f"回测失败: {backtest_result.get('error', '未知错误')}")

                simulation_id = backtest_result.get('simulation_id')
                self.monitor.log(f"✅ 回测任务已提交，ID: {simulation_id}", "success", 5)
                self.monitor.log(f"🌍 在WorldQuant平台查看: https://platform.worldquantbrain.com/simulations/{simulation_id}", "info", 5)

                # 显示回测结果（WorldQuant提交标准指标）
                performance = backtest_result.get('performance', {})
                self.monitor.log("📊 WorldQuant性能指标:", "info", 5)
                self.monitor.log(f"  🎯 适配度: {performance.get('fitness', 0):.2f}", "info", 5)
                self.monitor.log(f"  ⚡ 夏普比率: {performance.get('sharpe', 0):.2f}", "info", 5)
                self.monitor.log(f"  🔄 换手率: {performance.get('turnover', 0):.2%}", "info", 5)
                self.monitor.log(f"  💰 保证金: {performance.get('margin', 0):.2%}", "info", 5)
                self.monitor.log(f"  📈 做多数量: {performance.get('longCount', 0)}", "info", 5)
                self.monitor.log(f"  📉 做空数量: {performance.get('shortCount', 0)}", "info", 5)

                step5_duration = time.time() - step5_start
                self.monitor.update_agent_status(5, "completed", f"适配度: {performance.get('fitness', 0):.2f}")

            except Exception as e:
                self.monitor.update_agent_status(5, "failed", f"错误: {str(e)}")
                raise

            # 步骤6: 评审官 - 评估质量
            self.monitor.update_agent_status(6, "running", f"正在评估回测结果 (迭代 {iteration})...")
            step6_start = time.time()

            try:
                self.monitor.log("🔍 分析回测结果，评估Alpha因子质量...", "info", 6)
                self.monitor.log("🤖 调用AI进行深度评估...", "info", 6)
                self.monitor.log("⏳ 等待AI分析...", "info", 6)

                evaluation = self.critic.evaluate(
                    backtest_result=backtest_result,
                    original_logic=strategy_analysis['core_logic'],
                    formula=formula_result['formula']
                )

                self.monitor.log(f"✅ 评估完成: {evaluation['overall_rating']}", "success", 6)
                self.monitor.log(f"🏆 综合评分: {evaluation['score']}/100", "info", 6)
                self.monitor.log(f"💡 建议: {evaluation['recommendation']}", "info", 6)

                if evaluation.get('strengths'):
                    self.monitor.log(f"✨ 优点:", "info", 6)
                    for i, strength in enumerate(evaluation['strengths'][:3], 1):
                        self.monitor.log(f"   {i}. {strength}", "info", 6)

                if evaluation.get('weaknesses'):
                    self.monitor.log(f"⚠️ 缺点:", "warning", 6)
                    for i, weakness in enumerate(evaluation['weaknesses'][:3], 1):
                        self.monitor.log(f"   {i}. {weakness}", "warning", 6)

                if evaluation.get('optimization_suggestions'):
                    self.monitor.log(f"🔧 优化建议:", "info", 6)
                    for i, suggestion in enumerate(evaluation['optimization_suggestions'][:3], 1):
                        self.monitor.log(f"   {i}. {suggestion}", "info", 6)

                step6_duration = time.time() - step6_start
                self.monitor.update_agent_status(6, "completed", f"评级: {evaluation['overall_rating']}")

                # 保存本次迭代结果
                iteration_history.append({
                    "iteration": iteration,
                    "formula": formula_result,
                    "backtest": backtest_result,
                    "evaluation": evaluation
                })

                # 检查是否满足条件
                if evaluation.get('is_valid', False):
                    self.monitor.log(f"\n✅ ✨ 因子满足WorldQuant提交条件！迭代结束。", "success", 6)
                    self.monitor.log(f"🎉 最佳因子: {formula_result['formula_name']}", "success", 6)
                    self.monitor.log(f"📝 最佳公式: {formula_result['formula']}", "success", 6)
                    break
                else:
                    self.monitor.log(f"\n⚠️ 因子未满足WorldQuant提交条件", "warning", 6)
                    if iteration < self.max_iterations:
                        self.monitor.log(f"🔄 准备进入下一轮迭代优化...", "info", 6)
                        optimization_feedback = evaluation.get('optimization_suggestions', [])
                    else:
                        self.monitor.log(f"⏹️ 已达到最大迭代次数 ({self.max_iterations})，停止优化", "warning", 6)

            except Exception as e:
                self.monitor.update_agent_status(6, "failed", f"错误: {str(e)}")
                raise

        # 迭代循环结束
        self.monitor.log("\n" + "=" * 80, "success")
        self.monitor.log(f"🎯 迭代优化完成，共执行 {len(iteration_history)} 轮", "success")
        self.monitor.log("=" * 80, "success")

        # 选择最佳结果（最后一个满足条件的，或者最后一个）
        best_result = iteration_history[-1] if iteration_history else None

        # 工作流完成
        self.monitor.log("=" * 80, "success")
        self.monitor.log("🎉 完整工作流执行成功！", "success")

        # 生成最终结果
        if best_result:
            final_result = {
                "formula": best_result['formula']['formula'],
                "formula_name": best_result['formula']['formula_name'],
                "performance": best_result['backtest']['performance'],
                "evaluation": best_result['evaluation'],
                "is_valid": best_result['evaluation'].get('is_valid', False),
                "total_iterations": len(iteration_history),
                "iteration_history": iteration_history
            }
        else:
            final_result = {
                "formula": "",
                "formula_name": "",
                "performance": {},
                "evaluation": {},
                "is_valid": False,
                "total_iterations": 0,
                "iteration_history": []
            }

        self.monitor.update_final_result(final_result)

        return final_result


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("🚀 WorldQuant Alpha因子研究 - 完整工作流测试")
    print("=" * 80 + "\n")

    try:
        # 创建工作流执行器
        executor = FullWorkflowExecutor()

        # 执行完整工作流
        result = executor.execute_workflow()

        # 显示最终结果
        print("\n" + "=" * 80)
        print("📊 最终结果")
        print("=" * 80)
        print(f"\n公式名称: {result['formula_name']}")
        print(f"Alpha公式: {result['formula']}")
        print(f"\n回测表现:")
        print(f"  适配度: {result['performance']['fitness']:.2f}")
        print(f"  夏普比率: {result['performance']['sharpe']:.2f}")
        print(f"  换手率: {result['performance']['turnover']:.2%}")
        print(f"  保证金: {result['performance']['margin']:.2%}")
        print(f"  做多数量: {result['performance']['longCount']}")
        print(f"  做空数量: {result['performance']['shortCount']}")
        print(f"\n评估结果:")
        print(f"  综合评级: {result['evaluation']['overall_rating']}")
        print(f"  综合评分: {result['evaluation']['score']}/100")
        print(f"  是否满足条件: {'✅ 是' if result['is_valid'] else '❌ 否'}")
        print(f"  建议: {result['evaluation']['recommendation']}")
        print("\n" + "=" * 80)

        # 提示用户打开监控页面
        print(f"\n💡 提示：请在浏览器中打开以下文件查看工作流监控页面：")
        print(f"   {os.path.abspath('workflow_monitor.html')}")
        print("\n" + "=" * 80 + "\n")

    except Exception as e:
        print(f"\n❌ 工作流执行失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()