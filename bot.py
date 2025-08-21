import os
import pandas as pd
import pandas_ta as ta
from binance.client import Client
from datetime import datetime, timedelta
from telegram import Bot
import asyncio

# --- Configuration (will be moved to .env) ---
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

class DataFetcher:
      def __init__(self, api_key, api_secret):
                self.client = Client(api_key, api_secret)

      def get_candlestick_data(self, symbol, interval, limit=500):
                try:
                              klines = self.client.get_klines(symbol=symbol, interval=interval, limit=limit)
                              df = pd.DataFrame(klines, columns=[
                                  'open_time', 'open', 'high', 'low', 'close', 'volume',
                                  'close_time', 'quote_asset_volume', 'number_of_trades',
                                  'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
                              ])
                              df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
                              df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
                              df[['open', 'high', 'low', 'close', 'volume']] = df[['open', 'high', 'low', 'close', 'volume']].astype(float)
                              return df
except Exception as e:
            print(f"Error fetching data: {e}")
            return None

class TechnicalAnalyzer:
      def __init__(self):
                pass

      def calculate_macd(self, df, fast_period=12, slow_period=26, signal_period=9):
                df.ta.macd(close='close', fast=fast_period, slow=slow_period, signal=signal_period, append=True)
                return df

      def find_swing_points(self, df, window=5):
                # Simple swing high/low detection
                # A swing high is a candle with 'window' candles before and after it having lower highs.
                # A swing low is a candle with 'window' candles before and after it having higher lows.
                swing_highs = []
                swing_lows = []
                for i in range(window, len(df) - window):
                              if df['high'][i] == df['high'][i-window:i+window+1].max():
                                                swing_highs.append(i)
                                            if df['low'][i] == df['low'][i-window:i+window+1].min():
                                                              swing_lows.append(i)
                                                      return swing_highs, swing_lows

            def detect_trendline(self, df, swing_points, trend_type='uptrend'):
                      # This is a simplified trendline detection. A robust solution is complex.
                      # For an uptrend, connect two swing lows. For a downtrend, connect two swing highs.
                      # This function will return the points that define the trendline.
                      if len(swing_points) < 2:
                                    return None

                      # For simplicity, let's just take the first two valid swing points to form a line
                      # In a real scenario, you'd iterate through points to find the most valid trendline
                      p1_idx = swing_points[0]
                      p2_idx = swing_points[1]

        if trend_type == 'uptrend':
                      p1 = (df['open_time'][p1_idx], df['low'][p1_idx])
                      p2 = (df['open_time'][p2_idx], df['low'][p2_idx])
