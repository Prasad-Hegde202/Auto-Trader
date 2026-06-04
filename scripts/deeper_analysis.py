
import pandas as pd
import numpy as np

def deeper_analysis():
    trades = pd.read_csv("backtest_trades.csv")
    trades["left_on_table"] = trades["max_return_seen"] - trades["return"]
    
    print("\n--- Performance by Entry Mood ---")
    trades["mood_bin"] = pd.cut(trades["mood_at_entry"], bins=[0, 30, 50, 60, 70, 100])
    print(trades.groupby("mood_bin", observed=False)["return"].agg(["mean", "count"]))
    
    print("\n--- Performance by Days Held ---")
    trades["held_bin"] = pd.cut(trades["days_held"], bins=[0, 3, 5, 10, 20])
    print(trades.groupby("held_bin", observed=False)["return"].agg(["mean", "count"]))
    
    # Analyze the "Best Trades"
    best_trades = trades.sort_values("return", ascending=False).head(10)
    print("\n--- Best 10 Trades ---")
    print(best_trades[["ticker", "entry_date", "return", "exit_reason", "mood_at_entry"]])
    
    # Analyze the "Worst Trades"
    worst_trades = trades.sort_values("return", ascending=True).head(10)
    print("\n--- Worst 10 Trades ---")
    print(worst_trades[["ticker", "entry_date", "return", "exit_reason", "mood_at_entry"]])
    
    # RERANK logic check: trades with high 'left_on_table'
    trades["left_on_table"] = (trades["max_return_seen"] - trades["return"])
    stale_reranks = trades[(trades["exit_reason"] == "RERANK") & (trades["left_on_table"] > 0.03)]
    if not stale_reranks.empty:
        print("\n--- RERANK trades that left >3% on table ---")
        print(stale_reranks[["ticker", "entry_date", "return", "max_return_seen", "left_on_table", "days_held"]])
    
    # Check if a shorter rebalance or daily rank check would help
    # (This is harder without per-day rank data, but we can look at 'days_held')

if __name__ == "__main__":
    deeper_analysis()
