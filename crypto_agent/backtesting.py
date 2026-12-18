
import pandas as pd

def calculate_max_drawdown(equity_curve: list[dict]) -> float:
    """calculate the maximum percentage decline from a previous peak"""
    equity_df = pd.DataFrame(equity_curve)
    values = equity_df["portfolio_value"]
    running_peak = values.cummax()
    drawdown_pct = (values - running_peak)/running_peak * 100
    max_drawdown = - drawdown_pct.min()
    return round(max_drawdown, 2)

def run_backtest(
    df: pd.DataFrame,
    initial_cash: float = 10000.0,
    fee_rate: float = 0.001
) -> dict:

    cash = initial_cash
    btc = 0.0
    trades = []
    entry_cash = None
    trade_pnls = []

    equity_curve = [{
        "timestamp": df["timestamp"].iloc[0],
        "portfolio_value": initial_cash
    }]



    for i in range(1, len(df)):

        signal = df["signal"].iloc[i - 1]
        price = df["open"].iloc[i]

        if signal == "BUY" and btc == 0 and cash > 0:
            entry_cash = cash

            btc = (cash * (1 - fee_rate)) / price
            cash = 0.0

            trades.append({
                "action": "BUY",
                "price": price,
                "timestamp": df["timestamp"].iloc[i]
            })

        elif signal == "SELL" and btc > 0:

            cash = btc * price * (1 - fee_rate)
            btc = 0.0
            trade_profit = cash - entry_cash
            trade_pnls.append(trade_profit)
            entry_cash = None

            trades.append({
                "action": "SELL",
                "price": price,
                "timestamp": df["timestamp"].iloc[i]
            })

        equity_curve.append({
            "timestamp":df["timestamp"].iloc[i],
            "portfolio_value": cash + btc * df["close"].iloc[i]
        })

    final_value = cash + btc * df["close"].iloc[-1]
    total_return_pct = (final_value - initial_cash)/initial_cash * 100
    max_drawdown_pct = calculate_max_drawdown(equity_curve=equity_curve)

    winning_trades = sum(pnl > 0 for pnl in trade_pnls)
    completed_trades = len(trade_pnls)

    win_rate_pct = (
        winning_trades/ completed_trades * 100
        if completed_trades > 0
        else 0.0
    )

# calculate average win and average loss
    winning_pnls = [pnl for pnl in trade_pnls if pnl > 0]
    losing_pnl = [pnl for pnl in trade_pnls if pnl < 0]

    average_win = (
        sum(winning_pnls)/len(winning_pnls)
        if winning_pnls
        else 0.0
    )

    average_loss = (
        abs(sum(losing_pnl)/len(losing_pnl))
        if losing_pnl
        else 0.0
    )
# calculating profit factor
    gross_profit = sum(winning_pnls)
    gross_loss = abs(sum(losing_pnl))

    if gross_loss > 0:
        profit_factor = gross_profit/gross_loss
    elif gross_profit > 0:
        profit_factor = float("inf")
    else:
        profit_factor = None

    return {
        "initial_cash": initial_cash,
        "final_value": round(final_value, 2),
        "profit_loss": round(final_value - initial_cash, 2),
        "trades": trades,
        "equity_curve": equity_curve,
        "max_drawdown_pct": max_drawdown_pct,
        "completed_trades": completed_trades,
        "winning_trades": winning_trades,
        "win_rate_pct": round(win_rate_pct, 2),
        "average_win": round(average_win,2),
        "average_loss": round(average_loss,2),
        "profit_factor": round(profit_factor, 2) if profit_factor is not None else None,
        "total_return_pct": round(total_return_pct,2),
    }
