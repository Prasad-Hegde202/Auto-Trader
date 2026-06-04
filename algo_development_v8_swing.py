import upstox_client
from upstox_client.rest import ApiException
import pandas as pd
import numpy as np
import pandas_ta as ta
import joblib
import xgboost as xgb
try:
    import backtrader as bt
except ImportError:
    bt = None
from datetime import datetime, timedelta
import os
import time

# Configuration
# Strategy universe — Nifty 100
NIFTY_50 = {
    "ADANI ENTERPRISES":"NSE_EQ|INE423A01024",
    "ADANI PORTS":"NSE_EQ|INE742F01042",
    "APOLLO HOSPITALS":"NSE_EQ|INE437A01024",
    "ASIAN PAINTS":"NSE_EQ|INE021A01026",
    "AXIS BANK":"NSE_EQ|INE238A01034",
    "BAJAJ AUTO":"NSE_EQ|INE917I01010",
    "BAJAJ FINANCE":"NSE_EQ|INE296A01032",
    "BAJAJ FINSERV":"NSE_EQ|INE918I01026",
    "BHARAT ELECTRONICS":"NSE_EQ|INE263A01024",
    "BHARTI AIRTEL":"NSE_EQ|INE397D01024",
    "BPCL":"NSE_EQ|INE029A01011",
    "BRITANNIA":"NSE_EQ|INE216A01030",
    "CIPLA":"NSE_EQ|INE059A01026",
    "COAL INDIA":"NSE_EQ|INE522F01014",
    "DR REDDYS LAB":"NSE_EQ|INE089A01031",
    "EICHER MOTORS":"NSE_EQ|INE066A01021",
    "GRASIM":"NSE_EQ|INE047A01021",
    "HCL TECH":"NSE_EQ|INE860A01027",
    "HDFC BANK":"NSE_EQ|INE040A01034",
    "HDFC LIFE":"NSE_EQ|INE795G01014",
    "HERO MOTOCORP":"NSE_EQ|INE158A01026",
    "HINDALCO":"NSE_EQ|INE038A01020",
    "HINDUSTAN UNILEVER":"NSE_EQ|INE030A01027",
    "ICICI BANK":"NSE_EQ|INE090A01021",
    "INDUSIND BANK":"NSE_EQ|INE095A01012",
    "INFOSYS":"NSE_EQ|INE009A01021",
    "ITC":"NSE_EQ|INE154A01025",
    "JSW STEEL":"NSE_EQ|INE019A01038",
    "KOTAK BANK":"NSE_EQ|INE237A01036",
    "L&T":"NSE_EQ|INE018A01030",
    "M&M":"NSE_EQ|INE101A01026",
    "MARUTI SUZUKI":"NSE_EQ|INE585B01010",
    "NESTLE INDIA":"NSE_EQ|INE239A01024",
    "NTPC":"NSE_EQ|INE733E01010",
    "ONGC":"NSE_EQ|INE213A01029",
    "POWER GRID":"NSE_EQ|INE752E01010",
    "RELIANCE":"NSE_EQ|INE002A01018",
    "SBI":"NSE_EQ|INE062A01020",
    "SBI LIFE":"NSE_EQ|INE123W01016",
    "SHRIRAM FINANCE":"NSE_EQ|INE721A01047",
    "SUN PHARMA":"NSE_EQ|INE044A01036",
    "TATA CONSUMER":"NSE_EQ|INE192A01025",
    "TATA STEEL":"NSE_EQ|INE081A01020",
    "TCS":"NSE_EQ|INE467B01029",
    "TECH MAHINDRA":"NSE_EQ|INE669C01036",
    "TITAN":"NSE_EQ|INE280A01028",
    "TRENT":"NSE_EQ|INE849A01020",
    "ULTRATECH CEMENT":"NSE_EQ|INE481G01011",
    "WIPRO":"NSE_EQ|INE075A01022",
    # --- Nifty Next 50 (completing Nifty 100) ---
    "ABB INDIA":"NSE_EQ|INE117A01022",
    "AMBUJA CEMENTS":"NSE_EQ|INE079A01024",
    "ASHOK LEYLAND":"NSE_EQ|INE208A01029",
    "AUROBINDO PHARMA":"NSE_EQ|INE406A01037",
    "BANDHAN BANK":"NSE_EQ|INE545U01014",
    "BANK OF BARODA":"NSE_EQ|INE028A01039",
    "BERGER PAINTS":"NSE_EQ|INE463A01038",
    "BIOCON":"NSE_EQ|INE376G01013",
    "BOSCH":"NSE_EQ|INE323A01026",
    "COLGATE PALMOLIVE":"NSE_EQ|INE259A01022",
    "CUMMINS INDIA":"NSE_EQ|INE298A01020",
    "DLF":"NSE_EQ|INE271C01023",
    "GODREJ CONSUMER":"NSE_EQ|INE102D01028",
    "GODREJ PROPERTIES":"NSE_EQ|INE484J01027",
    "HAVELLS INDIA":"NSE_EQ|INE176B01034",
    "ICICI LOMBARD":"NSE_EQ|INE765G01017",
    "ICICI PRUDENTIAL":"NSE_EQ|INE726G01019",
    "INDIAN HOTELS":"NSE_EQ|INE053A01029",
    "INDIGO":"NSE_EQ|INE646L01027",
    "INFO EDGE":"NSE_EQ|INE663F01024",
    "IOC":"NSE_EQ|INE242A01010",
    "JINDAL STEEL":"NSE_EQ|INE749A01030",
    "LTI MINDTREE":"NSE_EQ|INE214T01019",
    "LUPIN":"NSE_EQ|INE326A01037",
    "MARICO":"NSE_EQ|INE196A01026",
    "MAX FINANCIAL":"NSE_EQ|INE180A01020",
    "MPHASIS":"NSE_EQ|INE356A01018",
    "MRF":"NSE_EQ|INE883A01011",
    "NAUKRI":"NSE_EQ|INE663F01024",
    "OBEROI REALTY":"NSE_EQ|INE093I01010",
    "OIL INDIA":"NSE_EQ|INE274J01014",
    "PAGE INDUSTRIES":"NSE_EQ|INE761H01022",
    "PERSISTENT SYSTEMS":"NSE_EQ|INE262H01021",
    "PETRONET LNG":"NSE_EQ|INE347G01014",
    "PHOENIX MILLS":"NSE_EQ|INE211B01039",
    "PIDILITE":"NSE_EQ|INE318A01026",
    "POLYCAB":"NSE_EQ|INE455K01017",
    "PRAJ INDUSTRIES":"NSE_EQ|INE074A01025",
    "SIEMENS":"NSE_EQ|INE003A01024",
    "TORRENT PHARMA":"NSE_EQ|INE685A01028",
    "TVS MOTOR":"NSE_EQ|INE494B01023",
    "UNITED SPIRITS":"NSE_EQ|INE854D01024",
    "VEDANTA":"NSE_EQ|INE205A01025",
    "VOLTAS":"NSE_EQ|INE226A01021",
    "ZYDUS LIFESCIENCES":"NSE_EQ|INE010B01027",
}

