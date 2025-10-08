from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional
from engine import MatchingEngine
import asyncio
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI()
engine = MatchingEngine()

class OrderRequest(BaseModel):
    symbol: str
    order_type: str
    side: str
    quantity: Decimal
    price: Optional[Decimal] = None

@app.post("/order")
async def submit_order(order: OrderRequest):
    try:
        logger.info(f"Order received: {order}")
        result = engine.submit_order(
            symbol=order.symbol,
            order_type=order.order_type,
            side=order.side,
            quantity=order.quantity,
            price=order.price
        )
        logger.info(f"Order result: {result}")
        return JSONResponse(result)
    except Exception as e:
        logger.error(f"Order error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# WebSocket manager for broadcasting
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

market_data_manager = ConnectionManager()
trade_feed_manager = ConnectionManager()

@app.get("/")
def root():
    return {"message": "Welcome to the Crypto Matching Engine API! Visit /docs for API documentation."}

@app.websocket("/ws/marketdata/{symbol}")
async def market_data_ws(websocket: WebSocket, symbol: str):
    await market_data_manager.connect(websocket)
    logger.info(f"Market data WebSocket connected: {symbol}")
    try:
        while True:
            bbo = engine.get_bbo(symbol)
            depth = engine.get_depth(symbol)
            message = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "symbol": symbol,
                "bids": depth["bids"],
                "asks": depth["asks"],
                "best_bid": bbo["best_bid"],
                "best_ask": bbo["best_ask"]
            }
            await websocket.send_json(message)
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        market_data_manager.disconnect(websocket)
        logger.info(f"Market data WebSocket disconnected: {symbol}")

@app.websocket("/ws/trades/{symbol}")
async def trade_feed_ws(websocket: WebSocket, symbol: str):
    await trade_feed_manager.connect(websocket)
    logger.info(f"Trade feed WebSocket connected: {symbol}")
    last_sent = 0
    try:
        while True:
            trades = engine.get_trades(symbol)
            if len(trades) > last_sent:
                for trade in trades[last_sent:]:
                    await websocket.send_json(trade)
                    logger.info(f"Trade sent: {trade}")
                last_sent = len(trades)
            await asyncio.sleep(0.2)
    except WebSocketDisconnect:
        trade_feed_manager.disconnect(websocket)
        logger.info(f"Trade feed WebSocket disconnected: {symbol}")
