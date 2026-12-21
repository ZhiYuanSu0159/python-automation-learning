# LLM API 自动化评测 Demo

[![smoke](https://github.com/ZhiYuanSu0159/python-automation-learning/actions/workflows/smoke.yml/badge.svg)](https://github.com/ZhiYuanSu0159/python-automation-learning/actions/workflows/smoke.yml)

基于 **pytest + requests** 的 LLM API 自动化测试与评测小项目：
调 DeepSeek API → 采集耗时 / token / 成本 → 生成评测报告 `reports/report.md`。

## 能做什么

- **带重试的调用封装**：`utils/client.py` 的 `post_with_retry`——429 / 5xx 自动重试（指数退避，优先遵守响应头 `Retry-After`），同时记录每次调用的耗时与 token
- **两本账收集**：`conftest.py` 用 `pytest_runtest_makereport` hook，把 pytest 的结果（outcome / 耗时）和 `utils/metrics.py` 的调用记录合并，session 结束写入 `reports/raw_metrics.json`
- **指标汇总**：通过率、平均 / P95 延迟、token、按模型成本
- **成本拆账**：输入 token 按缓存命中 / 未命中分开计价（命中 ¥0.02 vs 未命中 ¥1.0 / 百万 token），避免高估
- **评测报告**：`python -m utils.report` 一条命令生成 `reports/report.md`（概览 / 按模型成本 / 失败明细 / 口径说明）

## 项目结构

```
config/settings.py           接口地址、密钥读取（.env）、价格表 PRICING
utils/client.py              post_with_retry：重试 + 计时 + token / 缓存采集
utils/metrics.py             CALLS：每次 API 调用记一笔
utils/summarize.py           指标汇总（通过率 / 耗时 / token）
utils/report.py              生成 reports/report.md
conftest.py                  pytest hook：两本账合并 → reports/raw_metrics.json
test_cases/test_kimi_new.py  LLM 调用测试（含 smoke 冒烟用例）
test_cases/test_fail_demo.py 故意失败用例，演示失败用例的记账口径
practice/                    早期练习用例（HTTP / 参数化 / mock 等）
reports/report.md            评测报告（由 utils.report 生成）
```

## 快速开始

1. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```
2. 配置密钥：复制 `.env.example` 为 `.env`，填入 `DEEPSEEK_API_KEY`
3. 跑冒烟用例（1 条，短输入，成本极低）
   ```bash
   pytest -m smoke -q
   ```
4. 跑全部测试
   ```bash
   pytest
   ```
5. 生成评测报告
   ```bash
   python -m utils.report
   ```

## 报告示例（实测一次）

| 指标 | 值 |
|---|---|
| 用例数 | 1 |
| 通过率 | 100% |
| 平均 / P95 耗时 | 2666 ms |
| 总 token | 1117（输入 1081：命中 896 / 未命中 185；输出 36） |
| 成本 | ¥0.000347（deepseek-flash） |

## 指标口径

- 耗时 / token / 成本只统计 `api_calls > 0` 的用例；失败用例的 0 不是样本
- 成本 = 命中 × ¥0.02 + 未命中 × ¥1 + 输出 × ¥4（元 / 百万 token，DeepSeek 11 月账单）
- P95 采用 nearest-rank：升序第 ceil(0.95×n)−1 位
- 未在价格表中的模型跳过并提示，不按 0 计

## CI

push / PR 时 GitHub Actions 自动运行 `pytest -m smoke`；
`DEEPSEEK_API_KEY` 存在仓库 Secrets 里，不进代码、不进仓库。

## 说明

- 早期 HTTP 四大方法、Mock、Allure 等练习保留在 `practice/`、`Test/`、`test_cases_mock/`
- 缓存观察：DeepSeek 按 64 token 块缓存；41 token 的小请求命中恒为 0，1081 token 的输入命中 896（约 83%）
