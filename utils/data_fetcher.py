import requests
from newspaper import Article
import numpy as np
import time
from datetime import datetime, timedelta

# maps ticker symbols to standard abbreviations
def get_asset_symbol(ticker):
    mapping = {"bitcoin": "btc", "ethereum": "eth", "binancecoin": "bnb", "ripple": "xrp", "usd-coin": "usdc"}
    return mapping.get(ticker.lower(), ticker)

# fetches current market data for given tickers
def fetch_market_data(tickers):
    data = {}
    # iterate through each ticker
    for ticker in tickers:
        symbol = get_asset_symbol(ticker).upper()
        url = f"https://min-api.cryptocompare.com/data/price?fsym={symbol}&tsyms=USD"
        response = requests.get(url)
        if response.ok:
            price_data = response.json()
            data[ticker] = {"usd": price_data.get("USD", 0)}
    return data

# fetches historical prices for a ticker for a specified number of days
def fetch_historical_prices(ticker, days=30):
    symbol = get_asset_symbol(ticker).upper()
    url = f"https://min-api.cryptocompare.com/data/v2/histoday?fsym={symbol}&tsym=USD&limit={days}"
    response = requests.get(url)
    if response.ok:
        data = response.json()
        # extract closing prices from the data
        prices = [(datetime.fromtimestamp(entry["time"]).strftime("%Y-%m-%d"), entry["close"]) for entry in data["Data"]["Data"]]
        return prices
    return []

# fetches on-chain data (transaction volume, active addresses) for a ticker
def fetch_onchain_data(ticker):
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=TxCnt,AdrActCnt"
    response = requests.get(url)
    data = response.json().get("data")
    if data:
        latest = data[-1]
        return {
            "transaction_volume": float(latest["TxCnt"]),
            "active_addresses": float(latest["AdrActCnt"])
        }
    return {"transaction_volume": 1000, "active_addresses": 500}

# fetches network value to transactions (nvt) ratio for a ticker
def fetch_nvt(ticker):
    time.sleep(1)
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=NVTAdj"
    response = requests.get(url)
    data = response.json().get("data")
    if data:
        latest = data[-1]
        return float(latest["NVTAdj"])
    return 50

# fetches market value to realized value (mvrv) ratio for a ticker
def fetch_mvrv(ticker):
    time.sleep(1)
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=CapMrktCurUSD,CapRealUSD"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json().get("data")
        if data and len(data) > 0:
            latest = data[-1]
            market_cap = float(latest.get("CapMrktCurUSD", 0))
            realized_cap = float(latest.get("CapRealUSD", 0))
            if realized_cap > 0:
                mvrv = market_cap / realized_cap
                return round(mvrv, 2)
        return 1.5
    except requests.exceptions.RequestException:
        return 1.5

# calculates the relative strength index (RSI) for a list of prices
def calculate_rsi(prices, period=14):
    price_values = [p[1] for p in prices]
    deltas = [price_values[i + 1] - price_values[i] for i in range(len(price_values) - 1)]
    avg_gain = sum(d for d in deltas if d > 0) / period
    avg_loss = -sum(d for d in deltas if d < 0) / period
    rs = avg_gain / avg_loss if avg_loss > 0 else 0
    return 100 - (100 / (1 + rs))

# fetches the latest news articles from a specified URL
def fetch_news():
    url = "https://www.cryptotimes.io/all-news/"
    article = Article(url)
    article.download()
    article.parse()
    return article.text

# calculates the correlation matrix for historical prices of multiple tickers
def calculate_correlations(historical_prices_dict):
    tickers = list(historical_prices_dict.keys())
    if len(tickers) < 2:
        return {f"{tickers[0]}-{tickers[0]}": 1.0}
    min_length = min(len(prices) for prices in historical_prices_dict.values())
    price_matrix = np.array([
        [p[1] for p in historical_prices_dict[ticker][-min_length:]]
        for ticker in tickers
    ])
    returns = np.diff(price_matrix) / price_matrix[:, :-1]
    corr_matrix = np.corrcoef(returns)
    correlations = {}
    for i, ticker1 in enumerate(tickers):
        for j, ticker2 in enumerate(tickers):
            if i <= j:
                correlations[f"{ticker1}-{ticker2}"] = corr_matrix[i, j]
    return correlations

# calculates the value at risk (VaR) for a portfolio of assets
def calculate_var(historical_prices_dict, portfolio_weights, confidence_level=0.95, time_horizon=1):
    tickers = list(historical_prices_dict.keys())
    min_length = min(len(prices) for prices in historical_prices_dict.values())
    if min_length < 2:
        return 0
    price_matrix = np.array([
        [p[1] for p in historical_prices_dict[ticker][-min_length:]]
        for ticker in tickers
    ])
    returns = np.diff(price_matrix) / price_matrix[:, :-1]
    weights = np.array([portfolio_weights.get(ticker, 0) for ticker in tickers])
    portfolio_returns = np.dot(weights, returns)
    var_percentile = (1 - confidence_level) * 100
    var_value = np.percentile(portfolio_returns, var_percentile)
    var_scaled = var_value * np.sqrt(time_horizon)
    return var_scaled

# fetches historical prices for a ticker within a specified date range
def fetch_historical_prices_range(ticker, start_date, end_date, prior_days=30):
    symbol = get_asset_symbol(ticker).upper()
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    fetch_start_dt = start_dt - timedelta(days=prior_days)
    end_ts = int(end_dt.timestamp())
    days_to_fetch = (end_dt - fetch_start_dt).days
    url = f"https://min-api.cryptocompare.com/data/v2/histoday?fsym={symbol}&tsym=USD&limit={days_to_fetch}&toTs={end_ts}"
    response = requests.get(url)
    if response.ok:
        data = response.json()
        return [(datetime.fromtimestamp(entry["time"]).strftime("%Y-%m-%d"), entry["close"]) for entry in data["Data"]["Data"]]
    return []

# fetches on-chain data (transaction volume, active addresses) for a ticker within a specified date range
def fetch_onchain_data_range(ticker, start_date, end_date):
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=TxCnt,AdrActCnt&start_time={start_date}&end_time={end_date}"
    response = requests.get(url)
    data = response.json().get("data", [])
    if data:
        return [{"date": entry["time"], "transaction_volume": float(entry["TxCnt"]), "active_addresses": float(entry["AdrActCnt"])} for entry in data]
    return [{"date": start_date, "transaction_volume": 1000, "active_addresses": 500}] * days

# fetches network value to transactions (nvt) ratio for a ticker within a specified date range
def fetch_nvt_range(ticker, start_date, end_date):
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=NVTAdj&start_time={start_date}&end_time={end_date}"
    response = requests.get(url)
    data = response.json().get("data", [])
    if data:
        return [{"date": entry["time"], "nvt": float(entry["NVTAdj"])} for entry in data]
    days = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
    return [{"date": (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=i)).strftime("%Y-%m-%d"), "nvt": 50} for i in range(days)]

# fetches market value to realized value (mvrv) ratio for a ticker within a specified date range
def fetch_mvrv_range(ticker, start_date, end_date):
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=CapMrktCurUSD,CapRealUSD&start_time={start_date}&end_time={end_date}"
    response = requests.get(url)
    data = response.json().get("data", [])
    if data:
        return [{"date": entry["time"], "mvrv": float(entry["CapMrktCurUSD"]) / float(entry["CapRealUSD"]) if float(entry["CapRealUSD"]) > 0 else 1.5} for entry in data]
    days = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
    return [{"date": (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=i)).strftime("%Y-%m-%d"), "mvrv": 1.5} for i in range(days)]