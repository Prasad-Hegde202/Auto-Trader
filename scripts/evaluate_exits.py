import pandas as pd
import numpy as np
import os
import xgboost as xgb
from algo_development_v8_swing import prepare_swing_data, NIFTY_50

def evaluate_exits():
    # Load and prepare data
    print("Preparing data...")
    df, model_feats = prepare_swing_data()
    if df is None:
        print("Data preparation failed.")
        return

    # Load Model
    print("Loading model and generating predictions...")
    model = xgb.XGBRegressor()
    model.load_model("xgb_swing_ranker.json")
    
    # Add predictions to df
    X = df[model_feats].clip(lower=df[model_feats].quantile(0.01), upper=df[model_feats].quantile(0.99), axis=1)
    df["pred"] = model.predict(X)

    timestamps = df.index.unique().sort_values()
    split = int(len(timestamps) * 0.8)
    test_ts = timestamps[split:]
    
    EXIT_THRESHOLD = 0.0
    MAX_POSITIONS = 10
    FORWARD_WINDOW = 5 # Check return 5 days after exit
    
    exit_threshold_performance = []
    rank_drop_performance = []
    
    print(f"Analyzing exits over {len(test_ts)} test days...")

    for i in range(len(test_ts) - FORWARD_WINDOW - 1):
        ts = test_ts[i]
        current_data = df.loc[[ts]].copy().set_index("ticker")
        
        # Identify Top 10
        top_picks = current_data.sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
        
        # Check all stocks currently in Top 10 (simulating holding them)
        for ticker in top_picks:
            # Look at next day to see if exit triggers
            next_ts = test_ts[i+1]
            next_day_all = df.loc[[next_ts]].set_index("ticker")
            
            if ticker not in next_day_all.index: continue
            
            next_pred = next_day_all.loc[ticker, "pred"]
            next_top_picks = next_day_all.sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
            
            triggered_exit = False
            reason = None
            
            # Note: We only trigger one reason per exit for this analysis
            if next_pred < EXIT_THRESHOLD:
                triggered_exit = True
                reason = "Exit Threshold"
            elif ticker not in next_top_picks:
                triggered_exit = True
                reason = "Rank Drop"
                
            if triggered_exit:
                exit_price = next_day_all.loc[ticker, "close"]
                future_ts = test_ts[i + 1 + FORWARD_WINDOW]
                future_data = df.loc[[future_ts]].set_index("ticker")
                
                if ticker in future_data.index:
                    future_price = future_data.loc[ticker, "close"]
                    stock_return = (future_price - exit_price) / exit_price
                    
                    if reason == "Exit Threshold":
                        exit_threshold_performance.append(stock_return)
                    else:
                        rank_drop_performance.append(stock_return)

    print("\n--- Exit Performance Analysis (Forward 5-Day Return after Exit) ---")
    print("If avg forward return is negative or low, the exit was 'successful' at avoiding stagnation/drops.")
    
    if exit_threshold_performance:
        avg_et = np.mean(exit_threshold_performance) * 100
        hit_rate_et = np.sum(np.array(exit_threshold_performance) < 0) / len(exit_threshold_performance) * 100
        print(f"\nExit Threshold (Model pred < 0.0):")
        print(f"  Avg Forward 5D Return: {avg_et:.2f}%")
        print(f"  'Correct' Exit Rate (Price actually dropped): {hit_rate_et:.2f}%")
        print(f"  Sample Size: {len(exit_threshold_performance)} exits")
    
    if rank_drop_performance:
        avg_rd = np.mean(rank_drop_performance) * 100
        hit_rate_rd = np.sum(np.array(rank_drop_performance) < 0) / len(rank_drop_performance) * 100
        print(f"\nRank Drop (Fell out of Top 10):")
        print(f"  Avg Forward 5D Return: {avg_rd:.2f}%")
        print(f"  'Correct' Exit Rate (Price actually dropped): {hit_rate_rd:.2f}%")
        print(f"  Sample Size: {len(rank_drop_performance)} exits")

if __name__ == "__main__":
    evaluate_exits()
