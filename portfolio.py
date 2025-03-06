class Portfolio:
    def __init__(self, initial_cash=100000):
        self.cash = initial_cash
        self.positions = {}  # {ticker: {"long": dollars, "short": dollars}}
        self.margin_requirement = 0.5  # 50% margin for shorts

    def update_position(self, ticker, action, quantity, price):
        if ticker not in self.positions:
            self.positions[ticker] = {"long": 0, "short": 0}

        if action == "buy":
            if self.cash >= quantity:
                self.cash -= quantity
                self.positions[ticker]["long"] += quantity
        elif action == "sell" and self.positions[ticker]["long"] >= quantity:
            self.cash += quantity
            self.positions[ticker]["long"] -= quantity
        elif action == "short":
            margin_needed = quantity * self.margin_requirement
            if self.cash >= margin_needed:
                self.cash -= margin_needed
                self.positions[ticker]["short"] += quantity
        elif action == "cover" and self.positions[ticker]["short"] >= quantity:
            profit_loss = (self.positions[ticker]["short"] - quantity) * price
            self.cash += profit_loss + (quantity * self.margin_requirement)
            self.positions[ticker]["short"] -= quantity

    def get_state(self):
        return {"cash": self.cash, "positions": self.positions}