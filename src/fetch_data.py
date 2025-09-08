"""
Stock Market Dashboard - Data Fetching Module
This module handles fetching stock data for all S&P 500 companies using yfinance API.
"""

import yfinance as yf
import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stock_data_fetch.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SP500DataFetcher:
    """Class to handle fetching S&P 500 stock data."""
    
    def __init__(self):
        self.sp500_tickers = []
        self.stock_data = {}
        self.company_info = {}
        
    def get_sp500_tickers(self) -> List[str]:
        """
        Fetch current S&P 500 ticker symbols from Wikipedia.
        
        Returns:
            List of ticker symbols
        """
        try:
            url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
            response = requests.get(url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the table containing S&P 500 companies
            table = soup.find('table', {'class': 'wikitable sortable'})
            tickers = []
            
            for row in table.findAll('tr')[1:]:  # Skip header row
                ticker = row.findAll('td')[0].text.strip()
                # Handle special cases and clean ticker symbols
                ticker = ticker.replace('.', '-')  # Convert to yfinance format
                tickers.append(ticker)
            
            logger.info(f"Successfully fetched {len(tickers)} S&P 500 tickers")
            self.sp500_tickers = tickers
            return tickers
            
        except Exception as e:
            logger.error(f"Error fetching S&P 500 tickers: {str(e)}")
            # Fallback to a predefined list of major S&P 500 stocks
            fallback_tickers = [
                'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK-B',
                'UNH', 'JNJ', 'JPM', 'V', 'PG', 'XOM', 'HD', 'CVX', 'MA', 'PFE',
                'ABBV', 'BAC', 'COST', 'AVGO', 'WMT', 'DIS', 'KO', 'MRK', 'PEP',
                'TMO', 'NFLX', 'ABT', 'ACN', 'LLY', 'VZ', 'ADBE', 'NKE', 'DHR'
            ]
            self.sp500_tickers = fallback_tickers
            logger.warning(f"Using fallback list with {len(fallback_tickers)} major stocks")
            return fallback_tickers
    
    def get_stock_data(self, ticker: str, period: str = "1y") -> Optional[Dict]:
        """
        Fetch comprehensive stock data for a single ticker.
        
        Args:
            ticker: Stock ticker symbol
            period: Time period for historical data (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            Dictionary containing stock data or None if failed
        """
        try:
            stock = yf.Ticker(ticker)
            
            # Get historical price data
            hist_data = stock.history(period=period)
            if hist_data.empty:
                logger.warning(f"No historical data found for {ticker}")
                return None
            
            # Get company info
            info = stock.info
            
            # Get financial data
            financials = stock.financials
            balance_sheet = stock.balance_sheet
            cash_flow = stock.cashflow
            
            # Get current quote data
            quote_data = stock.history(period="1d").iloc[-1] if not hist_data.empty else None
            
            stock_data = {
                'ticker': ticker,
                'company_name': info.get('longName', ticker),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'market_cap': info.get('marketCap', 0),
                'enterprise_value': info.get('enterpriseValue', 0),
                'pe_ratio': info.get('forwardPE', info.get('trailingPE', 0)),
                'pb_ratio': info.get('priceToBook', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'beta': info.get('beta', 0),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 0),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 0),
                'current_price': quote_data['Close'] if quote_data is not None else 0,
                'volume': quote_data['Volume'] if quote_data is not None else 0,
                'avg_volume': info.get('averageVolume', 0),
                'revenue': info.get('totalRevenue', 0),
                'gross_profit': info.get('grossProfits', 0),
                'operating_income': info.get('operatingIncome', 0),
                'net_income': info.get('netIncomeToCommon', 0),
                'total_debt': info.get('totalDebt', 0),
                'total_cash': info.get('totalCash', 0),
                'book_value': info.get('bookValue', 0),
                'shares_outstanding': info.get('sharesOutstanding', 0),
                'historical_data': hist_data,
                'last_updated': datetime.now().isoformat()
            }
            
            logger.info(f"Successfully fetched data for {ticker}")
            return stock_data
            
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return None
    
    def fetch_all_stocks(self, max_stocks: Optional[int] = None, delay: float = 0.1) -> Dict:
        """
        Fetch data for all S&P 500 stocks.
        
        Args:
            max_stocks: Maximum number of stocks to fetch (for testing)
            delay: Delay between API calls to avoid rate limiting
            
        Returns:
            Dictionary containing all stock data
        """
        if not self.sp500_tickers:
            self.get_sp500_tickers()
        
        tickers_to_fetch = self.sp500_tickers[:max_stocks] if max_stocks else self.sp500_tickers
        total_stocks = len(tickers_to_fetch)
        
        logger.info(f"Starting to fetch data for {total_stocks} stocks...")
        
        successful_fetches = 0
        failed_fetches = 0
        
        for i, ticker in enumerate(tickers_to_fetch, 1):
            logger.info(f"Fetching data for {ticker} ({i}/{total_stocks})")
            
            stock_data = self.get_stock_data(ticker)
            if stock_data:
                self.stock_data[ticker] = stock_data
                successful_fetches += 1
            else:
                failed_fetches += 1
            
            # Add delay to avoid rate limiting
            if delay > 0:
                time.sleep(delay)
            
            # Progress update every 50 stocks
            if i % 50 == 0:
                logger.info(f"Progress: {i}/{total_stocks} stocks processed")
        
        logger.info(f"Data fetching completed. Success: {successful_fetches}, Failed: {failed_fetches}")
        return self.stock_data
    
    def save_data_to_json(self, filename: str = "sp500_raw_data.json"):
        """
        Save fetched data to JSON file for backup/caching.
        
        Args:
            filename: Output filename
        """
        try:
            # Convert DataFrame objects to dictionaries for JSON serialization
            json_data = {}
            for ticker, data in self.stock_data.items():
                json_compatible_data = data.copy()
                if 'historical_data' in json_compatible_data:
                    json_compatible_data['historical_data'] = json_compatible_data['historical_data'].to_dict('index')
                json_data[ticker] = json_compatible_data
            
            with open(filename, 'w') as f:
                json.dump(json_data, f, indent=2, default=str)
            
            logger.info(f"Data saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving data to JSON: {str(e)}")
    
    def load_data_from_json(self, filename: str = "sp500_raw_data.json") -> bool:
        """
        Load data from JSON file.
        
        Args:
            filename: Input filename
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(filename):
                logger.warning(f"File {filename} does not exist")
                return False
            
            with open(filename, 'r') as f:
                json_data = json.load(f)
            
            # Convert back to appropriate format
            for ticker, data in json_data.items():
                if 'historical_data' in data and data['historical_data']:
                    data['historical_data'] = pd.DataFrame.from_dict(data['historical_data'], orient='index')
                    data['historical_data'].index = pd.to_datetime(data['historical_data'].index)
                self.stock_data[ticker] = data
            
            logger.info(f"Data loaded from {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading data from JSON: {str(e)}")
            return False

def fetch_data(use_cache: bool = True, max_stocks: Optional[int] = None) -> Dict:
    """
    Main function to fetch S&P 500 stock data.
    
    Args:
        use_cache: Whether to use cached data if available
        max_stocks: Maximum number of stocks to fetch (for testing)
        
    Returns:
        Dictionary containing all stock data
    """
    fetcher = SP500DataFetcher()
    
    # Try to load from cache first
    if use_cache and fetcher.load_data_from_json():
        logger.info("Using cached data")
        return fetcher.stock_data
    
    # Fetch fresh data
    logger.info("Fetching fresh data from API")
    stock_data = fetcher.fetch_all_stocks(max_stocks=max_stocks)
    
    # Save to cache
    fetcher.save_data_to_json()
    
    return stock_data

if __name__ == "__main__":
    # Test the module with a small subset
    print("Testing S&P 500 data fetcher...")
    data = fetch_data(use_cache=False, max_stocks=5)
    print(f"Successfully fetched data for {len(data)} stocks")
    
    # Display sample data
    if data:
        sample_ticker = list(data.keys())[0]
        sample_data = data[sample_ticker]
        print(f"\nSample data for {sample_ticker}:")
        print(f"Company: {sample_data['company_name']}")
        print(f"Sector: {sample_data['sector']}")
        print(f"Current Price: ${sample_data['current_price']:.2f}")
        print(f"Market Cap: ${sample_data['market_cap']:,}")
