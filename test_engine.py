import pytest
from decimal import Decimal
from engine import MatchingEngine

def test_limit_order_match():
    engine = MatchingEngine()
    # Add a sell limit order
    engine.submit_order("BTC-USDT", "limit", "sell", Decimal("1.0"), Decimal("30000"))
    # Add a buy limit order that matches
    result = engine.submit_order("BTC-USDT", "limit", "buy", Decimal("1.0"), Decimal("31000"))
    assert len(result["trades"]) == 1
    assert result["trades"][0]["price"] == "30000"
    assert result["remaining"] == "0"

def test_market_order_match():
    engine = MatchingEngine()
    engine.submit_order("BTC-USDT", "limit", "sell", Decimal("2.0"), Decimal("30000"))
    result = engine.submit_order("BTC-USDT", "market", "buy", Decimal("1.5"))
    assert len(result["trades"]) == 1
    assert result["trades"][0]["quantity"] == "1.5"
    assert result["remaining"] == "0"

def test_ioc_order():
    engine = MatchingEngine()
    engine.submit_order("BTC-USDT", "limit", "sell", Decimal("1.0"), Decimal("30000"))
    result = engine.submit_order("BTC-USDT", "ioc", "buy", Decimal("2.0"), Decimal("31000"))
    assert len(result["trades"]) == 1
    assert result["remaining"] == "0"

def test_fok_order_full_fill():
    engine = MatchingEngine()
    engine.submit_order("BTC-USDT", "limit", "sell", Decimal("2.0"), Decimal("30000"))
    result = engine.submit_order("BTC-USDT", "fok", "buy", Decimal("2.0"), Decimal("31000"))
    assert len(result["trades"]) == 1
    assert result["remaining"] == "0"

def test_fok_order_no_fill():
    engine = MatchingEngine()
    engine.submit_order("BTC-USDT", "limit", "sell", Decimal("1.0"), Decimal("30000"))
    result = engine.submit_order("BTC-USDT", "fok", "buy", Decimal("2.0"), Decimal("31000"))
    assert len(result["trades"]) == 0
    assert result["remaining"] == "2.0"
