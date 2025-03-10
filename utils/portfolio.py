class Portfolio:
    def __init__(self, initial_cash=100000):
        # initialize portfolio with cash, positions, and margin requirement
        self.cash = initial_cash  # starting cash
        self.positions = {}  # dictionary to hold positions
        self.margin_requirement = 0.5  # margin req

    def update_position(self, ticker, action, units, price):
        # update a position based on action
        if ticker not in self.positions:
            self.positions[ticker] = {"long": 0.0, "short": 0.0}  # init if new

        if action == "buy":
            # handle buy
            cost = units * price  # calculate cost
            if self.cash >= cost:
                # check enough cash
                self.cash -= cost  # deduct cost
                self.positions[ticker]["long"] += units  # increase long pos
        elif action == "sell":
            # handle sell
            if self.positions[ticker]["long"] >= units:
                # check enough units
                self.cash += units * price  # credit cash
                self.positions[ticker]["long"] -= units  # reduce long pos
        elif action == "short":
            # handle short
            margin_needed = (units * price) * self.margin_requirement  # calc margin
            if self.cash >= margin_needed:
                # check enough cash
                self.cash -= margin_needed  # deduct margin
                self.positions[ticker]["short"] += units  # increase short pos
        elif action == "cover":
            # handle cover
            if self.positions[ticker]["short"] >= units:
                # check enough units
                cost = units * price  # calculate cost
                self.cash -= cost  # deduct cost
                margin_released = (units * price) * self.margin_requirement  # calc margin release
                self.cash += margin_released  # credit margin
                self.positions[ticker]["short"] -= units  # reduce short pos

    def get_state(self):
        # return current state
        return {"cash": self.cash, "positions": self.positions}  # cash and positions

    def get_value(self, current_prices):
        # calculate total value
        value = self.cash  # start with cash
        for ticker, pos in self.positions.items():
            # loop through positions
            price = current_prices.get(ticker, 0)  # get current price
            value += pos["long"] * price - pos["short"] * price  # add long, subtract short
        return value  # return total value