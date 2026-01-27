# WorldQuant Alpha因子研究多智能体系统

> 6个专业AI智能体组成的自动化流水线，将研报自动加工成可验证的Alpha因子公式

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![CrewAI](https://img.shields.io/badge/CrewAI-0.1.0+-green.svg)](https://www.crewai.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 核心架构

一个由6个专业AI智能体组成的流水线，像工厂一样将研报自动加工成可验证的Alpha因子公式。

### 智能体团队

| 智能体 | 角色 | 代码文件 | 职责 |
|--------|------|----------|------|
| 🕵️ **情报员** | 研报爬取 | `research_crawler.py` | 搜刮各类研报和策略文章，产出清洗好的文本材料 |
| 📚 **合规官** | 数据管理 | `data_manager.py` | 掌握WorldQuant所有数据字段和操作符规范，产出权威的"语法词典" |
| 🔄 **翻译官** | 策略分析 | `strategy_analyst.py` | 把研报文字转化成量化逻辑，产出清晰的量化策略描述 |
| 💻 **程序员** | Alpha工程师 | `alpha_engineer.py` | 把量化逻辑变成WorldQuant公式，产出合规的Alpha因子代码 |
| 🧪 **测试员** | 回测师 | `backtester.py` | 在WorldQuant平台测试公式效果，产出回测结果报告 |
| 📊 **评审官** | 评审员 | `critic.py` | 评估回测结果，提改进建议，产出质量评分+优化建议 |

### 工作流程

```
【输入】研报/想法
    ↓
情报员 → 收集资料
    ↓
合规官 → 提供规范
    ↓
翻译官 → 理解逻辑
    ↓
程序员 → 编写公式
    ↓
测试员 → 测试效果
    ↓
评审官 → 评估质量
    ↓
【输出】有效的Alpha因子 + 完整报告
```

---

## ✨ 关键特点

- 🤖 **全自动**：从想法到验证无人干预
- 📝 **守规矩**：严格遵守WorldQuant语法
- 💾 **有记忆**：记录所有步骤，可追溯
- 🎓 **能学习**：失败案例反馈优化
- 🔧 **可扩展**：随时增加新数据源、新策略

---

## 💡 系统价值

- 🌱 **对新手**：帮你把想法快速变成可测试的公式
- 🏆 **对老手**：批量处理研报，发现新策略
- 👥 **对团队**：标准化研究流程，积累知识库

**本质**：一个24小时不休息、不出错、严格守规的数字量化研究员团队。

---

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Conda (推荐)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd wq自动化
```

2. **创建Conda环境**
```bash
conda env create -f environment.yml
conda activate alpha_research
```

或者手动安装依赖：
```bash
pip install -r requirements.txt
```

3. **配置文件**
编辑 `config.yaml`，设置API密钥：
```yaml
wordquant:
  api_key: "YOUR_API_KEY"

ai:
  api_key: "YOUR_DEEPSEEK_KEY"
```

### 环境变量配置

由于CrewAI框架需要使用OpenAI兼容的环境变量，请使用提供的启动脚本：

**方法1：使用启动脚本（推荐）**
```bash
# Windows
run_with_env.bat python main.py

# Linux/Mac
chmod +x run_with_env.sh
./run_with_env.sh python main.py
```

启动脚本会自动设置以下环境变量：
- `OPENAI_API_KEY`：从config.yaml读取的DeepSeek密钥
- `OPENAI_API_BASE`：DeepSeek API地址
- `PYTHONIOENCODING`：UTF-8编码（解决中文乱码）

**方法2：手动设置环境变量**
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="sk-cb304dc7540b4b858aac0bc716551d04"
$env:OPENAI_API_BASE="https://api.deepseek.com"
$env:PYTHONIOENCODING="utf-8"
python main.py

# Linux/Mac
export OPENAI_API_KEY="sk-cb304dc7540b4b858aac0bc716551d04"
export OPENAI_API_BASE="https://api.deepseek.com"
export PYTHONIOENCODING="utf-8"
python main.py
```

### 运行程序

**测试完整工作流程（推荐）：**
```bash
# Windows
run_with_env.bat python main.py

# Linux/Mac
./run_with_env.sh python main.py
```

**测试各个智能体：**
```bash
# Windows
run_with_env.bat python main.py --test-agents

# Linux/Mac
./run_with_env.sh python main.py --test-agents
```

### 解决中文乱码问题

如果在Windows PowerShell中遇到中文乱码，请使用启动脚本 `run_with_env.bat`，它会自动设置正确的编码。

---

## 📁 项目结构

```
wq自动化/
├── agents/                    # 6个智能体实现
│   ├── base_agent.py         # 基础智能体类（CrewAI包装）
│   ├── research_crawler.py   # 🕵️ 情报员：研报爬取
│   ├── data_manager.py       # 📚 合规官：数据管理
│   ├── strategy_analyst.py   # 🔄 翻译官：策略分析
│   ├── alpha_engineer.py     # 💻 程序员：公式生成
│   ├── backtester.py         # 🧪 测试员：回测执行
│   └── critic.py             # 📊 评审官：质量评估
├── tools/                    # 工具函数
│   └── __init__.py
├── utils/                    # 工具函数
│   ├── logger.py            # 日志配置
│   └── config_loader.py     # 配置加载
├── schemas/                  # 数据规范
│   └── __init__.py
├── logs/                     # 日志文件目录
├── results/                  # 结果存储目录
├── tests/                    # 测试文件
├── crew.py                   # CrewAI协调器
├── main.py                   # 主程序入口
├── config.yaml               # 配置文件
├── requirements.txt          # 依赖包列表
├── environment.yml           # Conda环境配置
└── README.md                 # 本文件
```

---

## 🔧 配置说明

### config.yaml

```yaml
# WordQuant平台配置
wordquant:
  api_key: "YOUR_API_KEY"
  base_url: "https://api.wordquant.com"
  timeout: 30

# AI模型配置
ai:
  api_key: "YOUR_DEEPSEEK_KEY"
  model: "deepseek-chat"
  temperature: 0.1

# 日志配置
logging:
  level: "INFO"
  file: "logs/alpha_research.log"
  max_size_mb: 10
  backup_count: 5

# 研报爬取配置
crawler:
  timeout: 30
  retry_times: 3

# 回测配置
backtest:
  default_universe: "all"
  start_date: "2020-01-01"
  end_date: "2024-12-31"
  frequency: "daily"
  benchmark: "000300.SH"
```

---

## 📊 使用示例

### 示例1：从研报文本生成Alpha因子

```python
from crew import AlphaResearchCrew

# 初始化团队
crew = AlphaResearchCrew()

# 输入研报
report = """
根据近期市场表现，小市值股票在牛市中表现优于大市值股票。
特别是市值在50亿以下、市盈率低于30倍的股票，未来一个月有较高超额收益。
"""

# 执行完整流程
result = crew.execute_full_workflow({
    "text": report,
    "source": "manual_input"
})

# 查看结果
if result["success"]:
    print(f"Alpha公式: {result['summary']['formula']}")
    print(f"年化收益: {result['summary']['annual_return']:.2%}")
    print(f"夏普比率: {result['summary']['sharpe_ratio']:.2f}")
    print(f"评级: {result['summary']['overall_rating']}")
```

### 示例2：从文件加载研报

```python
result = crew.execute_full_workflow({
    "file_path": "reports/strategy_001.txt"
})
```

---

## 📈 输出示例

```json
{
  "success": true,
  "summary": {
    "formula": "rank(market_cap) * -1 * (pe_ratio < 30) * (close > ts_mean(close, 20))",
    "annual_return": 0.1587,
    "sharpe_ratio": 1.82,
    "max_drawdown": 0.1243,
    "overall_rating": "良好",
    "recommendation": "继续使用"
  },
  "workflow": {
    "step1_crawl": { "success": true, "report_text": "..." },
    "step2_analysis": { "involved_fields": ["market_cap", "pe_ratio", "close"] },
    "step3_formula": { "formula": "..." },
    "step4_validation": { "is_valid": true },
    "step5_backtest": { "performance": {...} },
    "step6_evaluation": { "overall_rating": "良好" }
  }
}
```

---

## 🛠️ 技术栈

- **核心框架**: CrewAI (多智能体协作)
- **AI模型**: DeepSeek API (兼容OpenAI格式)
- **数据处理**: Pandas, NumPy
- **配置管理**: PyYAML, python-dotenv
- **日志系统**: Python logging with rotation
- **数据验证**: Pydantic

---

## 📝 开发计划

- [x] 阶段一：基础框架搭建
- [x] 阶段二：6个智能体实现
- [x] 阶段三：智能体集成
- [ ] 阶段四：真实API对接
- [ ] 阶段五：Web界面开发
- [ ] 阶段六：性能优化

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 👥 联系方式

- 项目主页: [GitHub Repository]
- 问题反馈: [Issues]

---

## 🙏 致谢

- [CrewAI](https://www.crewai.com/) - 强大的多智能体协作框架
- [DeepSeek](https://www.deepseek.com/) - AI模型支持
- [WorldQuant](https://www.worldquant.com/) - Alpha因子研究平台

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**