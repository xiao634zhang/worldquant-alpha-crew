"""
Alpha研究团队
使用CrewAI框架协调6个智能体的工作流程
"""

from crewai import Crew, Process
from agents.research_crawler import ResearchCrawlerAgent
from agents.data_manager import DataManagerAgent
from agents.strategy_analyst import StrategyAnalystAgent
from agents.alpha_engineer import AlphaEngineerAgent
from agents.backtester import BacktesterAgent
from agents.critic import CriticAgent
from utils.logger import setup_logger
from utils.config_loader import get_config


class AlphaResearchCrew:
    """
    Alpha研究团队
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化研究团队

        Args:
            config_path: 配置文件路径
        """
        self.config = get_config(config_path)

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name="AlphaResearchCrew",
            log_file=log_config.get("file", "logs/alpha_research.log"),
            level=log_config.get("level", "INFO"),
            max_size_mb=log_config.get("max_size_mb", 10),
            backup_count=log_config.get("backup_count", 5)
        )

        self.logger.info("初始化Alpha研究团队")

        # 初始化所有智能体
        self.research_crawler = ResearchCrawlerAgent(config_path)
        self.data_manager = DataManagerAgent(config_path)
        self.strategy_analyst = StrategyAnalystAgent(config_path)
        self.alpha_engineer = AlphaEngineerAgent(config_path)
        self.backtester = BacktesterAgent(config_path)
        self.critic = CriticAgent(config_path)

        # 创建Crew
        self.crew = Crew(
            agents=[
                self.research_crawler.agent,
                self.strategy_analyst.agent,
                self.alpha_engineer.agent,
                self.backtester.agent,
                self.critic.agent
            ],
            process=Process.sequential,
            verbose=True
        )

        self.logger.info("Alpha研究团队初始化完成")

    def execute_full_workflow(
        self,
        input_data: dict,
        backtest_config: dict = None
    ) -> dict:
        """
        执行完整的研究工作流程

        Args:
            input_data: 输入数据（研报文本或文件路径）
            backtest_config: 回测配置

        Returns:
            完整的工作流程结果
        """
        try:
            self.logger.info("开始执行完整的研究工作流程")

            # 步骤1: 研报爬取
            self.logger.info("步骤1: 研报爬取")
            crawl_result = self.research_crawler.execute(input_data)
            if not crawl_result.get("success"):
                return {"success": False, "error": "研报爬取失败", "detail": crawl_result}

            report_text = crawl_result["report_text"]

            # 步骤2: 策略分析
            self.logger.info("步骤2: 策略分析")
            analysis_result = self.strategy_analyst.analyze(report_text)
            if not analysis_result:
                return {"success": False, "error": "策略分析失败"}

            # 步骤3: 生成Alpha公式
            self.logger.info("步骤3: 生成Alpha公式")
            formula_result = self.alpha_engineer.generate_formula(analysis_result)
            if not formula_result:
                return {"success": False, "error": "公式生成失败"}

            # 步骤4: 验证公式
            self.logger.info("步骤4: 验证公式")
            validation_result = self.data_manager.validate_formula(formula_result["formula"])

            # 步骤5: 执行回测
            self.logger.info("步骤5: 执行回测")
            backtest_result = self.backtester.execute_backtest(
                formula_result["formula"],
                backtest_config
            )
            if not backtest_result.get("success"):
                return {"success": False, "error": "回测失败", "detail": backtest_result}

            # 步骤6: 评估因子
            self.logger.info("步骤6: 评估因子")
            evaluation_result = self.critic.evaluate(
                backtest_result,
                analysis_result.get("core_logic", "")
            )

            # 组合完整结果
            final_result = {
                "success": True,
                "workflow": {
                    "step1_crawl": crawl_result,
                    "step2_analysis": analysis_result,
                    "step3_formula": formula_result,
                    "step4_validation": validation_result,
                    "step5_backtest": backtest_result,
                    "step6_evaluation": evaluation_result
                },
                "summary": {
                    "formula": formula_result["formula"],
                    "annual_return": backtest_result["performance"]["annual_return"],
                    "sharpe_ratio": backtest_result["performance"]["sharpe_ratio"],
                    "max_drawdown": backtest_result["performance"]["max_drawdown"],
                    "overall_rating": evaluation_result["overall_rating"],
                    "recommendation": evaluation_result["recommendation"]
                }
            }

            self.logger.info(f"工作流程完成，评级: {evaluation_result['overall_rating']}")
            return final_result

        except Exception as e:
            return {
                "success": False,
                "error": f"工作流程执行失败: {str(e)}",
                "error_type": type(e).__name__
            }

    def execute_with_crewai(self, input_data: dict) -> dict:
        """
        使用CrewAI执行任务

        Args:
            input_data: 输入数据

        Returns:
            执行结果
        """
        try:
            self.logger.info("使用CrewAI执行任务")

            # 创建任务
            crawl_task = self.research_crawler.create_crawl_task(input_data)

            # 使用Crew执行
            result = self.crew.kickoff(tasks=[crawl_task])

            return {"success": True, "result": result}

        except Exception as e:
            return {
                "success": False,
                "error": f"CrewAI执行失败: {str(e)}",
                "error_type": type(e).__name__
            }