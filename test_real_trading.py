#!/usr/bin/env python3
"""
Test script for real trading functionality
"""
import sys
import json
from database import Database
from exchange_client import create_exchange_client

def test_database_migration():
    """Test database structure"""
    print("[TEST] Testing database migration...")

    try:
        db = Database('test_trading_bot.db')
        db.init_db()

        # Test adding a model with real trading configuration
        model_id = db.add_model(
            name="Test Real Trading Model",
            api_key="test_api_key",
            api_url="https://api.openai.com/v1",
            model_name="gpt-4",
            initial_capital=10000,
            trading_mode="real",
            exchange_name="binance",
            exchange_api_key="test_exchange_key",
            exchange_api_secret="test_exchange_secret",
            trading_enabled=True,
            max_trade_amount=500
        )

        # Retrieve model and verify configuration
        model = db.get_model(model_id)

        required_fields = [
            'trading_mode', 'exchange_name', 'exchange_api_key',
            'exchange_api_secret', 'trading_enabled', 'max_trade_amount'
        ]

        for field in required_fields:
            if field not in model:
                print(f"[ERROR] Missing field: {field}")
                return False

        print(f"[SUCCESS] Database structure test passed. Model ID: {model_id}")
        return True

    except Exception as e:
        print(f"[ERROR] Database test failed: {e}")
        return False

def test_exchange_client():
    """Test exchange client creation"""
    print("[TEST] Testing exchange client...")

    try:
        # Test with invalid credentials (should fail gracefully)
        client = create_exchange_client(
            exchange_name="binance",
            api_key="invalid_key",
            api_secret="invalid_secret",
            test_mode=True
        )

        if client is None:
            print("[ERROR] Exchange client creation returned None")
            return False

        # Test connection (should fail with invalid credentials)
        success, message = client.test_connection()

        if success:
            print("[WARN] Connection succeeded with invalid credentials (unexpected)")
        else:
            print(f"[SUCCESS] Connection failed as expected: {message}")

        return True

    except Exception as e:
        print(f"[ERROR] Exchange client test failed: {e}")
        return False

def test_trading_engine():
    """Test trading engine initialization"""
    print("[TEST] Testing trading engine...")

    try:
        from trading_engine import TradingEngine
        from market_data import MarketDataFetcher
        from ai_trader import AITrader

        db = Database('test_trading_bot.db')
        market_fetcher = MarketDataFetcher()

        # Create AI trader
        ai_trader = AITrader(
            api_key="test_key",
            api_url="https://api.openai.com/v1",
            model_name="gpt-4"
        )

        # Get the test model we created earlier
        models = db.get_all_models()
        test_model = None
        for model in models:
            if model['name'] == "Test Real Trading Model":
                test_model = model
                break

        if not test_model:
            print("[ERROR] Test model not found")
            return False

        # Initialize trading engine
        engine = TradingEngine(
            model_id=test_model['id'],
            db=db,
            market_fetcher=market_fetcher,
            ai_trader=ai_trader
        )

        # Check if trading mode is correctly detected
        if engine.trading_mode != 'real':
            print(f"[ERROR] Expected trading_mode='real', got '{engine.trading_mode}'")
            return False

        print(f"[SUCCESS] Trading engine test passed. Mode: {engine.trading_mode}")
        return True

    except Exception as e:
        print(f"[ERROR] Trading engine test failed: {e}")
        return False

def test_api_integration():
    """Test Flask API integration"""
    print("[TEST] Testing Flask API integration...")

    try:
        from app import app

        with app.test_client() as client:
            # Test adding a model with real trading configuration
            test_data = {
                "name": "API Test Model",
                "api_key": "test_api_key",
                "api_url": "https://api.openai.com/v1",
                "model_name": "gpt-4",
                "initial_capital": 5000,
                "trading_mode": "real",
                "exchange_name": "binance",
                "exchange_api_key": "test_exchange_key",
                "exchange_api_secret": "test_exchange_secret",
                "trading_enabled": True,
                "max_trade_amount": 200
            }

            response = client.post('/api/models',
                                 data=json.dumps(test_data),
                                 content_type='application/json')

            if response.status_code != 200:
                print(f"[ERROR] API returned status {response.status_code}")
                return False

            response_data = json.loads(response.data)
            model_id = response_data.get('id')

            if not model_id:
                print("[ERROR] No model ID returned from API")
                return False

            print(f"[SUCCESS] API integration test passed. Model ID: {model_id}")
            return True

    except Exception as e:
        print(f"[ERROR] API integration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("AI Trading Game - Real Trading Tests")
    print("=" * 60)

    tests = [
        ("Database Migration", test_database_migration),
        ("Exchange Client", test_exchange_client),
        ("Trading Engine", test_trading_engine),
        ("API Integration", test_api_integration)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n{'-' * 40}")
        print(f"Running: {test_name}")
        print(f"{'-' * 40}")

        if test_func():
            passed += 1
            print(f"[PASSED] {test_name}")
        else:
            print(f"[FAILED] {test_name}")

    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    print("=" * 60)

    if passed == total:
        print("[SUCCESS] All tests passed!")
        print("\nThe real trading functionality has been successfully implemented.")
        print("You can now:")
        print("1. Run 'python setup_real_trading.py' to set up your environment")
        print("2. Configure exchange API credentials")
        print("3. Start real trading with small amounts on testnet")
    else:
        print("[ERROR] Some tests failed. Please check the implementation.")
        sys.exit(1)

if __name__ == '__main__':
    main()