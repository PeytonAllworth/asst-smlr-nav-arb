# ASST–SMLR NAV Arbitrage Analysis

**Quantitative merger arbitrage analysis** for Strive's (ASST) acquisition of Semler Scientific (SMLR). Features diluted NAV calculations, Monte Carlo volatility modeling, and Bitcoin correlation analysis.

## Key Features
- **NAV Calculations**: Post-merger diluted share analysis with Bitcoin treasury valuation
- **Scenario Modeling**: Monte Carlo simulations across BTC price/volatility scenarios  
- **Correlation Analysis**: Rolling volatility and correlation metrics vs Bitcoin
- **Risk Assessment**: Comprehensive arbitrage spread analysis with multiple mNAV scenarios

## Quick Start
```bash
make reproduce  # Run core NAV analysis + tests
make vol        # Generate volatility sensitivity analysis  
make corr       # Bitcoin-ASST correlation analysis
```

## Project Structure
```
├── model/           # Core analysis modules
│   ├── nav_model.py         # NAV calculations & scenario grids
│   ├── vol_sensitivity.py   # Monte Carlo volatility modeling
│   └── btc_asst_corr.py     # Correlation & volatility analysis
├── data/            # Market assumptions & parameters
├── tests/           # Unit tests for NAV calculations
└── memo/            # Detailed investment memo & analysis
```

## Key Findings
- **SMLR Fair Value**: ~$35/share (diluted NAV basis, mNAV=1.0)
- **Current Spread**: SMLR trading near adjusted NAV (~$33), ASST at ~2.0x premium
- **Trade Setup**: Long SMLR / Short ASST with BTC hedge
- **Risk**: High Bitcoin correlation (0.31) and extreme volatility (350%+ annualized)

*See `/memo/` for detailed investment thesis and risk analysis.*
