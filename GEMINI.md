# Algorithm Trader Project Overview

This project is an algorithmic trading system designed for swing trading stocks within the Nifty 50 index. It leverages machine learning (XGBoost) to rank stocks based on their predicted relative returns and includes a web-based dashboard for monitoring and execution.

## Core Technologies
- **Language:** Python 3.x
- **Frameworks:** Flask, Flask-SocketIO (Real-time updates)
- **Data Analysis:** Pandas, NumPy, Pandas-TA (Technical Analysis)
- **Machine Learning:** XGBoost (Ranking Model)
- **APIs:** Upstox SDK (Trading/Data), yfinance (Benchmark data)
- **Database/Auth:** Firebase Admin SDK (Firestore for users, Auth for login)

## Architecture
- `algo_development_v8_swing.py`: The core engine for the trading lifecycle: fetching historical data, training the XGBoost model, and running backtests.
- `server.py`: A Flask web server that provides a dashboard for the user to login via Upstox/Google and monitor the strategy's status.
- `xgb_swing_ranker.json`: The serialized XGBoost model used for ranking stock picks.
- `swing_features.pkl`: A pickle file containing the list of features the model was trained on.
- `templates/`: HTML files for the web interface (`login_page.html`, `home_page.html`, `trading_page.html`).
- `data_daily/`: Stores local cache of historical candle data in `.pkl` format to speed up processing.

## Building and Running

### 1. Environment Setup
Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Linux/macOS
pip install -r requirements.txt
```

### 2. Data Preparation
Fetch the last 3 years of daily data for all Nifty 50 stocks:
```bash
python algo_development_v8_swing.py fetch
```

### 3. Model Training
Train the XGBoost ranking model based on the fetched data:
```bash
python algo_development_v8_swing.py train
```

### 4. Backtesting
Evaluate the strategy performance on out-of-sample data:
```bash
python algo_development_v8_swing.py backtest
```

### 5. Running the Dashboard
Start the Flask development server:
```bash
python server.py
```
Access the dashboard at `http://localhost:5000`.

## Development Conventions

### Feature Engineering
The strategy heavily utilizes **cross-sectional features**. Indicators like RSI, EMA distance, and Momentum are calculated for each stock and then normalized relative to the Nifty 50 average for that day (`_rel` features). This helps the model identify relative strength.

### Risk Management
The backtest logic currently implements:
- **Initial Stop Loss:** 5% from entry price.
- **Time-Based Exit:** Exit positions after 10 days if the return is less than 2%.
- **Rank-Based Exit:** Exit if a stock falls out of the top rankings or its prediction becomes negative.

### Real-time Communication
`server.py` uses `SocketIO` to push index prices (Nifty/Sensex), graph data, and strategy status logs to the frontend without requiring page refreshes.
