"""
ASST-SMLR NAV Arbitrage Analysis

Core NAV calculations for Strive's (ASST) acquisition of Semler Scientific (SMLR).
Computes diluted post-merger NAV scenarios across Bitcoin price and mNAV multiples.

Key Functions:
- nav_share_clean/adjusted(): Calculate ASST NAV per share 
- implied_smlr_price(): SMLR fair value using 21.04x exchange ratio
- make_grid(): Generate scenario matrix for investment analysis
"""
import csv
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# --- load assumptions ---
ass = {}
with open(ROOT.parent / "data" / "assumptions.csv") as f:
    rd = csv.DictReader(f)
    for row in rd:
        ass[row["key"]] = float(row["value"])

BTC = ass["btc_usd"]
BTC_HOLD = ass["btc_holdings"]
ASST_SH = ass["asst_diluted_shares"]
RATIO = ass["smlr_exchange_ratio"]
NOTES = ass["smlr_notes_m"] * 1_000_000
DOJ = ass["doj_settlement_m"] * 1_000_000
ETF = ass["etf_value_m"] * 1_000_000

def nav_share_clean(btc_price=BTC):
    """Calculate ASST NAV per share (clean basis) using Bitcoin treasury value.
    
    Args:
        btc_price (float): Bitcoin price in USD
        
    Returns:
        float: NAV per ASST share (clean basis, no debt adjustments)
    """
    nav_total = btc_price * BTC_HOLD + ETF
    return nav_total / ASST_SH

def nav_share_adjusted(btc_price=BTC):
    """Calculate ASST NAV per share (adjusted for debt and liabilities).
    
    Args:
        btc_price (float): Bitcoin price in USD
        
    Returns:
        float: NAV per ASST share (adjusted for SMLR notes and DOJ settlement)
    """
    nav_total = btc_price * BTC_HOLD - NOTES - DOJ + ETF
    return nav_total / ASST_SH

def implied_smlr_price(mnav, btc_price=BTC, adjusted=True):
    """Calculate implied SMLR share price using exchange ratio and mNAV multiple.
    
    Args:
        mnav (float): Market-to-NAV multiple for ASST
        btc_price (float): Bitcoin price in USD
        adjusted (bool): Use adjusted NAV calculation (default: True)
        
    Returns:
        float: Implied SMLR share price based on exchange ratio (21.04x)
    """
    nav = nav_share_adjusted(btc_price) if adjusted else nav_share_clean(btc_price)
    return mnav * nav * RATIO

def make_grid():
    btc_list = [80000, 110000, 140000]
    mnav_list = [0.75, 1.0, 1.3, 1.75]
    rows = []
    for b in btc_list:
        for m in mnav_list:
            rows.append({
                "BTC": b,
                "mNAV": m,
                "Implied_SMLR_adj": round(implied_smlr_price(m, b, adjusted=True), 2),
                "Implied_SMLR_clean": round(implied_smlr_price(m, b, adjusted=False), 2)
            })
    df = pd.DataFrame(rows)
    df.to_csv(CHARTS / "smlr_grid.csv", index=False)
    return df

def plot_nav_vs_price():
    xs = [i/100 for i in range(75, 201, 5)]
    ys_clean = [nav_share_clean()*x for x in xs]
    ys_adj = [nav_share_adjusted()*x for x in xs]
    plt.figure()
    plt.plot(xs, ys_clean, label="ASST price if clean mNAV")
    plt.plot(xs, ys_adj, label="ASST price if adjusted mNAV")
    plt.xlabel("mNAV multiple")
    plt.ylabel("ASST price (USD)")
    plt.legend()
    plt.title("ASST Price vs mNAV (diluted)")
    plt.tight_layout()
    plt.savefig(CHARTS / "asst_price_vs_mnav.png", dpi=160)

if __name__ == "__main__":
    print("Clean NAV/share @ ${:,.0f} BTC: ${:.2f}".format(BTC, nav_share_clean()))
    print("Adj. NAV/share  @ ${:,.0f} BTC: ${:.2f}".format(BTC, nav_share_adjusted()))
    make_grid()
    print("SMLR grid saved ->", CHARTS / "smlr_grid.csv")
    plot_nav_vs_price()
    print("Chart saved ->", CHARTS / "asst_price_vs_mnav.png")
