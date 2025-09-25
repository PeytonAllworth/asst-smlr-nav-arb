import csv, math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --- paths & IO ---
ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# --- load assumptions ---
ass = {}
with open(ROOT.parent / "data" / "assumptions.csv") as f:
    rd = csv.DictReader(f)
    for row in rd:
        ass[row["key"]] = float(row["value"])

BTC0 = ass["btc_usd"]
BTC_HOLD = ass["btc_holdings"]
ASST_SH = ass["asst_diluted_shares"]
RATIO = ass["smlr_exchange_ratio"]
NOTES = ass["smlr_notes_m"] * 1_000_000
DOJ = ass["doj_settlement_m"] * 1_000_000
ETF = ass["etf_value_m"] * 1_000_000

# --- core NAV functions (same logic as nav_model.py) ---
def nav_share_clean(btc_price):
    return (btc_price * BTC_HOLD + ETF) / ASST_SH

def nav_share_adjusted(btc_price):
    return (btc_price * BTC_HOLD - NOTES - DOJ + ETF) / ASST_SH

def implied_smlr_price(mnav, btc_price, adjusted=True):
    nav = nav_share_adjusted(btc_price) if adjusted else nav_share_clean(btc_price)
    return mnav * nav * RATIO

# --- parameters (edit these if you want) ---
annual_vol = 0.25      # 25% annualized BTC vol
days = 30              # horizon (days)
sims = 20000           # number of Monte Carlo paths
asst_mkt_price = 3.01  # ASST market price used to compute mNAV distribution
use_adjusted = True    # focus on adjusted NAV for conservatism

# --- simulate terminal BTC (GBM, zero drift as a stress view) ---
dt = days / 365.0
sigma = annual_vol
Z = np.random.standard_normal(sims)
btc_terminal = BTC0 * np.exp((-0.5 * sigma**2) * dt + sigma * math.sqrt(dt) * Z)

# --- map BTC to NAV & mNAV & implied SMLR ---
navs_clean = nav_share_clean(btc_terminal)
navs_adj   = nav_share_adjusted(btc_terminal)
navs = navs_adj if use_adjusted else navs_clean

mnavs_asst = asst_mkt_price / navs
smlr_implied_at_mnav1 = implied_smlr_price(1.0, btc_terminal, adjusted=use_adjusted)

# --- percentiles table ---
pctls = [5, 25, 50, 75, 95]
summary = pd.DataFrame({
    "pctile": pctls,
    "BTC_USD": np.percentile(btc_terminal, pctls),
    "ASST_NAV_clean": np.percentile(navs_clean, pctls),
    "ASST_NAV_adjusted": np.percentile(navs_adj, pctls),
    f"ASST_mNAV_at_price_{asst_mkt_price:.2f}": np.percentile(mnavs_asst, pctls),
    "SMLR_implied_mNAV1": np.percentile(smlr_implied_at_mnav1, pctls)
})
summary_path = CHARTS / "vol_summary_percentiles.csv"
summary.to_csv(summary_path, index=False)

# --- side-by-side figure: BTC input vs ASST mNAV output ---
fig, axs = plt.subplots(1, 2, figsize=(12, 4))

# Left: BTC terminal price distribution
axs[0].hist(btc_terminal, bins=80, density=True)
axs[0].axvline(np.median(btc_terminal), linestyle="--", label="Median")
axs[0].set_title(f"BTC {days}-Day Terminal Price (vol={annual_vol*100:.0f}%)")
axs[0].set_xlabel("BTC Price (USD)")
axs[0].set_ylabel("Density")
axs[0].legend()

# Right: ASST mNAV distribution (driven by BTC vol)
axs[1].hist(mnavs_asst, bins=80, density=True)
axs[1].axvline(1.0, linestyle="--", label="Parity (1.0×)")
axs[1].axvline(np.median(mnavs_asst), linestyle=":", label="Median")
adj_label = "adjusted" if use_adjusted else "clean"
axs[1].set_title(
    f"ASST mNAV Distribution (driven by BTC {annual_vol*100:.0f}% vol, {days}d)\n"
    f"@ Price ${asst_mkt_price:.2f}, using {adj_label} NAV"
)
axs[1].set_xlabel("mNAV (Price / NAV per share)")
axs[1].set_ylabel("Density")
axs[1].legend()

fig.tight_layout()
combo_path = CHARTS / "btc_to_mnav_side_by_side.png"
fig.savefig(combo_path, dpi=160)

# Also save the individual plots (for README linking if you want)
plt.figure()
plt.hist(btc_terminal, bins=80, density=True)
plt.axvline(np.median(btc_terminal), linestyle="--", label="Median")
plt.title(f"BTC {days}-Day Terminal Price Distribution (vol={annual_vol*100:.0f}%)")
plt.xlabel("BTC Price (USD)"); plt.ylabel("Density"); plt.legend(); plt.tight_layout()
btc_hist_path = CHARTS / "btc_terminal_hist.png"
plt.savefig(btc_hist_path, dpi=160)

plt.figure()
plt.hist(mnavs_asst, bins=80, density=True)
plt.axvline(1.0, linestyle="--", label="Parity (1.0×)")
plt.axvline(np.median(mnavs_asst), linestyle=":", label="Median")
plt.title(
    f"ASST mNAV Distribution (driven by BTC {annual_vol*100:.0f}% vol, {days}d)\n"
    f"@ Price ${asst_mkt_price:.2f}, using {adj_label} NAV"
)
plt.xlabel("mNAV (Price / NAV per share)"); plt.ylabel("Density"); plt.legend(); plt.tight_layout()
mnav_hist_path = CHARTS / "asst_mnav_hist.png"
plt.savefig(mnav_hist_path, dpi=160)

print("Saved:")
print(" -", summary_path)
print(" -", combo_path)
print(" -", btc_hist_path)
print(" -", mnav_hist_path)
