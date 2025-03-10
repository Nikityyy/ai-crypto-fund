import questionary
from utils.data_fetcher import (
    fetch_historical_prices_range,
    calculate_rsi,
    calculate_correlations,
    calculate_var,
    fetch_news,
    fetch_onchain_data,
    fetch_nvt,
    fetch_mvrv,
)
from agents.valuation_agent import valuation_agent
from agents.sentiment_agent import sentiment_agent
from agents.fundamentals_agent import fundamentals_agent
from agents.technicals_agent import technicals_agent
from agents.strategy_agent import strategy_agent
from agents.risk_manager import risk_manager
from agents.portfolio_manager import portfolio_manager
from utils.portfolio import Portfolio
from termcolor import colored
import datetime
from tabulate import tabulate

# all available agents
AGENT_CHOICES = [
    {"name": "Valuation Agent (analyzes market valuation)", "value": "valuation"},
    {"name": "Sentiment Agent (analyzes news sentiment)", "value": "sentiment"},
    {"name": "Fundamentals Agent (analyzes on-chain metrics)", "value": "fundamentals"},
    {"name": "Technicals Agent (analyzes price charts)", "value": "technicals"},
    {"name": "Strategy Agent (synthesizes signals into trading strategies)", "value": "strategy"},
]

# all available cryptocurrencies
CRYPTO_CHOICES = [
    {"name": "Binance Coin (BNB)", "value": "binancecoin"},
    {"name": "Bitcoin (BTC)", "value": "bitcoin"},
    {"name": "Ethereum (ETH)", "value": "ethereum"},
    {"name": "Ripple (XRP)", "value": "xrp"},
    {"name": "USD Coin (USDC)", "value": "usd-coin"}
]

# all available models
MODEL_CHOICES = [
    {"name": "Qwen QwQ 32B (most accurate, may run into loop)", "value": "qwen-qwq-32b|131072|0.6|0.95"},
    {"name": "Deepseek R1 Distil Llama 70B (even more accurate)", "value": "deepseek-r1-distill-llama-70b|131072|0.6|0.95"},
    {"name": "Qwen 2.5 32B (more accurate)", "value": "qwen-2.5-32b|131072|0.7|0.8"},
    {"name": "Llama 3.3 70B (fastest)", "value": "llama-3.3-70b-specdec|8192|0.6|0.9"},
]

