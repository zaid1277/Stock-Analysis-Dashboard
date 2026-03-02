import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import pandas as pd
import numpy as np

# ── Config ────────────────────────────────────────────────────────────────────
TICKER = "AAPL"
PERIOD = "1y"
# ─────────────────────────────────────────────────────────────────────────────


def fetch_data(ticker: str, period: str) -> pd.DataFrame:
    print(f"Fetching {ticker} data...")
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(f"No data found for '{ticker}'")
    df.columns = df.columns.get_level_values(0)
    return df


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    close = df["Close"]

    # Moving averages
    df["MA20"] = close.rolling(20).mean()
    df["MA50"] = close.rolling(50).mean()

    # Bollinger Bands
    std20 = close.rolling(20).std()
    df["BB_upper"] = df["MA20"] + 2 * std20
    df["BB_lower"] = df["MA20"] - 2 * std20

    # RSI (14-period)
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    df["RSI"] = 100 - (100 / (1 + gain / (loss + 1e-9)))

    # Daily return & cumulative return
    df["Daily_Return"] = close.pct_change()
    df["Cumulative_Return"] = (1 + df["Daily_Return"]).cumprod() - 1

    return df.dropna()


def summary_stats(df: pd.DataFrame, ticker: str) -> dict:
    close = df["Close"]
    daily = df["Daily_Return"]
    return {
        "Ticker":            ticker.upper(),
        "Period":            f"{df.index[0].date()} to {df.index[-1].date()}",
        "Latest Close":      f"${float(close.iloc[-1]):.2f}",
        "52-Week High":      f"${float(close.max()):.2f}",
        "52-Week Low":       f"${float(close.min()):.2f}",
        "Total Return":      f"{float(df['Cumulative_Return'].iloc[-1])*100:.1f}%",
        "Avg Daily Return":  f"{float(daily.mean())*100:.3f}%",
        "Volatility (ann.)": f"{float(daily.std()) * np.sqrt(252) * 100:.1f}%",
        "Sharpe Ratio":      f"{float(daily.mean()) / float(daily.std()) * np.sqrt(252):.2f}",
    }


def plot_dashboard(df: pd.DataFrame, ticker: str):
    fig = plt.figure(figsize=(14, 11), facecolor="#f8f9fa")
    fig.suptitle(f"{ticker} — Stock Analysis Dashboard",
                 fontsize=16, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.55, wspace=0.35)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])
    ax4 = fig.add_subplot(gs[2, 0])
    ax5 = fig.add_subplot(gs[2, 1])

    close = df["Close"]

    # Panel 1: Price + MAs + Bollinger Bands
    ax1.fill_between(df.index, df["BB_upper"], df["BB_lower"],
                     alpha=0.12, color="steelblue", label="Bollinger Band")
    ax1.plot(close,          color="steelblue", lw=1.5, label="Close")
    ax1.plot(df["MA20"],     color="orange",    lw=1.2, ls="--", label="MA 20")
    ax1.plot(df["MA50"],     color="green",     lw=1.2, ls="--", label="MA 50")
    ax1.plot(df["BB_upper"], color="gray",      lw=0.8, ls=":")
    ax1.plot(df["BB_lower"], color="gray",      lw=0.8, ls=":")
    ax1.set_title("Price with Moving Averages & Bollinger Bands")
    ax1.set_ylabel("Price (USD)")
    ax1.legend(loc="upper left", fontsize=8)
    ax1.grid(alpha=0.3)

    # Panel 2: RSI
    ax2.plot(df.index, df["RSI"], color="purple", lw=1.2)
    ax2.axhline(70, color="red",   lw=0.9, ls="--", label="Overbought (70)")
    ax2.axhline(30, color="green", lw=0.9, ls="--", label="Oversold (30)")
    ax2.fill_between(df.index, df["RSI"], 70,
                     where=(df["RSI"] >= 70), alpha=0.2, color="red")
    ax2.fill_between(df.index, df["RSI"], 30,
                     where=(df["RSI"] <= 30), alpha=0.2, color="green")
    ax2.set_ylim(0, 100)
    ax2.set_title("RSI (14-period)")
    ax2.set_ylabel("RSI")
    ax2.legend(fontsize=7)
    ax2.grid(alpha=0.3)

    # Panel 3: Volume
    colors = ["tomato" if r < 0 else "mediumseagreen"
              for r in df["Daily_Return"]]
    ax3.bar(df.index, df["Volume"], color=colors, width=1.5, alpha=0.8)
    ax3.set_title("Volume (green = up day, red = down day)")
    ax3.set_ylabel("Shares Traded")
    ax3.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"{x/1e6:.0f}M"))
    ax3.grid(alpha=0.3, axis="y")

    # Panel 4: Daily returns histogram
    returns = df["Daily_Return"].dropna() * 100
    ax4.hist(returns, bins=40, color="steelblue", edgecolor="white", alpha=0.85)
    ax4.axvline(float(returns.mean()), color="orange", lw=1.5, ls="--",
                label=f"Mean: {float(returns.mean()):.2f}%")
    ax4.axvline(0, color="black", lw=0.8)
    ax4.set_title("Daily Return Distribution")
    ax4.set_xlabel("Daily Return (%)")
    ax4.set_ylabel("Frequency")
    ax4.legend(fontsize=8)
    ax4.grid(alpha=0.3)

    # Panel 5: Cumulative return
    cum = df["Cumulative_Return"] * 100
    color = "mediumseagreen" if float(cum.iloc[-1]) >= 0 else "tomato"
    ax5.fill_between(df.index, cum, alpha=0.25, color=color)
    ax5.plot(cum, color=color, lw=1.5)
    ax5.axhline(0, color="black", lw=0.8)
    ax5.set_title("Cumulative Return (%)")
    ax5.set_ylabel("Return (%)")
    ax5.grid(alpha=0.3)

    for ax in (ax1, ax2, ax3, ax4, ax5):
        ax.set_facecolor("white")
        for spine in ax.spines.values():
            spine.set_edgecolor("#cccccc")

    plt.savefig(f"{ticker}_dashboard.png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.show()
    print(f"Chart saved -> {ticker}_dashboard.png")


def main():
    df = fetch_data(TICKER, PERIOD)
    df = add_indicators(df)

    stats = summary_stats(df, TICKER)
    print("\n── Summary ──────────────────────────")
    for k, v in stats.items():
        print(f"  {k:<22} {v}")
    print("─────────────────────────────────────\n")

    plot_dashboard(df, TICKER)


if __name__ == "__main__":
    main()
