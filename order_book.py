from decimal import Decimal
from collections import defaultdict, deque
from typing import List, Optional, Dict, Tuple
from models import Order, Trade, OrderType, Side, OrderBookLevel

class OrderBook:
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.bids: Dict[Decimal, OrderBookLevel] = defaultdict(lambda: OrderBookLevel(price=None))
        self.asks: Dict[Decimal, OrderBookLevel] = defaultdict(lambda: OrderBookLevel(price=None))
        self.bid_prices = []  # descending
        self.ask_prices = []  # ascending
        self.trades: List[Trade] = []

    def _update_price_levels(self):
        self.bid_prices = sorted([p for p in self.bids if self.bids[p].orders], reverse=True)
        self.ask_prices = sorted([p for p in self.asks if self.asks[p].orders])

    def get_bbo(self) -> Tuple[Optional[Decimal], Optional[Decimal]]:
        best_bid = self.bid_prices[0] if self.bid_prices else None
        best_ask = self.ask_prices[0] if self.ask_prices else None
        return best_bid, best_ask

    def get_depth(self, depth: int = 10):
        bids = [[str(p), str(self.bids[p].total_quantity())] for p in self.bid_prices[:depth]]
        asks = [[str(p), str(self.asks[p].total_quantity())] for p in self.ask_prices[:depth]]
        return {"bids": bids, "asks": asks}

    def add_order(self, order: Order) -> List[Trade]:
        trades = []
        if order.side == Side.BUY:
            trades = self._match(order, self.asks, self.ask_prices, ascending=True)
            if order.remaining > 0 and order.order_type in [OrderType.LIMIT]:
                if order.price not in self.bids:
                    self.bids[order.price] = OrderBookLevel(order.price)
                self.bids[order.price].add_order(order)
        else:
            trades = self._match(order, self.bids, self.bid_prices, ascending=False)
            if order.remaining > 0 and order.order_type in [OrderType.LIMIT]:
                if order.price not in self.asks:
                    self.asks[order.price] = OrderBookLevel(order.price)
                self.asks[order.price].add_order(order)
        self._update_price_levels()
        self.trades.extend(trades)
        return trades

    def _match(self, order: Order, book: Dict[Decimal, OrderBookLevel], price_levels: List[Decimal], ascending: bool) -> List[Trade]:
        trades = []
        prices = sorted(price_levels)
        if not ascending:
            prices = list(reversed(prices))
        for price in prices:
            if order.remaining <= 0:
                break
            if (order.side == Side.BUY and (order.order_type == OrderType.MARKET or order.price >= price)) or \
               (order.side == Side.SELL and (order.order_type == OrderType.MARKET or order.price <= price)):
                level = book[price]
                for resting_order in list(level.orders):
                    if order.remaining <= 0:
                        break
                    trade_qty = min(order.remaining, resting_order.remaining)
                    trade = Trade(
                        symbol=order.symbol,
                        price=price,
                        quantity=trade_qty,
                        aggressor_side=order.side,
                        maker_order_id=resting_order.id,
                        taker_order_id=order.id
                    )
                    trades.append(trade)
                    order.remaining -= trade_qty
                    resting_order.remaining -= trade_qty
                    if resting_order.remaining == 0:
                        level.remove_order(resting_order)
                if not level.orders:
                    del book[price]
        return trades

    def cancel_order(self, order_id: str) -> bool:
        for book in [self.bids, self.asks]:
            for level in book.values():
                for order in level.orders:
                    if order.id == order_id:
                        level.remove_order(order)
                        self._update_price_levels()
                        return True
        return False