SECTOR_MAP = {
    "RELIANCE": "Energy", "ONGC": "Energy", "BPCL": "Energy", "COAL INDIA": "Energy", "NTPC": "Energy", "POWER GRID": "Energy", "IOC": "Energy", "OIL INDIA": "Energy", "PETRONET LNG": "Energy", "VEDANTA": "Energy",
    "HDFC BANK": "Financials", "ICICI BANK": "Financials", "SBI": "Financials", "KOTAK BANK": "Financials", "AXIS BANK": "Financials", "INDUSIND BANK": "Financials", "BAJAJ FINANCE": "Financials", "BAJAJ FINSERV": "Financials", "HDFC LIFE": "Financials", "SBI LIFE": "Financials", "SHRIRAM FINANCE": "Financials", "BANDHAN BANK": "Financials", "BANK OF BARODA": "Financials", "ICICI LOMBARD": "Financials", "ICICI PRUDENTIAL": "Financials", "MAX FINANCIAL": "Financials",
    "TCS": "IT", "INFOSYS": "IT", "HCL TECH": "IT", "WIPRO": "IT", "TECH MAHINDRA": "IT", "LTI MINDTREE": "IT", "MPHASIS": "IT", "PERSISTENT SYSTEMS": "IT", "INFO EDGE": "IT", "NAUKRI": "IT",
    "ITC": "FMCG", "HINDUSTAN UNILEVER": "FMCG", "NESTLE INDIA": "FMCG", "TATA CONSUMER": "FMCG", "BRITANNIA": "FMCG", "GODREJ CONSUMER": "FMCG", "MARICO": "FMCG", "COLGATE PALMOLIVE": "FMCG", "UNITED SPIRITS": "FMCG",
    "L&T": "Industrials", "ADANI PORTS": "Industrials", "ADANI ENTERPRISES": "Industrials", "BHARAT ELECTRONICS": "Industrials", "ABB INDIA": "Industrials", "SIEMENS": "Industrials", "CUMMINS INDIA": "Industrials", "ASHOK LEYLAND": "Industrials", "POLYCAB": "Industrials", "HAVELLS INDIA": "Industrials", "VOLTAS": "Industrials",
    "M&M": "Auto", "MARUTI SUZUKI": "Auto", "BAJAJ AUTO": "Auto", "HERO MOTOCORP": "Auto", "EICHER MOTORS": "Auto", "TVS MOTOR": "Auto", "BOSCH": "Auto", "MRF": "Auto",
    "SUN PHARMA": "Health", "DR REDDYS LAB": "Health", "CIPLA": "Health", "APOLLO HOSPITALS": "Health", "LUPIN": "Health", "AUROBINDO PHARMA": "Health", "BIOCON": "Health", "TORRENT PHARMA": "Health", "ZYDUS LIFESCIENCES": "Health",
    "TATA STEEL": "Materials", "JSW STEEL": "Materials", "HINDALCO": "Materials", "ULTRATECH CEMENT": "Materials", "GRASIM": "Materials", "ASIAN PAINTS": "Materials", "AMBUJA CEMENTS": "Materials", "BERGER PAINTS": "Materials", "PIDILITE": "Materials", "JINDAL STEEL": "Materials",
    "BHARTI AIRTEL": "Telecom",
    "TITAN": "Consumer Discretionary", "TRENT": "Consumer Discretionary", "INDIGO": "Consumer Discretionary", "INDIAN HOTELS": "Consumer Discretionary", "PAGE INDUSTRIES": "Consumer Discretionary",
    "DLF": "Real Estate", "GODREJ PROPERTIES": "Real Estate", "OBEROI REALTY": "Real Estate", "PHOENIX MILLS": "Real Estate",
    "PRAJ INDUSTRIES": "Industrials",
}

