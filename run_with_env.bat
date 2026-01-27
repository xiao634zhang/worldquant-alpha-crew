@echo off
set OPENAI_API_KEY=sk-cb304dc7540b4b858aac0bc716551d04
set OPENAI_API_BASE=https://api.deepseek.com
set PYTHONIOENCODING=utf-8
conda run -n alpha_research python %*
