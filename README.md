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

---

## 6）如何修改配置

可通过环境变量修改系统配置：

- `TELEGRAM_ENABLED`：是否开启Telegram推送（true/false）
- `TELEGRAM_BOT_TOKEN`：Telegram机器人Token
- `TELEGRAM_CHAT_ID`：Telegram聊天ID
- `REPORT_LOG_FILE`：每日报告日志文件路径

### 本地运行时配置示例

```bash
export TELEGRAM_ENABLED=true
export TELEGRAM_BOT_TOKEN=123456:ABCDEF
export TELEGRAM_CHAT_ID=987654321
export REPORT_LOG_FILE=data/daily_reports.log
uvicorn gold_ai.backend.main:app --host 0.0.0.0 --port 8000
```

### Docker运行时配置
请直接在 `docker-compose.yml` 的 `environment` 中修改。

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
- Docker / Docker Compose一键部署

