import pandas as pd
import numpy as np
import os
import pandas_ta as ta
from algo_development_v8_swing import NIFTY_50

def calculate_mmi():
    print("Calculating Market Mood Index...")
    
    # 1. Load Nifty 50 Index Data
    nifty_path = "data_daily/NIFTY_50.pkl"
    if not os.path.exists(nifty_path):
        print("Nifty data missing.")
        return
    
    nifty_df = pd.read_pickle(nifty_path)
    
    # Calculate Momentum Factor (Current vs 125d EMA)
    nifty_df["ema_125"] = ta.ema(nifty_df["close"], length=125)
    nifty_df["mom_factor"] = (nifty_df["close"] / nifty_df["ema_125"] - 1.0) * 100
    
    # Calculate RSI Factor
    nifty_df["rsi"] = ta.rsi(nifty_df["close"], length=14)
    
    # 2. Calculate Market Breadth (% of stocks above 50d EMA)
    breadth_series = {}
    
    for name in NIFTY_50.keys():
        path = f"data_daily/{name}.pkl"
        if os.path.exists(path):
            sdf = pd.read_pickle(path)
            ema_50 = ta.ema(sdf["close"], length=50)
            if ema_50 is not None:
                sdf["ema_50"] = ema_50
                # 1 if above EMA, 0 if below
                breadth_series[name] = (sdf["close"] > sdf["ema_50"]).astype(int)
            
    breadth_df = pd.DataFrame(breadth_series).fillna(0)
    # Average across all stocks per day
    market_breadth = (breadth_df.sum(axis=1) / len(NIFTY_50)) * 100
    
    # 3. Combine into Mood Score
    # We'll look at the last 30 days
    recent_indices = nifty_df.index[-30:]
    
    print("\nDate       | Mood Score | Zone           | Nifty Close")
    print("-" * 55)
    
    for ts in recent_indices:
        # Normalize Momentum (-5% to +5% mapped to 0-100)
        mom = nifty_df.loc[ts, "mom_factor"]
        mom_score = np.clip((mom + 5) * 10, 0, 100)
        
        # Breadth is already 0-100
        breadth_score = market_breadth.loc[ts] if ts in market_breadth.index else 50
        
        # RSI is already 0-100
        rsi_score = nifty_df.loc[ts, "rsi"]
        
        # Final Weighted Score
        # Breadth is the most accurate, so we give it 50% weight
        mood_score = (mom_score * 0.20) + (breadth_score * 0.50) + (rsi_score * 0.30)
        
        # Determine Zone
        if mood_score < 30: zone = "EXTREME FEAR"
        elif mood_score < 50: zone = "FEAR"
        elif mood_score < 70: zone = "GREED"
        else: zone = "EXTREME GREED"
        
        print(f"{ts.date()} | {mood_score:10.2f} | {zone:14} | {nifty_df.loc[ts, 'close']:10.2f}")

if __name__ == "__main__":
    calculate_mmi()
