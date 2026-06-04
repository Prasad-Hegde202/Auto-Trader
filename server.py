import upstox_client
from upstox_client.rest import ApiException
from functools import wraps

from kiteconnect import KiteConnect

import yfinance as yf
from apscheduler.schedulers.background import BackgroundScheduler
import pandas as pd
import numpy as np
import pandas_ta as ta
import joblib
import xgboost as xgb
import pytz
from datetime import datetime, timedelta
import os
import time
import threading
import secrets
import traceback
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import requests as http_requests
import xml.etree.ElementTree as ET
from html import unescape
from email.utils import parsedate_to_datetime
import re

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(override=True)

import firebase_admin
from firebase_admin import auth, credentials, firestore
from google.cloud.firestore_v1.base_query import FieldFilter

from flask import Flask, render_template, request, redirect, jsonify, session
from flask_session import Session
from flask_socketio import SocketIO, emit

# --- Configuration ---
# Removed global DRY_RUN. It is now a per-user setting in Firebase.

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

MARKET_DRIVERS = {
    "NIFTY_50": "NSE_INDEX|Nifty 50",
    "SENSEX": "BSE_INDEX|SENSEX",
    "INDIA_VIX": "NSE_INDEX|India VIX"
}

SECTOR_MAP = {
    "RELIANCE": "Energy", "ONGC": "Energy", "BPCL": "Energy", "COAL INDIA": "Energy", "NTPC": "Energy", "POWER GRID": "Energy", "IOC": "Energy", "OIL INDIA": "Energy", "PETRONET LNG": "Energy", "VEDANTA": "Energy",
    "HDFC BANK": "Financials", "ICICI BANK": "Financials", "SBI": "Financials", "KOTAK BANK": "Financials", "AXIS BANK": "Financials", "INDUSIND BANK": "Financials", "BAJAJ FINANCE": "Financials", "BAJAJ FINSERV": "Financials", "HDFC LIFE": "Financials", "SBI LIFE": "Financials", "SHRIRAM FINANCE": "Financials", "BANDHAN BANK": "Financials", "BANK OF BARODA": "Financials", "ICICI LOMBARD": "Financials", "ICICI PRUDENTIAL": "Financials", "MAX FINANCIAL": "Financials",
    "TCS": "IT", "INFOSYS": "IT", "HCL TECH": "IT", "WIPRO": "IT", "TECH MAHINDRA": "IT", "LTI MINDTREE": "IT", "MPHASIS": "IT", "PERSISTENT SYSTEMS": "IT", "INFO EDGE": "IT",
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

# --- Strategy Parameters (Optimized v2) ---
REBALANCE_FREQ = 10
STOP_LOSS_ATR_MULT = 1.5
TP_ATR_MULT = 3.0
TRAILING_STOP_ATR_MULT = 3.0
MAX_POSITIONS = 10
PRED_THRESHOLD = 0.0 # From backtest

# --- Global State ---
active_users = {} # {uid: {"token": T, "thread": TH, "active": B, "portfolio": P}}
upstox_data_token = None  # Global Upstox token for market data (persists across sessions)

# --- Caching and Market Hours ---
cached_index_data = None
cached_graph_data = None
cached_mood_data = None

def is_market_open():
    tz = pytz.timezone('Asia/Kolkata')
    now = datetime.now(tz)
    # Monday = 0, Sunday = 6
    if now.weekday() >= 5: 
        return False
    market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
    return market_open <= now <= market_close

def get_upstox_index_data(token, access_token=None):
    if not access_token:
        return "Login Req", 0
    try:
        # 1. Get real-time LTP using MarketQuoteApi for maximum accuracy
        cfg = upstox_client.Configuration()
        cfg.access_token = access_token
        api_client = upstox_client.ApiClient(cfg)
        quote_api = upstox_client.MarketQuoteApi(api_client)

        # Try the original token first
        try:
            quote_resp = quote_api.ltp(token, "2.0")
        except Exception as e:
            print(f"Initial LTP call failed for {token}: {e}")
            # Try alternative token format
            alt_token = token.upper() if "Nifty" in token or "VIX" in token else token
            quote_resp = quote_api.ltp(alt_token, "2.0")

        # Upstox returns keys with Pipe replaced by Colon in some responses
        if not quote_resp.data:
            print(f"No data in quote response for {token}")
            return "N/A", 0

        latest_ltp = next(iter(quote_resp.data.values())).last_price

        # 2. Get Previous Close from Historical Data (Daily candles)
        history_api = upstox_client.HistoryApi(api_client)
        to_date = datetime.today().strftime("%Y-%m-%d")
        # Go back enough days to ensure we get at least one trading day (weekends/holidays)
        from_date = (datetime.today() - timedelta(days=10)).strftime("%Y-%m-%d")

        try:
            h_resp = history_api.get_historical_candle_data1(token, "day", to_date, from_date, "2.0")
            h_candles = h_resp.to_dict()["data"]["candles"]
        except Exception as e:
            print(f"Historical data fetch failed for {token}: {e}")
            # Try alternative token format
            try:
                alt_token = token.upper() if "Nifty" in token or "VIX" in token else token
                h_resp = history_api.get_historical_candle_data1(alt_token, "day", to_date, from_date, "2.0")
                h_candles = h_resp.to_dict()["data"]["candles"]
            except Exception as e2:
                print(f"Alternative historical data fetch also failed for {token}: {e2}")
                return round(latest_ltp, 2), 0

        if not h_candles:
            print(f"No historical candles for {token}")
            return round(latest_ltp, 2), 0

        df_h = pd.DataFrame(h_candles, columns=["timestamp", "open", "high", "low", "close", "volume", "open_interest"])
        df_h["timestamp"] = pd.to_datetime(df_h["timestamp"])
        df_h = df_h.sort_values("timestamp")

        # Current local date
        tz = pytz.timezone('Asia/Kolkata')
        today_date = datetime.now(tz).date()

        # Yesterday's close (the last candle before today)
        df_prev = df_h[df_h["timestamp"].dt.date < today_date]

        if df_prev.empty:
            # If no previous days in the 10-day window (unlikely), use the first available
            prev_close = df_h.iloc[0]["close"]
        else:
            prev_close = df_prev.iloc[-1]["close"]

        pct = round(((latest_ltp - prev_close) / prev_close) * 100, 2)
        return round(latest_ltp, 2), pct
    except Exception as e:
        print(f"Upstox Index Fetch Error ({token}): {e}")
        return "Error", 0

# --- Classes ---

class UserHandler:
    def __init__(self, db):
        self.db = db

    def check_if_user_exists(self, uid):
        doc_ref = self.db.collection("Users")
        data = doc_ref.where(filter=FieldFilter("uid", "==", uid)).get()
        return any(doc.exists for doc in data)
    
    def add_user_to_database(self, user_name, user_email, user_id):
        if not self.check_if_user_exists(user_id):
            doc_ref = self.db.collection("Users").document(user_id)
            doc_ref.set({
                "username": user_name, 
                "email": user_email, 
                "uid": user_id, 
                "created_at": datetime.now(),
                "max_daily_approvals": 5,
                "daily_approvals_used": 0,
                "last_approval_date": ""
            })

class AuthHandler:
    def __init__(self, code, redirect_uri):
        self.code = code
        self.redirect_uri = redirect_uri
        self.api_version = "2.0"
        self.client_id = os.environ.get("UPSTOX_CLIENT_ID")
        self.client_secret = os.environ.get("UPSTOX_CLIENT_SECRET") 

    def get_token(self):
        api_instance = upstox_client.LoginApi()
        try:
            return api_instance.token(
                self.api_version, 
                code=self.code, 
                client_id=self.client_id, 
                client_secret=self.client_secret, 
                redirect_uri=self.redirect_uri, 
                grant_type="authorization_code"
            )
        except ApiException as e:
            print(f"Auth Error: {e}")
            return None

class SwingTrader:
    def __init__(self, access_token, uid, db):
        self.access_token = access_token
        self.uid = uid
        self.db = db
        self.history_api = None
        self.portfolio_api = None
        self.order_api = None
        
        if access_token:
            self.api_config = upstox_client.Configuration()
            self.api_config.access_token = access_token
            self.api_client = upstox_client.ApiClient(self.api_config)
            self.history_api = upstox_client.HistoryApi(self.api_client)
            self.portfolio_api = upstox_client.PortfolioApi(self.api_client)
            self.order_api = upstox_client.OrderApi(self.api_client)
        
        self.model = xgb.XGBRanker()
        self.features = []
        self.load_model()

    def load_model(self):
        if os.path.exists("xgb_swing_ranker_v2.json"):
            self.model.load_model("xgb_swing_ranker_v2.json")
            self.features = joblib.load("swing_features_v2.pkl")
            print(f"Swing Model v2 Loaded for User {self.uid}")
        else:
            print("Model v2 not found! Run algo_development_v8_swing.py train_ranker first.")

    def sync_portfolio(self):
        """Syncs local portfolio with real Upstox holdings."""
        if not self.portfolio_api:
            print(f"No broker connected for {self.uid}, skipping portfolio sync.")
            return {}
        try:
            holdings = self.portfolio_api.get_holdings("2.0").data
            portfolio_map = {}
            for h in holdings:
                ticker = next((name for name, token in NIFTY_50.items() if token == h.instrument_token), None)
                if ticker:
                    portfolio_map[ticker] = {
                        "shares": float(h.quantity),
                        "entry_price": float(h.average_price),
                        "entry_date": datetime.now(),
                        "token": h.instrument_token,
                        "atr": float(h.average_price) * 0.03, # Default 3% ATR if not known
                        "highest_high": float(h.last_price if h.last_price else h.average_price),
                        "scaled_out": False
                    }
            return portfolio_map
        except Exception as e:
            print(f"Portfolio Sync Error for {self.uid}: {e}")
            return {}

    def place_market_order(self, ticker, quantity, transaction_type, price=None, realized_pnl=None):
        """Places a real market order on Upstox (or simulates if DRY_RUN is True)."""
        try:
            token = NIFTY_50.get(ticker)
            if not token: return False
            
            order_id = "DRY_RUN_ID_" + str(int(time.time()))
            
            user_doc = self.db.collection("Users").document(self.uid).get()
            is_dry_run = user_doc.to_dict().get("dry_run", True) if (user_doc.exists and user_doc.to_dict() is not None) else True
            
            if not is_dry_run:
                body = upstox_client.PlaceOrderV3Request(
                    quantity=int(quantity),
                    product="D", # Delivery
                    validity="DAY",
                    price=0.0,
                    order_type="MARKET",
                    transaction_type=transaction_type,
                    instrument_token=token,
                    disclosed_quantity=0,
                    trigger_price=0.0,
                    is_amo=not is_market_open()
                )
                api_response = self.order_api.place_order(body)
                order_id = api_response.data.order_id
            else:
                print(f"[DRY RUN] {transaction_type} {quantity} shares of {ticker}")

            # Log to Firebase
            trade_data = {
                "ticker": ticker,
                "quantity": quantity,
                "type": transaction_type,
                "order_id": order_id,
                "timestamp": datetime.now(),
                "status": "DRY_RUN" if is_dry_run else "PLACED"
            }
            if price is not None:
                trade_data["price"] = float(price)
            if realized_pnl is not None:
                trade_data["realized_pnl"] = float(realized_pnl)

            self.db.collection("Users").document(self.uid).collection("Trades").add(trade_data)
            return True
        except Exception as e:
            print(f"Order Error for {ticker}: {e}")
            return False

    def fetch_data(self, ticker, days=250):
        try:
            df = yf.download(ticker, period=f"{days}d", interval="1d", progress=False)
            if df.empty: return None

            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.droplevel(1)
            df.columns = df.columns.str.lower()

            # Feature calculation matching algo_v8
            df["ema_50"] = ta.ema(df["close"], length=50)
            df["ema_200"] = ta.ema(df["close"], length=200)
            df["ema_50_dist"] = (df["close"] / df["ema_50"]) - 1.0
            df["ema_200_dist"] = (df["close"] / df["ema_200"]) - 1.0
            
            df["rsi"] = ta.rsi(df["close"], length=14) / 100.0
            df["mom_10d"] = df["close"].pct_change(periods=10)
            df["mom_30d"] = df["close"].pct_change(periods=30)
            df["mom_accel"] = df["mom_10d"] - df["mom_10d"].shift(5)
            df["natr"] = ta.natr(df["high"], df["low"], df["close"], length=14)
            
            macd = ta.macd(df["close"])
            if macd is not None and "MACD_12_26_9" in macd.columns:
                df["macd"] = macd["MACD_12_26_9"] / df["close"]
                df["macd_sig"] = macd["MACDs_12_26_9"] / df["close"]
                df["macd_hist"] = macd["MACDh_12_26_9"] / df["close"]
            
            # FIX: corrected BBand column name (was BBU_20_2.0 → BBU_20_2.0_2.0)
            bbands = ta.bbands(df["close"], length=20, std=2)
            if bbands is not None:
                bbu_col = next((c for c in bbands.columns if c.startswith("BBU")), None)
                bbl_col = next((c for c in bbands.columns if c.startswith("BBL")), None)
                if bbu_col and bbl_col:
                    df["bb_upper_dist"] = (bbands[bbu_col] / df["close"]) - 1.0
                    df["bb_lower_dist"] = (bbands[bbl_col] / df["close"]) - 1.0
            
            vol_mean = df["volume"].rolling(20).mean()
            df["v_rel"] = (df["volume"] / vol_mean.replace(0, np.nan)).fillna(0)
            df["body_pct"] = (df["close"] - df["open"]).abs() / (df["high"] - df["low"]).replace(0, 0.001)
            df["upper_shadow"] = (df["high"] - df[["open", "close"]].max(axis=1)) / (df["high"] - df["low"]).replace(0, 0.001)
            
            df["high_52w"] = df["high"].rolling(252, min_periods=50).max()
            df["prox_52w_high"] = (df["close"] / df["high_52w"].replace(0, np.nan)).fillna(1.0)
            vol_50d = df["volume"].rolling(50, min_periods=10).mean()
            df["rvs_50d"] = (df["volume"] / vol_50d.replace(0, np.nan)).fillna(1.0)
            
            return df
        except Exception as e:
            # FIX: was referencing undefined 'token', changed to 'ticker'
            print(f"Fetch Error ({ticker}): {e}")
            return None

    # yfinance ticker overrides (name → yfinance symbol)
    YF_OVERRIDES = {
        # Core Nifty 50
        "ADANI ENTERPRISES": "ADANIENT.NS", "ADANI PORTS": "ADANIPORTS.NS",
        "APOLLO HOSPITALS": "APOLLOHOSP.NS", "ASIAN PAINTS": "ASIANPAINT.NS",
        "AXIS BANK": "AXISBANK.NS", "BAJAJ AUTO": "BAJAJ-AUTO.NS",
        "BAJAJ FINANCE": "BAJFINANCE.NS", "BAJAJ FINSERV": "BAJAJFINSV.NS",
        "BHARAT ELECTRONICS": "BEL.NS", "BHARTI AIRTEL": "BHARTIARTL.NS",
        "BPCL": "BPCL.NS", "BRITANNIA": "BRITANNIA.NS", "CIPLA": "CIPLA.NS",
        "COAL INDIA": "COALINDIA.NS", "DR REDDYS LAB": "DRREDDY.NS",
        "EICHER MOTORS": "EICHERMOT.NS", "GRASIM": "GRASIM.NS",
        "HCL TECH": "HCLTECH.NS", "HDFC BANK": "HDFCBANK.NS",
        "HDFC LIFE": "HDFCLIFE.NS", "HERO MOTOCORP": "HEROMOTOCO.NS",
        "HINDALCO": "HINDALCO.NS", "HINDUSTAN UNILEVER": "HINDUNILVR.NS",
        "ICICI BANK": "ICICIBANK.NS", "INDUSIND BANK": "INDUSINDBK.NS",
        "INFOSYS": "INFY.NS", "ITC": "ITC.NS",
        "JSW STEEL": "JSWSTEEL.NS", "KOTAK BANK": "KOTAKBANK.NS",
        "L&T": "LT.NS", "M&M": "M&M.NS",
        "MARUTI SUZUKI": "MARUTI.NS", "NESTLE INDIA": "NESTLEIND.NS",
        "NTPC": "NTPC.NS", "ONGC": "ONGC.NS",
        "POWER GRID": "POWERGRID.NS", "RELIANCE": "RELIANCE.NS",
        "SBI": "SBIN.NS", "SBI LIFE": "SBILIFE.NS",
        "SHRIRAM FINANCE": "SHRIRAMFIN.NS", "SUN PHARMA": "SUNPHARMA.NS",
        "TATA CONSUMER": "TATACONSUM.NS",
        "TATA STEEL": "TATASTEEL.NS", "TCS": "TCS.NS",
        "TECH MAHINDRA": "TECHM.NS", "TITAN": "TITAN.NS",
        "TRENT": "TRENT.NS", "ULTRATECH CEMENT": "ULTRACEMCO.NS",
        "WIPRO": "WIPRO.NS",
        # Nifty Next 50
        "ABB INDIA": "ABB.NS", "AMBUJA CEMENTS": "AMBUJACEM.NS",
        "ASHOK LEYLAND": "ASHOKLEY.NS",
        "AUROBINDO PHARMA": "AUROPHARMA.NS", "BANDHAN BANK": "BANDHANBNK.NS",
        "BANK OF BARODA": "BANKBARODA.NS", "BERGER PAINTS": "BERGEPAINT.NS",
        "BIOCON": "BIOCON.NS", "BOSCH": "BOSCHLTD.NS",
        "COLGATE PALMOLIVE": "COLPAL.NS", "CUMMINS INDIA": "CUMMINSIND.NS",
        "DLF": "DLF.NS", "GODREJ CONSUMER": "GODREJCP.NS",
        "GODREJ PROPERTIES": "GODREJPROP.NS", "HAVELLS INDIA": "HAVELLS.NS",
        "ICICI LOMBARD": "ICICIGI.NS", "ICICI PRUDENTIAL": "ICICIPRULI.NS",
        "INDIAN HOTELS": "INDHOTEL.NS", "INDIGO": "INDIGO.NS",
        "INFO EDGE": "NAUKRI.NS", "IOC": "IOC.NS",
        "JINDAL STEEL": "JINDALSTEL.NS", "LTI MINDTREE": "LTIM.NS",
        "LUPIN": "LUPIN.NS", "MARICO": "MARICO.NS",
        "MAX FINANCIAL": "MFSL.NS", "MPHASIS": "MPHASIS.NS",
        "MRF": "MRF.NS",
        "OBEROI REALTY": "OBEROIRLTY.NS", "OIL INDIA": "OIL.NS",
        "PAGE INDUSTRIES": "PAGEIND.NS", "PERSISTENT SYSTEMS": "PERSISTENT.NS",
        "PETRONET LNG": "PETRONET.NS", "PHOENIX MILLS": "PHOENIXLTD.NS",
        "PIDILITE": "PIDILITIND.NS", "POLYCAB": "POLYCAB.NS",
        "PRAJ INDUSTRIES": "PRAJIND.NS", "SIEMENS": "SIEMENS.NS",
        "TORRENT PHARMA": "TORNTPHARM.NS", "TVS MOTOR": "TVSMOTOR.NS",
        "UNITED SPIRITS": "UNITDSPR.NS", "VEDANTA": "VEDL.NS",
        "VOLTAS": "VOLTAS.NS",
        "ZYDUS LIFESCIENCES": "ZYDUSLIFE.NS",
    }

    def fetch_data_upstox(self, upstox_token, days=250):
        """Fallback: fetch candle data from Upstox when yfinance fails."""
        if not self.access_token:
            return None
        try:
            cfg = upstox_client.Configuration()
            cfg.access_token = self.access_token
            api = upstox_client.HistoryApi(upstox_client.ApiClient(cfg))
            to_date = datetime.today().strftime("%Y-%m-%d")
            from_date = (datetime.today() - timedelta(days=days)).strftime("%Y-%m-%d")
            resp = api.get_historical_candle_data1(upstox_token, "day", to_date, from_date, "2.0")
            candles = resp.to_dict()["data"]["candles"]
            if not candles:
                return None
            df = pd.DataFrame(candles, columns=["timestamp", "open", "high", "low", "close", "volume", "open_interest"])
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp").set_index("timestamp")
            df.columns = df.columns.str.lower()
            # Calculate same technical indicators as fetch_data
            df["ema_50"] = ta.ema(df["close"], length=50)
            df["ema_200"] = ta.ema(df["close"], length=200)
            df["ema_50_dist"] = (df["close"] / df["ema_50"]) - 1.0
            df["ema_200_dist"] = (df["close"] / df["ema_200"]) - 1.0
            df["rsi"] = ta.rsi(df["close"], length=14) / 100.0
            df["mom_10d"] = df["close"].pct_change(periods=10)
            df["mom_30d"] = df["close"].pct_change(periods=30)
            df["mom_accel"] = df["mom_10d"] - df["mom_10d"].shift(5)
            df["natr"] = ta.natr(df["high"], df["low"], df["close"], length=14)
            macd = ta.macd(df["close"])
            if macd is not None and "MACD_12_26_9" in macd.columns:
                df["macd"] = macd["MACD_12_26_9"] / df["close"]
                df["macd_sig"] = macd["MACDs_12_26_9"] / df["close"]
                df["macd_hist"] = macd["MACDh_12_26_9"] / df["close"]
            bbands = ta.bbands(df["close"], length=20, std=2)
            if bbands is not None:
                bbu_col = next((c for c in bbands.columns if c.startswith("BBU")), None)
                bbl_col = next((c for c in bbands.columns if c.startswith("BBL")), None)
                if bbu_col and bbl_col:
                    df["bb_upper_dist"] = (bbands[bbu_col] / df["close"]) - 1.0
                    df["bb_lower_dist"] = (bbands[bbl_col] / df["close"]) - 1.0
            vol_mean = df["volume"].rolling(20).mean()
            df["v_rel"] = (df["volume"] / vol_mean.replace(0, np.nan)).fillna(0)
            df["body_pct"] = (df["close"] - df["open"]).abs() / (df["high"] - df["low"]).replace(0, 0.001)
            df["upper_shadow"] = (df["high"] - df[["open", "close"]].max(axis=1)) / (df["high"] - df["low"]).replace(0, 0.001)
            df["high_52w"] = df["high"].rolling(252, min_periods=50).max()
            df["prox_52w_high"] = (df["close"] / df["high_52w"].replace(0, np.nan)).fillna(1.0)
            vol_50d = df["volume"].rolling(50, min_periods=10).mean()
            df["rvs_50d"] = (df["volume"] / vol_50d.replace(0, np.nan)).fillna(1.0)
            return df
        except Exception as e:
            print(f"Upstox Fetch Error ({upstox_token}): {e}")
            return None

    def get_predictions(self):
        nifty_df = self.fetch_data("^NSEI")
        if nifty_df is None: return None, None
        nifty_mom = nifty_df.iloc[-1]["mom_10d"]
        
        stock_data = []
        failed_yf = 0
        for name in NIFTY_50.keys():
            yf_ticker = self.YF_OVERRIDES.get(name, name.replace(" ", "") + ".NS")
            df = self.fetch_data(yf_ticker)
            if df is None and self.access_token:
                # Fallback to Upstox if yfinance fails and broker is connected
                upstox_token = NIFTY_50[name]
                df = self.fetch_data_upstox(upstox_token)
                if df is not None:
                    failed_yf += 1
            if df is not None:
                latest = df.iloc[-1].copy()
                latest["nifty_mom"] = nifty_mom
                latest["ticker"] = name
                latest["sector"] = SECTOR_MAP.get(name, "Other")
                stock_data.append(latest)
        
        if failed_yf > 0:
            print(f"[Strategy] {len(stock_data)} stocks fetched ({failed_yf} via Upstox fallback)")
        else:
            print(f"[Strategy] {len(stock_data)} stocks fetched via yfinance")
        
        if not stock_data: return None, None
        current_df = pd.DataFrame(stock_data).set_index("ticker")
        
        # Sector Momentum
        sector_mom = current_df.groupby("sector")["mom_10d"].mean().to_dict()
        current_df["sector_mom_10d"] = current_df["sector"].map(sector_mom)
        
        # Relative and Sector-Relative Features
        base_features = ["ema_50_dist", "ema_200_dist", "rsi", "mom_10d", "mom_30d", "natr", "macd", "macd_sig", "macd_hist", "bb_upper_dist", "bb_lower_dist", "v_rel", "body_pct", "upper_shadow", "sector_mom_10d", "mom_accel", "prox_52w_high", "rvs_50d"]
        
        for feat in base_features:
            if feat in current_df.columns:
                # Market Relative
                current_df[f"{feat}_rel"] = current_df[feat] - current_df[feat].mean()
                # Sector Relative
                sector_means = current_df.groupby("sector")[feat].transform("mean")
                current_df[f"{feat}_sec_rel"] = current_df[feat] - sector_means
        
        # One-hot Sectors
        for sector_name in set(SECTOR_MAP.values()):
            current_df[f"sector_{sector_name}"] = (current_df["sector"] == sector_name).astype(int)
        
        # Ensure all required features are present
        X = current_df.reindex(columns=self.features).fillna(0)
        current_df["pred"] = self.model.predict(X)
        return current_df, nifty_df

    def calculate_market_mood(self, current_df, nifty_df):
        try:
            # 1. Momentum Score (Distance from EMA 125)
            ema_125 = nifty_df["close"].ewm(span=125, adjust=False).mean().iloc[-1]
            mom = (nifty_df["close"].iloc[-1] / ema_125 - 1.0) * 100
            mom_score = np.clip((mom + 5) * 10, 0, 100)
            
            # 2. RSI Score
            rsi_val = ta.rsi(nifty_df["close"], length=14).iloc[-1]
            
            # 3. Breadth Score (Stocks above EMA 50)
            breadth_count = sum(current_df["close"] > current_df["ema_50"])
            breadth_score = (breadth_count / len(current_df) * 100)
            
            # 4. VIX Score (Fear index)
            vix_price, _ = get_upstox_index_data(MARKET_DRIVERS["INDIA_VIX"], self.access_token)
            vix_score = 50 # Default
            if isinstance(vix_price, (int, float)):
                # Map VIX [10, 25] inversely to score [100, 0]
                vix_score = 100 - np.clip((vix_price - 10) / 15 * 100, 0, 100)
            
            # Weights: 40% Breadth, 20% Momentum, 20% RSI, 20% VIX
            return (mom_score * 0.20) + (breadth_score * 0.40) + (rsi_val * 0.20) + (vix_score * 0.20)
        except Exception as e:
            print(f"Mood Calc Error: {e}")
            return 50

# --- Flask App ---

app = Flask(__name__, static_url_path='/static', static_folder='static')
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True
Session(app)
socket_io = SocketIO(app, manage_session=False)

firebase_creds_path = os.environ.get("FIREBASE_CREDENTIALS_PATH", "cedwin-trading-firebase-adminsdk.json")
cred = credentials.Certificate(firebase_creds_path)
firebase_app = firebase_admin.initialize_app(cred)
db = firestore.client()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("uid"):
            return redirect("/")
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def login():
    return render_template("login_page.html")

@app.route("/google_login", methods=["POST"])
def google_login():
    data = request.json
    uid = data["user_id"]
    user_handler = UserHandler(db)
    user_handler.add_user_to_database(data["user_name"], data["user_email"], uid)
    
    # Store uid in server-side session
    session["uid"] = uid
    session["user_name"] = data.get("user_name", "Trader")
    session["user_email"] = data.get("user_email", "")
    
    print(f"[LOGIN] User '{data.get('user_name')}' logged in. Firestore document ID: {uid}")
    
    if uid not in active_users:
        active_users[uid] = {"token": None, "thread": None, "active": False, "portfolio": {}, "cash": 0}
        
    return jsonify({"login_check": True})

@app.route("/home")
@login_required
def home():
    code = request.args.get("code")
    request_token = request.args.get("request_token")
    uid = session.get("uid", "temp_user")

    try:
        trades_ref = db.collection("Users").document(uid).collection("Trades").order_by("timestamp").get()
        trades = []
        total_pnl = 0
        winning_trades = 0
        losing_trades = 0
        total_win_amount = 0
        total_loss_amount = 0
        pnl_sequence = []
        for trade_doc in trades_ref:
            t = trade_doc.to_dict()
            t["id"] = trade_doc.id
            if "timestamp" in t:
                t["time_str"] = t["timestamp"].strftime("%d %b %H:%M")
            else:
                t["time_str"] = "N/A"
                
            trades.append(t)
            
            if "realized_pnl" in t and t["type"] == "SELL":
                pnl = float(t["realized_pnl"])
                total_pnl += pnl
                pnl_sequence.append(pnl)
                if pnl > 0:
                    winning_trades += 1
                    total_win_amount += pnl
                elif pnl < 0:
                    losing_trades += 1
                    total_loss_amount += abs(pnl)

        total_closed_trades = winning_trades + losing_trades
        win_rate = (winning_trades / total_closed_trades * 100) if total_closed_trades > 0 else 0
        avg_win = (total_win_amount / winning_trades) if winning_trades > 0 else 0
        avg_loss = (total_loss_amount / losing_trades) if losing_trades > 0 else 0
        
        sharpe_ratio = 0.0
        max_drawdown = 0.0
        
        if len(pnl_sequence) > 1:
            returns = pd.Series(pnl_sequence)
            mean_return = returns.mean()
            std_return = returns.std()
            if std_return > 0:
                # Annualized Trade Sharpe Ratio (assuming ~100 trades a year)
                sharpe_ratio = (mean_return / std_return) * np.sqrt(100)
            
            # Cumulative Absolute PnL Drawdown
            cumulative_pnls = returns.cumsum()
            running_max = np.maximum.accumulate(cumulative_pnls)
            drawdowns = running_max - cumulative_pnls
            max_drawdown = drawdowns.max()
        
        metrics = {
            "total_pnl": round(total_pnl, 2),
            "win_rate": round(win_rate, 1),
            "total_trades": total_closed_trades,
            "avg_win": round(avg_win, 2),
            "avg_loss": round(avg_loss, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_drawdown, 2)
        }
    except Exception as e:
        print(f"Analytics Fetch Error: {e}")
        trades = []
        metrics = {"total_pnl": 0, "win_rate": 0, "total_trades": 0, "avg_win": 0, "avg_loss": 0, "sharpe_ratio": 0, "max_drawdown": 0}

    try:
        user_doc = db.collection("Users").document(uid).get()
        user_data = user_doc.to_dict() if (user_doc.exists and user_doc.to_dict() is not None) else {}
        is_dry_run = user_data.get("dry_run", True)
        max_daily_approvals = user_data.get("max_daily_approvals", 5)
        email_enabled = user_data.get("email_enabled", False)
    except Exception as e:
        print(f"Settings Fetch Error: {e}")
        is_dry_run = True
        max_daily_approvals = 5
        email_enabled = False

    try:
        pos_ref = db.collection("Users").document(uid).collection("Positions").get()
        position_count = len(pos_ref)
    except Exception as e:
        print(f"Positions Fetch Error: {e}")
        position_count = 0

    trades = trades[::-1]

    # If Upstox auth code is present, exchange for token
    if code:
        redirect_uri = os.environ.get("UPSTOX_REDIRECT_URI", "http://localhost:5000/home")
        auth = AuthHandler(code, redirect_uri)
        token_resp = auth.get_token()
        if token_resp:
            global upstox_data_token
            user_access_token = token_resp.access_token
            # Always store the latest Upstox token for market data
            upstox_data_token = user_access_token
            # Always store token in active_users so it persists for subsequent requests
            active_users[uid] = {
                "token": user_access_token,
                "active": False,
                "cash": 0,
                "portfolio": {}
            }
            try:
                user_cfg = upstox_client.Configuration()
                user_cfg.access_token = user_access_token
                user_api = upstox_client.UserApi(upstox_client.ApiClient(user_cfg))
                funds = user_api.get_user_fund_margin("2.0", segment="SEC")
                cash = funds.data["equity"].available_margin
                active_users[uid]["cash"] = float(cash)
            except Exception as e:
                print(f"Upstox funds fetch error (market may be closed): {e}")
                cash = "Off-Market"
            
            # Retrieve user_name from token response or fallback
            user_name = getattr(token_resp, 'user_name', "Trader")
            
            class UserData:
                def __init__(self, name):
                    self.name = name

            return render_template("home_page.html", user_data=UserData(user_name), total_cash=cash, trades=trades, metrics=metrics, is_dry_run=is_dry_run, max_daily_approvals=max_daily_approvals, email_enabled=email_enabled, position_count=position_count)

    # If Zerodha auth request_token is present
    if request_token:
        api_key = os.environ.get("ZERODHA_API_KEY")
        api_secret = os.environ.get("ZERODHA_SECRET_KEY")
        try:
            kite = KiteConnect(api_key=api_key)
            data = kite.generate_session(request_token, api_secret=api_secret)
            access_token = data["access_token"]
            kite.set_access_token(access_token)
            
            margins = kite.margins()
            cash = margins.get("equity", {}).get("available", {}).get("live_balance", 0)
            
            active_users[uid] = {
                "token": access_token,
                "broker": "zerodha",
                "active": False,
                "cash": float(cash),
                "portfolio": {}
            }
            user_name = data.get("user_name", data.get("user_id", "Trader"))
            class UserData:
                def __init__(self, name):
                    self.name = name
            return render_template("home_page.html", user_data=UserData(user_name), total_cash=cash, trades=trades, metrics=metrics, is_dry_run=is_dry_run, max_daily_approvals=max_daily_approvals, email_enabled=email_enabled, position_count=position_count)
        except Exception as e:
            print(f"Zerodha Login Error: {e}")
            cash = "Error/Off-Market"

    # Show dashboard without Upstox connection (read-only mode)
    class MockUserData:
        def __init__(self):
            self.name = "Trader"
    return render_template("home_page.html", user_data=MockUserData(), total_cash="Connect Broker", trades=trades, metrics=metrics, is_dry_run=is_dry_run, max_daily_approvals=max_daily_approvals, email_enabled=email_enabled, position_count=position_count)

@app.route("/select_broker")
@login_required
def select_broker():
    return render_template("select_broker.html")

@app.route("/skip_broker")
@login_required
def skip_broker():
    """Skip broker connection — go directly to dashboard in paper trading mode."""
    uid = session.get("uid")
    if uid not in active_users:
        active_users[uid] = {"token": None, "thread": None, "active": False, "portfolio": {}, "cash": 0}
    # Ensure dry_run is enabled for paper trading
    try:
        db.collection("Users").document(uid).update({"dry_run": True})
    except Exception:
        pass
    return redirect("/home")

@app.route("/open_login_page", methods=["GET", "POST"])
@login_required
def open_login():
    client_id = os.environ.get("UPSTOX_CLIENT_ID")
    redirect_uri = os.environ.get("UPSTOX_REDIRECT_URI", "http://localhost:5000/home")
    return redirect(f"https://api.upstox.com/v2/login/authorization/dialog?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}")

@app.route("/open_zerodha_login", methods=["GET", "POST"])
@login_required
def open_zerodha_login():
    api_key = os.environ.get("ZERODHA_API_KEY")
    return redirect(f"https://kite.trade/connect/login?v=3&api_key={api_key}")

@app.route("/analytics")
@login_required
def analytics():
    return redirect("/home?tab=analytics")

@app.route("/settings")
@login_required
def settings():
    return redirect("/home?tab=settings")

@app.route("/market_news")
@login_required
def market_news():
    """Fetch Indian market news from RSS feeds."""
    try:
        news = []
        rss_sources = [
            ("https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "Economic Times"),
            ("https://news.google.com/rss/search?q=indian+stock+market+nifty+sensex&hl=en-IN&gl=IN&ceid=IN:en", "Google News"),
        ]
        for rss_url, fallback_source in rss_sources:
            if len(news) >= 8:
                break
            try:
                resp = http_requests.get(rss_url, timeout=8, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                })
                resp.raise_for_status()
                root = ET.fromstring(resp.content)
                items = root.findall(".//item")[:6]
                for item in items:
                    if len(news) >= 8:
                        break
                    title_el = item.find("title")
                    link_el = item.find("link")
                    pub_date_el = item.find("pubDate")
                    title = title_el.text.strip() if title_el is not None and title_el.text else ""
                    link = link_el.text.strip() if link_el is not None and link_el.text else "#"
                    pub_date = pub_date_el.text if pub_date_el is not None else ""
                    source_el = item.find("source")
                    source = source_el.text if source_el is not None else fallback_source
                    time_str = ""
                    if pub_date:
                        try:
                            dt = parsedate_to_datetime(pub_date)
                            tz = pytz.timezone("Asia/Kolkata")
                            dt = dt.astimezone(tz)
                            now = datetime.now(tz)
                            diff = now - dt
                            seconds = diff.total_seconds()
                            if seconds < 0:
                                time_str = "Just now"
                            elif seconds < 3600:
                                time_str = f"{max(1, int(seconds // 60))}m ago"
                            elif seconds < 86400:
                                time_str = f"{int(seconds // 3600)}h ago"
                            else:
                                time_str = f"{int(diff.days)}d ago"
                        except Exception:
                            time_str = ""
                    clean_title = re.sub(r'\s*-\s*[^-]+$', '', title) if ' - ' in title else title
                    if clean_title:
                        news.append({
                            "title": unescape(clean_title),
                            "url": link,
                            "source": source,
                            "time": time_str
                        })
            except Exception as e:
                print(f"RSS fetch error for {rss_url}: {e}")
                continue
        if not news:
            return jsonify([]), 404
        return jsonify(news)
    except Exception as e:
        print(f"Market News Error: {e}")
        return jsonify([]), 500

def trading_loop(uid, token):
    """Background monitoring thread: emits live mood + position data via SocketIO."""
    global cached_mood_data
    print(f"[trading_loop] Starting for user {uid}")
    trader = SwingTrader(token, uid, db)
    
    while active_users.get(uid, {}).get("active", False):
        try:
            current_df, nifty_df = trader.get_predictions()
            if current_df is not None and nifty_df is not None:
                mood_score = trader.calculate_market_mood(current_df, nifty_df)
                zone = "Extreme Greed" if mood_score >= 70 else ("Greed" if mood_score >= 55 else ("Neutral" if mood_score >= 45 else ("Fear" if mood_score >= 30 else "Extreme Fear")))
                cached_mood_data = {"score": float(mood_score), "zone": zone}
                socket_io.emit("mood_data", cached_mood_data)
                
                # Emit position count
                portfolio_ref = db.collection("Users").document(uid).collection("Positions").get()
                socket_io.emit("status", {"status": f"Live monitoring active. Mood: {zone} ({mood_score:.0f}). Positions: {len(portfolio_ref)}"})
        except Exception as e:
            print(f"[trading_loop] Error for {uid}: {e}")
            socket_io.emit("status", {"status": f"Monitor error: {e}"})
        
        time.sleep(300)  # Poll every 5 minutes
    
    socket_io.emit("status", {"status": "Agent Offline"})
    print(f"[trading_loop] Stopped for user {uid}")

@app.route("/start_trading", methods=["POST"])
@login_required
def start_trading():
    uid = session.get("uid", "temp_user")
    if uid in active_users and not active_users[uid]["active"]:
        active_users[uid]["active"] = True
        
        user_doc = db.collection("Users").document(uid).get()
        is_dry_run = user_doc.to_dict().get("dry_run", True) if user_doc.exists else True
        
        status_msg = "DRY RUN MODE ENABLED - No real trades will be made" if is_dry_run else "LIVE TRADING ACTIVE"
        socket_io.emit("status", {"status": f"Strategy Started for User {uid}. {status_msg}"})
        thread = threading.Thread(target=trading_loop, args=(uid, active_users[uid]["token"]), daemon=True)
        thread.start()
        active_users[uid]["thread"] = thread
    return "Started"

@app.route("/stop_trading", methods=["POST"])
@login_required
def stop_trading():
    uid = session.get("uid", "temp_user")
    if uid in active_users:
        active_users[uid]["active"] = False
        socket_io.emit("status", {"status": "Agent Offline"})
    return "Stopped"

@socket_io.on("index_data")
def index_data():
    global cached_index_data
    market_is_open = is_market_open()
    
    if not market_is_open and cached_index_data:
        cached_index_data["market_open"] = False
        emit("index_data", cached_index_data)
        return

    uid = session.get("uid", "temp_user")
    user_data = active_users.get(uid, {})
    # Use global Upstox data token (works regardless of which broker user logged in with)
    data_token = upstox_data_token or user_data.get("token")

    nifty_price, nifty_pct = "N/A", 0
    sensex_price, sensex_pct = "N/A", 0
    vix_price = "--"

    print(f"[index_data] Called. market_open={market_is_open}, has_token={bool(data_token)}")

    # --- PRIMARY: Upstox API (always try first) ---
    if data_token:
        try:
            n_p, n_pct = get_upstox_index_data(MARKET_DRIVERS["NIFTY_50"], data_token)
            s_p, s_pct = get_upstox_index_data(MARKET_DRIVERS["SENSEX"], data_token)
            v_p, _ = get_upstox_index_data(MARKET_DRIVERS["INDIA_VIX"], data_token)

            print(f"Upstox Index Data - NIFTY: {n_p} ({n_pct}%), SENSEX: {s_p} ({s_pct}%), VIX: {v_p}")

            if isinstance(n_p, (int, float)):
                nifty_price, nifty_pct = n_p, n_pct
            if isinstance(s_p, (int, float)):
                sensex_price, sensex_pct = s_p, s_pct
            if isinstance(v_p, (int, float)):
                vix_price = v_p
        except Exception as e:
            print(f"Upstox Index Error: {e}")

    # --- FALLBACK 1: NSE India API (for Nifty/VIX - most reliable) ---
    if nifty_price == "N/A" or vix_price == "--":
        try:
            nse_session = http_requests.Session()
            nse_session.headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "application/json",
            })
            nse_session.get("https://www.nseindia.com", timeout=5)
            nse_resp = nse_session.get("https://www.nseindia.com/api/allIndices", timeout=5)
            if nse_resp.status_code == 200:
                nse_data = nse_resp.json().get("data", [])
                for idx in nse_data:
                    name = idx.get("index", "")
                    if name == "NIFTY 50" and nifty_price == "N/A":
                        nifty_price = round(float(idx["last"]), 2)
                        nifty_pct = round(float(idx["percentChange"]), 2)
                        print(f"NSE API - nifty: {nifty_price} ({nifty_pct}%)")
                    elif name == "INDIA VIX" and vix_price == "--":
                        vix_price = round(float(idx["last"]), 2)
                        print(f"NSE API - vix: {vix_price}")
        except Exception as e:
            print(f"NSE API error: {e}")

    # --- FALLBACK 2: Google Finance (for Sensex price + percentage) ---
    if sensex_price == "N/A":
        try:
            resp = http_requests.get("https://www.google.com/finance/quote/SENSEX:INDEXBOM", timeout=8, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            price_match = re.search(r'data-last-price="([\d.]+)"', resp.text)
            if price_match:
                sensex_price = round(float(price_match.group(1)), 2)
                # Extract % from JwB6zf elements (comparison indices shown on page)
                # The Sensex page shows multiple index changes; we pick the second
                # non-empty one which corresponds to Sensex's own change
                sensex_pct = 0
                try:
                    jw_vals = re.findall(r'class="JwB6zf[^"]*"[^>]*>([^<]*)', resp.text)
                    pct_vals = [v.strip() for v in jw_vals if v.strip() and '%' in v]
                    if len(pct_vals) >= 2:
                        # Second percentage is typically the queried index's own change
                        raw = pct_vals[1].replace('%', '').replace('+', '').strip()
                        sensex_pct = float(raw)
                        if pct_vals[1].startswith('-'):
                            sensex_pct = -abs(sensex_pct)
                except Exception:
                    pass
                print(f"Google Finance - sensex: {sensex_price} ({sensex_pct}%)")
            else:
                print(f"Google Finance - sensex: Could not parse price (status {resp.status_code})")
        except Exception as e:
            print(f"Google Finance error (sensex): {e}")

    # --- FALLBACK 3: Google Finance for Nifty if NSE API also failed ---
    if nifty_price == "N/A":
        try:
            resp = http_requests.get("https://www.google.com/finance/quote/NIFTY_50:INDEXNSE", timeout=8, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            price_match = re.search(r'data-last-price="([\d.]+)"', resp.text)
            if price_match:
                nifty_price = round(float(price_match.group(1)), 2)
                nifty_pct = 0  # Can't reliably scrape % from Google Finance HTML
                print(f"Google Finance - nifty: {nifty_price} (pct unavailable)")
        except Exception as e:
            print(f"Google Finance error (nifty): {e}")
    
    cached_index_data = {
        "nifty_price": nifty_price, 
        "nifty_percentage": nifty_pct, 
        "sensex_price": sensex_price, 
        "sensex_percentage": sensex_pct, 
        "vix_price": vix_price,
        "market_open": market_is_open
    }
    emit("index_data", cached_index_data)

@socket_io.on("get_mood")
def handle_get_mood():
    if cached_mood_data:
        emit("mood_data", cached_mood_data)

@socket_io.on("graph_data")
def handle_graph_data(data=None):
    global cached_graph_data
    period = data.get("period", "6m") if data else "6m"
    
    # Return cache for non-market hours (6m only)
    if not is_market_open() and cached_graph_data and period == "6m":
        emit("graph_data", cached_graph_data)
        return

    # --- PRIMARY: Upstox Historical API ---
    data_token = upstox_data_token
    if data_token:
        try:
            period_days = {"1d": 5, "1m": 35, "6m": 185, "1y": 370}.get(period, 185)
            cfg = upstox_client.Configuration()
            cfg.access_token = data_token
            api = upstox_client.HistoryApi(upstox_client.ApiClient(cfg))
            to_date = datetime.today().strftime("%Y-%m-%d")
            from_date = (datetime.today() - timedelta(days=period_days)).strftime("%Y-%m-%d")

            interval = "1minute" if period == "1d" else "day"
            nifty_token = MARKET_DRIVERS["NIFTY_50"]
            resp = api.get_historical_candle_data1(nifty_token, interval, to_date, from_date, "2.0")
            candles = resp.to_dict()["data"]["candles"]

            if candles:
                df = pd.DataFrame(candles, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
                df["timestamp"] = pd.to_datetime(df["timestamp"])
                df = df.sort_values("timestamp")

                if period == "1d":
                    # Filter to today's data only for intraday
                    tz = pytz.timezone('Asia/Kolkata')
                    today = datetime.now(tz).date()
                    df = df[df["timestamp"].dt.date == today]
                    if df.empty:
                        # Use last available trading day
                        last_date = pd.to_datetime(candles[0][0]).date()
                        df = pd.DataFrame(candles, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
                        df["timestamp"] = pd.to_datetime(df["timestamp"])
                        df = df.sort_values("timestamp")
                        df = df[df["timestamp"].dt.date == last_date]
                    label = df["timestamp"].dt.strftime("%H:%M").tolist()
                else:
                    label = df["timestamp"].dt.strftime("%d %b").tolist()

                price = df["close"].round(2).tolist()
                graph_payload = {"label": label, "price": price, "period": period}
                if period == "6m":
                    cached_graph_data = graph_payload
                emit("graph_data", graph_payload)
                print(f"Upstox Graph: {len(price)} data points for {period}")
                return
        except Exception as e:
            print(f"Upstox Graph Error: {e}")

    # --- FALLBACK: yfinance ---
    period_map = {
        "1d": ("1d", "1m"),
        "1m": ("1mo", "1d"),
        "6m": ("6mo", "1d"),
        "1y": ("1y", "1d")
    }
    yf_period, yf_interval = period_map.get(period, ("6mo", "1d"))

    try:
        df = yf.download("^NSEI", period=yf_period, interval=yf_interval, progress=False, timeout=10)
        if df is None or df.empty:
            if cached_graph_data: emit("graph_data", cached_graph_data)
            return

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        df.columns = df.columns.str.lower()

        if yf_interval == "1m":
            if df.index.tz is None:
                df.index = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata')
            else:
                df.index = df.index.tz_convert('Asia/Kolkata')
            label = df.index.strftime("%H:%M").tolist()
        else:
            label = df.index.strftime("%d %b").tolist()

        price = df["close"].round(2).tolist()
        graph_payload = {"label": label, "price": price, "period": period}
        
        if period == "6m":
            cached_graph_data = graph_payload
            
        emit("graph_data", graph_payload)
    except Exception as e:
        print(f"Graph Error: {e}")
        if cached_graph_data: emit("graph_data", cached_graph_data)


def send_trade_email(to_email, user_name, pending_trades):
    """Send an email notification listing pending trades needing approval."""
    smtp_email = os.environ.get("SMTP_EMAIL")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    smtp_from_name = os.environ.get("SMTP_FROM_NAME", "Vantage Algo")
    if not smtp_email or not smtp_password:
        print("Email not configured — skipping notification.")
        return
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"[{smtp_from_name}] {len(pending_trades)} Trade(s) Pending Approval"
        msg["From"] = f"{smtp_from_name} <{smtp_email}>"
        msg["To"] = to_email

        rows = "".join(
            f"<tr><td style='padding:8px 12px;border-bottom:1px solid #1e293b'><b style='color:{'#34d399' if t['type']=='BUY' else '#f87171'}'>{t['type']}</b></td>"
            f"<td style='padding:8px 12px;border-bottom:1px solid #1e293b;color:#e2e8f0'>{t['ticker']}</td>"
            f"<td style='padding:8px 12px;border-bottom:1px solid #1e293b;color:#94a3b8'>{t['quantity']} shares</td>"
            f"<td style='padding:8px 12px;border-bottom:1px solid #1e293b;color:#94a3b8'>₹{float(t.get('price',0)):.2f}</td>"
            f"<td style='padding:8px 12px;border-bottom:1px solid #1e293b;color:#64748b'>{t.get('reason','')}</td></tr>"
            for t in pending_trades
        )
        html = f"""
        <div style='background:#0f172a;color:#e2e8f0;font-family:Inter,sans-serif;padding:32px;border-radius:12px;max-width:640px;margin:auto'>
            <h2 style='color:#38bdf8;margin-top:0'>Vantage Algo — Trades Awaiting Approval</h2>
            <p>Hi {user_name}, the daily strategy has generated <b>{len(pending_trades)} trade(s)</b> that require your approval.</p>
            <table style='width:100%;border-collapse:collapse;background:#1e293b;border-radius:8px;overflow:hidden'>
                <thead><tr style='color:#64748b;font-size:12px;text-transform:uppercase'>
                    <th style='padding:8px 12px;text-align:left'>Action</th><th style='padding:8px 12px;text-align:left'>Stock</th>
                    <th style='padding:8px 12px;text-align:left'>Qty</th><th style='padding:8px 12px;text-align:left'>Price</th>
                    <th style='padding:8px 12px;text-align:left'>Reason</th></tr></thead>
                <tbody>{rows}</tbody>
            </table>
            <p style='margin-top:24px;color:#64748b;font-size:12px'>Log in to the dashboard and go to the Terminal tab to review and execute these trades. Trades not approved by 9:30 AM tomorrow will be automatically expired.</p>
        </div>
        """
        msg.attach(MIMEText(html, "html"))
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(smtp_email, smtp_password)
            server.sendmail(smtp_email, to_email, msg.as_string())
        print(f"Email sent to {to_email}")
    except Exception as e:
        print(f"Email send error: {e}")


def daily_strategy_job():
    print("Running Daily Strategy Job...")
    
    # Iterate through all users in Firestore
    users_ref = db.collection("Users").get()
    
    for user_doc in users_ref:
        uid = user_doc.id
        user_data = user_doc.to_dict()
        is_dry_run = user_data.get("dry_run", True)
        user_email = user_data.get("email", "")
        user_name = user_data.get("username", "Trader")
        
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
        today = datetime.now(pytz.timezone('Asia/Kolkata')).date()
        
        # 1. Manage Existing Positions (stop-loss, trailing stop, scale-out, TIME-BASED EXIT)
        for ticker in list(portfolio.keys()):
            if ticker not in current_df.index: continue
            
            pos = portfolio[ticker]
            # Same-day protection: don't generate exit signals for positions entered today
            pos_entry = pos.get("entry_date")
            if pos_entry:
                try:
                    pos_day = pos_entry.date() if hasattr(pos_entry, 'date') else pos_entry
                    if pos_day == today:
                        continue
                except Exception:
                    pass
            
            curr_price = current_df.loc[ticker, "close"]
            high = current_df.loc[ticker, "high"]
            
            pos["highest_high"] = max(pos.get("highest_high", curr_price), high)
            db.collection("Users").document(uid).collection("Positions").document(ticker).update({"highest_high": pos["highest_high"]})
            
            atr = pos.get("atr", curr_price * 0.03)
            exit_reason = None
            qty_to_sell = pos["shares"]

            # TP Scale-out at 3 ATR
            if not pos.get("scaled_out") and curr_price >= pos["entry_price"] + (TP_ATR_MULT * atr):
                exit_reason = "TP (Scaling 50%)"
                qty_to_sell = pos["shares"] // 2
                
            # Stop-loss and trailing stop
            stop_loss = pos["entry_price"] if pos.get("scaled_out") else pos["entry_price"] - (STOP_LOSS_ATR_MULT * atr)
            trailing_stop = pos["highest_high"] - (TRAILING_STOP_ATR_MULT * atr)
            actual_stop = max(stop_loss, trailing_stop)

            if curr_price < actual_stop:
                exit_reason = "SL/Trailing Stop"
                qty_to_sell = pos["shares"]

            # TIME-BASED EXIT: exit if < 1% return after 15 days
            if exit_reason is None:
                entry_date = pos.get("entry_date")
                if entry_date:
                    try:
                        entry_day = entry_date.date() if hasattr(entry_date, 'date') else entry_date
                        days_held = (today - entry_day).days
                    except Exception:
                        days_held = 0
                    unrealized_pct = (curr_price - pos["entry_price"]) / pos["entry_price"] * 100 if pos["entry_price"] > 0 else 0
                    if days_held >= 15 and unrealized_pct < 1.0:
                        exit_reason = f"TIME EXIT ({days_held}d, {unrealized_pct:.1f}%)"
                        qty_to_sell = pos["shares"]

            if exit_reason:
                pending_trades.append({
                    "ticker": ticker,
                    "quantity": qty_to_sell,
                    "type": "SELL",
                    "reason": exit_reason,
                    "price": float(curr_price),
                    "created_at": datetime.now()
                })

        # 2. Rebalance (Ranking & New Entries)
        top_targets = current_df.sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
        
        for ticker in list(portfolio.keys()):
            if ticker not in top_targets and not any(t["ticker"] == ticker for t in pending_trades):
                # Same-day protection: don't rank-exit positions entered today
                pos_entry = portfolio[ticker].get("entry_date")
                if pos_entry:
                    try:
                        pos_day = pos_entry.date() if hasattr(pos_entry, 'date') else pos_entry
                        if pos_day == today:
                            continue
                    except Exception:
                        pass
                curr_price = current_df.loc[ticker, "close"]
                qty = portfolio[ticker]["shares"]
                pending_trades.append({
                    "ticker": ticker,
                    "quantity": qty,
                    "type": "SELL",
                    "reason": "RANK",
                    "price": float(curr_price),
                    "created_at": datetime.now()
                })

        if market_uptrend and mood_score < 70:
            median_natr = current_df["natr"].median()

            # FIX: use real broker cash from active_users if available, else Firestore, else 0
            current_cash = active_users.get(uid, {}).get("cash", 0)
            if current_cash == 0:
                # Try to get from Firestore user doc as a fallback
                try:
                    user_cash_doc = db.collection("Users").document(uid).get()
                    current_cash = float(user_cash_doc.to_dict().get("cash", 0) or 0) if user_cash_doc.exists else 0
                    if current_cash == 0 and is_dry_run:
                        current_cash = 100000
                except Exception:
                    current_cash = 100000 if is_dry_run else 0  # Default 1L for paper trading

            # Build sector count for concentration limiting (max 3 per sector)
            sector_counts = {}
            for t in [tk for tk in portfolio.keys() if tk not in [x["ticker"] for x in pending_trades if x["type"] == "SELL"]]:
                sec = SECTOR_MAP.get(t, "Other")
                sector_counts[sec] = sector_counts.get(sec, 0) + 1
            
            for ticker in top_targets:
                sell_count = len([t for t in pending_trades if t["type"] == "SELL" and portfolio.get(t["ticker"], {}).get("shares", 0) == t["quantity"]])
                buy_trades_count = len([t for t in pending_trades if t["type"] == "BUY"])
                if len(portfolio) - sell_count + buy_trades_count >= MAX_POSITIONS: 
                    break
                if ticker not in portfolio:
                    if current_df.loc[ticker, "close"] < current_df.loc[ticker, "ema_50"]:
                        continue

                    # SECTOR CONCENTRATION LIMIT: max 3 from same sector
                    ticker_sector = SECTOR_MAP.get(ticker, "Other")
                    if sector_counts.get(ticker_sector, 0) >= 3:
                        continue
                        
                    buy_price = current_df.loc[ticker, "close"]
                    stock_natr = current_df.loc[ticker, "natr"]
                    
                    total_val = current_cash + sum(p["shares"] * current_df.loc[t, "close"] for t, p in portfolio.items() if t in current_df.index)
                    base_alloc = total_val / MAX_POSITIONS if MAX_POSITIONS > 0 else 0
                    
                    vol_scalar = np.clip(median_natr / stock_natr, 0.5, 2.0) if stock_natr > 0 else 1.0
                    alloc = base_alloc * vol_scalar
                    
                    buy_amt = min(current_cash, alloc)
                    if pd.isna(buy_price) or buy_price <= 0 or pd.isna(buy_amt) or buy_amt <= 1000:
                        continue
                        
                    shares = int((buy_amt * 0.99) / buy_price)
                    if shares > 0:
                            pending_trades.append({
                                "ticker": ticker,
                                "quantity": shares,
                                "type": "BUY",
                                "reason": "NEW ENTRY",
                                "price": float(buy_price),
                                "atr": float(buy_price * (stock_natr / 100.0) if stock_natr > 0 else buy_price * 0.03),
                                "created_at": datetime.now()
                            })
                            current_cash -= (shares * buy_price * 1.0015)
                            sector_counts[ticker_sector] = sector_counts.get(ticker_sector, 0) + 1
                            
        # Write pending trades to Firestore and send email
        if pending_trades:
            print(f"ALERT: {len(pending_trades)} trade(s) required for user {uid}")
            # Clear stale un-actioned trades first
            old_trades = db.collection("Users").document(uid).collection("Pending_Trades").get()
            for old in old_trades:
                old.reference.update({"stale": True})
            
            pending_ref = db.collection("Users").document(uid).collection("Pending_Trades")
            for pt in pending_trades:
                pending_ref.add(pt)
            
            # Email notification
            if user_email and user_data.get("email_enabled", False):
                send_trade_email(user_email, user_name, pending_trades)

@app.route("/pending_trades", methods=["GET"])
@login_required
def get_pending_trades():
    uid = session.get("uid", "temp_user")
    # Fetch all and filter client-side: Firestore won't return docs missing the 'stale' field on an equality filter
    all_pending = db.collection("Users").document(uid).collection("Pending_Trades").get()
    trades = []
    for p in all_pending:
        t = p.to_dict()
        if t.get("stale", False):
            continue  # skip stale trades
        t["id"] = p.id
        # Convert non-JSON-serializable Firestore timestamps
        if "created_at" in t and hasattr(t["created_at"], "isoformat"):
            t["created_at"] = t["created_at"].isoformat()
        trades.append(t)
    return jsonify(trades)

@app.route("/approve_trade", methods=["POST"])
@login_required
def approve_single_trade():
    """Approve a single pending trade by ID."""
    uid = session.get("uid", "temp_user")
    trade_id = request.json.get("trade_id")
    if not trade_id:
        return jsonify({"success": False, "error": "Missing trade_id"}), 400

    token = active_users.get(uid, {}).get("token")
    if not token:
        return jsonify({"success": False, "error": "Broker not connected"})

    user_ref = db.collection("Users").document(uid)
    user_doc = user_ref.get()
    if not user_doc.exists:
        return jsonify({"success": False, "error": "User not found"})
        
    user_data = user_doc.to_dict()
    max_approvals = user_data.get("max_daily_approvals", 5)
    approvals_used = user_data.get("daily_approvals_used", 0)
    
    today_str = datetime.now().strftime('%Y-%m-%d')
    last_date = user_data.get("last_approval_date", "")
    
    if last_date != today_str:
        approvals_used = 0
        last_date = today_str
        
    if approvals_used >= max_approvals:
        return jsonify({"success": False, "error": f"Daily approval limit reached ({max_approvals}/{max_approvals})"}), 403

    trader = SwingTrader(token, uid, db)
    trade_ref = user_ref.collection("Pending_Trades").document(trade_id)
    t = trade_ref.get().to_dict()
    if not t:
        return jsonify({"success": False, "error": "Trade not found"})

    realized_pnl = None
    if t["type"] == "SELL":
        pos_doc = user_ref.collection("Positions").document(t["ticker"]).get()
        if pos_doc.exists:
            pos_data = pos_doc.to_dict()
            entry_price = float(pos_data.get("entry_price", 0))
            exit_price = float(t.get("price", 0))
            if entry_price > 0:
                realized_pnl = (exit_price - entry_price) * int(t["quantity"])

    success = trader.place_market_order(t["ticker"], t["quantity"], t["type"], price=t.get("price"), realized_pnl=realized_pnl)
    if success:
        user_ref.update({
            "daily_approvals_used": approvals_used + 1,
            "last_approval_date": today_str
        })
        
        pos_ref = user_ref.collection("Positions").document(t["ticker"])
        if t["type"] == "BUY":
            pos_ref.set({"shares": t["quantity"], "entry_price": t["price"], "entry_date": datetime.now(), "atr": t.get("atr", t["price"] * 0.03), "highest_high": t["price"], "scaled_out": False})
        else:
            pos = pos_ref.get().to_dict()
            if pos:
                if t["quantity"] >= pos["shares"]:
                    pos_ref.delete()
                else:
                    pos_ref.update({"shares": pos["shares"] - t["quantity"], "scaled_out": True})
        trade_ref.delete()
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Order placement failed"})

@app.route("/reject_trade", methods=["POST"])
@login_required
def reject_single_trade():
    """Reject (delete) a single pending trade by ID."""
    uid = session.get("uid", "temp_user")
    trade_id = request.json.get("trade_id")
    if not trade_id:
        return jsonify({"success": False, "error": "Missing trade_id"}), 400
    db.collection("Users").document(uid).collection("Pending_Trades").document(trade_id).delete()
    return jsonify({"success": True})

@app.route("/reset_demo_data", methods=["POST"])
@login_required
def reset_demo_data():
    """Clear all Trades, Positions, and Pending_Trades for the current user. For demo prep only."""
    uid = session.get("uid", "temp_user")
    try:
        user_ref = db.collection("Users").document(uid)
        # Delete all Trades
        for doc in user_ref.collection("Trades").get():
            doc.reference.delete()
        # Delete all Positions
        for doc in user_ref.collection("Positions").get():
            doc.reference.delete()
        # Delete all Pending Trades
        for doc in user_ref.collection("Pending_Trades").get():
            doc.reference.delete()
        # Reset daily approvals counter
        user_ref.update({"daily_approvals_used": 0})
        return jsonify({"success": True, "message": "All trade history, positions, and pending trades cleared."})
    except Exception as e:
        print(f"Reset Error: {e}")
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/settings", methods=["POST"])
def update_settings():
    uid = session.get("uid", "temp_user")
    data = request.json
    try:
        user_ref = db.collection("Users").document(uid)
        update_data = {}
        if "dry_run" in data:
            update_data["dry_run"] = bool(data["dry_run"])
        if "max_daily_approvals" in data:
            update_data["max_daily_approvals"] = int(data["max_daily_approvals"])
        if "email_enabled" in data:
            update_data["email_enabled"] = bool(data["email_enabled"])
            
        if update_data:
            user_ref.update(update_data)
        return jsonify({"success": True})
    except Exception as e:
        print(f"Error updating settings: {e}")
        return jsonify({"success": False, "error": str(e)})

def run_strategy_for_user(uid):
    """Run the daily strategy logic for a single user. Called from /run_strategy."""
    global cached_mood_data
    try:
        socket_io.emit("status", {"status": "Strategy running... Fetching market data"})
        
        user_doc = db.collection("Users").document(uid).get()
        user_data = user_doc.to_dict() if (user_doc.exists and user_doc.to_dict()) else {}
        is_dry_run = user_data.get("dry_run", True)
        user_email = user_data.get("email", "")
        user_name = user_data.get("username", "Trader")
        
        # Load portfolio from Firestore Positions
        portfolio_ref = db.collection("Users").document(uid).collection("Positions").get()
        portfolio = {}
        for p in portfolio_ref:
            pos_data = p.to_dict()
            portfolio[p.id] = pos_data

        token = active_users.get(uid, {}).get("token")
        trader = SwingTrader(token, uid, db)
        
        socket_io.emit("status", {"status": "Analyzing 100 stocks... this may take 2-3 minutes"})
        current_df, nifty_df = trader.get_predictions()
        if current_df is None:
            socket_io.emit("status", {"status": "Error: Failed to fetch market data"})
            return {"success": False, "error": "Data fetch failed"}
        
        socket_io.emit("status", {"status": f"Analysis complete. Calculating market mood..."})
        mood_score = trader.calculate_market_mood(current_df, nifty_df)
        zone = "Extreme Greed" if mood_score >= 70 else ("Greed" if mood_score >= 55 else ("Neutral" if mood_score >= 45 else ("Fear" if mood_score >= 30 else "Extreme Fear")))
        cached_mood_data = {"score": float(mood_score), "zone": zone}
        socket_io.emit("mood_data", cached_mood_data)
        
        nifty_close = nifty_df["close"].iloc[-1]
        nifty_ema50 = nifty_df["close"].ewm(span=50, adjust=False).mean().iloc[-1]
        market_uptrend = nifty_close > nifty_ema50
        
        pending_trades = []
        today = datetime.now(pytz.timezone('Asia/Kolkata')).date()
        
        # 1. Manage Existing Positions
        for ticker in list(portfolio.keys()):
            if ticker not in current_df.index: continue
            
            pos = portfolio[ticker]
            # Same-day protection: don't generate exit signals for positions entered today
            pos_entry = pos.get("entry_date")
            if pos_entry:
                try:
                    pos_day = pos_entry.date() if hasattr(pos_entry, 'date') else pos_entry
                    if pos_day == today:
                        continue
                except Exception:
                    pass
            
            curr_price = current_df.loc[ticker, "close"]
            high = current_df.loc[ticker, "high"]
            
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

            if exit_reason is None:
                entry_date = pos.get("entry_date")
                if entry_date:
                    try:
                        entry_day = entry_date.date() if hasattr(entry_date, 'date') else entry_date
                        days_held = (today - entry_day).days
                    except Exception:
                        days_held = 0
                    unrealized_pct = (curr_price - pos["entry_price"]) / pos["entry_price"] * 100 if pos["entry_price"] > 0 else 0
                    if days_held >= 15 and unrealized_pct < 1.0:
                        exit_reason = f"TIME EXIT ({days_held}d, {unrealized_pct:.1f}%)"
                        qty_to_sell = pos["shares"]

            if exit_reason:
                pending_trades.append({
                    "ticker": ticker, "quantity": qty_to_sell, "type": "SELL",
                    "reason": exit_reason, "price": float(curr_price), "created_at": datetime.now()
                })

        # 2. Rebalance
        top_targets = current_df.sort_values("pred", ascending=False).head(MAX_POSITIONS).index.tolist()
        
        for ticker in list(portfolio.keys()):
            if ticker not in top_targets and not any(t["ticker"] == ticker for t in pending_trades):
                # Same-day protection: don't rank-exit positions entered today
                pos_entry = portfolio[ticker].get("entry_date")
                if pos_entry:
                    try:
                        pos_day = pos_entry.date() if hasattr(pos_entry, 'date') else pos_entry
                        if pos_day == today:
                            continue
                    except Exception:
                        pass
                curr_price = current_df.loc[ticker, "close"]
                qty = portfolio[ticker]["shares"]
                pending_trades.append({
                    "ticker": ticker, "quantity": qty, "type": "SELL",
                    "reason": "RANK", "price": float(curr_price), "created_at": datetime.now()
                })

        if market_uptrend and mood_score < 70:
            median_natr = current_df["natr"].median()
            if is_dry_run:
                current_cash = 100000
            else:
                current_cash = active_users.get(uid, {}).get("cash", 0)
                if current_cash == 0:
                    try:
                        user_cash_doc = db.collection("Users").document(uid).get()
                        current_cash = float(user_cash_doc.to_dict().get("cash", 0) or 0) if user_cash_doc.exists else 0
                    except Exception:
                        current_cash = 0

            print(f"[DEBUG STRATEGY] uid={uid}, is_dry_run={is_dry_run}, current_cash={current_cash}, mood_score={mood_score}, uptrend={market_uptrend}")

            sector_counts = {}
            for t in [tk for tk in portfolio.keys() if tk not in [x["ticker"] for x in pending_trades if x["type"] == "SELL"]]:
                sec = SECTOR_MAP.get(t, "Other")
                sector_counts[sec] = sector_counts.get(sec, 0) + 1
            
            for ticker in top_targets:
                sell_count = len([t for t in pending_trades if t["type"] == "SELL" and portfolio.get(t["ticker"], {}).get("shares", 0) == t["quantity"]])
                buy_trades_count = len([t for t in pending_trades if t["type"] == "BUY"])
                if len(portfolio) - sell_count + buy_trades_count >= MAX_POSITIONS: 
                    break
                if ticker not in portfolio:
                    if current_df.loc[ticker, "close"] < current_df.loc[ticker, "ema_50"]:
                        continue
                    ticker_sector = SECTOR_MAP.get(ticker, "Other")
                    if sector_counts.get(ticker_sector, 0) >= 3:
                        continue
                    buy_price = current_df.loc[ticker, "close"]
                    stock_natr = current_df.loc[ticker, "natr"]
                    
                    total_val = current_cash + sum(p["shares"] * current_df.loc[t, "close"] for t, p in portfolio.items() if t in current_df.index)
                    base_alloc = total_val / MAX_POSITIONS if MAX_POSITIONS > 0 else 0
                    vol_scalar = np.clip(median_natr / stock_natr, 0.5, 2.0) if stock_natr > 0 else 1.0
                    alloc = base_alloc * vol_scalar
                    
                    buy_amt = min(current_cash, alloc)
                    if pd.isna(buy_price) or buy_price <= 0 or pd.isna(buy_amt) or buy_amt <= 1000:
                        continue
                        
                    shares = int((buy_amt * 0.99) / buy_price)
                    if shares > 0:
                            pending_trades.append({
                                "ticker": ticker, "quantity": shares, "type": "BUY",
                                "reason": "NEW ENTRY", "price": float(buy_price),
                                "atr": float(buy_price * (stock_natr / 100.0) if stock_natr > 0 else buy_price * 0.03),
                                "created_at": datetime.now()
                            })
                            current_cash -= (shares * buy_price * 1.0015)
                            sector_counts[ticker_sector] = sector_counts.get(ticker_sector, 0) + 1
                            
        # Write pending trades to Firestore
        if pending_trades:
            # Clear stale un-actioned trades first
            old_trades = db.collection("Users").document(uid).collection("Pending_Trades").get()
            for old in old_trades:
                old.reference.update({"stale": True})
            
            pending_ref = db.collection("Users").document(uid).collection("Pending_Trades")
            for pt in pending_trades:
                pending_ref.add(pt)
            
            if user_email and user_data.get("email_enabled", False):
                send_trade_email(user_email, user_name, pending_trades)
            
            socket_io.emit("status", {"status": f"Strategy complete: {len(pending_trades)} trade(s) generated. Mood: {mood_score:.0f}"})
        else:
            socket_io.emit("status", {"status": f"Strategy complete: No trades needed. Mood: {mood_score:.0f}, Uptrend: {market_uptrend}"})
        
        return {"success": True, "trades_count": len(pending_trades), "mood": round(mood_score, 1)}
    except Exception as e:
        print(f"Strategy Error for {uid}: {e}")
        traceback.print_exc()
        socket_io.emit("status", {"status": f"Strategy error: {str(e)}"})
        return {"success": False, "error": str(e)}

@app.route("/run_strategy", methods=["POST"])
@login_required
def run_strategy():
    """User-facing endpoint to trigger the strategy scan for the current user."""
    uid = session.get("uid")
    
    # Run in background thread to avoid blocking
    def bg_run():
        run_strategy_for_user(uid)
    
    thread = threading.Thread(target=bg_run, daemon=True)
    thread.start()
    
    return jsonify({"success": True, "message": "Strategy scan started. Results will appear shortly."})


@app.route("/execute_pending_trades", methods=["POST"])
@login_required
def execute_pending_trades():
    uid = session.get("uid", "temp_user")
    token = active_users.get(uid, {}).get("token")
    if not token:
        return jsonify({"success": False, "error": "User not logged in to broker"})
        
    user_ref = db.collection("Users").document(uid)
    user_doc = user_ref.get()
    user_data = user_doc.to_dict() if user_doc.exists else {}
    max_approvals = user_data.get("max_daily_approvals", 5)
    approvals_used = user_data.get("daily_approvals_used", 0)
    today_str = datetime.now().strftime('%Y-%m-%d')
    last_date = user_data.get("last_approval_date", "")
    
    if last_date != today_str:
        approvals_used = 0
        last_date = today_str

    trader = SwingTrader(token, uid, db)
    pending_ref = user_ref.collection("Pending_Trades").get()
    
    success_count = 0
    for p in pending_ref:
        if approvals_used >= max_approvals:
            break
            
        t = p.to_dict()
        if t.get("stale", False):
            continue
            
        realized_pnl = None
        if t["type"] == "SELL":
            pos_doc = user_ref.collection("Positions").document(t["ticker"]).get()
            if pos_doc.exists:
                pos_data = pos_doc.to_dict()
                entry_price = float(pos_data.get("entry_price", 0))
                exit_price = float(t.get("price", 0))
                if entry_price > 0:
                    realized_pnl = (exit_price - entry_price) * int(t["quantity"])

        # Execute order
        if trader.place_market_order(t["ticker"], t["quantity"], t["type"], price=t.get("price"), realized_pnl=realized_pnl):
            approvals_used += 1
            # Update Positions collection
            pos_ref = user_ref.collection("Positions").document(t["ticker"])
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
            user_ref.collection("Pending_Trades").document(p.id).delete()
            
    if user_doc.exists:
        user_ref.update({
            "daily_approvals_used": approvals_used,
            "last_approval_date": today_str
        })
            
    if success_count == 0 and approvals_used >= max_approvals:
        return jsonify({"success": False, "error": "Daily limit reached before any execution"})
    return jsonify({"success": True, "executed": success_count})

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=daily_strategy_job, trigger="cron", hour=15, minute=15, timezone=pytz.timezone('Asia/Kolkata'))
    scheduler.start()

    socket_io.run(app, host="localhost", debug=True, port=5000)