MARKET_DRIVERS = {
    "NIFTY_50": "NSE_INDEX|Nifty 50",
    "INDIA_VIX": "NSE_INDEX|India VIX"
}
INTERVAL = "day"
TARGET_HORIZON = 10
FETCH_YEARS = 3

def add_factors(df: pd.DataFrame, is_index=False) -> pd.DataFrame:
    df = df.copy()
    # 1. Trend (Distance from EMAs)
    df["ema_50"] = ta.ema(df["close"], length=50)
    df["ema_200"] = ta.ema(df["close"], length=200)
    df["ema_50_dist"] = (df["close"] / df["ema_50"]) - 1.0
    df["ema_200_dist"] = (df["close"] / df["ema_200"]) - 1.0
    
    # 2. Momentum
    df["rsi"] = ta.rsi(df["close"], length=14) / 100.0
    df["mom_10d"] = df["close"].pct_change(periods=10)
    df["mom_30d"] = df["close"].pct_change(periods=30)
    # NEW: Momentum acceleration (2nd derivative of momentum)
    df["mom_accel"] = df["mom_10d"] - df["mom_10d"].shift(5)
    
    # 3. Volatility
    df["natr"] = ta.natr(df["high"], df["low"], df["close"], length=14)
    
    # 4. MACD
    macd = ta.macd(df["close"])
    if macd is not None and "MACD_12_26_9" in macd.columns:
        df["macd"] = macd["MACD_12_26_9"] / df["close"]
        df["macd_sig"] = macd["MACDs_12_26_9"] / df["close"]
        df["macd_hist"] = macd["MACDh_12_26_9"] / df["close"]
    
    # 5. Bollinger Bands
    bbands = ta.bbands(df["close"], length=20, std=2)
    if bbands is not None and "BBU_20_2.0_2.0" in bbands.columns:
        df["bb_upper_dist"] = (bbands["BBU_20_2.0_2.0"] / df["close"]) - 1.0
        df["bb_lower_dist"] = (bbands["BBL_20_2.0_2.0"] / df["close"]) - 1.0
    
    # 6. Volume & Price Action
    vol_mean = df["volume"].rolling(20).mean()
    df["v_rel"] = (df["volume"] / vol_mean.replace(0, np.nan)).fillna(0)
    df["body_pct"] = (df["close"] - df["open"]).abs() / (df["high"] - df["low"]).replace(0, 0.001)
    df["upper_shadow"] = (df["high"] - df[["open", "close"]].max(axis=1)) / (df["high"] - df["low"]).replace(0, 0.001)

    if not is_index:
        # NEW: 52-week high proximity (strong momentum signal)
        df["high_52w"] = df["high"].rolling(252, min_periods=50).max()
        df["prox_52w_high"] = df["close"] / df["high_52w"].replace(0, np.nan)
        df["prox_52w_high"] = df["prox_52w_high"].fillna(1.0)

        # NEW: Relative Volume Strength vs 50-day avg (institutional interest proxy)
        vol_50d = df["volume"].rolling(50, min_periods=10).mean()
        df["rvs_50d"] = (df["volume"] / vol_50d.replace(0, np.nan)).fillna(1.0)

    # 7. Target: 10-day Forward Return
    df["target"] = df["close"].shift(-TARGET_HORIZON) / df["close"] - 1.0
    
    return df

def calculate_market_mood(ts=None):
    nifty_path = "data_daily/NIFTY_50.pkl"
    vix_path = "data_daily/INDIA_VIX.pkl"
    
    if not os.path.exists(nifty_path): return 50
    nifty_df = pd.read_pickle(nifty_path)
    nifty_df.index = pd.to_datetime(nifty_df.index).tz_localize(None).normalize()
    
    if ts is None: ts = nifty_df.index[-1]
    else: ts = pd.to_datetime(ts).tz_localize(None).normalize()
    
    if ts not in nifty_df.index:
        prev_idx = nifty_df.index[nifty_df.index <= ts]
        if len(prev_idx) == 0: return 50
        ts = prev_idx[-1]
        
    ema_125 = nifty_df["close"].ewm(span=125, adjust=False).mean()
    mom = (nifty_df.loc[ts, "close"] / ema_125.loc[ts] - 1.0) * 100
    mom_score = np.clip((mom + 5) * 10, 0, 100)
    rsi = ta.rsi(nifty_df["close"], length=14).loc[ts]
    
    # Process VIX
    vix_score = 50 # Neutral default
    if os.path.exists(vix_path):
        vix_df = pd.read_pickle(vix_path)
        vix_df.index = pd.to_datetime(vix_df.index).tz_localize(None).normalize()
        if ts in vix_df.index:
            vix_close = vix_df.loc[ts, "close"]
            # A VIX > 20 indicates high fear (lower mood score)
            # A VIX < 12 indicates complacency (higher mood score, could be bad if too high)
            # We map VIX [10, 25] inversely to score [100, 0]
            vix_score = 100 - np.clip((vix_close - 10) / 15 * 100, 0, 100)
            
    breadth_count = 0; available_stocks = 0
    for name in NIFTY_50.keys():
        path = f"data_daily/{name}.pkl"
        if os.path.exists(path):
            sdf = pd.read_pickle(path); sdf.index = pd.to_datetime(sdf.index).tz_localize(None).normalize()
            if ts in sdf.index:
                available_stocks += 1
                ema_50 = sdf["close"].ewm(span=50, adjust=False).mean().loc[ts]
                if sdf.loc[ts, "close"] > ema_50: breadth_count += 1
                
    breadth_score = (breadth_count / available_stocks * 100) if available_stocks > 0 else 50
    
    # New weights: 40% Breadth, 20% Momentum, 20% RSI, 20% VIX
    return (mom_score * 0.20) + (breadth_score * 0.40) + (rsi * 0.20) + (vix_score * 0.20)

