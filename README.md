# Crypto Matching Engine

A high-performance cryptocurrency matching engine implementing price-time priority and internal order protection, inspired by REG NMS principles.

## Features
- Real-time BBO and order book
- Market, Limit, IOC, FOK order types
- REST API for order submission
- WebSocket APIs for market data and trade execution
- Comprehensive logging and error handling
- Unit tests for core logic

## System Architecture
- **Matching Engine**: Central class managing order books for each symbol, enforcing price-time priority and internal order protection.
- **Order Book**: Maintains bids and asks as price levels, each with FIFO queues of orders.
- **APIs**: FastAPI-based REST and WebSocket endpoints for order submission and data dissemination.

## Data Structures
- **Order**: Represents a user order (id, symbol, type, side, quantity, price, timestamp, remaining).
- **Trade**: Represents a trade execution (trade_id, symbol, price, quantity, aggressor_side, maker_order_id, taker_order_id, timestamp).
- **OrderBookLevel**: Represents a price level with a FIFO queue of orders.

## Matching Algorithm
- **Price-Time Priority**: Orders are matched by best price, then by arrival time (FIFO at each price).
- **Internal Order Protection**: No trade-throughs; marketable orders always match at the best available price(s).
- **Order Types**:
    - **Market**: Fills at best available prices.
    - **Limit**: Fills at specified price or better, rests if not filled.
    - **IOC**: Fills as much as possible immediately, cancels remainder.
    - **FOK**: Fills entire order immediately or cancels fully.

## API Specifications
### REST API
- **POST /order**
    - **Request**:
        - symbol: str (e.g., "BTC-USDT")
        - order_type: "market" | "limit" | "ioc" | "fok"
        - side: "buy" | "sell"
        - quantity: decimal
        - price: decimal (required for limit, ioc, fok)
    - **Response**:
        - order_id: str
        - trades: list of trade execution reports
        - remaining: str (unfilled quantity)

### WebSocket APIs
- **/ws/marketdata/{symbol}**
    - Streams real-time BBO and top 10 levels of order book depth.
    - Sample message:
    ```json
    {
      "timestamp": "YYYY-MM-DDTHH:MM:SS.ssssssZ",
      "symbol": "BTC-USDT",
      "asks": [["30100", "2.5"]],
      "bids": [["30000", "1.0"]],
      "best_bid": "30000",
      "best_ask": "30100"
    }
    ```
- **/ws/trades/{symbol}**
    - Streams trade execution reports as they occur.
    - Sample message:
    ```json
    {
      "timestamp": "YYYY-MM-DDTHH:MM:SS.ssssssZ",
      "symbol": "BTC-USDT",
      "trade_id": "unique_trade_identifier",
      "price": "execution_price",
      "quantity": "executed_quantity",
      "aggressor_side": "buy/sell",
      "maker_order_id": "id_of_the_resting_order",
      "taker_order_id": "id_of_the_incoming_order"
    }
    ```

## Running the Engine
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Testing
```bash
pytest
```

## Design Trade-offs
- **Python** chosen for rapid development and readability; for ultra-high-frequency trading, C++ or Rust may be preferred.
- **In-memory order book** for simplicity; persistence can be added for production.
- **Single-threaded** for clarity; concurrency can be added for higher throughput.
