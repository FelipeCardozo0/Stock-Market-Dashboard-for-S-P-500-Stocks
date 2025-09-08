"""
Stock Market Dashboard - Advanced Metrics Calculation Module
This module calculates technical indicators and advanced financial metrics.
"""

import pandas as pd
import numpy as np
import ta
from scipy import stats
import logging
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedMetricsCalculator:
    """Class to calculate technical indicators and advanced financial metrics."""
    
    def __init__(self, processed_data: Dict):
        self.processed_data = processed_data
        self.technical_data = {}
        
    def calculate_moving_averages(self, hist_data: pd.DataFrame) -> Dict:
        """
        Calculate various moving averages.
        
        Args:
            hist_data: Historical price data DataFrame
            
        Returns:
            Dictionary with moving averages
        """
        try:
            if hist_data.empty or 'Close' not in hist_data.columns:
                return {}
            
            close_prices = hist_data['Close']
            ma_data = {}
            
            # Simple Moving Averages
            periods = [5, 10, 20, 50, 100, 200]
            for period in periods:
                if len(close_prices) >= period:
                    ma_data[f'SMA_{period}'] = close_prices.rolling(window=period).mean().iloc[-1]
                    
                    # Calculate current price position relative to MA
                    current_price = close_prices.iloc[-1]
                    ma_value = ma_data[f'SMA_{period}']
                    if ma_value > 0:
                        ma_data[f'SMA_{period}_position'] = ((current_price - ma_value) / ma_value) * 100
            
            # Exponential Moving Averages
            ema_periods = [12, 26, 50, 200]
            for period in ema_periods:
                if len(close_prices) >= period:
                    ma_data[f'EMA_{period}'] = close_prices.ewm(span=period).mean().iloc[-1]
                    
                    # Calculate current price position relative to EMA
                    current_price = close_prices.iloc[-1]
                    ema_value = ma_data[f'EMA_{period}']
                    if ema_value > 0:
                        ma_data[f'EMA_{period}_position'] = ((current_price - ema_value) / ema_value) * 100
            
            return ma_data
            
        except Exception as e:
            logger.error(f"Error calculating moving averages: {str(e)}")
            return {}
    
    def calculate_technical_indicators(self, hist_data: pd.DataFrame) -> Dict:
        """
        Calculate various technical indicators.
        
        Args:
            hist_data: Historical price data DataFrame
            
        Returns:
            Dictionary with technical indicators
        """
        try:
            if hist_data.empty:
                return {}
            
            indicators = {}
            
            # Ensure we have required columns
            required_cols = ['High', 'Low', 'Close', 'Volume']
            if not all(col in hist_data.columns for col in required_cols):
                return {}
            
            # RSI (Relative Strength Index)
            if len(hist_data) >= 14:
                indicators['RSI'] = ta.momentum.RSIIndicator(hist_data['Close']).rsi().iloc[-1]
                
                # RSI interpretation
                rsi_value = indicators['RSI']
                if rsi_value >= 70:
                    indicators['RSI_signal'] = 'Overbought'
                elif rsi_value <= 30:
                    indicators['RSI_signal'] = 'Oversold'
                else:
                    indicators['RSI_signal'] = 'Neutral'
            
            # MACD (Moving Average Convergence Divergence)
            if len(hist_data) >= 26:
                macd_indicator = ta.trend.MACD(hist_data['Close'])
                indicators['MACD'] = macd_indicator.macd().iloc[-1]
                indicators['MACD_signal'] = macd_indicator.macd_signal().iloc[-1]
                indicators['MACD_histogram'] = macd_indicator.macd_diff().iloc[-1]
                
                # MACD signal interpretation
                if indicators['MACD'] > indicators['MACD_signal']:
                    indicators['MACD_trend'] = 'Bullish'
                else:
                    indicators['MACD_trend'] = 'Bearish'
            
            # Bollinger Bands
            if len(hist_data) >= 20:
                bb_indicator = ta.volatility.BollingerBands(hist_data['Close'])
                indicators['BB_upper'] = bb_indicator.bollinger_hband().iloc[-1]
                indicators['BB_middle'] = bb_indicator.bollinger_mavg().iloc[-1]
                indicators['BB_lower'] = bb_indicator.bollinger_lband().iloc[-1]
                
                # Current price position within Bollinger Bands
                current_price = hist_data['Close'].iloc[-1]
                bb_width = indicators['BB_upper'] - indicators['BB_lower']
                if bb_width > 0:
                    indicators['BB_position'] = ((current_price - indicators['BB_lower']) / bb_width) * 100
                
                # Bollinger Band squeeze detection
                indicators['BB_width'] = bb_width / indicators['BB_middle'] * 100
            
            # Stochastic Oscillator
            if len(hist_data) >= 14:
                stoch_indicator = ta.momentum.StochasticOscillator(
                    hist_data['High'], hist_data['Low'], hist_data['Close']
                )
                indicators['Stoch_K'] = stoch_indicator.stoch().iloc[-1]
                indicators['Stoch_D'] = stoch_indicator.stoch_signal().iloc[-1]
                
                # Stochastic signal
                if indicators['Stoch_K'] >= 80:
                    indicators['Stoch_signal'] = 'Overbought'
                elif indicators['Stoch_K'] <= 20:
                    indicators['Stoch_signal'] = 'Oversold'
                else:
                    indicators['Stoch_signal'] = 'Neutral'
            
            # Average True Range (ATR)
            if len(hist_data) >= 14:
                indicators['ATR'] = ta.volatility.AverageTrueRange(
                    hist_data['High'], hist_data['Low'], hist_data['Close']
                ).average_true_range().iloc[-1]
                
                # ATR as percentage of current price
                current_price = hist_data['Close'].iloc[-1]
                if current_price > 0:
                    indicators['ATR_percent'] = (indicators['ATR'] / current_price) * 100
            
            # Williams %R
            if len(hist_data) >= 14:
                indicators['Williams_R'] = ta.momentum.WilliamsRIndicator(
                    hist_data['High'], hist_data['Low'], hist_data['Close']
                ).williams_r().iloc[-1]
            
            # Commodity Channel Index (CCI)
            if len(hist_data) >= 20:
                indicators['CCI'] = ta.trend.CCIIndicator(
                    hist_data['High'], hist_data['Low'], hist_data['Close']
                ).cci().iloc[-1]
            
            # Volume indicators
            if len(hist_data) >= 20:
                # On Balance Volume (OBV)
                indicators['OBV'] = ta.volume.OnBalanceVolumeIndicator(
                    hist_data['Close'], hist_data['Volume']
                ).on_balance_volume().iloc[-1]
                
                # Volume SMA
                indicators['Volume_SMA_20'] = hist_data['Volume'].rolling(20).mean().iloc[-1]
                
                # Current volume vs average
                current_volume = hist_data['Volume'].iloc[-1]
                if indicators['Volume_SMA_20'] > 0:
                    indicators['Volume_ratio'] = current_volume / indicators['Volume_SMA_20']
            
            return indicators
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators: {str(e)}")
            return {}
    
    def calculate_advanced_financial_metrics(self, stock_data: Dict) -> Dict:
        """
        Calculate advanced financial metrics and ratios.
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Dictionary with advanced financial metrics
        """
        try:
            metrics = {}
            
            # Extract financial data
            market_cap = stock_data.get('market_cap', 0)
            enterprise_value = stock_data.get('enterprise_value', 0)
            revenue = stock_data.get('revenue', 0)
            gross_profit = stock_data.get('gross_profit', 0)
            operating_income = stock_data.get('operating_income', 0)
            net_income = stock_data.get('net_income', 0)
            total_debt = stock_data.get('total_debt', 0)
            total_cash = stock_data.get('total_cash', 0)
            shares_outstanding = stock_data.get('shares_outstanding', 0)
            current_price = stock_data.get('current_price', 0)
            
            # Enterprise Value ratios
            if enterprise_value > 0:
                if revenue > 0:
                    metrics['EV_Revenue'] = enterprise_value / revenue
                if operating_income > 0:
                    metrics['EV_EBITDA'] = enterprise_value / operating_income  # Simplified EBITDA
            
            # Profitability metrics
            if revenue > 0:
                metrics['Gross_Margin'] = (gross_profit / revenue) * 100 if gross_profit > 0 else 0
                metrics['Operating_Margin'] = (operating_income / revenue) * 100 if operating_income else 0
                metrics['Net_Margin'] = (net_income / revenue) * 100 if net_income else 0
            
            # Efficiency ratios
            if shares_outstanding > 0:
                metrics['Revenue_Per_Share'] = revenue / shares_outstanding if revenue > 0 else 0
                metrics['Book_Value_Per_Share'] = stock_data.get('book_value', 0)
                
                # Cash per share
                metrics['Cash_Per_Share'] = total_cash / shares_outstanding if total_cash > 0 else 0
                
                # Debt per share
                metrics['Debt_Per_Share'] = total_debt / shares_outstanding if total_debt > 0 else 0
            
            # Liquidity and solvency
            if total_debt > 0:
                metrics['Cash_to_Debt'] = total_cash / total_debt
            
            # Asset turnover (simplified)
            if market_cap > 0 and revenue > 0:
                metrics['Asset_Turnover'] = revenue / market_cap
            
            # Calculate quality scores
            metrics['Financial_Strength_Score'] = self._calculate_financial_strength_score(stock_data)
            metrics['Growth_Score'] = self._calculate_growth_score(stock_data)
            metrics['Value_Score'] = self._calculate_value_score(stock_data)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating advanced financial metrics: {str(e)}")
            return {}
    
    def _calculate_financial_strength_score(self, stock_data: Dict) -> float:
        """
        Calculate a financial strength score (0-100).
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Financial strength score
        """
        try:
            score = 0
            max_score = 100
            
            # Debt-to-equity ratio (20 points)
            debt_to_equity = stock_data.get('debt_to_equity', 0)
            if debt_to_equity < 0.3:
                score += 20
            elif debt_to_equity < 0.6:
                score += 15
            elif debt_to_equity < 1.0:
                score += 10
            elif debt_to_equity < 2.0:
                score += 5
            
            # Current ratio equivalent (cash to debt) (20 points)
            total_cash = stock_data.get('total_cash', 0)
            total_debt = stock_data.get('total_debt', 0)
            if total_debt > 0:
                cash_to_debt = total_cash / total_debt
                if cash_to_debt >= 1.0:
                    score += 20
                elif cash_to_debt >= 0.5:
                    score += 15
                elif cash_to_debt >= 0.25:
                    score += 10
                elif cash_to_debt >= 0.1:
                    score += 5
            else:
                score += 20  # No debt is good
            
            # Profitability (20 points)
            net_margin = stock_data.get('Net_Margin', 0)
            if net_margin > 20:
                score += 20
            elif net_margin > 10:
                score += 15
            elif net_margin > 5:
                score += 10
            elif net_margin > 0:
                score += 5
            
            # ROE (20 points)
            roe = stock_data.get('roe', 0)
            if roe > 20:
                score += 20
            elif roe > 15:
                score += 15
            elif roe > 10:
                score += 10
            elif roe > 5:
                score += 5
            
            # Market cap stability (20 points)
            market_cap = stock_data.get('market_cap', 0)
            if market_cap > 50_000_000_000:  # Large cap
                score += 20
            elif market_cap > 10_000_000_000:  # Mid-large cap
                score += 15
            elif market_cap > 2_000_000_000:   # Mid cap
                score += 10
            elif market_cap > 300_000_000:     # Small cap
                score += 5
            
            return min(score, max_score)
            
        except Exception:
            return 0
    
    def _calculate_growth_score(self, stock_data: Dict) -> float:
        """
        Calculate a growth score (0-100).
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Growth score
        """
        try:
            score = 0
            
            # Price performance (40 points)
            ytd_change = stock_data.get('ytd_change', 0)
            one_year_change = stock_data.get('1y_change', 0)
            
            # YTD performance (20 points)
            if ytd_change > 30:
                score += 20
            elif ytd_change > 15:
                score += 15
            elif ytd_change > 5:
                score += 10
            elif ytd_change > 0:
                score += 5
            
            # 1-year performance (20 points)
            if one_year_change > 50:
                score += 20
            elif one_year_change > 25:
                score += 15
            elif one_year_change > 10:
                score += 10
            elif one_year_change > 0:
                score += 5
            
            # Revenue growth proxy (30 points)
            # Using P/S ratio as inverse proxy for revenue growth potential
            ps_ratio = stock_data.get('ps_ratio', 0)
            if 0 < ps_ratio < 2:
                score += 30  # Low P/S might indicate undervalued growth
            elif ps_ratio < 5:
                score += 20
            elif ps_ratio < 10:
                score += 10
            elif ps_ratio < 20:
                score += 5
            
            # Market momentum (30 points)
            short_term_momentum = (
                stock_data.get('1w_change', 0) * 0.3 +
                stock_data.get('1m_change', 0) * 0.4 +
                stock_data.get('3m_change', 0) * 0.3
            )
            
            if short_term_momentum > 15:
                score += 30
            elif short_term_momentum > 5:
                score += 20
            elif short_term_momentum > 0:
                score += 10
            elif short_term_momentum > -10:
                score += 5
            
            return min(score, 100)
            
        except Exception:
            return 0
    
    def _calculate_value_score(self, stock_data: Dict) -> float:
        """
        Calculate a value score (0-100).
        
        Args:
            stock_data: Stock data dictionary
            
        Returns:
            Value score
        """
        try:
            score = 0
            
            # P/E ratio (25 points)
            pe_ratio = stock_data.get('pe_ratio', 0)
            if 0 < pe_ratio < 10:
                score += 25
            elif pe_ratio < 15:
                score += 20
            elif pe_ratio < 20:
                score += 15
            elif pe_ratio < 25:
                score += 10
            elif pe_ratio < 35:
                score += 5
            
            # P/B ratio (25 points)
            pb_ratio = stock_data.get('pb_ratio', 0)
            if 0 < pb_ratio < 1:
                score += 25
            elif pb_ratio < 2:
                score += 20
            elif pb_ratio < 3:
                score += 15
            elif pb_ratio < 5:
                score += 10
            elif pb_ratio < 10:
                score += 5
            
            # P/S ratio (25 points)
            ps_ratio = stock_data.get('ps_ratio', 0)
            if 0 < ps_ratio < 1:
                score += 25
            elif ps_ratio < 2:
                score += 20
            elif ps_ratio < 3:
                score += 15
            elif ps_ratio < 5:
                score += 10
            elif ps_ratio < 10:
                score += 5
            
            # Dividend yield (25 points)
            dividend_yield = stock_data.get('dividend_yield', 0)
            if dividend_yield > 0.05:  # > 5%
                score += 25
            elif dividend_yield > 0.03:  # > 3%
                score += 20
            elif dividend_yield > 0.02:  # > 2%
                score += 15
            elif dividend_yield > 0.01:  # > 1%
                score += 10
            elif dividend_yield > 0:
                score += 5
            
            return min(score, 100)
            
        except Exception:
            return 0
    
    def calculate_all_metrics(self) -> Dict:
        """
        Calculate all advanced metrics for all stocks.
        
        Returns:
            Dictionary with enhanced stock data
        """
        logger.info(f"Calculating advanced metrics for {len(self.processed_data)} stocks...")
        
        enhanced_data = {}
        successful_calculations = 0
        
        for ticker, stock_data in self.processed_data.items():
            try:
                enhanced_stock = stock_data.copy()
                
                # Calculate moving averages
                if 'historical_data' in stock_data and not stock_data['historical_data'].empty:
                    ma_data = self.calculate_moving_averages(stock_data['historical_data'])
                    enhanced_stock.update(ma_data)
                    
                    # Calculate technical indicators
                    tech_indicators = self.calculate_technical_indicators(stock_data['historical_data'])
                    enhanced_stock.update(tech_indicators)
                
                # Calculate advanced financial metrics
                financial_metrics = self.calculate_advanced_financial_metrics(enhanced_stock)
                enhanced_stock.update(financial_metrics)
                
                enhanced_data[ticker] = enhanced_stock
                successful_calculations += 1
                
            except Exception as e:
                logger.error(f"Error calculating metrics for {ticker}: {str(e)}")
                enhanced_data[ticker] = stock_data  # Keep original data
        
        logger.info(f"Advanced metrics calculated for {successful_calculations} stocks")
        return enhanced_data

