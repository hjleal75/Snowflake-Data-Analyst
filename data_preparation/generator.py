import pandas as pd
import numpy as np
import uuid
from datetime import datetime, timedelta
import os
import random
from faker import Faker

fake = Faker()
output_dir = "./data"
os.makedirs(output_dir, exist_ok=True)

# --- CLIENTS ---
clients = [
    {"CLIENT_ID": "C001", "CLIENT_NAME": "Blackstone Wealth", "RISK_PROFILE": "High", "TIME_HORIZON": "Long", "LIQUIDITY_NEEDS": "Low"},
    {"CLIENT_ID": "C002", "CLIENT_NAME": "Oakridge Capital", "RISK_PROFILE": "Moderate", "TIME_HORIZON": "Medium", "LIQUIDITY_NEEDS": "Medium"},
    {"CLIENT_ID": "C003", "CLIENT_NAME": "Summit Institutional", "RISK_PROFILE": "Low", "TIME_HORIZON": "Long", "LIQUIDITY_NEEDS": "Low"},
    {"CLIENT_ID": "C004", "CLIENT_NAME": "Beacon Financial", "RISK_PROFILE": "High", "TIME_HORIZON": "Short", "LIQUIDITY_NEEDS": "High"},
    {"CLIENT_ID": "C005", "CLIENT_NAME": "Horizon Wealth Partners", "RISK_PROFILE": "Moderate", "TIME_HORIZON": "Long", "LIQUIDITY_NEEDS": "Medium"},
]
clients_df = pd.DataFrame(clients)
clients_df.to_csv(f"{output_dir}/clients.csv", index=False)

# --- PORTFOLIOS ---
portfolios = []
for c in clients:
    portfolios.append({
        "CLIENT_ID": c["CLIENT_ID"],
        "PORTFOLIO_ID": f"P{c['CLIENT_ID'][1:]}",
        "PORTFOLIO_NAME": f"{c['CLIENT_NAME']} Core Portfolio",
        "OBJECTIVE": "Long-term growth",
        "STRATEGY": "Core-Satellite"
    })
portfolios_df = pd.DataFrame(portfolios)
portfolios_df.to_csv(f"{output_dir}/portfolios.csv", index=False)

# --- DATES ---
date_range = pd.date_range(start="2020-01-31", end="2024-12-31", freq="M")
txn_dates = pd.date_range(start="2020-01-15", end="2024-12-15", freq="15D")

# --- PERFORMANCE_METRICS ---
performance = []
for p in portfolios:
    for d in date_range:
        port_ret = round(np.random.normal(0.01, 0.04), 4)
        bench_ret = round(np.random.normal(0.008, 0.03), 4)
        performance.append({
            "CLIENT_ID": p["CLIENT_ID"],
            "PORTFOLIO_ID": p["PORTFOLIO_ID"],
            "AS_OF_DATE": d.date(),
            "PERIOD": "1M",
            "PORTFOLIO_RETURN": port_ret,
            "BENCHMARK_RETURN": bench_ret,
            "EXCESS_RETURN": round(port_ret - bench_ret, 4),
            "SHARPE_RATIO": round(np.random.uniform(0.5, 1.5), 2),
            "ALPHA": round(np.random.uniform(-0.01, 0.02), 4),
            "BETA": round(np.random.uniform(0.8, 1.2), 2),
            "VOLATILITY": round(np.random.uniform(10, 25), 2),
            "MAX_DRAWDOWN": round(np.random.uniform(-25, -5), 2)
        })
pd.DataFrame(performance).to_csv(f"{output_dir}/performance_metrics.csv", index=False)

# --- TRANSACTIONS ---
transactions = []
for p in portfolios:
    for d in txn_dates:
        for _ in range(random.randint(1, 2)):
            price = round(random.uniform(100, 500), 2)
            units = round(random.uniform(10, 100), 2)
            txn_type = random.choice(["Buy", "Sell"])
            amt = price * units * (1 if txn_type == "Buy" else -1)
            transactions.append({
                "CLIENT_ID": p["CLIENT_ID"],
                "PORTFOLIO_ID": p["PORTFOLIO_ID"],
                "TRANSACTION_ID": str(uuid.uuid4()),
                "TRANSACTION_DATE": d.date(),
                "TRANSACTION_TYPE": txn_type,
                "TICKER": random.choice(["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]),
                "ASSET_NAME": fake.company(),
                "UNITS": units,
                "PRICE": price,
                "AMOUNT": round(amt, 2)
            })
pd.DataFrame(transactions).to_csv(f"{output_dir}/transactions.csv", index=False)

# --- HOLDINGS ---
holdings = []
for p in portfolios:
    for d in date_range:
        for _ in range(3):
            units = round(random.uniform(10, 100), 2)
            mv = units * random.uniform(100, 500)
            holdings.append({
                "CLIENT_ID": p["CLIENT_ID"],
                "PORTFOLIO_ID": p["PORTFOLIO_ID"],
                "HOLDING_ID": str(uuid.uuid4()),
                "AS_OF_DATE": d.date(),
                "TICKER": random.choice(["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]),
                "ASSET_NAME": fake.company(),
                "SECTOR": random.choice(["Technology", "Finance", "Healthcare"]),
                "REGION": random.choice(["North America", "Europe", "Asia"]),
                "ASSET_CLASS": random.choice(["Equity", "Bond", "ETF"]),
                "UNITS": units,
                "MARKET_VALUE": round(mv, 2),
                "COST_BASIS": round(mv * 0.85, 2)
            })
pd.DataFrame(holdings).to_csv(f"{output_dir}/holdings.csv", index=False)

# --- FEES ---
fees = []
for p in portfolios:
    for d in date_range:
        nav = round(random.uniform(1_000_000, 5_000_000), 2)
        mgmt_fee = round(nav * 0.0075 / 12, 2)
        admin_fee = round(nav * 0.002 / 12, 2)
        trading = round(nav * 0.001 / 12, 2)
        custody = round(nav * 0.0005 / 12, 2)
        fees.append({
            "CLIENT_ID": p["CLIENT_ID"],
            "PORTFOLIO_ID": p["PORTFOLIO_ID"],
            "FEE_ID": str(uuid.uuid4()),
            "PERIOD_START": d.date().replace(day=1),
            "PERIOD_END": d.date(),
            "MANAGEMENT_FEE": mgmt_fee,
            "ADMINISTRATIVE_FEE": admin_fee,
            "TRADING_COSTS": trading,
            "CUSTODY_FEE": custody,
            "TOTAL_FEE": round(mgmt_fee + admin_fee + trading + custody, 2),
            "PORTFOLIO_NAV": nav
        })
pd.DataFrame(fees).to_csv(f"{output_dir}/fees.csv", index=False)

# --- COMPLIANCE ---
compliance = []
for p in portfolios:
    for d in date_range:
        compliance.append({
            "CLIENT_ID": p["CLIENT_ID"],
            "PORTFOLIO_ID": p["PORTFOLIO_ID"],
            "COMPLIANCE_ID": str(uuid.uuid4()),
            "CHECK_TYPE": "Liquidity Minimum",
            "VALUE": round(random.uniform(10, 30), 2),
            "THRESHOLD": 15.0,
            "STATUS": random.choice(["Pass", "Warning", "Fail"]),
            "IMPACT": "Low",
            "CHECKED_AT": d
        })
pd.DataFrame(compliance).to_csv(f"{output_dir}/compliance_metrics.csv", index=False)

print("✅ All CSVs generated in ./data/")