def fetch_historical_data(force=False, use_yf=True):
    import yfinance as yf
    api_instance = upstox_client.HistoryApi()
    if not os.path.exists("data_daily"): os.makedirs("data_daily")
    for name, token in {**NIFTY_50, **MARKET_DRIVERS}.items():
        path = f"data_daily/{name}.pkl"
        if not force and os.path.exists(path): continue
        try:
            if use_yf and name in NIFTY_50:
                print(f"Fetching {name} from yfinance (Adjusted)...")
                # Specific overrides for Nifty 50 tickers
                overrides = {
                    "ADANI ENTERPRISES": "ADANIENT.NS",
                    "ADANI PORTS": "ADANIPORTS.NS",
                    "APOLLO HOSPITALS": "APOLLOHOSP.NS",
                    "ASIAN PAINTS": "ASIANPAINT.NS",
                    "AXIS BANK": "AXISBANK.NS",
                    "BAJAJ AUTO": "BAJAJ-AUTO.NS",
                    "BAJAJ FINANCE": "BAJFINANCE.NS",
                    "BAJAJ FINSERV": "BAJAJFINSV.NS",
                    "BHARAT ELECTRONICS": "BEL.NS",
                    "BHARTI AIRTEL": "BHARTIARTL.NS",
                    "COAL INDIA": "COALINDIA.NS",
                    "DR REDDYS LAB": "DRREDDY.NS",
                    "EICHER MOTORS": "EICHERMOT.NS",
                    "HCL TECH": "HCLTECH.NS",
                    "HDFC BANK": "HDFCBANK.NS",
                    "HDFC LIFE": "HDFCLIFE.NS",
                    "HERO MOTOCORP": "HEROMOTOCO.NS",
                    "HINDALCO": "HINDALCO.NS",
                    "HINDUSTAN UNILEVER": "HINDUNILVR.NS",
                    "ICICI BANK": "ICICIBANK.NS",
                    "INDUSIND BANK": "INDUSINDBK.NS",
                    "INFOSYS": "INFY.NS",
                    "JSW STEEL": "JSWSTEEL.NS",
                    "KOTAK BANK": "KOTAKBANK.NS",
                    "L&T": "LT.NS",
                    "M&M": "M&M.NS",
                    "MARUTI SUZUKI": "MARUTI.NS",
                    "NESTLE INDIA": "NESTLEIND.NS",
                    "POWER GRID": "POWERGRID.NS",
                    "RELIANCE": "RELIANCE.NS",
                    "SBI": "SBIN.NS",
                    "SBI LIFE": "SBILIFE.NS",
                    "SHRIRAM FINANCE": "SHRIRAMFIN.NS",
                    "SUN PHARMA": "SUNPHARMA.NS",
                    "TATA CONSUMER": "TATACONSUM.NS",
                    "TATA STEEL": "TATASTEEL.NS",
                    "TECH MAHINDRA": "TECHM.NS",
                    "ULTRATECH CEMENT": "ULTRACEMCO.NS"
                }
                
                yf_ticker = overrides.get(name, name.replace(" ", "") + ".NS")
                
                df_yf = yf.download(yf_ticker, period=f"{FETCH_YEARS}y", interval="1d", auto_adjust=True)
                if df_yf.empty:
                    # Fallback to Upstox if yf fails
                    print(f"  yfinance failed for {name}, falling back to Upstox.")
                    to_date = datetime.today().strftime("%Y-%m-%d")
                    from_date = (datetime.today() - timedelta(days=365 * FETCH_YEARS)).strftime("%Y-%m-%d")
                    api_response = api_instance.get_historical_candle_data1(token, INTERVAL, to_date, from_date, "2.0")
                    prices = api_response.to_dict()["data"]["candles"]
                    df = pd.DataFrame(prices, columns=["timestamp", "open", "high", "low", "close", "volume", "open_interest"])
                else:
                    # Map yf columns to our format
                    # yfinance returns MultiIndex if multiple tickers, but here it's single
                    df = df_yf.reset_index()
                    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
                    df.rename(columns={"Date": "timestamp", "Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"}, inplace=True)
                    df["open_interest"] = 0
            else:
                to_date = datetime.today().strftime("%Y-%m-%d")
                from_date = (datetime.today() - timedelta(days=365 * FETCH_YEARS)).strftime("%Y-%m-%d")
                api_response = api_instance.get_historical_candle_data1(token, INTERVAL, to_date, from_date, "2.0")
                prices = api_response.to_dict()["data"]["candles"]
                df = pd.DataFrame(prices, columns=["timestamp", "open", "high", "low", "close", "volume", "open_interest"])

            df["timestamp"] = pd.to_datetime(df["timestamp"]); df = df.sort_values(by="timestamp").set_index("timestamp")
            df = add_factors(df, is_index=(name in MARKET_DRIVERS))
            df.to_pickle(path)
            print(f"Saved {name} (Length: {len(df)})")
            time.sleep(0.1)
        except Exception as e: print(f"Error {name}: {e}")

