class Portfolio:
    def __init__(self, initial_cash=100000):
        self.cash = initial_cash
        self.positions = {}  # {ticker: {"long": units, "short": units}}
        self.margin_requirement = 0.5

    def update_position(self, ticker, action, units, price):
        if ticker not in self.positions:
            self.positions[ticker] = {"long": 0.0, "short": 0.0}

        if action == "buy":
            cost = units * price
            if self.cash >= cost:
                self.cash -= cost
                self.positions[ticker]["long"] += units
        elif action == "sell":
            if self.positions[ticker]["long"] >= units:
                self.cash += units * price
                self.positions[ticker]["long"] -= units
        elif action == "short":
            margin_needed = (units * price) * self.margin_requirement
            if self.cash >= margin_needed:
                self.cash -= margin_needed
                self.positions[ticker]["short"] += units
        elif action == "cover":
            if self.positions[ticker]["short"] >= units:
                cost = units * price
                self.cash -= cost
                margin_released = (units * price) * self.margin_requirement
                self.cash += margin_released
                self.positions[ticker]["short"] -= units

    def get_state(self):
        return {"cash": self.cash, "positions": self.positions}

    def get_value(self, current_prices):
        value = self.cash
        for ticker, pos in self.positions.items():
            price = current_prices.get(ticker, 0)
            value += pos["long"] * price - pos["short"] * price
        return value