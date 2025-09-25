import argparse, math
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

try:
    import yfinance as yf
except ImportError:
    raise SystemExit("Please install yfinance:  pip install yfinance")

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

def realized_vol_annualized(returns, window=30, trading_days=365):
    return returns.rolling(window).std() * math.sqrt(trading_days)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--btc", default="BTC-USD")
    p.add_argument("--stk", default="ASST")
    p.add_argument("--start", default="2024-01-01")
    p.add_argument("--win", type=int, default=30)
    p.add_argument("--days", type=int, default=365)
    args = p.parse_args()

    tickers = [args.btc, args.stk]
    df = yf.download(tickers, start=args.start, interval="1d", auto_adjust=True, progress=False)["Close"]
    if isinstance(df, pd.Series):
        df = df.to_frame()
    df = df.dropna(how="any")

    rets = np.log(df / df.shift(1)).dropna()

    vol = pd.DataFrame({
        f"{args.btc}_vol": realized_vol_annualized(rets[args.btc], args.win, args.days),
        f"{args.stk}_vol": realized_vol_annualized(rets[args.stk], args.win, args.days)
    }).dropna()

    corr = rets[args.btc].rolling(args.win).corr(rets[args.stk]).to_frame("rolling_corr").dropna()

    out = vol.join(corr, how="inner")
    out.to_csv(CHARTS / "btc_asst_vol_corr.csv")

    plt.figure(figsize=(10,4))
    ax = plt.gca()
    vol.plot(ax=ax)
    plt.title(f"Rolling {args.win}-Day Realized Vol (annualized)")
    plt.xlabel("Date")
    plt.ylabel("Volatility")
    
    # Format y-axis as percentages
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    
    plt.tight_layout()
    plt.savefig(CHARTS / "rolling_vol_btc_asst.png", dpi=160)

    plt.figure(figsize=(10,3.6))
    corr.plot(ax=plt.gca())
    plt.axhline(0.0, linestyle="--")
    plt.title(f"Rolling {args.win}-Day Correlation: {args.stk} vs {args.btc}")
    plt.xlabel("Date")
    plt.ylabel("Correlation")
    plt.tight_layout()
    plt.savefig(CHARTS / "rolling_corr_asst_vs_btc.png", dpi=160)

    latest = out.dropna().iloc[-1]
    print("Latest snapshot")
    print("----------------")
    print(f"{args.btc} {args.win}d vol: {latest[f'{args.btc}_vol']:.2%}")
    print(f"{args.stk} {args.win}d vol: {latest[f'{args.stk}_vol']:.2%}")
    print(f"Rolling {args.win}d corr ({args.stk} vs {args.btc}): {latest['rolling_corr']:.2f}")
    print("Saved:")
    print(" -", CHARTS / "rolling_vol_btc_asst.png")
    print(" -", CHARTS / "rolling_corr_asst_vs_btc.png")
    print(" -", CHARTS / "btc_asst_vol_corr.csv")

if __name__ == "__main__":
    main()