def prepare_swing_data():
    nifty_path = "data_daily/NIFTY_50.pkl"
    if not os.path.exists(nifty_path): return None, []
    nifty = pd.read_pickle(nifty_path)[["close", "mom_10d"]].rename(columns={"close":"nifty_close", "mom_10d":"nifty_mom"})
    nifty.index = pd.to_datetime(nifty.index).tz_localize(None).normalize()
    all_stocks = []
    for name in NIFTY_50.keys():
        path = f"data_daily/{name}.pkl"
        if not os.path.exists(path): continue
        df = pd.read_pickle(path); df.index = pd.to_datetime(df.index).tz_localize(None).normalize(); df["ticker"] = name
        df = df.join(nifty["nifty_mom"], how="left")
        
        sector = SECTOR_MAP.get(name, "Other")
        df["sector"] = sector
        df[f"sector_{sector}"] = 1
        
        all_stocks.append(df)
    if not all_stocks: return None, []
    big_df = pd.concat(all_stocks).sort_index().fillna(0) # Fill NaN in sector columns with 0
    
    # Calculate Sector Momentum
    if "mom_10d" in big_df.columns:
        sector_mom = big_df.groupby([big_df.index, "sector"])["mom_10d"].mean().reset_index()
        sector_mom.rename(columns={"mom_10d": "sector_mom_10d"}, inplace=True)
        big_df = big_df.reset_index().merge(sector_mom, on=["timestamp", "sector"], how="left").set_index("timestamp")
        
    sector_cols = [col for col in big_df.columns if col.startswith("sector_") and col != "sector_mom_10d"]
    base_features = ["ema_50_dist", "ema_200_dist", "rsi", "mom_10d", "mom_30d", "natr", "nifty_mom", "macd", "macd_sig", "macd_hist", "bb_upper_dist", "bb_lower_dist", "v_rel", "body_pct", "upper_shadow", "mom_accel", "prox_52w_high", "rvs_50d"]
    
    if "sector_mom_10d" in big_df.columns:
        base_features.append("sector_mom_10d")
        
    rel_features = []
    for feat in base_features:
        if feat in big_df.columns and feat != "nifty_mom":
            # Relative to the entire Nifty 50
            big_df[f"{feat}_rel"] = big_df.groupby(level=0)[feat].transform(lambda x: x - x.mean())
            rel_features.append(f"{feat}_rel")
            
            # Relative to the specific Sector
            big_df[f"{feat}_sec_rel"] = big_df.groupby([big_df.index, "sector"])[feat].transform(lambda x: x - x.mean())
            rel_features.append(f"{feat}_sec_rel")
    big_df["target_rel"] = big_df.groupby(level=0)["target"].transform(lambda x: x - x.mean())
    # Drop rows missing features. target_rel can be missing for recent days.
    big_df = big_df.dropna(subset=rel_features)
    final_features = [f for f in big_df.columns if ("_rel" in f and f != "target_rel") or f in base_features] + sector_cols
    return big_df, final_features

def train_swing_model(optimize=False):
    df, features = prepare_swing_data()
    if df is None or df.empty: return
    # Only use rows where target_rel exists for training
    train_data = df.dropna(subset=["target_rel"])
    timestamps = train_data.index.unique().sort_values(); split_idx = int(len(timestamps) * 0.8)
    train_ts, test_ts = timestamps[:split_idx - TARGET_HORIZON], timestamps[split_idx:]
    train_df, test_df = train_data.loc[train_ts].copy(), train_data.loc[test_ts].copy()
    train_df["target_rel"] *= 200.0; test_df["target_rel"] *= 200.0
    for f in features + ["target_rel"]:
        q_low, q_high = train_df[f].quantile(0.01), train_df[f].quantile(0.99)
        train_df[f] = train_df[f].clip(q_low, q_high); test_df[f] = test_df[f].clip(q_low, q_high)
    if optimize:
        from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
        param_grid = {"max_depth": [3, 4, 5, 6, 8], "learning_rate": [0.01, 0.02, 0.03, 0.05], "n_estimators": [500, 1000], "subsample": [0.8, 0.9], "colsample_bytree": [0.8, 0.9], "gamma": [0, 0.1, 0.5], "min_child_weight": [1, 3, 5]}
        search = RandomizedSearchCV(xgb.XGBRegressor(tree_method="hist", random_state=42, base_score=0), param_distributions=param_grid, n_iter=30, cv=TimeSeriesSplit(n_splits=5), scoring="neg_mean_squared_error", verbose=1, random_state=42, n_jobs=-1)
        search.fit(train_df[features], train_df["target_rel"]); model = search.best_estimator_; print(f"Best Params: {search.best_params_}")
    else:
        model = xgb.XGBRegressor(n_estimators=1000, max_depth=6, learning_rate=0.03, subsample=0.8, colsample_bytree=0.8, tree_method="hist", random_state=42, base_score=0, early_stopping_rounds=50)
        model.fit(train_df[features], train_df["target_rel"], eval_set=[(test_df[features], test_df["target_rel"])], verbose=100)
    model.save_model("xgb_swing_ranker.json"); joblib.dump(features, "swing_features.pkl"); print("Stable Model saved.")

