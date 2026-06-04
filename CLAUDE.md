# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ML-powered swing trading system for NIFTY 50 equities with real-time web dashboard. Uses XGBoost to rank stocks by predicted 10-day forward returns, with technical indicators and cross-sectional features.

## Commands

```bash
# Python environment setup
python -m venv venv && source venv/bin/activate  # Linux/macOS
python -m venv venv && venv\Scripts\activate       # Windows
pip install -r requirements.txt

# Data & model pipeline
python algo_development_v8_swing.py fetch              # Fetch 3 years historical data
python algo_development_v8_swing.py train              # Train XGBRegressor model
python algo_development_v8_swing.py train_ranker       # Train XGBRanker model
python algo_development_v8_swing.py optimize           # Hyperparameter search (regressor)
python algo_development_v8_swing.py optimize_ranker    # Hyperparameter search (ranker)
python algo_development_v8_swing.py backtest           # Run custom backtest
python algo_development_v8_swing.py backtrader         # Run Backtrader backtest

# Analysis scripts
python scripts/analyze_backtest.py    # Detailed backtest analysis → CSV outputs
python scripts/deeper_analysis.py      # Performance by mood/hold time
python scripts/evaluate_exits.py       # Exit strategy comparison
python scripts/market_mood.py          # Standalone MMI calculator

# Web server
python server.py                       # Start Flask dev server (localhost:5000)

# Frontend CSS build (if modifying Tailwind)
npx tailwindcss -i ./static/css/input.css -o ./static/css/output.css --watch
```

## Architecture

### Core Files
| File | Purpose |
|------|---------|
| `algo_development_v8_swing.py` | ML training, backtesting, feature engineering |
| `server.py` | Flask + SocketIO web server, live trading execution |
| `xgb_swing_ranker.json` | Trained XGBRegressor model |
| `xgb_swing_ranker_v2.json` | Trained XGBRanker model |
| `swing_features.pkl` | Feature list for regressor |
| `swing_features_v2.pkl` | Feature list for ranker |

### Data Flow
```
yfinance/Upstox API → data_daily/*.pkl → feature engineering → XGBoost prediction → ranking → execution
```

### Key Classes/Functions
- `add_factors()` (`algo_development_v8_swing.py:87`): Computes 15+ technical indicators
- `calculate_market_mood()` (`algo_development_v8_swing.py:127`): MMI = 0.20×Momentum + 0.40×Breadth + 0.20×RSI + 0.20×VIX
- `prepare_swing_data()` (`algo_development_v8_swing.py:260`): Cross-sectional feature generation
- `SwingTrader` (`server.py:193`): Live trading class with portfolio management
- `SwingStrategy` (`algo_development_v8_swing.py:454`): Backtrader strategy class

### Strategy Parameters (Defined at file top)
- `NIFTY_50`: Dict of 50 stock names → Upstox instrument tokens
- `SECTOR_MAP`: Sector classification (10 sectors)
- `INTERVAL = "day"`: Daily timeframe
- `TARGET_HORIZON = 10`: 10-day forward return prediction
- `REBALANCE_FREQ = 10`: Rebalance every 10 days
- `MAX_POSITIONS = 10`: Maximum concurrent positions
- `DRY_RUN = True`: Paper trading mode (set to False for live)

### Feature Engineering Pattern
Base indicators (RSI, EMA_dist, NATR, MACD, etc.) get three variants:
1. Raw value (e.g., `rsi`)
2. Market-relative: `rsi_rel` = stock value - NIFTY average
3. Sector-relative: `rsi_sec_rel` = stock value - sector average

### Entry Conditions
1. NIFTY > 50-day EMA (market uptrend)
2. Market Mood < 70 (not Extreme Greed)
3. Stock in top 10 by model prediction
4. Stock price > 50-day EMA (individual trend)

### Exit Conditions
- Stop loss: 1.5 ATR (breakeven after scale-out)
- Trailing stop: 3 ATR from highest high
- Scale out: 50% at 3 ATR profit
- Rank exit: Falls out of top 10
- Rebalance: Every 10 days

## Configuration

Environment variables are loaded from `.env`:
```
UPSTOX_CLIENT_ID=
UPSTOX_CLIENT_SECRET=
UPSTOX_REDIRECT_URI=http://localhost:5000/home
FLASK_SECRET_KEY=
FIREBASE_CREDENTIALS_PATH=
```

## Security Notes

- `DRY_RUN = True` is the default - must explicitly enable for live trading
- Firebase credentials JSON should never be committed
- API credentials stored in `.env` (gitignored)

## Scripts Directory

Analysis utilities for backtest evaluation:
- `analyze_backtest.py`: Generates `backtest_trades.csv`, `backtest_daily.csv`, `backtest_missed.csv`
- `deeper_analysis.py`: Performance breakdown by market mood bins, hold time
- `evaluate_exits.py`: Compares exit strategy effectiveness
- `market_mood.py`: Calculates and displays MMI for last 30 days