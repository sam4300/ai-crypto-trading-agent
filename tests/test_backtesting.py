import pandas as pd

from crypto_agent.backtesting import run_backtest, calculate_max_drawdown

def test_buy_and_sell_with_fees():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01", periods=4, freq="h", tz="UTC"

        ),
        "open": [90,100,110,120],
        "close": [95, 105, 115, 125],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]

    })

    result = run_backtest(df, initial_cash= 1000, fee_rate= 0.001)

    assert result["initial_cash"] == 1000
    assert result["final_value"] == 1197.60
    assert result["profit_loss"] == 197.60

    assert len(result["trades"]) == 2

    assert result["trades"][0]["action"] == "BUY"
    assert result["trades"][0]["price"] == 100

    assert result["trades"][1]["action"] == "SELL"
    assert result["trades"][1]["price"] == 120

def test_open_position_final_value():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01", periods=3, freq="h", tz="UTC"
        ),
        "open": [90, 100, 105],
        "close": [95, 105, 110],
        "signal": ["BUY", "HOLD", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.001)

    assert result["final_value"] == 1098.90
    assert result["profit_loss"] == 98.90
    assert len(result["trades"]) == 1


def test_calculate_max_drawdown():
    equity_curve = [
        {"portfolio_value": 10000},
        {"portfolio_value": 11000},
        {"portfolio_value": 9000},
        {"portfolio_value": 9500},
        {"portfolio_value": 10500}
    ]

    result = calculate_max_drawdown(equity_curve)

    assert result == 18.18


def test_max_drawdown_without_loss():
    equity_curve = [
        {"portfolio_value": 10000},
        {"portfolio_value": 10500},
        {"portfolio_value": 11000},
        {"portfolio_value": 12000}
    ]

    result = calculate_max_drawdown(equity_curve)

    assert result == 0.0


def test_win_rate_with_profitable_trade():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01", periods=4, freq="h"
        ),
        "open": [100, 100, 100, 120],
        "close": [100, 100, 100, 120],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.001)

    assert result["completed_trades"] == 1
    assert result["winning_trades"] == 1
    assert result["win_rate_pct"] == 100.0



def test_win_rate_with_losing_trade():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01", periods=4, freq="h"
        ),
        "open": [100, 100, 100, 90],
        "close": [100, 100, 100, 90],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.001)

    assert result["completed_trades"] == 1
    assert result["winning_trades"] == 0
    assert result["win_rate_pct"] == 0.0


def test_win_rate_with_open_position():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01", periods=3, freq="h"
        ),
        "open": [100, 100, 110],
        "close": [100, 110, 115],
        "signal": ["BUY", "HOLD", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.001)

    assert len(result["trades"]) == 1
    assert result["completed_trades"] == 0
    assert result["winning_trades"] == 0
    assert result["win_rate_pct"] == 0.0



def test_profit_factor_with_wins_and_losses():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=8, freq="h"),
        "open": [100, 100, 110, 120, 110, 100, 90, 80],
        "close": [100, 100, 110, 120, 110, 100, 90, 80],
        "signal": [
            "BUY", "HOLD", "SELL", "HOLD",
            "BUY", "HOLD", "SELL", "HOLD"
        ]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["completed_trades"] == 2
    assert result["winning_trades"] == 1
    assert result["profit_factor"] == 0.83


def test_profit_factor_only_winning_trades():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=4, freq="h"),
        "open": [100, 100, 110, 120],
        "close": [100, 100, 110, 120],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["profit_factor"] == float("inf")


def test_profit_factor_only_losing_trades():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=4, freq="h"),
        "open": [100, 100, 100, 90],
        "close": [100, 100, 100, 90],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["profit_factor"] == 0.0


def test_profit_factor_without_trades():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=3, freq="h"),
        "open": [100, 110, 120],
        "close": [100, 110, 120],
        "signal": ["HOLD", "HOLD", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["profit_factor"] is None


def test_total_return_with_profit():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=4, freq="h"),
        "open": [100, 100, 110, 120],
        "close": [100, 100, 110, 120],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["final_value"] == 1200.0
    assert result["total_return_pct"] == 20.0


def test_total_return_with_loss():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=4, freq="h"),
        "open": [100, 100, 100, 90],
        "close": [100, 100, 100, 90],
        "signal": ["BUY", "HOLD", "SELL", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["final_value"] == 900.0
    assert result["total_return_pct"] == -10.0


def test_total_return_without_trades():
    df = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=3, freq="h"),
        "open": [100, 110, 120],
        "close": [100, 110, 120],
        "signal": ["HOLD", "HOLD", "HOLD"]
    })

    result = run_backtest(df, initial_cash=1000, fee_rate=0.0)

    assert result["final_value"] == 1000.0
    assert result["total_return_pct"] == 0.0
