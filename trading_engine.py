from datetime import datetime
from typing import Dict, Optional
import json

from exchange_client import create_exchange_client

class TradingEngine:
    def __init__(self, model_id: int, db, market_fetcher, ai_trader):
        self.model_id = model_id
        self.db = db
        self.market_fetcher = market_fetcher
        self.ai_trader = ai_trader
        self.coins = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP', 'DOGE']

        # Get model configuration
        model = self.db.get_model(model_id)
        self.trading_mode = model.get('trading_mode', 'simulation')
        self.exchange_client = None

        # Initialize exchange client for real trading
        if self.trading_mode == 'real' and model.get('trading_enabled', False):
            try:
                self.exchange_client = create_exchange_client(
                    exchange_name=model['exchange_name'],
                    api_key=model['exchange_api_key'],
                    api_secret=model['exchange_api_secret'],
                    test_mode=True  # Always use test mode for safety
                )
                if self.exchange_client:
                    print(f"[INFO] Exchange client initialized for {model['exchange_name']}")
                else:
                    print(f"[ERROR] Failed to initialize exchange client")
            except Exception as e:
                print(f"[ERROR] Exchange client initialization failed: {e}")
                self.exchange_client = None
    
    def execute_trading_cycle(self) -> Dict:
        try:
            market_state = self._get_market_state()
            
            current_prices = {coin: market_state[coin]['price'] for coin in market_state}
            
            portfolio = self.db.get_portfolio(self.model_id, current_prices)
            
            account_info = self._build_account_info(portfolio)
            
            decisions = self.ai_trader.make_decision(
                market_state, portfolio, account_info
            )
            
            self.db.add_conversation(
                self.model_id,
                user_prompt=self._format_prompt(market_state, portfolio, account_info),
                ai_response=json.dumps(decisions, ensure_ascii=False),
                cot_trace=''
            )
            
            execution_results = self._execute_decisions(decisions, market_state, portfolio)
            
            updated_portfolio = self.db.get_portfolio(self.model_id, current_prices)
            self.db.record_account_value(
                self.model_id,
                updated_portfolio['total_value'],
                updated_portfolio['cash'],
                updated_portfolio['positions_value']
            )
            
            return {
                'success': True,
                'decisions': decisions,
                'executions': execution_results,
                'portfolio': updated_portfolio
            }
            
        except Exception as e:
            print(f"[ERROR] Trading cycle failed (Model {self.model_id}): {e}")
            import traceback
            print(traceback.format_exc())
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_market_state(self) -> Dict:
        market_state = {}
        prices = self.market_fetcher.get_current_prices(self.coins)
        
        for coin in self.coins:
            if coin in prices:
                market_state[coin] = prices[coin].copy()
                indicators = self.market_fetcher.calculate_technical_indicators(coin)
                market_state[coin]['indicators'] = indicators
        
        return market_state
    
    def _build_account_info(self, portfolio: Dict) -> Dict:
        model = self.db.get_model(self.model_id)
        initial_capital = model['initial_capital']
        total_value = portfolio['total_value']
        total_return = ((total_value - initial_capital) / initial_capital) * 100
        
        return {
            'current_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_return': total_return,
            'initial_capital': initial_capital
        }
    
    def _format_prompt(self, market_state: Dict, portfolio: Dict, 
                      account_info: Dict) -> str:
        return f"Market State: {len(market_state)} coins, Portfolio: {len(portfolio['positions'])} positions"
    
    def _execute_decisions(self, decisions: Dict, market_state: Dict,
                          portfolio: Dict) -> list:
        results = []

        for coin, decision in decisions.items():
            if coin not in self.coins:
                continue

            signal = decision.get('signal', '').lower()

            try:
                if signal == 'buy_to_enter':
                    if self.trading_mode == 'real' and self.exchange_client:
                        result = self._execute_real_buy(coin, decision, market_state, portfolio)
                    else:
                        result = self._execute_buy(coin, decision, market_state, portfolio)
                elif signal == 'sell_to_enter':
                    if self.trading_mode == 'real' and self.exchange_client:
                        result = self._execute_real_sell(coin, decision, market_state, portfolio)
                    else:
                        result = self._execute_sell(coin, decision, market_state, portfolio)
                elif signal == 'close_position':
                    if self.trading_mode == 'real' and self.exchange_client:
                        result = self._execute_real_close(coin, decision, market_state, portfolio)
                    else:
                        result = self._execute_close(coin, decision, market_state, portfolio)
                elif signal == 'hold':
                    result = {'coin': coin, 'signal': 'hold', 'message': 'Hold position'}
                else:
                    result = {'coin': coin, 'error': f'Unknown signal: {signal}'}

                results.append(result)

            except Exception as e:
                results.append({'coin': coin, 'error': str(e)})

        return results
    
    def _execute_buy(self, coin: str, decision: Dict, market_state: Dict, 
                    portfolio: Dict) -> Dict:
        quantity = float(decision.get('quantity', 0))
        leverage = int(decision.get('leverage', 1))
        price = market_state[coin]['price']
        
        if quantity <= 0:
            return {'coin': coin, 'error': 'Invalid quantity'}
        
        required_margin = (quantity * price) / leverage
        if required_margin > portfolio['cash']:
            return {'coin': coin, 'error': 'Insufficient cash'}
        
        self.db.update_position(
            self.model_id, coin, quantity, price, leverage, 'long'
        )
        
        self.db.add_trade(
            self.model_id, coin, 'buy_to_enter', quantity, 
            price, leverage, 'long', pnl=0
        )
        
        return {
            'coin': coin,
            'signal': 'buy_to_enter',
            'quantity': quantity,
            'price': price,
            'leverage': leverage,
            'message': f'Long {quantity:.4f} {coin} @ ${price:.2f}'
        }
    
    def _execute_sell(self, coin: str, decision: Dict, market_state: Dict, 
                     portfolio: Dict) -> Dict:
        quantity = float(decision.get('quantity', 0))
        leverage = int(decision.get('leverage', 1))
        price = market_state[coin]['price']
        
        if quantity <= 0:
            return {'coin': coin, 'error': 'Invalid quantity'}
        
        required_margin = (quantity * price) / leverage
        if required_margin > portfolio['cash']:
            return {'coin': coin, 'error': 'Insufficient cash'}
        
        self.db.update_position(
            self.model_id, coin, quantity, price, leverage, 'short'
        )
        
        self.db.add_trade(
            self.model_id, coin, 'sell_to_enter', quantity, 
            price, leverage, 'short', pnl=0
        )
        
        return {
            'coin': coin,
            'signal': 'sell_to_enter',
            'quantity': quantity,
            'price': price,
            'leverage': leverage,
            'message': f'Short {quantity:.4f} {coin} @ ${price:.2f}'
        }
    
    def _execute_close(self, coin: str, decision: Dict, market_state: Dict, 
                      portfolio: Dict) -> Dict:
        position = None
        for pos in portfolio['positions']:
            if pos['coin'] == coin:
                position = pos
                break
        
        if not position:
            return {'coin': coin, 'error': 'Position not found'}
        
        current_price = market_state[coin]['price']
        entry_price = position['avg_price']
        quantity = position['quantity']
        side = position['side']
        
        if side == 'long':
            pnl = (current_price - entry_price) * quantity
        else:
            pnl = (entry_price - current_price) * quantity
        
        self.db.close_position(self.model_id, coin, side)
        
        self.db.add_trade(
            self.model_id, coin, 'close_position', quantity,
            current_price, position['leverage'], side, pnl=pnl
        )
        
        return {
            'coin': coin,
            'signal': 'close_position',
            'quantity': quantity,
            'price': current_price,
            'pnl': pnl,
            'message': f'Close {coin}, P&L: ${pnl:.2f}'
        }

    def _execute_real_buy(self, coin: str, decision: Dict, market_state: Dict,
                          portfolio: Dict) -> Dict:
        """Execute real buy order on exchange"""
        try:
            # Get model configuration for trade limits
            model = self.db.get_model(self.model_id)
            max_trade_amount = model.get('max_trade_amount', 1000)

            quantity = float(decision.get('quantity', 0))
            price = market_state[coin]['price']
            order_value = quantity * price

            # Check trade limits
            if order_value > max_trade_amount:
                return {
                    'coin': coin,
                    'error': f'Order value ${order_value:.2f} exceeds maximum ${max_trade_amount:.2f}'
                }

            # Check exchange connection
            if not self.exchange_client:
                return {'coin': coin, 'error': 'Exchange client not available'}

            # Convert coin symbol to exchange format
            symbol = f"{coin}USDT"

            # Place market buy order
            order_result = self.exchange_client.place_market_order(symbol, 'buy', quantity)

            if not order_result:
                return {'coin': coin, 'error': 'Failed to place order'}

            # Record exchange trade
            exchange_trade_id = self.db.add_exchange_trade(
                model_id=self.model_id,
                exchange_name=model['exchange_name'],
                coin=coin,
                side='buy',
                quantity=quantity,
                price=price,
                exchange_order_id=order_result.get('orderId')
            )

            # Update trade status based on order result
            if order_result.get('status') == 'FILLED':
                executed_price = float(order_result.get('price', price))
                self.db.update_exchange_trade_status(
                    exchange_trade_id, 'filled', executed_price
                )

                # Update portfolio (simplified - would need more sophisticated logic)
                self.db.update_position(
                    self.model_id, coin, quantity, executed_price, 1, 'long'
                )

                return {
                    'coin': coin,
                    'signal': 'buy_to_enter',
                    'quantity': quantity,
                    'price': executed_price,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Real Buy: {quantity:.4f} {coin} @ ${executed_price:.2f}'
                }
            else:
                # Order pending or failed
                status = order_result.get('status', 'unknown')
                self.db.update_exchange_trade_status(
                    exchange_trade_id, status, error_message=str(order_result)
                )
                return {
                    'coin': coin,
                    'signal': 'buy_to_enter',
                    'status': status,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Order {status}: {quantity:.4f} {coin}'
                }

        except Exception as e:
            print(f"[ERROR] Real buy order failed: {e}")
            return {'coin': coin, 'error': f'Real buy order failed: {str(e)}'}

    def _execute_real_sell(self, coin: str, decision: Dict, market_state: Dict,
                           portfolio: Dict) -> Dict:
        """Execute real sell order on exchange"""
        try:
            # Get model configuration for trade limits
            model = self.db.get_model(self.model_id)
            max_trade_amount = model.get('max_trade_amount', 1000)

            quantity = float(decision.get('quantity', 0))
            price = market_state[coin]['price']
            order_value = quantity * price

            # Check trade limits
            if order_value > max_trade_amount:
                return {
                    'coin': coin,
                    'error': f'Order value ${order_value:.2f} exceeds maximum ${max_trade_amount:.2f}'
                }

            # Check exchange connection
            if not self.exchange_client:
                return {'coin': coin, 'error': 'Exchange client not available'}

            # Convert coin symbol to exchange format
            symbol = f"{coin}USDT"

            # Place market sell order
            order_result = self.exchange_client.place_market_order(symbol, 'sell', quantity)

            if not order_result:
                return {'coin': coin, 'error': 'Failed to place order'}

            # Record exchange trade
            exchange_trade_id = self.db.add_exchange_trade(
                model_id=self.model_id,
                exchange_name=model['exchange_name'],
                coin=coin,
                side='sell',
                quantity=quantity,
                price=price,
                exchange_order_id=order_result.get('orderId')
            )

            # Update trade status based on order result
            if order_result.get('status') == 'FILLED':
                executed_price = float(order_result.get('price', price))
                self.db.update_exchange_trade_status(
                    exchange_trade_id, 'filled', executed_price
                )

                # Update portfolio (simplified - would need more sophisticated logic)
                self.db.update_position(
                    self.model_id, coin, quantity, executed_price, 1, 'short'
                )

                return {
                    'coin': coin,
                    'signal': 'sell_to_enter',
                    'quantity': quantity,
                    'price': executed_price,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Real Sell: {quantity:.4f} {coin} @ ${executed_price:.2f}'
                }
            else:
                # Order pending or failed
                status = order_result.get('status', 'unknown')
                self.db.update_exchange_trade_status(
                    exchange_trade_id, status, error_message=str(order_result)
                )
                return {
                    'coin': coin,
                    'signal': 'sell_to_enter',
                    'status': status,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Order {status}: {quantity:.4f} {coin}'
                }

        except Exception as e:
            print(f"[ERROR] Real sell order failed: {e}")
            return {'coin': coin, 'error': f'Real sell order failed: {str(e)}'}

    def _execute_real_close(self, coin: str, decision: Dict, market_state: Dict,
                           portfolio: Dict) -> Dict:
        """Execute real close position order on exchange"""
        try:
            # Find existing position
            position = None
            for pos in portfolio['positions']:
                if pos['coin'] == coin:
                    position = pos
                    break

            if not position:
                return {'coin': coin, 'error': 'Position not found'}

            quantity = position['quantity']
            side = position['side']
            current_price = market_state[coin]['price']

            # Determine close order side
            close_side = 'sell' if side == 'long' else 'buy'

            # Check exchange connection
            if not self.exchange_client:
                return {'coin': coin, 'error': 'Exchange client not available'}

            # Convert coin symbol to exchange format
            symbol = f"{coin}USDT"

            # Place market order to close position
            order_result = self.exchange_client.place_market_order(symbol, close_side, quantity)

            if not order_result:
                return {'coin': coin, 'error': 'Failed to place close order'}

            # Record exchange trade
            model = self.db.get_model(self.model_id)
            exchange_trade_id = self.db.add_exchange_trade(
                model_id=self.model_id,
                exchange_name=model['exchange_name'],
                coin=coin,
                side=close_side,
                quantity=quantity,
                price=current_price,
                exchange_order_id=order_result.get('orderId')
            )

            # Update trade status based on order result
            if order_result.get('status') == 'FILLED':
                executed_price = float(order_result.get('price', current_price))
                self.db.update_exchange_trade_status(
                    exchange_trade_id, 'filled', executed_price
                )

                # Calculate P&L
                if side == 'long':
                    pnl = (executed_price - position['avg_price']) * quantity
                else:  # short
                    pnl = (position['avg_price'] - executed_price) * quantity

                # Close position in database
                self.db.close_position(self.model_id, coin, side)

                # Record trade in regular trades table for compatibility
                self.db.add_trade(
                    self.model_id, coin, 'close_position', quantity,
                    executed_price, position['leverage'], side, pnl=pnl
                )

                return {
                    'coin': coin,
                    'signal': 'close_position',
                    'quantity': quantity,
                    'price': executed_price,
                    'pnl': pnl,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Real Close {coin}, P&L: ${pnl:.2f}'
                }
            else:
                # Order pending or failed
                status = order_result.get('status', 'unknown')
                self.db.update_exchange_trade_status(
                    exchange_trade_id, status, error_message=str(order_result)
                )
                return {
                    'coin': coin,
                    'signal': 'close_position',
                    'status': status,
                    'exchange_order_id': order_result.get('orderId'),
                    'message': f'Close order {status}: {quantity:.4f} {coin}'
                }

        except Exception as e:
            print(f"[ERROR] Real close order failed: {e}")
            return {'coin': coin, 'error': f'Real close order failed: {str(e)}'}
