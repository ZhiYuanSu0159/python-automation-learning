# Python 自动化测试项目
## 项目简介
基于 pytest + requests 的接口自动化测试项目，包含普通 HTTP 接口测试与 AI 大模型测试。

## 项目结构
- config/：配置文件（接口地址、密钥读取）
- test_cases/：测试用例（GET/POST/PUT/DELETE、Kimi API）
- test_data/：外部测试数据（JSON）
- conftest.py：日志配置
- pytest.ini：pytest 配置

## 环境准备
1. 安装依赖：`pip install -r requirements.txt`
2. 在项目根目录创建 `.env` 文件，写入：`KIMI_API_KEY=你的密钥`
3. 运行测试：`pytest -v`

## 测试报告
pytest --alluredir=allure-results
allure generate allure-results -o allure-report --clean
allure open allure-report

## 已覆盖内容
- HTTP 四大方法接口测试（GET/POST/PUT/DELETE）
- fixture、参数化、数据驱动
- Mock、日志、失败重试
- AI 大模型测试：基础问答、安全合规、响应时间
- Allure 可视化报告