else: # downtrend
            p1 = (df['open_time'][p1_idx], df['high'][p1_idx])
              p2 = (df['open_time'][p2_idx], df['high'][p2_idx])

        # Calculate slope and intercept for the trendline equation (y = mx + c)
        # Convert datetime to numerical for calculation
        time_diff = (p2[0] - p1[0]).total_seconds()
        if time_diff == 0:
                      return None # Avoid division by zero

        slope = (p2[1] - p1[1]) / time_diff
        intercept = p1[1] - slope * p1[0].timestamp()

        return {'p1': p1, 'p2': p2, 'slope': slope, 'intercept': intercept, 'type': trend_type}

    def is_price_above_trendline(self, price, timestamp, trendline):
              # Calculate the trendline price at a given timestamp
              trendline_price = trendline['slope'] * timestamp.timestamp() + trendline['intercept']
              return price > trendline_price        downtrend_line = analyzer.detect_trendline(df, swing_highs, trend_type='downtrend')
                  if downtrend_line:
                                    # Check for trendline break (current candle close above downtrend line)
                                    current_candle = df.iloc[-1]
                                    previous_candle = df.iloc[-2]

                # Check if previous candle was below trendline and current is above
                if analyzer.is_price_below_trendline(previous_candle['close'], previous_candle['open_time'], downtrend_line) and \
                   analyzer.is_price_above_trendline(current_candle['close'], current_candle['open_time'], downtrend_line):

                                         # Check for pullback (price retests the broken trendline)
                                         # This is a very simplified pullback detection. A real one would involve more candles.
                                         # For now, let's assume a pullback if the current candle's low touched or came close to the broken trendline
                                         # and then closed above it.
                                         trendline_price_at_current_time = downtrend_line['slope'] * current_candle['open_time'].timestamp() + downtrend_line['intercept']

                    # Define a small tolerance for pullback retest
                    pullback_tolerance = 0.005 * current_candle['close'] # 0.5% of close price

                    if abs(current_candle['low'] - trendline_price_at_current_time) <= pullback_tolerance and \
                       current_candle['close'] > trendline_price_at_current_time:

                                                 # MACD Confirmation (bullish crossover)
                                                 macd_line = df['MACD_12_26_9'].iloc[-1]
                                                 signal_line = df['MACDs_12_26_9'].iloc[-1]
                                                 prev_macd_line = df['MACD_12_26_9'].iloc[-2]
                                                 prev_signal_line = df['MACDs_12_26_9'].iloc[-2]

                        if prev_macd_line < prev_signal_line and macd_line > signal_line: # Bullish crossover
 signal

                                  # Check for downtrend and potential uptrend break (for short signal)
                                  if len(swing_lows) >= 2:
                                                uptrend_line = analyzer.detect_trendline(df, swing_lows, trend_type='uptrend')
                                                if uptrend_line:
                                                                  # Check for trendline break (current candle close below uptrend line)
                                                                  current_candle = df.iloc[-1]
                                                                  previous_candle = df.iloc[-2]

                                                    # Check if previous candle was above trendline and current is below
                                                    if analyzer.is_price_above_trendline(previous_candle['close'], previous_candle['open_time'], uptrend_line) and \
                   analyzer.is_price_below_trendline(current_candle['close'], current_candle['open_time'], uptrend_line):

                                         # Check for pullback
                                         trendline_price_at_current_time = uptrend_line['slope'] * current_candle['open_time'].timestamp() + uptrend_line['intercept']
                                         pullback_tolerance = 0.005 * current_candle['close'] # 0.5% of close price

                                         if abs(current_candle['high'] - trendline_price_at_current_time) <= pullback_tolerance and \
                                            current_candle['close'] < trendline_price_at_current_time:

                                                                      # MACD Confirmation (bearish crossover)
                                                                      macd_line = df['MACD_12_26_9'].iloc[-1]
                                                                      signal_line = df['MACDs_12_26_9'].iloc[-1]
                                                                      prev_macd_line = df['MACD_12_26_9'].iloc[-2]
                                                                      prev_signal_line = df['MACDs_12_26_9'].iloc[-2]

                                             if prev_macd_line > prev_signal_line and macd_line < signal_line: # Bearish crossover
l
        return None

class TelegramNotifier:
      def __init__(self, bot_token, chat_id):
                self.bot = Bot(token=bot_token)
                self.chat_id = chat_id

            async def send_signal(self, signal):
                      message = (
                                    f"🚨 **New Trading Signal** 🚨\n\n"
                                    f"📊 Pair: {signal['pair']}\n"
                                    f"📈 Direction: {signal['direction']}\n"
                                    f"➡️ Entry Price: {signal['entry']:.4f}\n"
                                    f"🛑 Stop Loss: {signal['stop_loss']:.4f}\n"
                                    f"🎯 Take Profit: {signal['take_profit']:.4f}\n"
                                    f"⚖️ R:R Ratio: {signal['rr_ratio']}\n\n"
                                    f"💡 Reason: {signal['reason']}"
                      )
                      try:
                                    await self.bot.send_message(chat_id=self.chat_id, text=message, parse_mode='Markdown')
                                    print("Signal sent to Telegram.")
                      except Exception as e:
                                    print(f"Error sending message to Telegram: {e}")

                        async def run_bot():
                              print("Bot started...")

                              api_key = BINANCE_API_KEY
                              api_secret = BINANCE_API_SECRET
                              bot_token = TELEGRAM_BOT_TOKEN
                              chat_id = TELEGRAM_CHAT_ID

                              if not all([api_key, api_secret, bot_token, chat_id]):
                                        print("Error: Missing environment variables. Please set BINANCE_API_KEY, BINANCE_API_SECRET, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID.")
                                        return

                                    data_fetcher = DataFetcher(api_key, api_secret)
    analyzer = TechnicalAnalyzer()
    strategy = TradingStrategy()
    notifier = TelegramNotifier(bot_token, chat_id)

    symbol = 'BTCUSDT'
    interval = '1h'

    while True:
              print(f"[{datetime.now()}] Fetching {symbol} {interval} data...")
              df = data_fetcher.get_candlestick_data(symbol, interval, limit=200) # Fetch enough data for indicators and trendlines

              if df is not None and not df.empty:
                            # Add symbol column for signal message
                            df['symbol'] = symbol
                            signal = strategy.check_for_signal(df, analyzer)
                            if signal:
                                              print("Signal detected:", signal)
                                              await notifier.send_signal(signal)
                            else:
                                              print("No signal detected.")
              else:
                            print("Failed to fetch data or data is empty. Retrying...")

                        # Wait for 1 hour before checking again (adjust as needed)
                        await asyncio.sleep(3600) # 3600 seconds = 1 hour