def calculate_metrics(processed_data: Dict) -> Dict:
    """
    Main function to calculate all advanced metrics.
    
    Args:
        processed_data: Processed stock data from process_data module
        
    Returns:
        Dictionary with enhanced stock data including all metrics
    """
    calculator = AdvancedMetricsCalculator(processed_data)
    enhanced_data = calculator.calculate_all_metrics()
    
    logger.info("Advanced metrics calculation completed")
    return enhanced_data

if __name__ == "__main__":
    # Test the module
    print("Testing advanced metrics calculator...")
    
    # Create sample data for testing
    sample_hist_data = pd.DataFrame({
        'High': np.random.uniform(170, 180, 100),
        'Low': np.random.uniform(160, 170, 100),
        'Close': np.random.uniform(165, 175, 100),
        'Volume': np.random.randint(40000000, 80000000, 100)
    })
    
    sample_data = {
        'AAPL': {
            'ticker': 'AAPL',
            'current_price': 175.0,
            'market_cap': 3000000000000,
            'pe_ratio': 25.0,
            'pb_ratio': 5.0,
            'ps_ratio': 7.0,
            'dividend_yield': 0.005,
            'historical_data': sample_hist_data,
            'ytd_change': 15.5,
            '1y_change': 25.3
        }
    }
    
    enhanced = calculate_metrics(sample_data)
    print(f"Enhanced data for AAPL includes {len(enhanced['AAPL'])} fields")
    
    # Display some calculated metrics
    aapl_data = enhanced['AAPL']
    print(f"RSI: {aapl_data.get('RSI', 'N/A')}")
    print(f"Financial Strength Score: {aapl_data.get('Financial_Strength_Score', 'N/A')}")
    print(f"Growth Score: {aapl_data.get('Growth_Score', 'N/A')}")
    print(f"Value Score: {aapl_data.get('Value_Score', 'N/A')}")