def backtest():
    print(colored("Welcome to the AI Crypto Fund Backtester", "red", attrs=["bold"]))

    # user inputs with past dates as default (updated to 2025-03-03 to 2025-03-07)
    selected_agents = questionary.checkbox(
        "Select agents to use:", choices=AGENT_CHOICES
    ).ask()
    selected_cryptos = questionary.checkbox(
        "Select cryptocurrencies to trade:", choices=CRYPTO_CHOICES
    ).ask()
    selected_model = questionary.select(
        "Select model to use:", choices=MODEL_CHOICES
    ).ask()
    start_date = questionary.text(
        "Enter start date (YYYY-MM-DD):", default="2025-03-03"
    ).ask()
    end_date = questionary.text(
        "Enter end date (YYYY-MM-DD):", default="2025-03-07"
    ).ask()
    initial_cash = questionary.text("Enter initial cash:", default="100000").ask()

    # validate user inputs
    try:
        start_dt = datetime.datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.datetime.strptime(end_date, "%Y-%m-%d")
        if start_dt >= end_dt:
            print(colored("Start date must be before end date.", "red"))
            return
        initial_cash = float(initial_cash)
        if initial_cash <= 0:
            raise ValueError
    except ValueError:
        print(colored("Invalid input.", "red"))
        return

    # fetch historical prices for selected cryptocurrencies
    historical_prices = {
        crypto: fetch_historical_prices_range(
            crypto, start_date, end_date, prior_days=30
        )
        for crypto in selected_cryptos
    }
    for crypto in selected_cryptos:
        if not historical_prices[crypto]:
            print(colored(f"No price data for {crypto}", "red"))
            return

    # generate list of dates for simulation
    dates = [
        start_dt + datetime.timedelta(days=i)
        for i in range((end_dt - start_dt).days + 1)
    ]
    num_days = len(dates)

    # initialize portfolio and records
    portfolio = Portfolio(initial_cash=initial_cash)
    records = []

    # daily simulation loop
    for t in range(num_days - 1):
        day_t = dates[t].strftime("%Y-%m-%d")
        print(colored(f"\n\nProcessing {day_t}", "blue"))

        # slice historical prices up to day_t
        historical_prices_up_to_t = {}
        for crypto in selected_cryptos:
            prices_list = historical_prices[crypto]
            try:
                idx = next(i for i, (d, p) in enumerate(prices_list) if d == day_t)
                historical_prices_up_to_t[crypto] = prices_list[: idx + 1]
            except StopIteration:
                print(colored(f"No data for {crypto} on {day_t}", "red"))
                continue

        # fetch current prices for the day
        current_prices = {
            crypto: historical_prices_up_to_t[crypto][-1][1]
            for crypto in selected_cryptos
        }

        # fetch on-chain data and valuation metrics for the day
        onchain_data_t = {
            crypto: fetch_onchain_data(crypto) for crypto in selected_cryptos
        }
        valuation_metrics_t = {
            crypto: {"NVT": fetch_nvt(crypto), "MVRV": fetch_mvrv(crypto)}
            for crypto in selected_cryptos
        }

        # fetch news articles for the day
        news = fetch_news()

        # calculate technical indicators for the day
        technical_indicators = {
            crypto: {"RSI": calculate_rsi(historical_prices_up_to_t[crypto])}
            for crypto in selected_cryptos
        }

        # generate signals from selected agents
        signals = {}
        for crypto in selected_cryptos:
            signals[crypto] = {}
            for agent in selected_agents:
                prefix = colored(f"Analyzing {crypto} with {agent}...", "magenta")
                print(prefix, end="", flush=True)
                if agent == "valuation":
                    signals[crypto][agent] = valuation_agent(
                        crypto,
                        current_prices[crypto],
                        valuation_metrics_t[crypto],
                        prefix=prefix,
                        model=selected_model,
                    )
                elif agent == "sentiment":
                    signals[crypto][agent] = sentiment_agent(
                        crypto, news, prefix=prefix, model=selected_model
                    )
                elif agent == "fundamentals":
                    signals[crypto][agent] = fundamentals_agent(
                        crypto,
                        onchain_data_t[crypto],
                        prefix=prefix,
                        model=selected_model,
                    )
                elif agent == "technicals":
                    signals[crypto][agent] = technicals_agent(
                        crypto,
                        historical_prices_up_to_t[crypto],
                        technical_indicators[crypto],
                        prefix=prefix,
                        model=selected_model,
                    )
                elif agent == "strategy":
                    signals[crypto][agent] = strategy_agent(
                        crypto,
                        signals[crypto],
                        portfolio.get_state()["positions"],
                        prefix=prefix,
                        model=selected_model,
                    )
                print()

        # risk management
        correlations = calculate_correlations(historical_prices_up_to_t)
        total_value = portfolio.get_value(current_prices)
        portfolio_weights = {
            crypto: (
                (
                    portfolio.positions.get(crypto, {"long": 0})["long"]
                    * current_prices[crypto]
                    - portfolio.positions.get(crypto, {"short": 0})["short"]
                    * current_prices[crypto]
                )
                / total_value
                if total_value > 0
                else 1 / len(selected_cryptos)
            )
            for crypto in selected_cryptos
        }
        # calculate VaR
        var = calculate_var(historical_prices_up_to_t, portfolio_weights)
        risk_output = risk_manager(
            portfolio.get_state()["positions"],
            historical_prices_up_to_t,
            correlations,
            {"var": var},
            prefix=colored("Assessing risk...", "blue"),
            model=selected_model,
        )

        # make the decisions
        decisions = portfolio_manager(
            signals,
            risk_output["max_amounts"],
            portfolio.cash,
            portfolio.get_state()["positions"],
            current_prices,
            0.5,
            prefix=colored("Making decisions...", "blue"),
            model=selected_model,
        )

        # execute the trades
        trades = []
        for crypto, decision in decisions["decisions"].items():
            action = decision["action"]
            quantity_dollars = decision["quantity"]
            price = current_prices[crypto]
            if action == "buy":
                cost = min(quantity_dollars, portfolio.cash)
                units = cost / price
                portfolio.update_position(crypto, "buy", units, price)
                trades.append(f"Bought {units:.6f} {crypto} at ${price:.2f}")
            elif (
                action == "sell"
                and crypto in portfolio.positions
                and portfolio.positions[crypto]["long"] > 0
            ):
                units = min(
                    quantity_dollars / price, portfolio.positions[crypto]["long"]
                )
                portfolio.update_position(crypto, "sell", units, price)
                trades.append(f"Sold {units:.6f} {crypto} at ${price:.2f}")
            elif action == "short":
                margin_needed = quantity_dollars * 0.5
                if portfolio.cash >= margin_needed:
                    units = quantity_dollars / price
                    portfolio.update_position(crypto, "short", units, price)
                    trades.append(f"Shorted {units:.6f} {crypto} at ${price:.2f}")
            elif (
                action == "cover"
                and crypto in portfolio.positions
                and portfolio.positions[crypto]["short"] > 0
            ):
                units = min(
                    quantity_dollars / price, portfolio.positions[crypto]["short"]
                )
                portfolio.update_position(crypto, "cover", units, price)
                trades.append(f"Covered {units:.6f} {crypto} at ${price:.2f}")
            elif action == "hold":
                trades.append(f"Held {crypto}")

        # record the results
        value_t = portfolio.get_value(current_prices)
        next_day_prices = {}
        for crypto in selected_cryptos:
            try:
                next_day_str = dates[t + 1].strftime("%Y-%m-%d")
                idx = next(
                    i
                    for i, (d, p) in enumerate(historical_prices[crypto])
                    if d == next_day_str
                )
                next_day_prices[crypto] = historical_prices[crypto][idx][1]
            except StopIteration:
                next_day_prices[crypto] = current_prices[crypto]
        value_t1 = portfolio.get_value(next_day_prices)
        daily_pnl = value_t1 - value_t
        records.append(
            {
                "day": day_t,
                "portfolio_value": value_t,
                "daily_pnl": daily_pnl,
                "trades": ", ".join(trades) or "No trades",
            }
        )

    # display backtest results
    print(colored("\nBacktest Results:", "green", attrs=["bold"]))
    table = [
        [
            r["day"],
            f"${r['portfolio_value']:.2f}",
            colored(
                f"${r['daily_pnl']:.2f}",
                (
                    "green"
                    if r["daily_pnl"] > 0
                    else "red" if r["daily_pnl"] < 0 else "white"
                ),
            ),
            r["trades"],
        ]
        for r in records
    ]
    print(
        tabulate(
            table,
            headers=["Day", "Portfolio Value", "Daily P&L", "Trades"],
            tablefmt="grid",
        )
    )


if __name__ == "__main__":
    backtest()
