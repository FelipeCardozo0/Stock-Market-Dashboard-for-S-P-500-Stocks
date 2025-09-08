"""
Stock Market Dashboard - Data Processing Module
This module handles cleaning, processing, and structuring the raw stock data.
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockDataProcessor:
    """Class to handle processing and cleaning of stock data."""
    
    def __init__(self, raw_data: Dict):
        self.raw_data = raw_data
        self.processed_data = {}
        self.summary_stats = {}
        
    def clean_stock_data(self, stock_data: Dict) -> Dict:
        """
        Clean individual stock data by handling missing values and outliers.
        
        Args:
            stock_data: Raw stock data dictionary
            
        Returns:
            Cleaned stock data dictionary
        """
        try:
            cleaned_data = stock_data.copy()
            
            # Handle missing numerical values
            numerical_fields = [
                'market_cap', 'enterprise_value', 'pe_ratio', 'pb_ratio',
                'dividend_yield', 'beta', 'fifty_two_week_high', 'fifty_two_week_low',
                'current_price', 'volume', 'avg_volume', 'revenue', 'gross_profit',
                'operating_income', 'net_income', 'total_debt', 'total_cash',
                'book_value', 'shares_outstanding'
            ]
            
            for field in numerical_fields:
                if field in cleaned_data:
                    value = cleaned_data[field]
                    if value is None or (isinstance(value, (int, float)) and np.isnan(value)):
                        cleaned_data[field] = 0
                    elif isinstance(value, str):
                        try:
                            cleaned_data[field] = float(value)
                        except (ValueError, TypeError):
                            cleaned_data[field] = 0
            
            # Handle missing string values
            string_fields = ['company_name', 'sector', 'industry']
            for field in string_fields:
                if field in cleaned_data and (cleaned_data[field] is None or cleaned_data[field] == ''):
                    cleaned_data[field] = 'Unknown'
            
            # Clean historical data if present
            if 'historical_data' in cleaned_data and not cleaned_data['historical_data'].empty:
                hist_data = cleaned_data['historical_data'].copy()
                
                # Remove any rows with all NaN values
                hist_data = hist_data.dropna(how='all')
                
                # Forward fill missing values
                hist_data = hist_data.fillna(method='ffill')
                
                # Backward fill any remaining missing values
                hist_data = hist_data.fillna(method='bfill')
                
                cleaned_data['historical_data'] = hist_data
            
            return cleaned_data
            
        except Exception as e:
            logger.error(f"Error cleaning data for {stock_data.get('ticker', 'Unknown')}: {str(e)}")
            return stock_data
    
    def calculate_price_changes(self, stock_data: Dict) -> Dict:
        """
        Calculate price changes over different time periods.
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Stock data with price change calculations
        """
        try:
            if 'historical_data' not in stock_data or stock_data['historical_data'].empty:
                return stock_data
            
            hist_data = stock_data['historical_data']
            current_price = stock_data['current_price']
            
            if current_price == 0 and not hist_data.empty:
                current_price = hist_data['Close'].iloc[-1]
                stock_data['current_price'] = current_price
            
            # Calculate percentage changes for different periods
            price_changes = {}
            
            # 1-day change
            if len(hist_data) >= 2:
                prev_price = hist_data['Close'].iloc[-2]
                price_changes['1d_change'] = ((current_price - prev_price) / prev_price * 100) if prev_price != 0 else 0
                price_changes['1d_change_abs'] = current_price - prev_price
            
            # 1-week change (5 trading days)
            if len(hist_data) >= 6:
                week_ago_price = hist_data['Close'].iloc[-6]
                price_changes['1w_change'] = ((current_price - week_ago_price) / week_ago_price * 100) if week_ago_price != 0 else 0
                price_changes['1w_change_abs'] = current_price - week_ago_price
            
            # 1-month change (approximately 22 trading days)
            if len(hist_data) >= 23:
                month_ago_price = hist_data['Close'].iloc[-23]
                price_changes['1m_change'] = ((current_price - month_ago_price) / month_ago_price * 100) if month_ago_price != 0 else 0
                price_changes['1m_change_abs'] = current_price - month_ago_price
            
            # 3-month change
            if len(hist_data) >= 66:
                quarter_ago_price = hist_data['Close'].iloc[-66]
                price_changes['3m_change'] = ((current_price - quarter_ago_price) / quarter_ago_price * 100) if quarter_ago_price != 0 else 0
                price_changes['3m_change_abs'] = current_price - quarter_ago_price
            
            # 6-month change
            if len(hist_data) >= 132:
                half_year_price = hist_data['Close'].iloc[-132]
                price_changes['6m_change'] = ((current_price - half_year_price) / half_year_price * 100) if half_year_price != 0 else 0
                price_changes['6m_change_abs'] = current_price - half_year_price
            
            # Year-to-date change
            current_year = datetime.now().year
            ytd_data = hist_data[hist_data.index.year == current_year]
            if not ytd_data.empty:
                ytd_start_price = ytd_data['Close'].iloc[0]
                price_changes['ytd_change'] = ((current_price - ytd_start_price) / ytd_start_price * 100) if ytd_start_price != 0 else 0
                price_changes['ytd_change_abs'] = current_price - ytd_start_price
            
            # 1-year change
            if len(hist_data) >= 252:
                year_ago_price = hist_data['Close'].iloc[-252]
                price_changes['1y_change'] = ((current_price - year_ago_price) / year_ago_price * 100) if year_ago_price != 0 else 0
                price_changes['1y_change_abs'] = current_price - year_ago_price
            
            # Add price changes to stock data
            stock_data.update(price_changes)
            
            return stock_data
            
        except Exception as e:
            logger.error(f"Error calculating price changes for {stock_data.get('ticker', 'Unknown')}: {str(e)}")
            return stock_data
    
    def calculate_basic_metrics(self, stock_data: Dict) -> Dict:
        """
        Calculate basic financial and performance metrics.
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Stock data with calculated metrics
        """
        try:
            metrics = {}
            
            # Financial ratios and metrics
            market_cap = stock_data.get('market_cap', 0)
            revenue = stock_data.get('revenue', 0)
            net_income = stock_data.get('net_income', 0)
            total_debt = stock_data.get('total_debt', 0)
            total_cash = stock_data.get('total_cash', 0)
            book_value = stock_data.get('book_value', 0)
            shares_outstanding = stock_data.get('shares_outstanding', 0)
            current_price = stock_data.get('current_price', 0)
            
            # Price-to-Sales ratio
            if revenue > 0:
                metrics['ps_ratio'] = market_cap / revenue
            else:
                metrics['ps_ratio'] = 0
            
            # Earnings per Share (EPS)
            if shares_outstanding > 0 and net_income != 0:
                metrics['eps'] = net_income / shares_outstanding
            else:
                metrics['eps'] = 0
            
            # Debt-to-Equity ratio
            if book_value > 0 and shares_outstanding > 0:
                total_equity = book_value * shares_outstanding
                metrics['debt_to_equity'] = total_debt / total_equity if total_equity > 0 else 0
            else:
                metrics['debt_to_equity'] = 0
            
            # Net Debt
            metrics['net_debt'] = total_debt - total_cash
            
            # Return on Equity (ROE) - simplified calculation
            if book_value > 0 and shares_outstanding > 0:
                total_equity = book_value * shares_outstanding
                metrics['roe'] = (net_income / total_equity * 100) if total_equity > 0 else 0
            else:
                metrics['roe'] = 0
            
            # Price-to-Book ratio (if not already available)
            if 'pb_ratio' not in stock_data or stock_data['pb_ratio'] == 0:
                if book_value > 0:
                    metrics['pb_ratio'] = current_price / book_value
                else:
                    metrics['pb_ratio'] = 0
            
            # Market cap categories
            if market_cap >= 200_000_000_000:  # $200B+
                metrics['market_cap_category'] = 'Mega Cap'
            elif market_cap >= 10_000_000_000:  # $10B-$200B
                metrics['market_cap_category'] = 'Large Cap'
            elif market_cap >= 2_000_000_000:   # $2B-$10B
                metrics['market_cap_category'] = 'Mid Cap'
            elif market_cap >= 300_000_000:     # $300M-$2B
                metrics['market_cap_category'] = 'Small Cap'
            else:
                metrics['market_cap_category'] = 'Micro Cap'
            
            # Volatility calculation (if historical data available)
            if 'historical_data' in stock_data and not stock_data['historical_data'].empty:
                hist_data = stock_data['historical_data']
                if len(hist_data) >= 30:
                    # Calculate 30-day volatility
                    returns = hist_data['Close'].pct_change().dropna()
                    if len(returns) > 0:
                        metrics['volatility_30d'] = returns.std() * np.sqrt(252) * 100  # Annualized volatility
                        metrics['avg_daily_return'] = returns.mean() * 100
                        metrics['sharpe_ratio'] = (returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0
            
            # Add calculated metrics to stock data
            stock_data.update(metrics)
            
            return stock_data
            
        except Exception as e:
            logger.error(f"Error calculating metrics for {stock_data.get('ticker', 'Unknown')}: {str(e)}")
            return stock_data
    
    def process_all_stocks(self) -> Dict:
        """
        Process all stocks in the raw data.
        
        Returns:
            Dictionary of processed stock data
        """
        logger.info(f"Processing data for {len(self.raw_data)} stocks...")
        
        processed_count = 0
        failed_count = 0
        
        for ticker, stock_data in self.raw_data.items():
            try:
                # Clean the data
                cleaned_data = self.clean_stock_data(stock_data)
                
                # Calculate price changes
                with_price_changes = self.calculate_price_changes(cleaned_data)
                
                # Calculate basic metrics
                processed_stock = self.calculate_basic_metrics(with_price_changes)
                
                self.processed_data[ticker] = processed_stock
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Failed to process {ticker}: {str(e)}")
                failed_count += 1
        
        logger.info(f"Processing completed. Success: {processed_count}, Failed: {failed_count}")
        return self.processed_data
    
    def create_summary_dataframe(self) -> pd.DataFrame:
        """
        Create a summary DataFrame with key metrics for all stocks.
        
        Returns:
            DataFrame with summary data
        """
        if not self.processed_data:
            logger.warning("No processed data available")
            return pd.DataFrame()
        
        summary_data = []
        
        for ticker, data in self.processed_data.items():
            summary_row = {
                'Ticker': ticker,
                'Company Name': data.get('company_name', ''),
                'Sector': data.get('sector', ''),
                'Industry': data.get('industry', ''),
                'Market Cap': data.get('market_cap', 0),
                'Market Cap Category': data.get('market_cap_category', ''),
                'Current Price': data.get('current_price', 0),
                'P/E Ratio': data.get('pe_ratio', 0),
                'P/B Ratio': data.get('pb_ratio', 0),
                'P/S Ratio': data.get('ps_ratio', 0),
                'Dividend Yield (%)': data.get('dividend_yield', 0) * 100 if data.get('dividend_yield') else 0,
                'Beta': data.get('beta', 0),
                '52W High': data.get('fifty_two_week_high', 0),
                '52W Low': data.get('fifty_two_week_low', 0),
                '1D Change (%)': data.get('1d_change', 0),
                '1W Change (%)': data.get('1w_change', 0),
                '1M Change (%)': data.get('1m_change', 0),
                '3M Change (%)': data.get('3m_change', 0),
                '6M Change (%)': data.get('6m_change', 0),
                'YTD Change (%)': data.get('ytd_change', 0),
                '1Y Change (%)': data.get('1y_change', 0),
                'Volume': data.get('volume', 0),
                'Avg Volume': data.get('avg_volume', 0),
                'EPS': data.get('eps', 0),
                'ROE (%)': data.get('roe', 0),
                'Debt/Equity': data.get('debt_to_equity', 0),
                'Volatility 30D (%)': data.get('volatility_30d', 0),
                'Sharpe Ratio': data.get('sharpe_ratio', 0),
            }
            summary_data.append(summary_row)
        
        df = pd.DataFrame(summary_data)
        
        # Sort by market cap (descending)
        df = df.sort_values('Market Cap', ascending=False).reset_index(drop=True)
        
        return df
    
    def calculate_sector_summary(self) -> pd.DataFrame:
        """
        Calculate sector-wise summary statistics.
        
        Returns:
            DataFrame with sector summary
        """
        if not self.processed_data:
            return pd.DataFrame()
        
        summary_df = self.create_summary_dataframe()
        if summary_df.empty:
            return pd.DataFrame()
        
        # Group by sector and calculate statistics
        sector_stats = summary_df.groupby('Sector').agg({
            'Ticker': 'count',
            'Market Cap': ['sum', 'mean', 'median'],
            'Current Price': 'mean',
            'P/E Ratio': 'mean',
            'Dividend Yield (%)': 'mean',
            'Beta': 'mean',
            '1D Change (%)': 'mean',
            '1W Change (%)': 'mean',
            '1M Change (%)': 'mean',
            'YTD Change (%)': 'mean',
            '1Y Change (%)': 'mean',
            'Volatility 30D (%)': 'mean'
        }).round(2)
        
        # Flatten column names
        sector_stats.columns = [
            'Stock Count', 'Total Market Cap', 'Avg Market Cap', 'Median Market Cap',
            'Avg Price', 'Avg P/E', 'Avg Dividend Yield (%)', 'Avg Beta',
            'Avg 1D Change (%)', 'Avg 1W Change (%)', 'Avg 1M Change (%)',
            'Avg YTD Change (%)', 'Avg 1Y Change (%)', 'Avg Volatility (%)'
        ]
        
        # Sort by total market cap
        sector_stats = sector_stats.sort_values('Total Market Cap', ascending=False)
        
        return sector_stats

def process_data(raw_data: Dict) -> Tuple[Dict, pd.DataFrame, pd.DataFrame]:
    """
    Main function to process stock data.
    
    Args:
        raw_data: Raw stock data from fetch_data module
        
    Returns:
        Tuple of (processed_data, summary_dataframe, sector_summary)
    """
    processor = StockDataProcessor(raw_data)
    
    # Process all stocks
    processed_data = processor.process_all_stocks()
    
    # Create summary DataFrames
    summary_df = processor.create_summary_dataframe()
    sector_summary = processor.calculate_sector_summary()
    
    logger.info(f"Data processing completed for {len(processed_data)} stocks")
    
    return processed_data, summary_df, sector_summary

if __name__ == "__main__":
    # Test the module
    print("Testing stock data processor...")
    
    # This would normally use data from fetch_data module
    # For testing, we'll create sample data
    sample_data = {
        'AAPL': {
            'ticker': 'AAPL',
            'company_name': 'Apple Inc.',
            'sector': 'Technology',
            'industry': 'Consumer Electronics',
            'market_cap': 3000000000000,
            'current_price': 175.0,
            'pe_ratio': 25.0,
            'dividend_yield': 0.005,
            'historical_data': pd.DataFrame({
                'Close': [170, 172, 174, 175],
                'Volume': [50000000, 45000000, 55000000, 60000000]
            })
        }
    }
    
    processed, summary, sector = process_data(sample_data)
    print(f"Processed {len(processed)} stocks")
    print(f"Summary shape: {summary.shape}")
    print(f"Sector summary shape: {sector.shape}")
