# Gold AI Trading Intelligence System

一个可直接运行、可部署、可扩展的黄金（XAUUSD）AI交易情报系统。

## 1）环境要求

你只需要准备下面两种环境之一：

### 方案A：本地Python运行
- Python 3.11+
- pip

### 方案B：Docker运行（推荐）
- Docker
- Docker Compose

---

## 2）如何安装依赖（本地Python方式）

在项目根目录执行：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 3）如何运行（本地Python方式）

在项目根目录执行：

```bash
uvicorn gold_ai.backend.main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问：

- 前端页面：http://localhost:8000/
- API文档：http://localhost:8000/docs

---

## 4）如何使用Docker启动（一步到位）

在项目根目录执行：

```bash
docker-compose up --build
```

启动后访问：

- 前端页面：http://localhost:8000/
- API文档：http://localhost:8000/docs

停止服务：

```bash
docker-compose down
```

---

## 5）如何访问网页和API

### 网页
浏览器打开：

```text
http://localhost:8000/
```

页面会显示：
- 黄金价格
- 上涨概率
- 交易信号
- AI分析报告

### API接口

1. 获取预测：
```bash
curl http://localhost:8000/predict
```

2. 获取信号：
```bash
curl http://localhost:8000/signal
```

3. 获取报告：
```bash
curl http://localhost:8000/report
```

4. 手动触发每日任务：
```bash
curl -X POST http://localhost:8000/run-daily-job
```

5. 回测指标：
```bash
curl http://localhost:8000/backtest
```

6. Walk-forward验证：
```bash
curl "http://localhost:8000/walkforward?train_size=240&test_size=60"
```

7. MT5健康检查：
```bash
curl http://localhost:8000/mt5/health
```

8. MT5专用信号（需token）：
```bash
curl "http://localhost:8000/mt5/signal?token=change_me_mt5_token"
```


如果你在服务器上 `curl` 本机地址出现 `502 Bad Gateway`，先执行：

```bash
export NO_PROXY=127.0.0.1,localhost
curl --noproxy "*" -i http://127.0.0.1:8000/mt5/health
```

---

## 6）如何修改配置

可通过环境变量修改系统配置：

- `TELEGRAM_ENABLED`：是否开启Telegram推送（true/false）
- `TELEGRAM_BOT_TOKEN`：Telegram机器人Token
- `TELEGRAM_CHAT_ID`：Telegram聊天ID
- `REPORT_LOG_FILE`：每日报告日志文件路径
- `ANALYSIS_CACHE_SECONDS`：分析缓存秒数（默认60）
- `MT5_API_TOKEN`：MT5接口访问token

### 本地运行时配置示例

```bash
export TELEGRAM_ENABLED=true
export TELEGRAM_BOT_TOKEN=123456:ABCDEF
export TELEGRAM_CHAT_ID=987654321
export REPORT_LOG_FILE=data/daily_reports.log
export ANALYSIS_CACHE_SECONDS=60
export MT5_API_TOKEN=your_secure_token
uvicorn gold_ai.backend.main:app --host 0.0.0.0 --port 8000
```

### Docker运行时配置
请直接在 `docker-compose.yml` 的 `environment` 中修改。


### 快速下载真实黄金历史数据（推荐）

```bash
python scripts/fetch_xauusd_data.py
```

脚本会生成：`data/xauusd_real.csv`（包含 `date,close`）。

---

## 7）回测与盈利评估

- 回测文档：`docs/BACKTEST_GUIDE.md`
- 核心接口：`GET /backtest`、`GET /walkforward`
- 推荐提供真实历史数据：`data/xauusd_real.csv`（至少包含 `close` 列）
- 建议先达到 Sharpe、回撤、Profit Factor 的目标后再上模拟盘

---

## 8）MT5集成（可直接上手）

1. 在 MT5 中启用 `Allow WebRequest for listed URL`，并添加 `http://127.0.0.1:8000`
2. 将 `gold_ai/mt5/GoldAIConnector.mq5` 放入 `MQL5/Experts`（即 EA/Advisors 对应目录）
3. 设置 EA 参数：
   - `ApiBaseUrl=http://127.0.0.1:8000`
   - `ApiToken=你的MT5_API_TOKEN`
   - `PollSeconds=60`
4. 将 EA 挂到 XAUUSD 图表并开启 AutoTrading

完整详细文档见：`docs/MT5_INTEGRATION_GUIDE.md`

---


## 9）测试

安装依赖后执行：

```bash
pytest -q
```

CI 已配置：`.github/workflows/ci.yml`，推送后会自动运行测试。

---

## 项目功能清单（已实现）

- FastAPI后端API：`/predict`、`/signal`、`/report`
- 模块化数据层（mock，可替换真实API）
- AI分析逻辑（实际利率 + 权重评分 + Sigmoid）
- 技术指标（RSI、MA20、MACD）
- 信号策略（BUY/SELL/HOLD）
- 前端页面展示
- APScheduler每日自动任务
- Telegram推送开关
- 回测指标接口（Sharpe/回撤/胜率/盈亏比）
- Walk-forward样本外验证接口
- MT5集成接口与EA模板
- Docker / Docker Compose一键部署

