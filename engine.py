from decimal import Decimal
from typing import Dict, List, Optional
from models import Order, Trade, OrderType, Side
from order_book import OrderBook

class MatchingEngine:
    def __init__(self):
        self.books: Dict[str, OrderBook] = {}
        self.trade_log: List[Trade] = []

    def get_or_create_book(self, symbol: str) -> OrderBook:
        if symbol not in self.books:
            self.books[symbol] = OrderBook(symbol)
        return self.books[symbol]

    def submit_order(self, symbol: str, order_type: str, side: str, quantity: Decimal, price: Optional[Decimal] = None) -> Dict:
        book = self.get_or_create_book(symbol)
        order = Order(symbol, OrderType(order_type), Side(side), quantity, price)
        trades = []
        if order.order_type == OrderType.MARKET:
            trades = book.add_order(order)
        elif order.order_type == OrderType.LIMIT:
            trades = book.add_order(order)
        elif order.order_type == OrderType.IOC:
            trades = book.add_order(order)
            if order.remaining > 0:
                order.remaining = Decimal('0')  # Cancel unfilled
        elif order.order_type == OrderType.FOK:
            # Check if fully fillable
            preview_order = Order(symbol, OrderType.LIMIT, Side(side), quantity, price)
            preview_trades = book._match(preview_order, book.asks if side == Side.BUY else book.bids, book.ask_prices if side == Side.BUY else book.bid_prices, ascending=(side == Side.BUY))
            total_fill = sum(t.quantity for t in preview_trades)
            if total_fill == quantity:
                trades = book.add_order(order)
            else:
                order.remaining = quantity  # Not filled at all
        self.trade_log.extend(trades)
        return {
            "order_id": order.id,
            "trades": [self.trade_to_dict(t) for t in trades],
            "remaining": str(order.remaining)
        }

    def trade_to_dict(self, trade: Trade) -> Dict:
        return {
            "timestamp": trade.timestamp.isoformat() + "Z",
            "symbol": trade.symbol,
            "trade_id": trade.trade_id,
            "price": str(trade.price),
            "quantity": str(trade.quantity),
            "aggressor_side": trade.aggressor_side,
            "maker_order_id": trade.maker_order_id,
            "taker_order_id": trade.taker_order_id
        }

    def get_bbo(self, symbol: str):
        book = self.get_or_create_book(symbol)
        best_bid, best_ask = book.get_bbo()
        return {"best_bid": str(best_bid) if best_bid else None, "best_ask": str(best_ask) if best_ask else None}

    def get_depth(self, symbol: str, depth: int = 10):
        book = self.get_or_create_book(symbol)
        return book.get_depth(depth)

    def get_trades(self, symbol: str, limit: int = 50):
        return [self.trade_to_dict(t) for t in self.trade_log if t.symbol == symbol][-limit:]
