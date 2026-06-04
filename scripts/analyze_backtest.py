
import pandas as pd
import numpy as np
import xgboost as xgb
import os
import joblib
from datetime import datetime
from algo_development_v8_swing import prepare_swing_data, calculate_market_mood, NIFTY_50

def analyze_backtest():
    df, features = prepare_swing_data()
    model = xgb.XGBRegressor()
    model.load_model("xgb_swing_ranker.json")
    
    timestamps = df.index.unique().sort_values()
    split = int(len(timestamps) * 0.8)
    test_ts = timestamps[split:]
    
    initial_cap = 100000.0
    capital = initial_cap
    fee_rate = 0.0015
    current_positions = {}
    
    REBALANCE_FREQ = 5
    PRED_THRESHOLD = 0.0
    STOP_LOSS_PCT = 0.05
    TIME_STOP_DAYS = 10
    MIN_RETURN_THRESHOLD = 0.02
    MAX_POSITIONS = 10
    
    nifty_df = pd.read_pickle("data_daily/NIFTY_50.pkl")
    nifty_df.index = pd.to_datetime(nifty_df.index).tz_localize(None).normalize()
    nifty_df["ema_50"] = nifty_df["close"].ewm(span=50, adjust=False).mean()
    
    trade_logs = []
    daily_logs = []
    missed_opportunities = []

    for i in range(len(test_ts) - 1):
        ts, next_ts = test_ts[i], test_ts[i+1]
        ts_norm = pd.Timestamp(ts).tz_localize(None).normalize()
        
        current_data = df.loc[[ts]].copy().set_index("ticker")
        next_day_data = df.loc[[next_ts]].copy().set_index("ticker")
        current_data["pred"] = model.predict(current_data[features])
        
        market_uptrend = nifty_df.loc[ts_norm, "close"] > nifty_df.loc[ts_norm, "ema_50"]
        mood_score = calculate_market_mood(ts)
        
        # 1. Update Current Value & Check Exits
        current_val = capital
        for ticker, pos in list(current_positions.items()):
            if ticker in current_data.index:
                price = current_data.loc[ticker, "close"]
                current_val += pos["shares"] * price
                pos["days_held"] += 1
                rel_return = price / pos["entry_price"] - 1.0
                pos["max_return"] = max(pos.get("max_return", -1.0), rel_return)
                
                exit_reason = None
                if rel_return < -STOP_LOSS_PCT: exit_reason = "STOP_LOSS"
                elif pos["days_held"] >= TIME_STOP_DAYS and rel_return < MIN_RETURN_THRESHOLD: exit_reason = "TIME_STOP"
                elif current_data.loc[ticker, "pred"] < 0: exit_reason = "NEG_PRED"
                
                if exit_reason:
                    exit_val = pos["shares"] * price * (1 - fee_rate)
                    capital += exit_val
                    trade_logs.append({
                        "ticker": ticker,
                        "entry_date": pos["entry_date"],
                        "exit_date": ts_norm,
                        "entry_price": pos["entry_price"],
                        "exit_price": price,
                        "return": rel_return,
                        "max_return_seen": pos["max_return"],
                        "exit_reason": exit_reason,
                        "days_held": pos["days_held"],
                        "mood_at_entry": pos["mood_at_entry"]
                    })
                    del current_positions[ticker]

        # 2. Rebalance (Every 5 days)
        if i % REBALANCE_FREQ == 0:
            top_10 = current_data.sort_values("pred", ascending=False).head(10).index.tolist()
            
            # Sell those no longer in top 10
            for ticker in list(current_positions.keys()):
                if ticker not in top_10 and ticker in next_day_data.index:
                    sell_price = next_day_data.loc[ticker, "open"]
                    pos = current_positions.pop(ticker)
                    rel_return = sell_price / pos["entry_price"] - 1.0
                    capital += pos["shares"] * sell_price * (1 - fee_rate)
                    trade_logs.append({
                        "ticker": ticker,
                        "entry_date": pos["entry_date"],
                        "exit_date": next_ts,
                        "entry_price": pos["entry_price"],
                        "exit_price": sell_price,
                        "return": rel_return,
                        "max_return_seen": max(pos.get("max_return", -1.0), rel_return),
                        "exit_reason": "RERANK",
                        "days_held": pos["days_held"] + 1,
                        "mood_at_entry": pos["mood_at_entry"]
                    })

            # Buy new ones
            targets = current_data[current_data["pred"] > PRED_THRESHOLD].sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
            
            if not market_uptrend:
                # Log missed due to market trend
                for t in targets:
                    if t not in current_positions:
                        missed_opportunities.append({"date": ts_norm, "ticker": t, "reason": "MARKET_DOWNTREND", "pred": current_data.loc[t, "pred"]})
            elif mood_score >= 70:
                # Log missed due to mood
                for t in targets:
                    if t not in current_positions:
                        missed_opportunities.append({"date": ts_norm, "ticker": t, "reason": "HIGH_MOOD", "mood": mood_score, "pred": current_data.loc[t, "pred"]})
            else:
                for ticker in targets:
                    if len(current_positions) >= MAX_POSITIONS: 
                        if ticker not in current_positions:
                            missed_opportunities.append({"date": ts_norm, "ticker": ticker, "reason": "MAX_POSITIONS", "pred": current_data.loc[ticker, "pred"]})
                        continue
                    if ticker not in current_positions and ticker in next_day_data.index:
                        buy_price = next_day_data.loc[ticker, "open"]
                        current_pos_val = sum(p["shares"] * next_day_data.loc[t, "open"] for t, p in current_positions.items() if t in next_day_data.index)
                        alloc = (capital + current_pos_val) / MAX_POSITIONS
                        buy_amt = min(capital, alloc)
                        if buy_amt > 1000:
                            shares = (buy_amt * (1 - fee_rate)) / buy_price
                            capital -= shares * buy_price * (1 + fee_rate)
                            current_positions[ticker] = {
                                "shares": shares, 
                                "entry_price": buy_price, 
                                "entry_date": next_ts,
                                "days_held": 0,
                                "max_return": 0.0,
                                "mood_at_entry": mood_score
                            }

        daily_logs.append({
            "date": ts_norm,
            "value": current_val,
            "mood": mood_score,
            "positions": len(current_positions)
        })

    # Save to CSVs
    trades_df = pd.DataFrame(trade_logs)
    daily_df = pd.DataFrame(daily_logs)
    missed_df = pd.DataFrame(missed_opportunities)
    
    trades_df.to_csv("backtest_trades.csv", index=False)
    daily_df.to_csv("backtest_daily.csv", index=False)
    missed_df.to_csv("backtest_missed.csv", index=False)
    
    print(f"Analysis complete. Generated backtest_trades.csv, backtest_daily.csv, backtest_missed.csv")
    
    # Quick insights
    print("\n--- Insight: Exit Reasons ---")
    print(trades_df["exit_reason"].value_counts(normalize=True) * 100)
    
    print("\n--- Insight: Return by Exit Reason ---")
    print(trades_df.groupby("exit_reason")["return"].mean() * 100)
    
    print("\n--- Insight: Missed Opportunities ---")
    print(missed_df["reason"].value_counts())
    
    # Check for "Leaving money on the table"
    # Compare 'return' with 'max_return_seen'
    trades_df["left_on_table"] = (trades_df["max_return_seen"] - trades_df["return"])
    print(f"\nAvg Return left on table: {trades_df['left_on_table'].mean()*100:.2f}%")
    
    # Analyze highly successful missed opportunities
    # Note: We don't have the full path of missed opportunities, but we can see their predictions.

if __name__ == "__main__":
    analyze_backtest()
