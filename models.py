from enum import Enum
from typing import Optional
from uuid import uuid4
from datetime import datetime
from decimal import Decimal

class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    IOC = "ioc"
    FOK = "fok"

class Side(str, Enum):
    BUY = "buy"
    SELL = "sell"

class Order:
    def __init__(self, symbol: str, order_type: OrderType, side: Side, quantity: Decimal, price: Optional[Decimal], timestamp: Optional[datetime] = None):
        self.id = str(uuid4())
        self.symbol = symbol
        self.order_type = order_type
        self.side = side
        self.quantity = quantity
        self.price = price
        self.timestamp = timestamp or datetime.utcnow()
        self.remaining = quantity

class Trade:
    def __init__(self, symbol: str, price: Decimal, quantity: Decimal, aggressor_side: Side, maker_order_id: str, taker_order_id: str):
        self.trade_id = str(uuid4())
        self.symbol = symbol
        self.price = price
        self.quantity = quantity
        self.aggressor_side = aggressor_side
        self.maker_order_id = maker_order_id
        self.taker_order_id = taker_order_id
        self.timestamp = datetime.utcnow()

class OrderBookLevel:
    def __init__(self, price: Decimal):
        self.price = price
        self.orders = []  # FIFO queue of Order objects

    def add_order(self, order: Order):
        self.orders.append(order)

    def remove_order(self, order: Order):
        self.orders = [o for o in self.orders if o.id != order.id]

    def total_quantity(self):
        return sum(o.remaining for o in self.orders)
