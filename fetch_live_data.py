import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API keys from environment
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

if not api_key or not api_secret:
    print("❌ Error: API keys not found in .env file")
    print("\nPlease create a .env file in the project root with:")
    print("BINANCE_API_KEY=your_key_here")
    print("BINANCE_API_SECRET=your_secret_here")
    sys.exit(1)

print("="*60)
print("Fetching Live Market Data from Binance Testnet")
print("="*60)
print(f"\nAPI Key found: {api_key[:10]}...")
print("Connecting to Binance Testnet...")

# Import CCXT directly since ExchangeConnector uses config file
import ccxt

try:
    # Initialize Binance testnet
    exchange = ccxt.binance({
        'apiKey': api_key,
        'secret': api_secret,
        'enableRateLimit': True,
        'options': {
            'defaultType': 'spot',
        }
    })
    
    # Set to testnet
    exchange.set_sandbox_mode(True)
    
    print("✅ Connected to Binance Testnet")
    
    # Fetch market data
    symbol = "BTC/USDT"
    timeframe = "1h"
    limit = 1000
    
    print(f"\nFetching {symbol} {timeframe} data (last {limit} candles)...")
    
    # Fetch OHLCV data
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
    
    if ohlcv:
        print(f"✅ Successfully fetched {len(ohlcv)} candles")
        
        # Save to database
        from data.storage import DataStorage
        storage = DataStorage(db_path="data/live_market_data.db")
        storage.save_data(symbol, timeframe, ohlcv)
        print(f"✅ Saved to database: data/live_market_data.db")
        
        # Display latest candle
        latest = ohlcv[-1]
        print(f"\n📊 Latest Candle:")
        print(f"  Timestamp: {latest[0]}")
        print(f"  Open:      ${latest[1]:,.2f}")
        print(f"  High:      ${latest[2]:,.2f}")
        print(f"  Low:       ${latest[3]:,.2f}")
        print(f"  Close:     ${latest[4]:,.2f}")
        print(f"  Volume:    {latest[5]:,.4f}")
        
        # Display price range
        prices = [candle[4] for candle in ohlcv]  # Close prices
        print(f"\n📈 Data Summary:")
        print(f"  Total Candles: {len(ohlcv)}")
        print(f"  Price Range:   ${min(prices):,.2f} - ${max(prices):,.2f}")
        print(f"  Latest Price:  ${latest[4]:,.2f}")
        
        print(f"\n✅ Data fetch complete!")
        print(f"You can now run paper_trading.py to analyze this data.")
        
    else:
        print("❌ Failed to fetch data")
        
except ccxt.AuthenticationError as e:
    print(f"❌ Authentication Error: {e}")
    print("\nPlease check:")
    print("  - Your API keys are correct")
    print("  - API keys are for Binance Testnet (not main Binance)")
    print("  - API permissions include 'Enable Reading'")
    
except ccxt.NetworkError as e:
    print(f"❌ Network Error: {e}")
    print("\nPlease check your internet connection")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTroubleshooting:")
    print("  1. Verify .env file exists in project root")
    print("  2. Check API keys are valid for testnet")
    print("  3. Ensure ccxt is installed: pip install ccxt")