def train_swing_model_ranker(optimize=False):
    print("Training XGBRanker Model...")
    df, features = prepare_swing_data()
    if df is None or df.empty: return
    train_data = df.dropna(subset=["target_rel"]).sort_index()
    timestamps = train_data.index.unique().sort_values(); split_idx = int(len(timestamps) * 0.8)
    train_ts, test_ts = timestamps[:split_idx - TARGET_HORIZON], timestamps[split_idx:]
    
    # Downsample training data to reduce autocorrelation (every 5th day)
    downsampled_train_ts = train_ts[::5]
    train_df = train_data.loc[downsampled_train_ts].copy()
    
    # Keep full test set to evaluate real daily performance
    test_df = train_data.loc[test_ts].copy()
    
    # We don't scale the target_rel because ranker only cares about the order, 
    # but we will clip the features to remove outliers
    for f in features:
        q_low, q_high = train_df[f].quantile(0.01), train_df[f].quantile(0.99)
        train_df[f] = train_df[f].clip(q_low, q_high); test_df[f] = test_df[f].clip(q_low, q_high)
        
    # XGBRanker requires integer relevance degrees (e.g., 0 to 4)
    # We convert the continuous target_rel into 5 quintiles (0=worst, 4=best) per day
    train_df["target_rank"] = train_df.groupby(level=0)["target_rel"].transform(lambda x: pd.qcut(x.rank(method='first'), q=5, labels=False)).astype(int)
    test_df["target_rank"] = test_df.groupby(level=0)["target_rel"].transform(lambda x: pd.qcut(x.rank(method='first'), q=5, labels=False)).astype(int)

    train_qid = train_df.index.factorize()[0]
    test_qid = test_df.index.factorize()[0]
    
    if optimize:
        print("Optimizing XGBRanker Hyperparameters...")
        # For ranker, we must use a custom CV loop because sklearn's RandomizedSearchCV 
        # doesn't natively handle 'qid' groupings easily with TimeSeriesSplit
        from sklearn.model_selection import ParameterSampler
        import scipy.stats as stats
        
        param_distributions = {
            "max_depth": [3, 4, 5, 6, 8], 
            "learning_rate": [0.01, 0.02, 0.05, 0.1], 
            "n_estimators": [300, 500, 800], 
            "subsample": [0.7, 0.8, 0.9], 
            "colsample_bytree": [0.7, 0.8, 0.9],
            "min_child_weight": [1, 3, 5]
        }
        
        best_score = -np.inf
        best_params = {}
        
        # Simple hold-out validation for random search (last 20% of train set)
        opt_split_idx = int(len(downsampled_train_ts) * 0.8)
        opt_train_ts, opt_val_ts = downsampled_train_ts[:opt_split_idx - TARGET_HORIZON], downsampled_train_ts[opt_split_idx:]
        opt_train_df, opt_val_df = train_df.loc[opt_train_ts], train_df.loc[opt_val_ts]
        opt_train_qid = opt_train_df.index.factorize()[0]
        opt_val_qid = opt_val_df.index.factorize()[0]

        sampler = ParameterSampler(param_distributions, n_iter=15, random_state=42)
        
        for i, params in enumerate(sampler):
            print(f"Trial {i+1}/15: {params}")
            temp_model = xgb.XGBRanker(**params, tree_method="hist", random_state=42, objective='rank:pairwise', early_stopping_rounds=30)
            
            temp_model.fit(
                opt_train_df[features], opt_train_df["target_rank"], qid=opt_train_qid,
                eval_set=[(opt_val_df[features], opt_val_df["target_rank"])], eval_qid=[opt_val_qid],
                verbose=False
            )
            
            # XGBoost stores the best score in best_score
            score = temp_model.best_score
            if score > best_score:
                best_score = score
                best_params = params
                print(f"  New Best Score: {best_score:.4f}")
                
        print(f"Optimization Complete. Best Params: {best_params}")
        
        model = xgb.XGBRanker(**best_params, tree_method="hist", random_state=42, objective='rank:pairwise', early_stopping_rounds=50)
    else:
        model = xgb.XGBRanker(
            n_estimators=1000, 
            max_depth=6, 
            learning_rate=0.03, 
            subsample=0.8, 
            colsample_bytree=0.8, 
            tree_method="hist", 
            random_state=42, 
            objective='rank:pairwise',
            early_stopping_rounds=50
        )
    
    model.fit(
        train_df[features], 
        train_df["target_rank"], 
        qid=train_qid,
        eval_set=[(test_df[features], test_df["target_rank"])], 
        eval_qid=[test_qid],
        verbose=100
    )
    
    model.save_model("xgb_swing_ranker_v2.json")
    joblib.dump(features, "swing_features_v2.pkl")
    print("Ranker Model saved as xgb_swing_ranker_v2.json")

def backtest_backtrader():
    print("Error: backtrader is not installed. Use 'backtest' instead.")
    print("Install with: pip install backtrader")