if __name__ == "__main__":
      # For local testing, you might want to set dummy env vars or load from a .env file
      # For deployment on Render, these will be set in the Render dashboard
      # os.environ['BINANCE_API_KEY'] = 'YOUR_BINANCE_API_KEY'
      # os.environ['BINANCE_API_SECRET'] = 'YOUR_BINANCE_API_SECRET'
      # os.environ['TELEGRAM_BOT_TOKEN'] = 'YOUR_TELEGRAM_BOT_TOKEN'
      # os.environ['TELEGRAM_CHAT_ID'] = 'YOUR_TELEGRAM_CHAT_ID'

      asyncio.run(run_bot())


  
                                                                           # Calculate Risk-to-Reward 1:2
                                                                           entry_price = current_candle['close']
                                                                           stop_loss = current_candle['high'] # Above the pullback candle's high
                                                                           risk = stop_loss - entry_price

                            if risk <= 0: # Ensure valid risk
                                                              return None

                            take_profit = entry_price - (2 * risk)

                            signal = {
                                                              'pair': df['symbol'].iloc[-1] if 'symbol' in df.columns else 'UNKNOWN',
                                                              'direction': 'SHORT',
                                                              'entry': entry_price,
                                                              'stop_loss': stop_loss,
                                                              'take_profit': take_profit,
                                                              'rr_ratio': '1:2',
                                                              'reason': 'Pullback to broken 1H uptrend line, MACD bearish crossover'
                            }
                            return signa
                                                      # Calculate Risk-to-Reward 1:2
                                                      entry_price = current_candle['close']
                                                      stop_loss = current_candle['low'] # Below the pullback candle's low
                                                      risk = entry_price - stop_loss

                            if risk <= 0: # Ensure valid risk
                                                              return None

                            take_profit = entry_price + (2 * risk)

                            signal = {
                                                              'pair': df['symbol'].iloc[-1] if 'symbol' in df.columns else 'UNKNOWN',
                                                              'direction': 'LONG',
                                                              'entry': entry_price,
                                                              'stop_loss': stop_loss,
                                                              'take_profit': take_profit,
                                                              'rr_ratio': '1:2',
                                                              'reason': 'Pullback to broken 1H downtrend line, MACD bullish crossover'
                            }
                            return

    def is_price_below_trendline(self, price, timestamp, trendline):
              # Calculate the trendline price at a given timestamp
              trendline_price = trendline['slope'] * timestamp.timestamp() + trendline['intercept']
              return price < trendline_price

class TradingStrategy:
      def __init__(self):
                self.last_signal_time = None

      def check_for_signal(self, df, analyzer):
                # Ensure we have enough data for MACD and trendline detection
                if len(df) < 50: # Arbitrary minimum for MACD and swing points
                    return None

                df = analyzer.calculate_macd(df)
                swing_highs, swing_lows = analyzer.find_swing_points(df)

          # Check for uptrend and potential downtrend break (for long signal)
                if len(swing_highs) >= 2:
                      
