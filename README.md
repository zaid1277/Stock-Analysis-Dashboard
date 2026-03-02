# Stock-Analysis-Dashboard

A Python data visualization project that pulls real stock market data and generates a 5-panel analysis dashboard — built with pandas, matplotlib, and yfinance.

## Dashboard Panels

| Panel | What it shows |
|-------|---------------|
| Price chart | Closing price, 20/50-day moving averages, Bollinger Bands |
| RSI | 14-period Relative Strength Index with overbought/oversold zones |
| Volume | Daily trading volume colored by up/down days |
| Return distribution | Histogram of daily returns |
| Cumulative return | Total % gained/lost over the period |

## Summary stats printed to console

- Latest close price, 52-week high/low
- Total return, average daily return
- Annualized volatility
- Sharpe ratio

## Setup

```bash
pip install yfinance matplotlib pandas numpy
python stock_visualizer.py
```

## Customize

At the top of `stock_visualizer.py`, change:

```python
TICKER = "AAPL"   # any Yahoo Finance symbol: TSLA, MSFT, BTC-USD, SPY ...
PERIOD = "1y"     # 1mo, 3mo, 6mo, 1y, 2y, 5y
```

## Example output

```
── Summary ──────────────────────────
  Ticker                 AAPL
  Period                 2024-03-01 to 2025-03-01
  Latest Close           $228.14
  52-Week High           $260.10
  52-Week Low            $169.21
  Total Return           18.4%
  Avg Daily Return       0.073%
  Volatility (ann.)      24.1%
  Sharpe Ratio           1.21
─────────────────────────────────────
```

## Built with

- [yfinance](https://github.com/ranaroussi/yfinance) — free stock data
- [pandas](https://pandas.pydata.org/) — data wrangling
- [matplotlib](https://matplotlib.org/) — charting
- [numpy](https://numpy.org/) — numerical calculations

## Disclaimer

For educational purposes only. Not financial advice.
