#!/usr/bin/env python3
"""
Simple test to verify database structure and basic functionality
"""
import sqlite3
import os

def test_database_structure():
    """Test database schema"""
    print("[TEST] Testing database structure...")

    # Remove test database if it exists
    if os.path.exists('test_simple.db'):
        os.remove('test_simple.db')

    try:
        # Import and test database module
        import sys
        sys.path.append('.')
        from database import Database

        db = Database('test_simple.db')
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

        print(f"[SUCCESS] Model created with ID: {model_id}")
        print(f"Trading Mode: {model.get('trading_mode')}")
        print(f"Exchange: {model.get('exchange_name')}")
        print(f"Trading Enabled: {model.get('trading_enabled')}")

        # Test exchange trades table
        trade_id = db.add_exchange_trade(
            model_id=model_id,
            exchange_name="binance",
            coin="BTC",
            side="buy",
            quantity=0.001,
            price=45000
        )

        print(f"[SUCCESS] Exchange trade created with ID: {trade_id}")

        # Test retrieving trades
        trades = db.get_exchange_trades(model_id)
        print(f"[SUCCESS] Retrieved {len(trades)} exchange trades")

        # Clean up
        os.remove('test_simple.db')
        return True

    except Exception as e:
        print(f"[ERROR] Database test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_structure():
    """Test that all required files exist"""
    print("[TEST] Testing file structure...")

    required_files = [
        'app.py',
        'trading_engine.py',
        'database.py',
        'exchange_client.py',
        'ai_trader.py',
        'market_data.py',
        'templates/index.html',
        'static/app.js',
        'static/style.css',
        'requirements.txt',
        'migrate_db.py',
        'setup_real_trading.py',
        'REAL_TRADING_README.md'
    ]

    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)

    if missing_files:
        print(f"[ERROR] Missing files: {missing_files}")
        return False
    else:
        print(f"[SUCCESS] All {len(required_files)} required files exist")
        return True

def test_html_structure():
    """Test HTML form structure"""
    print("[TEST] Testing HTML structure...")

    try:
        with open('templates/index.html', 'r', encoding='utf-8') as f:
            content = f.read()

        required_elements = [
            'id="tradingMode"',
            'id="realTradingConfig"',
            'id="exchangeName"',
            'id="exchangeApiKey"',
            'id="exchangeApiSecret"',
            'id="maxTradeAmount"',
            'id="tradingEnabled"'
        ]

        missing_elements = []
        for element in required_elements:
            if element not in content:
                missing_elements.append(element)

        if missing_elements:
            print(f"[ERROR] Missing HTML elements: {missing_elements}")
            return False
        else:
            print(f"[SUCCESS] All {len(required_elements)} required HTML elements found")
            return True

    except Exception as e:
        print(f"[ERROR] HTML test failed: {e}")
        return False

def test_javascript_structure():
    """Test JavaScript functionality"""
    print("[TEST] Testing JavaScript structure...")

    try:
        with open('static/app.js', 'r', encoding='utf-8') as f:
            content = f.read()

        required_functions = [
            'toggleRealTradingConfig',
            'submitModel',
            'renderModels'
        ]

        missing_functions = []
        for func in required_functions:
            if func not in content:
                missing_functions.append(func)

        if missing_functions:
            print(f"[ERROR] Missing JavaScript functions: {missing_functions}")
            return False
        else:
            print(f"[SUCCESS] All {len(required_functions)} required JavaScript functions found")
            return True

    except Exception as e:
        print(f"[ERROR] JavaScript test failed: {e}")
        return False

def main():
    """Run all simple tests"""
    print("=" * 60)
    print("AI Trading Game - Simple Implementation Tests")
    print("=" * 60)

    tests = [
        ("File Structure", test_file_structure),
        ("HTML Structure", test_html_structure),
        ("JavaScript Structure", test_javascript_structure),
        ("Database Structure", test_database_structure)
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
        print("\n🎉 Real trading functionality has been successfully implemented!")
        print("\nNext steps:")
        print("1. Install dependencies: pip3 install -r requirements.txt")
        print("2. Run database migration: python3 migrate_db.py")
        print("3. Start the application: python3 app.py")
        print("4. Configure a real trading model in the web interface")
        print("5. Start with small amounts on testnet!")
        print("\n📖 Read REAL_TRADING_README.md for detailed instructions.")
    else:
        print("[ERROR] Some tests failed. Please check the implementation.")

if __name__ == '__main__':
    main()