def backtest():
    # --- Strategy Preset ---
    MAX_POSITIONS = 10
    TP_ATR_MULT = 3.0
    SL_ATR_MULT = 1.5
    TS_ATR_MULT = 3.0
    
    df, _ = prepare_swing_data()
    features_reg = joblib.load("swing_features.pkl")
    features_rank = joblib.load("swing_features_v2.pkl")
    
    model_reg = xgb.XGBRegressor()
    model_reg.load_model("xgb_swing_ranker.json")
    
    model_rank = xgb.XGBRanker()
    model_rank.load_model("xgb_swing_ranker_v2.json")
    
    timestamps = df.index.unique().sort_values()
    
    # DYNAMIC START DATE (6 Months Ago)
    start_date = (pd.Timestamp.now() - pd.DateOffset(months=6)).tz_localize(None).normalize()
    test_ts = timestamps[timestamps >= start_date]
    
    initial_cap = 100000.0; capital = initial_cap; fee_rate = 0.0015; current_positions = {}
    REBALANCE_FREQ = 10; PRED_THRESHOLD_REG = 0.0
    
    nifty_df = pd.read_pickle("data_daily/NIFTY_50.pkl"); nifty_df.index = pd.to_datetime(nifty_df.index).tz_localize(None).normalize()
    nifty_df["ema_50"] = nifty_df["close"].ewm(span=50, adjust=False).mean()
    nifty_df["ema_200"] = nifty_df["close"].ewm(span=200, adjust=False).mean()
    # Reindex nifty_df to ensure it has all timestamps from the main dataframe
    nifty_df = nifty_df.reindex(timestamps).ffill()
    
    n_start_date = pd.Timestamp(test_ts[0]).tz_localize(None).normalize()
    n_end_date = pd.Timestamp(test_ts[-1]).tz_localize(None).normalize()
    
    n_start_price = nifty_df.loc[nifty_df.index <= n_start_date, "close"].iloc[-1]
    n_end_price = nifty_df.loc[nifty_df.index <= n_end_date, "close"].iloc[-1]
    nifty_return = (n_end_price - n_start_price) / n_start_price * 100
    
    equity_curve = []
    closed_trades = []
    
    print(f"Running Backtest... Period: {n_start_date.date()} to {n_end_date.date()}")
    print(f"Nifty 50 Return for this period: {nifty_return:.2f}%")
    
    for i in range(len(test_ts) - 1):
        ts, next_ts = test_ts[i], test_ts[i+1]
        current_data = df.loc[[ts]].copy().set_index("ticker"); next_day_data = df.loc[[next_ts]].copy().set_index("ticker")
        
        current_data["pred_reg"] = model_reg.predict(current_data[features_reg])
        current_data["pred_rank"] = model_rank.predict(current_data[features_rank])
        
        ts_norm = pd.Timestamp(ts).tz_localize(None).normalize()
        nifty_close = nifty_df.loc[ts_norm, "close"]
        nifty_ema200 = nifty_df.loc[ts_norm, "ema_200"]
        mood_score = calculate_market_mood(ts)
        
        if nifty_close > nifty_ema200 and mood_score > 50:
            regime = "BULL"
            current_max_pos = MAX_POSITIONS
            current_rebalance_freq = REBALANCE_FREQ
        elif nifty_close < nifty_ema200 and mood_score < 40:
            regime = "BEAR"
            current_max_pos = 0 # Stop new entries
            current_rebalance_freq = 5 # Faster exits in bear market
        else:
            regime = "NEUTRAL"
            current_max_pos = max(1, MAX_POSITIONS // 2)
            current_rebalance_freq = REBALANCE_FREQ
            
        market_uptrend = nifty_close > nifty_df.loc[ts_norm, "ema_50"]
        
        current_val = capital + sum(p["shares"] * current_data.loc[t, "close"] for t, p in current_positions.items() if t in current_data.index)
        equity_curve.append(current_val)

        for ticker in list(current_positions.keys()):
            if ticker in current_data.index:
                price = current_data.loc[ticker, "close"]
                high = current_data.loc[ticker, "high"] if "high" in current_data.columns else price
                pos = current_positions[ticker]
                pos["days_held"] += 1
                pos["highest_high"] = max(pos["highest_high"], high)
                
                rel_return = price / pos["entry_price"] - 1.0
                
                # PDF Finding: Profit Target (Scale Out 50% at 1:2 R/R)
                if not pos["scaled_out"] and price >= pos["entry_price"] + TP_ATR_MULT * pos["atr"]:
                    sell_shares = pos["shares"] * 0.5
                    pos["shares"] -= sell_shares
                    pos["scaled_out"] = True
                    exec_price = next_day_data.loc[ticker, "open"] if ticker in next_day_data.index else price
                    capital += sell_shares * exec_price * (1 - fee_rate)
                    closed_trades.append(exec_price / pos["entry_price"] - 1.0)
                
                # PDF Finding: Stop loss logic (Breakeven if scaled out, otherwise 1.5 ATR)
                stop_loss_price = pos["entry_price"] if pos["scaled_out"] else pos["entry_price"] - SL_ATR_MULT * pos["atr"]
                
                # PDF Finding: Trailing Stop logic (3 ATR Chandelier Exit from highest high)
                trailing_stop = pos["highest_high"] - TS_ATR_MULT * pos["atr"]
                
                actual_stop = max(stop_loss_price, trailing_stop)
                
                exit_reason = None
                if price < actual_stop:
                    exit_reason = "SL"
                elif pos["days_held"] >= 15 and rel_return < 0.01:
                    exit_reason = "TIME_EXIT"
                
                if exit_reason:
                    exit_price = next_day_data.loc[ticker, "open"] if ticker in next_day_data.index else price
                    final_return = exit_price / pos["entry_price"] - 1.0

                    exit_val = pos["shares"] * exit_price * (1 - fee_rate)
                    capital += exit_val
                    closed_trades.append(final_return)
                    print(f"{ts_norm.date()}, Exit {exit_reason} for {ticker} at {exit_price:.2f} (Return: {final_return*100:.2f}%)")
                    del current_positions[ticker]
        
        if i % current_rebalance_freq == 0:
            top_10 = current_data.sort_values("pred_rank", ascending=False).head(current_max_pos).index.tolist()
            print(f"Custom Rebalance {ts_norm.date()}: Regime={regime}, Mood={mood_score:.2f}")
            
            for ticker in list(current_positions.keys()):
                if ticker not in top_10 and ticker in next_day_data.index:
                    sell_price = next_day_data.loc[ticker, "open"]; pos = current_positions.pop(ticker)
                    rel_return = (sell_price / pos["entry_price"] - 1.0)
                        
                    capital += pos["shares"] * sell_price * (1 - fee_rate)
                    closed_trades.append(rel_return)
                    print(f"{ts_norm.date()}, Selling {ticker} at {sell_price} (Rebalance, Return: {rel_return*100:.2f}%)")
            
            if regime != "BEAR" and mood_score < 70 and current_max_pos > 0:
                targets = current_data[current_data["pred_reg"] > PRED_THRESHOLD_REG].sort_values("pred_rank", ascending=False).index.tolist()
                median_natr = current_data["natr"].median()
                
                # Build sector counts mapping
                sector_counts = {}
                for t in current_positions.keys():
                    sec = current_data.loc[t, "sector"] if t in current_data.index else "Other"
                    sector_counts[sec] = sector_counts.get(sec, 0) + 1
                
                for ticker in targets:
                    # PDF Finding: Trend Filter - Stock must be above 50-day EMA
                    if "ema_50" in current_data.columns and current_data.loc[ticker, "close"] < current_data.loc[ticker, "ema_50"]:
                        continue
                        
                    sec = current_data.loc[ticker, "sector"]
                    if sector_counts.get(sec, 0) >= 3: # Sector concentration limit
                        continue
                        
                    if len(current_positions) >= current_max_pos: break
                    if ticker not in current_positions and ticker in next_day_data.index:
                        buy_price = next_day_data.loc[ticker, "open"]
                        print(f"{ts_norm.date()}, Buying {ticker} at {buy_price} (Rank Score: {current_data.loc[ticker, 'pred_rank']:.4f}, Reg Score: {current_data.loc[ticker, 'pred_reg']:.4f})")
                        current_pos_val = sum(p["shares"] * next_day_data.loc[t, "open"] for t, p in current_positions.items() if t in next_day_data.index)
                        
                        # Base allocation scaled by inverse volatility (ATR)
                        base_alloc = (capital + current_pos_val) / MAX_POSITIONS # Uses fixed MAX_POSITIONS for stable allocation size
                        vol_scalar = median_natr / current_data.loc[ticker, "natr"] if current_data.loc[ticker, "natr"] > 0 else 1.0
                        alloc = base_alloc * np.clip(vol_scalar, 0.5, 2.0) # Clip to avoid extreme sizing
                        
                        buy_amt = min(capital, alloc)
                        if buy_amt > 1000:
                            shares = (buy_amt * (1 - fee_rate)) / buy_price
                            capital -= shares * buy_price * (1 + fee_rate)
                            
                            atr_val = buy_price * (current_data.loc[ticker, "natr"] / 100.0) if current_data.loc[ticker, "natr"] > 0 else buy_price * 0.02
                            current_positions[ticker] = {
                                "shares": shares, 
                                "entry_price": buy_price, 
                                "days_held": 0,
                                "highest_high": buy_price,
                                "atr": atr_val,
                                "scaled_out": False
                            }
        
        if i % 20 == 0: print(f"{pd.Timestamp(ts).date()}: Value = {current_val:.2f}, Positions = {len(current_positions)}")

    equity_curve = np.array(equity_curve)
    returns = np.diff(equity_curve) / equity_curve[:-1]
    sharpe = (np.mean(returns) / np.std(returns) * np.sqrt(252)) if np.std(returns) > 0 else 0
    peak = np.maximum.accumulate(equity_curve); drawdown = (equity_curve - peak) / peak; max_dd = np.min(drawdown) * 100
    total_return = (equity_curve[-1] / initial_cap - 1) * 100
    win_rate = (np.sum(np.array(closed_trades) > 0) / len(closed_trades) * 100) if closed_trades else 0
    
    print("\n" + "="*30 + "\n BACKTEST PERFORMANCE REPORT\n" + "="*30)
    print(f"Strategy Return:   {total_return:.2f}%")
    print(f"Nifty 50 Return:   {nifty_return:.2f}%")
    print(f"Alpha vs Nifty:    {total_return - nifty_return:.2f}%")
    print("-" * 30)
    print(f"Sharpe Ratio:      {sharpe:.2f}")
    print(f"Max Drawdown:      {max_dd:.2f}%")
    print(f"Win Rate:          {win_rate:.2f}% ({len(closed_trades)} trades)")
    if closed_trades:
        print(f"Avg Gain/Trade:    {np.mean(closed_trades)*100:.2f}%\nBest Trade:        {np.max(closed_trades)*100:.2f}%\nWorst Trade:       {np.min(closed_trades)*100:.2f}%")
    print("="*30)

if __name__ == "__main__":
    import sys
    force = "--force" in sys.argv
    if len(sys.argv) < 2: print("Usage: python algo_development_v8_swing.py [fetch|train|train_ranker|optimize|optimize_ranker|backtest|backtrader] [--force]")
    elif sys.argv[1] == "fetch": fetch_historical_data(force=force)
    elif sys.argv[1] == "train": train_swing_model(optimize=False)
    elif sys.argv[1] == "train_ranker": train_swing_model_ranker(optimize=False)
    elif sys.argv[1] == "optimize": train_swing_model(optimize=True)
    elif sys.argv[1] == "optimize_ranker": train_swing_model_ranker(optimize=True)
    elif sys.argv[1] == "backtest": backtest()
    elif sys.argv[1] == "backtrader": backtest_backtrader()
