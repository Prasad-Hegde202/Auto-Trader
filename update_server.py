import re

with open('server.py', 'r', encoding='utf-8') as f:
    content = f.read()

# remove start_trading and stop_trading
content = re.sub(r'@app\.route\("/start_trading"\).*?return "Started"', '', content, flags=re.DOTALL)
content = re.sub(r'@app\.route\("/stop_trading"\).*?return "Stopped"', '', content, flags=re.DOTALL)

# remove trading_loop
content = re.sub(r'def trading_loop\(uid, token\):.*?if __name__ == "__main__":', 'if __name__ == "__main__":', content, flags=re.DOTALL)

# Add APScheduler job and new routes right before if __name__ == "__main__":
new_code = """
def daily_strategy_job():
    print("Running Daily Strategy Job...")
    
    # Iterate through all users in Firestore
    users_ref = db.collection("Users").get()
    
    for user_doc in users_ref:
        uid = user_doc.id
        user_data = user_doc.to_dict()
        is_dry_run = user_data.get("dry_run", True)
        
        print(f"Processing user {uid} (DRY RUN: {is_dry_run})")
        
        # Load portfolio from Firestore Positions
        portfolio_ref = db.collection("Users").document(uid).collection("Positions").get()
        portfolio = {}
        for p in portfolio_ref:
            pos_data = p.to_dict()
            portfolio[p.id] = pos_data

        trader = SwingTrader(None, uid, db)
        
        current_df, nifty_df = trader.get_predictions()
        if current_df is None:
            print(f"Data Fetch Failed for {uid}")
            continue
            
        mood_score = trader.calculate_market_mood(current_df, nifty_df)
        nifty_close = nifty_df["close"].iloc[-1]
        nifty_ema50 = nifty_df["close"].ewm(span=50, adjust=False).mean().iloc[-1]
        market_uptrend = nifty_close > nifty_ema50
        
        pending_trades = []
        
        # 1. Manage Existing Positions
        for ticker in list(portfolio.keys()):
            if ticker not in current_df.index: continue
            
            curr_price = current_df.loc[ticker, "close"]
            high = current_df.loc[ticker, "high"]
            pos = portfolio[ticker]
            
            pos["highest_high"] = max(pos.get("highest_high", curr_price), high)
            db.collection("Users").document(uid).collection("Positions").document(ticker).update({"highest_high": pos["highest_high"]})
            
            atr = pos.get("atr", curr_price * 0.03)
            exit_reason = None
            qty_to_sell = pos["shares"]

            if not pos.get("scaled_out") and curr_price >= pos["entry_price"] + (TP_ATR_MULT * atr):
                exit_reason = "TP (Scaling 50%)"
                qty_to_sell = pos["shares"] // 2
                
            stop_loss = pos["entry_price"] if pos.get("scaled_out") else pos["entry_price"] - (STOP_LOSS_ATR_MULT * atr)
            trailing_stop = pos["highest_high"] - (TRAILING_STOP_ATR_MULT * atr)
            actual_stop = max(stop_loss, trailing_stop)

            if curr_price < actual_stop:
                exit_reason = "SL/Trailing Stop"
                qty_to_sell = pos["shares"]

            if exit_reason:
                pending_trades.append({
                    "ticker": ticker,
                    "quantity": qty_to_sell,
                    "type": "SELL",
                    "reason": exit_reason,
                    "price": curr_price
                })

        # 2. Rebalance (Ranking & New Entries)
        top_targets = current_df.sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
        
        for ticker in list(portfolio.keys()):
            if ticker not in top_targets and not any(t["ticker"] == ticker for t in pending_trades):
                curr_price = current_df.loc[ticker, "close"]
                qty = portfolio[ticker]["shares"]
                pending_trades.append({
                    "ticker": ticker,
                    "quantity": qty,
                    "type": "SELL",
                    "reason": "RANK",
                    "price": curr_price
                })

        if market_uptrend and mood_score < 70:
            median_natr = current_df["natr"].median()
            current_cash = active_users.get(uid, {}).get("cash", 100000) # Mock or real if available
            
            for ticker in top_targets:
                sell_trades_qty = sum([t["quantity"] for t in pending_trades if t["type"] == "SELL" and portfolio.get(t["ticker"], {}).get("shares") == t["quantity"]])
                buy_trades_count = len([t for t in pending_trades if t["type"] == "BUY"])
                if len(portfolio) - sell_trades_qty + buy_trades_count >= MAX_POSITIONS: 
                    break
                if ticker not in portfolio:
                    if current_df.loc[ticker, "close"] < current_df.loc[ticker, "ema_50"]:
                        continue
                        
                    buy_price = current_df.loc[ticker, "close"]
                    stock_natr = current_df.loc[ticker, "natr"]
                    
                    total_val = current_cash + sum(p["shares"] * current_df.loc[t, "close"] for t, p in portfolio.items() if t in current_df.index)
                    base_alloc = total_val / MAX_POSITIONS if MAX_POSITIONS > 0 else 0
                    
                    vol_scalar = np.clip(median_natr / stock_natr, 0.5, 2.0) if stock_natr > 0 else 1.0
                    alloc = base_alloc * vol_scalar
                    
                    buy_amt = min(current_cash, alloc)
                    if buy_amt > 1000:
                        shares = int((buy_amt * 0.99) / buy_price)
                        if shares > 0:
                            pending_trades.append({
                                "ticker": ticker,
                                "quantity": shares,
                                "type": "BUY",
                                "reason": "NEW ENTRY",
                                "price": buy_price,
                                "atr": buy_price * (stock_natr / 100.0) if stock_natr > 0 else buy_price * 0.03
                            })
                            current_cash -= (shares * buy_price * 1.0015)
                            
        # Write pending trades to Firestore
        if pending_trades:
            print(f"ALERT: Trade required for user {uid}")
            pending_ref = db.collection("Users").document(uid).collection("Pending_Trades")
            for pt in pending_trades:
                pending_ref.add(pt)

@app.route("/pending_trades", methods=["GET"])
def get_pending_trades():
    uid = "temp_user"
    pending_ref = db.collection("Users").document(uid).collection("Pending_Trades").get()
    trades = []
    for p in pending_ref:
        t = p.to_dict()
        t["id"] = p.id
        trades.append(t)
    return jsonify(trades)

@app.route("/execute_pending_trades", methods=["POST"])
def execute_pending_trades():
    uid = "temp_user"
    token = active_users.get(uid, {}).get("token")
    if not token:
        return jsonify({"success": False, "error": "User not logged in to broker"})
        
    trader = SwingTrader(token, uid, db)
    pending_ref = db.collection("Users").document(uid).collection("Pending_Trades").get()
    
    success_count = 0
    for p in pending_ref:
        t = p.to_dict()
        # Execute order
        if trader.place_market_order(t["ticker"], t["quantity"], t["type"], price=t.get("price")):
            # Update Positions collection
            pos_ref = db.collection("Users").document(uid).collection("Positions").document(t["ticker"])
            if t["type"] == "BUY":
                pos_ref.set({
                    "shares": t["quantity"],
                    "entry_price": t["price"],
                    "entry_date": datetime.now(),
                    "atr": t.get("atr", t["price"] * 0.03),
                    "highest_high": t["price"],
                    "scaled_out": False
                })
            else:
                pos = pos_ref.get().to_dict()
                if pos:
                    if t["quantity"] >= pos["shares"]:
                        pos_ref.delete()
                    else:
                        pos_ref.update({"shares": pos["shares"] - t["quantity"], "scaled_out": True})
            
            success_count += 1
            db.collection("Users").document(uid).collection("Pending_Trades").document(p.id).delete()
            
    return jsonify({"success": True, "executed": success_count})

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=daily_strategy_job, trigger="cron", hour=15, minute=15, timezone=pytz.timezone('Asia/Kolkata'))
    scheduler.start()
"""

content = content.replace('if __name__ == "__main__":', new_code)

with open('server.py', 'w', encoding='utf-8') as f:
    f.write(content)
