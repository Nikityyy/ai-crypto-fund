import json
import time
from data_fetcher import fetch_historical_data, fetch_news, mock_onchain_data
from agents.valuation_agent import valuation_agent
from agents.sentiment_agent import sentiment_agent
from agents.fundamentals_agent import fundamentals_agent
from agents.technicals_agent import technicals_agent
from agents.risk_manager import risk_manager
from agents.portfolio_manager import portfolio_manager
from portfolio import Portfolio
from termcolor import colored

def calculate_performance(portfolio, historical_prices):
    total_value = portfolio.cash
    for ticker, positions in portfolio.positions.items():
        price = list(historical_prices[ticker].values())[-1]
        total_value += positions["long"] * price - positions["short"] * price
    total_return = (total_value - 100000) / 100000 * 100
    return {"total_return": total_return, "sharpe_ratio": "TBD", "max_drawdown": "TBD"}

def backtest(start_date=1672531200, end_date=1704067200):  # 2023-01-01 to 2023-12-31
    tickers = ["bitcoin", "ethereum"]
    portfolio = Portfolio()
    historical_prices = {ticker: fetch_historical_data(ticker, start_date, end_date) for ticker in tickers}

    print(colored("Starting backtest simulation...", "yellow"))

    for timestamp in sorted(list(historical_prices["bitcoin"].keys()))[:-1]:
        print(colored(f"\nSimulating day: {time.strftime('%Y-%m-%d', time.localtime(timestamp))}", "cyan"))
        current_prices = {ticker: historical_prices[ticker][timestamp] for ticker in tickers}
        news = fetch_news()  # Simplified: same news each day
        onchain_data = {ticker: mock_onchain_data(ticker) for ticker in tickers}
        price_volume_data = {ticker: "mocked" for ticker in tickers}
        technical_indicators = {ticker: "mocked" for ticker in tickers}

        signals = {}
        for ticker in tickers:
            print(colored(f"Analyzing {ticker}...", "magenta"))
            signals[ticker] = {
                "valuation": valuation_agent(ticker, current_prices[ticker], {"NVT": 50}, "mocked"),
                "sentiment": sentiment_agent(ticker, news),
                "fundamentals": fundamentals_agent(ticker, onchain_data[ticker], "mocked", "mocked"),
                "technicals": technicals_agent(ticker, price_volume_data[ticker], technical_indicators[ticker])
            }

        print(colored("Assessing portfolio risk...", "blue"))
        risk_output = risk_manager(portfolio.get_state()["positions"], historical_prices, "mocked", "mocked")

        print(colored("Making trading decisions...", "blue"))
        decisions = portfolio_manager(signals, risk_output["max_amounts"], portfolio.cash, portfolio.get_state()["positions"], current_prices, 0.5)

        for ticker, decision in decisions["decisions"].items():
            print(colored(f"Executing {decision['action']} for {ticker}", "green"))
            portfolio.update_position(ticker, decision["action"], decision["quantity"], current_prices[ticker])

    performance = calculate_performance(portfolio, historical_prices)
    print(colored("\nBacktest Complete", "green", attrs=["bold"]))
    print(json.dumps({"portfolio": portfolio.get_state(), "performance": performance}, indent=2))

if __name__ == "__main__":
    backtest()