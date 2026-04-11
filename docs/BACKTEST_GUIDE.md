# Gold AI 回测与盈利评估文档

## 1. 为什么必须先回测

系统输出 BUY/SELL/HOLD 只是策略信号，不代表稳定盈利。必须先做回测，关注：
- 总收益（Total Return）
- 年化收益（Annualized Return）
- 夏普比率（Sharpe）
- 最大回撤（Max Drawdown）
- 胜率（Win Rate）
- 盈亏比（Profit Factor）

## 2. 准备真实历史数据（推荐）

优先使用脚本自动下载：

```bash
python scripts/fetch_xauusd_data.py
```

或手动在项目根目录创建文件：`data/xauusd_real.csv`

CSV 至少包含：

```csv
close
2180.1
2185.4
...
```

系统会优先使用该文件；不存在时才回退到 mock 数据。

## 3. 回测接口

```bash
curl http://127.0.0.1:8000/backtest
```

返回示例：

```json
{
  "total_return": 0.1234,
  "annualized_return": 0.0891,
  "sharpe": 1.23,
  "max_drawdown": -0.112,
  "win_rate": 0.53,
  "profit_factor": 1.35,
  "trades": 42
}
```

## 4. Walk-forward（样本外）验证

```bash
curl "http://127.0.0.1:8000/walkforward?train_size=240&test_size=60"
```

这会把数据按滚动窗口分片，评估多段样本外表现，输出：
- 每个切片收益/Sharpe/回撤
- 平均收益、平均 Sharpe、最差回撤

## 5. 判定标准（建议）

可作为初步上线门槛（非绝对）：
- Sharpe > 1.0
- Max Drawdown > -20%
- Profit Factor > 1.2
- 交易次数 > 30（避免样本太小）
- Walk-forward 平均 Sharpe > 0.8

## 6. 迭代流程

1. 更新真实历史数据 CSV
2. 跑 `/backtest`
3. 跑 `/walkforward`
4. 调整权重和阈值后重复
5. 先模拟盘，后小资金实盘

## 7. 风险提示

任何策略都不保证未来盈利。必须持续监控回撤、执行质量和交易成本。
