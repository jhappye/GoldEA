# Gold AI 与 MT5 集成操作文档（详细版）

> 目标：让 MT5 EA 自动读取 `Gold AI` 的交易信号，并按 BUY/SELL/HOLD 执行。

## 1. 架构说明

- `Gold AI`（FastAPI）负责计算信号：`/mt5/signal`
- `MT5 EA`（`GoldAIConnector.mq5`）定时请求 API
- EA 收到信号后可自动下单（你也可改成仅提醒）

## 2. 启动 Gold AI 服务

在项目根目录执行：

```bash
docker-compose up --build
```

启动后检查：

```bash
curl http://127.0.0.1:8000/mt5/health
```

返回 `{"status":"ok"...}` 表示正常。

## 3. 配置 MT5 Token（强烈建议）

在启动容器前，配置环境变量：

```bash
export MT5_API_TOKEN="your_secure_token"
export ANALYSIS_CACHE_SECONDS=60
```

也可以直接改 `docker-compose.yml` 的 `environment`。

手动验证 token：

```bash
curl "http://127.0.0.1:8000/mt5/signal?token=your_secure_token"
```

## 4. 安装 EA 到 MT5

1. 打开 MT5 → `File` → `Open Data Folder`
2. 进入 `MQL5/Experts`（在部分中文资料里也叫 Advisors 目录，但 MT5 实际目录名是 Experts）
3. 把 `gold_ai/mt5/GoldAIConnector.mq5` 复制进去
4. 回到 MT5 的 `Navigator`，右键 `Expert Advisors` → `Refresh`
5. 把 `GoldAIConnector` 拖到 `XAUUSD` 图表

## 5. MT5 必做设置（否则 WebRequest 会失败）

1. `Tools` → `Options` → `Expert Advisors`
2. 勾选 **Allow WebRequest for listed URL**
3. 添加你 API 地址，比如：
   - `http://127.0.0.1:8000`
   - 如果 API 部署到服务器，就填服务器域名地址

## 6. EA 参数建议

- `ApiBaseUrl`: `http://127.0.0.1:8000`
- `ApiToken`: 与 `MT5_API_TOKEN` 一致
- `PollSeconds`: 60~300
- `LotSize`: 0.01 起步
- `Slippage`: 20~50

## 7. 自动交易流程

1. EA 每 `PollSeconds` 请求一次 `/mt5/signal`
2. 如果信号变成 BUY 或 SELL：
   - 无持仓时发单
   - 自动带 `stop_loss` / `target`
3. HOLD 不下单

## 8. 优化建议（已在后端实现）

- 新增分析结果缓存（`ANALYSIS_CACHE_SECONDS`），避免每个接口重复计算
- 新增 `/mt5/signal` 专用接口（含 token 校验）
- 新增 `/mt5/health` 健康检查

## 9. 常见问题排查

### Q1: MT5 日志显示 WebRequest failed
- 没有在 MT5 里添加 URL 白名单
- API 地址写错（127.0.0.1 仅表示 MT5 所在机器本机）
- 防火墙拦截

### Q2: 信号一直不变
- 你在缓存时间窗口内（默认 60 秒）
- 使用 `force_refresh=true` 强制刷新：
  `http://127.0.0.1:8000/mt5/signal?token=xxx&force_refresh=true`

### Q3: EA 不下单
- 检查是否已开启 AutoTrading
- 检查账户交易权限
- 检查合约最小手数与 `LotSize`


### Q4: 本机 curl 返回 502 Bad Gateway
- 通常是系统代理把 `127.0.0.1` 请求转发走了代理。
- 先用：`curl --noproxy "*" -i http://127.0.0.1:8000/mt5/health`
- 或设置：`export NO_PROXY=127.0.0.1,localhost`

## 10. 上线建议（生产）

- 用 VPS 部署 FastAPI + HTTPS 反向代理
- `MT5_API_TOKEN` 使用高强度随机串
- 开启日志轮转，监控 API 可用性
- 先模拟盘回测 2~4 周再实盘



## 11. MT5 是否可以跑真实数据？

可以。

- **执行层**：MT5 下单价格来自你连接的经纪商实时行情（真实/模拟取决于账户类型）。
- **信号层**：Gold AI 后端可使用真实历史数据 CSV（`data/xauusd_real.csv`）进行回测与策略验证。

建议流程：
1. 先运行 `python scripts/fetch_xauusd_data.py` 准备历史数据
2. 先通过 `/backtest` + `/walkforward` 验证
3. 再用 MT5 模拟账户联调
4. 最后小资金实盘

