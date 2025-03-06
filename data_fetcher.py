import requests
from newspaper import Article
import numpy as np
import time

def get_asset_symbol(ticker):
    mapping = {
        "bitcoin": "btc",
        "ethereum": "eth",
        "binancecoin": "bnb",
        "ripple": "xrp",
        "usd-coin": "usdc"
    }
    return mapping.get(ticker.lower(), ticker)

# Fetch market data (current prices) from CoinGecko
def fetch_market_data(tickers):
    data = {}
    for ticker in tickers:
        symbol = get_asset_symbol(ticker).upper()
        url = f"https://min-api.cryptocompare.com/data/price?fsym={symbol}&tsyms=USD"
        response = requests.get(url)
        if response.ok:
            price_data = response.json()
            data[ticker] = {"usd": price_data.get("USD", 0)}
    return data

def fetch_historical_prices(ticker, days=30):
    symbol = get_asset_symbol(ticker).upper()
    url = f"https://min-api.cryptocompare.com/data/v2/histoday?fsym={symbol}&tsym=USD&limit={days}"
    response = requests.get(url)
    if response.ok:
        data = response.json()
        prices = [entry["close"] for entry in data["Data"]["Data"]]
        return prices
    return []

# Fetch on-chain data from CoinMetrics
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
    return {"transaction_volume": 1000, "active_addresses": 500}  # Fallback

# Fetch NVT from CoinMetrics
def fetch_nvt(ticker):
    time.sleep(1) # add delay to avoid rate limiting
    asset = get_asset_symbol(ticker)
    url = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={asset}&metrics=NVTAdj"
    response = requests.get(url)
    data = response.json().get("data")
    if data:
        latest = data[-1]
        return float(latest["NVTAdj"])
    return 50  # Fallback

def fetch_mvrv(ticker):
    time.sleep(1) # add delay to avoid rate limiting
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
            
            if realized_cap > 0:  # Prevent division by zero
                mvrv = market_cap / realized_cap
                return round(mvrv, 2)
            
        return 1.5  # Fallback
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching MVRV data: {e}")
        return 1.5  # Fallback

def calculate_rsi(prices, period=14):
    deltas = [prices[i + 1] - prices[i] for i in range(len(prices) - 1)]
    avg_gain = sum(d for d in deltas if d > 0) / period
    avg_loss = -sum(d for d in deltas if d < 0) / period
    rs = avg_gain / avg_loss if avg_loss > 0 else 0
    return 100 - (100 / (1 + rs))

# Fetch news articles from Cryptotimes.io
def fetch_news():
    url = "https://www.cryptotimes.io/all-news/"
    article = Article(url)
    article.download()
    article.parse()
    return article.text

# New function: Calculate correlations between assets
def calculate_correlations(historical_prices_dict):
    """
    Calculate correlation matrix for multiple assets based on their historical prices.
    historical_prices_dict: dict with tickers as keys and price lists as values
    """
    tickers = list(historical_prices_dict.keys())
    if len(tickers) < 2:
        return {f"{tickers[0]}-{tickers[0]}": 1.0}  # Single asset case
    
    # Ensure all price lists are the same length by trimming to shortest
    min_length = min(len(prices) for prices in historical_prices_dict.values())
    price_matrix = np.array([prices[-min_length:] for prices in historical_prices_dict.values()])
    
    # Calculate daily returns
    returns = np.diff(price_matrix) / price_matrix[:, :-1]
    
    # Compute correlation matrix
    corr_matrix = np.corrcoef(returns)
    
    # Create a dictionary of correlations
    correlations = {}
    for i, ticker1 in enumerate(tickers):
        for j, ticker2 in enumerate(tickers):
            if i <= j:  # Only upper triangle to avoid redundancy
                correlations[f"{ticker1}-{ticker2}"] = corr_matrix[i, j]
    
    return correlations

# New function: Calculate Historical VaR
def calculate_var(historical_prices_dict, portfolio_weights, confidence_level=0.95, time_horizon=1):
    """
    Calculate Value at Risk (VaR) for a portfolio using historical simulation.
    historical_prices_dict: dict with tickers as keys and price lists as values
    portfolio_weights: dict with tickers as keys and weights (0-1) as values
    confidence_level: probability (e.g., 0.95 for 95%)
    time_horizon: number of days for VaR
    """
    tickers = list(historical_prices_dict.keys())
    min_length = min(len(prices) for prices in historical_prices_dict.values())
    price_matrix = np.array([prices[-min_length:] for prices in historical_prices_dict.values()])
    
    # Calculate daily returns
    returns = np.diff(price_matrix) / price_matrix[:, :-1]
    
    # Simulate portfolio returns
    weights = np.array([portfolio_weights.get(ticker, 0) for ticker in tickers])
    portfolio_returns = np.dot(weights, returns)
    
    # Sort returns and find VaR at confidence level
    var_percentile = (1 - confidence_level) * 100
    var_value = np.percentile(portfolio_returns, var_percentile)
    
    # Scale to time horizon (assuming sqrt of time rule)
    var_scaled = var_value * np.sqrt(time_horizon)
    
    return var_scaled  # Negative value indicates loss