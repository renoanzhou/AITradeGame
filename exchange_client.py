"""
Exchange client for real trading operations
"""
import time
import hashlib
import hmac
import requests
from typing import Dict, Optional, Tuple
from decimal import Decimal

class ExchangeClient:
    """Client for interacting with cryptocurrency exchanges"""

    def __init__(self, exchange_name: str, api_key: str, api_secret: str, test_mode: bool = True):
        self.exchange_name = exchange_name.lower()
        self.api_key = api_key
        self.api_secret = api_secret
        self.test_mode = test_mode

        # Exchange-specific configurations
        if self.exchange_name == 'binance':
            self.base_url = "https://api.binance.com" if not test_mode else "https://testnet.binance.vision"
            self.client = BinanceClient(api_key, api_secret, self.base_url)
        elif self.exchange_name == 'okx':
            self.base_url = "https://www.okx.com" if not test_mode else "https://www.okx.com"  # OKX uses same URL for test
            self.client = OKXClient(api_key, api_secret, self.base_url)
        else:
            raise ValueError(f"Unsupported exchange: {exchange_name}")

    def test_connection(self) -> Tuple[bool, str]:
        """Test API connection and credentials"""
        try:
            account_info = self.get_account_info()
            if account_info:
                return True, "Connection successful"
            else:
                return False, "Failed to get account info"
        except Exception as e:
            return False, f"Connection failed: {str(e)}"

    def get_account_info(self) -> Optional[Dict]:
        """Get account information and balances"""
        return self.client.get_account_info()

    def get_symbol_price(self, symbol: str) -> Optional[float]:
        """Get current price for a trading symbol"""
        return self.client.get_symbol_price(symbol)

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Optional[Dict]:
        """Place a market order"""
        try:
            return self.client.place_market_order(symbol, side, quantity)
        except Exception as e:
            print(f"[ERROR] Order placement failed: {e}")
            return None

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Optional[Dict]:
        """Place a limit order"""
        try:
            return self.client.place_limit_order(symbol, side, quantity, price)
        except Exception as e:
            print(f"[ERROR] Order placement failed: {e}")
            return None

    def get_order_status(self, symbol: str, order_id: str) -> Optional[Dict]:
        """Get order status"""
        try:
            return self.client.get_order_status(symbol, order_id)
        except Exception as e:
            print(f"[ERROR] Get order status failed: {e}")
            return None

    def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel an order"""
        try:
            return self.client.cancel_order(symbol, order_id)
        except Exception as e:
            print(f"[ERROR] Order cancellation failed: {e}")
            return False


class BinanceClient:
    """Binance API client"""

    def __init__(self, api_key: str, api_secret: str, base_url: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        })

    def _sign_request(self, params: Dict) -> Dict:
        """Sign request with HMAC-SHA256"""
        params['timestamp'] = int(time.time() * 1000)
        query_string = '&'.join([f"{k}={v}" for k, v in sorted(params.items())])
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        params['signature'] = signature
        return params

    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        try:
            params = self._sign_request({})
            response = self.session.get(f"{self.base_url}/api/v3/account", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Get account info failed: {e}")
            return None

    def get_symbol_price(self, symbol: str) -> Optional[float]:
        """Get symbol price"""
        try:
            response = self.session.get(f"{self.base_url}/api/v3/ticker/price", params={'symbol': symbol})
            response.raise_for_status()
            return float(response.json()['price'])
        except Exception as e:
            print(f"[ERROR] Get symbol price failed: {e}")
            return None

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Optional[Dict]:
        """Place market order"""
        try:
            params = {
                'symbol': symbol,
                'side': side.upper(),
                'type': 'MARKET',
                'quantity': f"{quantity:.6f}"
            }
            params = self._sign_request(params)
            response = self.session.post(f"{self.base_url}/api/v3/order", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Market order failed: {e}")
            return None

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Optional[Dict]:
        """Place limit order"""
        try:
            params = {
                'symbol': symbol,
                'side': side.upper(),
                'type': 'LIMIT',
                'timeInForce': 'GTC',
                'quantity': f"{quantity:.6f}",
                'price': f"{price:.2f}"
            }
            params = self._sign_request(params)
            response = self.session.post(f"{self.base_url}/api/v3/order", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Limit order failed: {e}")
            return None

    def get_order_status(self, symbol: str, order_id: str) -> Optional[Dict]:
        """Get order status"""
        try:
            params = {'symbol': symbol, 'orderId': order_id}
            params = self._sign_request(params)
            response = self.session.get(f"{self.base_url}/api/v3/order", params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Get order status failed: {e}")
            return None

    def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel order"""
        try:
            params = {'symbol': symbol, 'orderId': order_id}
            params = self._sign_request(params)
            response = self.session.delete(f"{self.base_url}/api/v3/order", params=params)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"[ERROR] Cancel order failed: {e}")
            return False


class OKXClient:
    """OKX API client (simplified implementation)"""

    def __init__(self, api_key: str, api_secret: str, base_url: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        # Note: OKX API implementation would require additional passphrase and signing logic
        # This is a simplified placeholder

    def get_account_info(self) -> Optional[Dict]:
        """Get account information - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return None

    def get_symbol_price(self, symbol: str) -> Optional[float]:
        """Get symbol price - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return None

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Optional[Dict]:
        """Place market order - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return None

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Optional[Dict]:
        """Place limit order - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return None

    def get_order_status(self, symbol: str, order_id: str) -> Optional[Dict]:
        """Get order status - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return None

    def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel order - placeholder implementation"""
        print("[WARN] OKX client not fully implemented")
        return False


# Utility function to create exchange client
def create_exchange_client(exchange_name: str, api_key: str, api_secret: str,
                          test_mode: bool = True) -> Optional[ExchangeClient]:
    """Create exchange client based on exchange name"""
    try:
        return ExchangeClient(exchange_name, api_key, api_secret, test_mode)
    except Exception as e:
        print(f"[ERROR] Failed to create exchange client: {e}")
        return None