# Gold AI 回测与盈利评估文档

## 1. 为什么必须先回测

系统输出 BUY/SELL/HOLD 只是策略信号，不代表稳定盈利。必须先做回测，关注：
- 总收益（Total Return）
- 年化收益（Annualized Return）
- 夏普比率（Sharpe）
- 最大回撤（Max Drawdown）
- 胜率（Win Rate）
- 盈亏比（Profit Factor）

## 2. 新增回测接口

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

## 3. 判定标准（建议）

可作为初步上线门槛（非绝对）：
- Sharpe > 1.0
- Max Drawdown > -20%
- Profit Factor > 1.2
- 交易次数 > 30（避免样本太小）

## 4. 迭代流程

1. 调整权重与阈值（概率阈值、止盈止损比例）
2. 再跑 `/backtest`
3. 对比指标是否改善
4. 先模拟盘，后小资金实盘

## 5. 风险提示

当前回测仍基于项目内置价格序列（可运行示例用途）。接入真实历史数据后，结果才有实盘参考价值。
