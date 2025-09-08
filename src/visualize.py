"""
Stock Market Dashboard - Advanced Visualizations Module
This module creates advanced charts and visualizations for stock data analysis.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import seaborn as sns
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Tuple, Any
import os
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style for matplotlib
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class StockVisualizer:
    """Class to create advanced visualizations for stock data."""
    
    def __init__(self, enhanced_data: Dict, summary_df: pd.DataFrame, sector_summary: pd.DataFrame):
        self.enhanced_data = enhanced_data
        self.summary_df = summary_df
        self.sector_summary = sector_summary
        self.output_dir = "visualizations"
        
        # Create output directory if it doesn't exist
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def create_market_overview_dashboard(self) -> str:
        """
        Create a comprehensive market overview dashboard.
        
        Returns:
            Filename of the saved dashboard
        """
        try:
            fig = make_subplots(
                rows=3, cols=2,
                subplot_titles=[
                    'Market Cap Distribution by Sector',
                    'Average Daily Performance by Sector',
                    'Top 20 Stocks by Market Cap',
                    'Performance Distribution (YTD)',
                    'P/E Ratio vs Market Cap',
                    'Dividend Yield vs Beta'
                ],
                specs=[
                    [{"type": "pie"}, {"type": "bar"}],
                    [{"type": "bar", "colspan": 2}, None],
                    [{"type": "scatter"}, {"type": "scatter"}]
                ],
                vertical_spacing=0.08,
                horizontal_spacing=0.1
            )
            
            # 1. Market Cap Distribution by Sector (Pie Chart)
            sector_market_caps = self.sector_summary['Total Market Cap']
            fig.add_trace(
                go.Pie(
                    labels=sector_market_caps.index,
                    values=sector_market_caps.values,
                    name="Market Cap Distribution",
                    hole=0.4,
                    textinfo='label+percent',
                    textposition='outside'
                ),
                row=1, col=1
            )
            
            # 2. Average Daily Performance by Sector (Bar Chart)
            fig.add_trace(
                go.Bar(
                    x=self.sector_summary.index,
                    y=self.sector_summary['Avg 1D Change (%)'],
                    name="Avg 1D Change",
                    marker_color=['green' if x > 0 else 'red' for x in self.sector_summary['Avg 1D Change (%)']],
                    text=[f"{x:.2f}%" for x in self.sector_summary['Avg 1D Change (%)']],
                    textposition='outside'
                ),
                row=1, col=2
            )
            
            # 3. Top 20 Stocks by Market Cap (Horizontal Bar)
            top_20_stocks = self.summary_df.head(20)
            fig.add_trace(
                go.Bar(
                    x=top_20_stocks['Market Cap'] / 1e12,  # Convert to trillions
                    y=top_20_stocks['Ticker'],
                    orientation='h',
                    name="Market Cap (Trillions)",
                    marker_color='lightblue',
                    text=[f"${x/1e12:.2f}T" for x in top_20_stocks['Market Cap']],
                    textposition='outside'
                ),
                row=2, col=1
            )
            
            # 4. Performance Distribution (YTD) - Histogram
            fig.add_trace(
                go.Histogram(
                    x=self.summary_df['YTD Change (%)'],
                    nbinsx=30,
                    name="YTD Performance Distribution",
                    marker_color='skyblue',
                    opacity=0.7
                ),
                row=3, col=1
            )
            
            # 5. P/E Ratio vs Market Cap (Scatter)
            valid_pe_data = self.summary_df[
                (self.summary_df['P/E Ratio'] > 0) & 
                (self.summary_df['P/E Ratio'] < 100)  # Filter extreme P/E ratios
            ]
            fig.add_trace(
                go.Scatter(
                    x=valid_pe_data['Market Cap'] / 1e9,  # Convert to billions
                    y=valid_pe_data['P/E Ratio'],
                    mode='markers',
                    name="P/E vs Market Cap",
                    text=valid_pe_data['Ticker'],
                    marker=dict(
                        size=8,
                        color=valid_pe_data['YTD Change (%)'],
                        colorscale='RdYlGn',
                        showscale=True,
                        colorbar=dict(title="YTD Change (%)")
                    )
                ),
                row=3, col=2
            )
            
            # 6. Dividend Yield vs Beta (Scatter)
            dividend_data = self.summary_df[self.summary_df['Dividend Yield (%)'] > 0]
            fig.add_trace(
                go.Scatter(
                    x=dividend_data['Beta'],
                    y=dividend_data['Dividend Yield (%)'],
                    mode='markers',
                    name="Dividend Yield vs Beta",
                    text=dividend_data['Ticker'],
                    marker=dict(
                        size=10,
                        color='orange',
                        opacity=0.7
                    )
                ),
                row=3, col=1
            )
            
            # Update layout
            fig.update_layout(
                height=1200,
                title_text="S&P 500 Market Overview Dashboard",
                title_x=0.5,
                title_font_size=24,
                showlegend=False
            )
            
            # Update axes labels
            fig.update_xaxes(title_text="Sector", row=1, col=2)
            fig.update_yaxes(title_text="Change (%)", row=1, col=2)
            
            fig.update_xaxes(title_text="Market Cap (Trillions)", row=2, col=1)
            fig.update_yaxes(title_text="Stock Ticker", row=2, col=1)
            
            fig.update_xaxes(title_text="YTD Change (%)", row=3, col=1)
            fig.update_yaxes(title_text="Frequency", row=3, col=1)
            
            fig.update_xaxes(title_text="Market Cap (Billions)", row=3, col=2)
            fig.update_yaxes(title_text="P/E Ratio", row=3, col=2)
            
            # Save the dashboard
            filename = os.path.join(self.output_dir, "market_overview_dashboard.html")
            fig.write_html(filename)
            
            logger.info(f"Market overview dashboard saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error creating market overview dashboard: {str(e)}")
            return ""
    
    def create_sector_performance_chart(self) -> str:
        """
        Create detailed sector performance visualization.
        
        Returns:
            Filename of the saved chart
        """
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle('Sector Performance Analysis', fontsize=20, fontweight='bold')
            
            # 1. Sector Performance Comparison (Multiple timeframes)
            timeframes = ['Avg 1D Change (%)', 'Avg 1W Change (%)', 'Avg 1M Change (%)', 'Avg YTD Change (%)']
            x = np.arange(len(self.sector_summary.index))
            width = 0.2
            
            for i, timeframe in enumerate(timeframes):
                if timeframe in self.sector_summary.columns:
                    values = self.sector_summary[timeframe]
                    colors = ['green' if val > 0 else 'red' for val in values]
                    ax1.bar(x + i * width, values, width, label=timeframe.replace('Avg ', '').replace(' (%)', ''), alpha=0.8)
            
            ax1.set_xlabel('Sector')
            ax1.set_ylabel('Performance (%)')
            ax1.set_title('Sector Performance by Timeframe')
            ax1.set_xticks(x + width * 1.5)
            ax1.set_xticklabels(self.sector_summary.index, rotation=45, ha='right')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.axhline(y=0, color='black', linestyle='-', alpha=0.5)
            
            # 2. Market Cap Distribution
            market_caps = self.sector_summary['Total Market Cap'] / 1e12  # Convert to trillions
            colors = plt.cm.Set3(np.linspace(0, 1, len(market_caps)))
            wedges, texts, autotexts = ax2.pie(
                market_caps, 
                labels=market_caps.index, 
                autopct='%1.1f%%',
                colors=colors,
                startangle=90
            )
            ax2.set_title('Market Cap Distribution by Sector')
            
            # 3. Stock Count vs Average Performance
            ax3.scatter(
                self.sector_summary['Stock Count'],
                self.sector_summary['Avg YTD Change (%)'],
                s=self.sector_summary['Total Market Cap'] / 1e10,  # Size by market cap
                alpha=0.6,
                c=self.sector_summary['Avg 1D Change (%)'],
                cmap='RdYlGn',
                edgecolors='black'
            )
            
            # Add sector labels
            for i, sector in enumerate(self.sector_summary.index):
                ax3.annotate(
                    sector, 
                    (self.sector_summary.loc[sector, 'Stock Count'], 
                     self.sector_summary.loc[sector, 'Avg YTD Change (%)']),
                    xytext=(5, 5), 
                    textcoords='offset points',
                    fontsize=8
                )
            
            ax3.set_xlabel('Number of Stocks')
            ax3.set_ylabel('Average YTD Change (%)')
            ax3.set_title('Stock Count vs YTD Performance\n(Bubble size = Market Cap)')
            ax3.grid(True, alpha=0.3)
            ax3.axhline(y=0, color='black', linestyle='-', alpha=0.5)
            
            # 4. Volatility Analysis
            if 'Avg Volatility (%)' in self.sector_summary.columns:
                volatility_data = self.sector_summary['Avg Volatility (%)']
                performance_data = self.sector_summary['Avg YTD Change (%)']
                
                ax4.scatter(volatility_data, performance_data, s=100, alpha=0.7, c='purple')
                
                for i, sector in enumerate(self.sector_summary.index):
                    ax4.annotate(
                        sector,
                        (volatility_data.iloc[i], performance_data.iloc[i]),
                        xytext=(5, 5),
                        textcoords='offset points',
                        fontsize=8
                    )
                
                ax4.set_xlabel('Average Volatility (%)')
                ax4.set_ylabel('Average YTD Change (%)')
                ax4.set_title('Risk vs Return by Sector')
                ax4.grid(True, alpha=0.3)
                ax4.axhline(y=0, color='black', linestyle='-', alpha=0.5)
                ax4.axvline(x=volatility_data.mean(), color='red', linestyle='--', alpha=0.5, label='Avg Volatility')
                ax4.legend()
            else:
                # Alternative visualization if volatility data is not available
                beta_data = []
                for sector in self.sector_summary.index:
                    sector_stocks = self.summary_df[self.summary_df['Sector'] == sector]
                    avg_beta = sector_stocks['Beta'].mean()
                    beta_data.append(avg_beta)
                
                ax4.bar(self.sector_summary.index, beta_data, alpha=0.7, color='lightcoral')
                ax4.set_ylabel('Average Beta')
                ax4.set_title('Average Beta by Sector')
                ax4.set_xticklabels(self.sector_summary.index, rotation=45, ha='right')
                ax4.grid(True, alpha=0.3)
                ax4.axhline(y=1, color='black', linestyle='-', alpha=0.5, label='Market Beta')
                ax4.legend()
            
            plt.tight_layout()
            
            # Save the chart
            filename = os.path.join(self.output_dir, "sector_performance_analysis.png")
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Sector performance chart saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error creating sector performance chart: {str(e)}")
            return ""
    
    def create_top_stocks_analysis(self) -> str:
        """
        Create visualization for top performing stocks.
        
        Returns:
            Filename of the saved chart
        """
        try:
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=[
                    'Top 15 YTD Performers',
                    'Top 15 Market Cap Leaders',
                    'Best vs Worst Performers (YTD)',
                    'Performance vs Valuation Matrix'
                ]
            )
            
            # 1. Top 15 YTD Performers
            top_ytd = self.summary_df.nlargest(15, 'YTD Change (%)')
            fig.add_trace(
                go.Bar(
                    x=top_ytd['YTD Change (%)'],
                    y=top_ytd['Ticker'],
                    orientation='h',
                    name="YTD Change",
                    marker_color='green',
                    text=[f"{x:.1f}%" for x in top_ytd['YTD Change (%)']],
                    textposition='outside'
                ),
                row=1, col=1
            )
            
            # 2. Top 15 Market Cap Leaders
            top_mcap = self.summary_df.nlargest(15, 'Market Cap')
            fig.add_trace(
                go.Bar(
                    x=top_mcap['Market Cap'] / 1e12,
                    y=top_mcap['Ticker'],
                    orientation='h',
                    name="Market Cap",
                    marker_color='blue',
                    text=[f"${x/1e12:.2f}T" for x in top_mcap['Market Cap']],
                    textposition='outside'
                ),
                row=1, col=2
            )
            
            # 3. Best vs Worst Performers
            best_5 = self.summary_df.nlargest(5, 'YTD Change (%)')
            worst_5 = self.summary_df.nsmallest(5, 'YTD Change (%)')
            
            fig.add_trace(
                go.Bar(
                    x=best_5['Ticker'],
                    y=best_5['YTD Change (%)'],
                    name="Best Performers",
                    marker_color='green',
                    text=[f"{x:.1f}%" for x in best_5['YTD Change (%)']],
                    textposition='outside'
                ),
                row=2, col=1
            )
            
            fig.add_trace(
                go.Bar(
                    x=worst_5['Ticker'],
                    y=worst_5['YTD Change (%)'],
                    name="Worst Performers",
                    marker_color='red',
                    text=[f"{x:.1f}%" for x in worst_5['YTD Change (%)']],
                    textposition='outside'
                ),
                row=2, col=1
            )
            
            # 4. Performance vs Valuation Matrix
            valid_data = self.summary_df[
                (self.summary_df['P/E Ratio'] > 0) & 
                (self.summary_df['P/E Ratio'] < 50)
            ].copy()
            
            # Create categories for better visualization
            valid_data['Performance_Category'] = pd.cut(
                valid_data['YTD Change (%)'], 
                bins=[-np.inf, -10, 0, 10, np.inf], 
                labels=['Poor', 'Below Average', 'Above Average', 'Excellent']
            )
            
            for category in valid_data['Performance_Category'].unique():
                if pd.notna(category):
                    cat_data = valid_data[valid_data['Performance_Category'] == category]
                    fig.add_trace(
                        go.Scatter(
                            x=cat_data['P/E Ratio'],
                            y=cat_data['YTD Change (%)'],
                            mode='markers',
                            name=f"{category} Performance",
                            text=cat_data['Ticker'],
                            marker=dict(size=8, opacity=0.7)
                        ),
                        row=2, col=2
                    )
            
            # Update layout
            fig.update_layout(
                height=800,
                title_text="Top Stocks Analysis Dashboard",
                title_x=0.5,
                title_font_size=20,
                showlegend=True
            )
            
            # Update axes
            fig.update_xaxes(title_text="YTD Change (%)", row=1, col=1)
            fig.update_xaxes(title_text="Market Cap (Trillions)", row=1, col=2)
            fig.update_xaxes(title_text="Stock Ticker", row=2, col=1)
            fig.update_xaxes(title_text="P/E Ratio", row=2, col=2)
            
            fig.update_yaxes(title_text="Stock Ticker", row=1, col=1)
            fig.update_yaxes(title_text="Stock Ticker", row=1, col=2)
            fig.update_yaxes(title_text="YTD Change (%)", row=2, col=1)
            fig.update_yaxes(title_text="YTD Change (%)", row=2, col=2)
            
            # Save the chart
            filename = os.path.join(self.output_dir, "top_stocks_analysis.html")
            fig.write_html(filename)
            
            logger.info(f"Top stocks analysis saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error creating top stocks analysis: {str(e)}")
            return ""
    
    def create_technical_analysis_chart(self, ticker: str) -> str:
        """
        Create detailed technical analysis chart for a specific stock.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Filename of the saved chart
        """
        try:
            if ticker not in self.enhanced_data:
                logger.warning(f"No data available for {ticker}")
                return ""
            
            stock_data = self.enhanced_data[ticker]
            
            if 'historical_data' not in stock_data or stock_data['historical_data'].empty:
                logger.warning(f"No historical data available for {ticker}")
                return ""
            
            hist_data = stock_data['historical_data'].copy()
            
            # Create subplots
            fig = make_subplots(
                rows=4, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.05,
                subplot_titles=[
                    f'{ticker} - Price and Moving Averages',
                    'Volume',
                    'RSI',
                    'MACD'
                ],
                row_heights=[0.5, 0.2, 0.15, 0.15]
            )
            
            # 1. Price and Moving Averages
            fig.add_trace(
                go.Scatter(
                    x=hist_data.index,
                    y=hist_data['Close'],
                    mode='lines',
                    name='Close Price',
                    line=dict(color='blue', width=2)
                ),
                row=1, col=1
            )
            
            # Add moving averages if available
            ma_periods = [20, 50, 200]
            ma_colors = ['orange', 'red', 'purple']
            
            for period, color in zip(ma_periods, ma_colors):
                if len(hist_data) >= period:
                    ma = hist_data['Close'].rolling(window=period).mean()
                    fig.add_trace(
                        go.Scatter(
                            x=hist_data.index,
                            y=ma,
                            mode='lines',
                            name=f'SMA {period}',
                            line=dict(color=color, width=1),
                            opacity=0.7
                        ),
                        row=1, col=1
                    )
            
            # Add Bollinger Bands if available
            if 'BB_upper' in stock_data and 'BB_lower' in stock_data:
                bb_upper = stock_data.get('BB_upper', 0)
                bb_lower = stock_data.get('BB_lower', 0)
                
                if bb_upper > 0 and bb_lower > 0:
                    # Create simple Bollinger Bands for visualization
                    sma_20 = hist_data['Close'].rolling(20).mean()
                    std_20 = hist_data['Close'].rolling(20).std()
                    bb_upper_series = sma_20 + (std_20 * 2)
                    bb_lower_series = sma_20 - (std_20 * 2)
                    
                    fig.add_trace(
                        go.Scatter(
                            x=hist_data.index,
                            y=bb_upper_series,
                            mode='lines',
                            name='BB Upper',
                            line=dict(color='gray', width=1, dash='dash'),
                            opacity=0.5
                        ),
                        row=1, col=1
                    )
                    
                    fig.add_trace(
                        go.Scatter(
                            x=hist_data.index,
                            y=bb_lower_series,
                            mode='lines',
                            name='BB Lower',
                            line=dict(color='gray', width=1, dash='dash'),
                            fill='tonexty',
                            fillcolor='rgba(128,128,128,0.1)',
                            opacity=0.5
                        ),
                        row=1, col=1
                    )
            
            # 2. Volume
            fig.add_trace(
                go.Bar(
                    x=hist_data.index,
                    y=hist_data['Volume'],
                    name='Volume',
                    marker_color='lightblue',
                    opacity=0.7
                ),
                row=2, col=1
            )
            
            # 3. RSI
            if len(hist_data) >= 14:
                # Calculate RSI
                delta = hist_data['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                
                fig.add_trace(
                    go.Scatter(
                        x=hist_data.index,
                        y=rsi,
                        mode='lines',
                        name='RSI',
                        line=dict(color='purple', width=2)
                    ),
                    row=3, col=1
                )
                
                # Add RSI levels
                fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.7, row=3, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.7, row=3, col=1)
                fig.add_hline(y=50, line_dash="dot", line_color="gray", opacity=0.5, row=3, col=1)
            
            # 4. MACD
            if len(hist_data) >= 26:
                # Calculate MACD
                ema_12 = hist_data['Close'].ewm(span=12).mean()
                ema_26 = hist_data['Close'].ewm(span=26).mean()
                macd_line = ema_12 - ema_26
                signal_line = macd_line.ewm(span=9).mean()
                histogram = macd_line - signal_line
                
                fig.add_trace(
                    go.Scatter(
                        x=hist_data.index,
                        y=macd_line,
                        mode='lines',
                        name='MACD',
                        line=dict(color='blue', width=2)
                    ),
                    row=4, col=1
                )
                
                fig.add_trace(
                    go.Scatter(
                        x=hist_data.index,
                        y=signal_line,
                        mode='lines',
                        name='Signal',
                        line=dict(color='red', width=2)
                    ),
                    row=4, col=1
                )
                
                fig.add_trace(
                    go.Bar(
                        x=hist_data.index,
                        y=histogram,
                        name='Histogram',
                        marker_color=['green' if x > 0 else 'red' for x in histogram],
                        opacity=0.7
                    ),
                    row=4, col=1
                )
            
            # Update layout
            fig.update_layout(
                height=1000,
                title_text=f"Technical Analysis - {ticker} ({stock_data.get('company_name', '')})",
                title_x=0.5,
                title_font_size=18,
                showlegend=True,
                xaxis_rangeslider_visible=False
            )
            
            # Update y-axes
            fig.update_yaxes(title_text="Price ($)", row=1, col=1)
            fig.update_yaxes(title_text="Volume", row=2, col=1)
            fig.update_yaxes(title_text="RSI", row=3, col=1, range=[0, 100])
            fig.update_yaxes(title_text="MACD", row=4, col=1)
            
            # Save the chart
            filename = os.path.join(self.output_dir, f"technical_analysis_{ticker}.html")
            fig.write_html(filename)
            
            logger.info(f"Technical analysis chart for {ticker} saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error creating technical analysis chart for {ticker}: {str(e)}")
            return ""
    
    def create_correlation_heatmap(self) -> str:
        """
        Create correlation heatmap for key financial metrics.
        
        Returns:
            Filename of the saved heatmap
        """
        try:
            # Select numeric columns for correlation
            numeric_columns = [
                'Market Cap', 'Current Price', 'P/E Ratio', 'P/B Ratio', 'P/S Ratio',
                'Dividend Yield (%)', 'Beta', '1D Change (%)', '1W Change (%)',
                '1M Change (%)', 'YTD Change (%)', '1Y Change (%)', 'Volume', 'EPS', 'ROE (%)'
            ]
            
            # Filter columns that exist in the data
            available_columns = [col for col in numeric_columns if col in self.summary_df.columns]
            correlation_data = self.summary_df[available_columns].copy()
            
            # Remove infinite values and replace with NaN
            correlation_data = correlation_data.replace([np.inf, -np.inf], np.nan)
            
            # Calculate correlation matrix
            corr_matrix = correlation_data.corr()
            
            # Create heatmap
            plt.figure(figsize=(14, 12))
            
            # Create mask for upper triangle
            mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
            
            # Generate heatmap
            sns.heatmap(
                corr_matrix,
                mask=mask,
                annot=True,
                cmap='RdBu_r',
                center=0,
                square=True,
                fmt='.2f',
                cbar_kws={'shrink': 0.8},
                linewidths=0.5
            )
            
            plt.title('Correlation Heatmap - Key Financial Metrics', fontsize=16, fontweight='bold', pad=20)
            plt.xticks(rotation=45, ha='right')
            plt.yticks(rotation=0)
            plt.tight_layout()
            
            # Save the heatmap
            filename = os.path.join(self.output_dir, "correlation_heatmap.png")
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Correlation heatmap saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error creating correlation heatmap: {str(e)}")
            return ""
    
    def create_all_visualizations(self, sample_tickers: Optional[List[str]] = None) -> List[str]:
        """
        Create all visualizations.
        
        Args:
            sample_tickers: Optional list of tickers for technical analysis
            
        Returns:
            List of created visualization filenames
        """
        created_files = []
        
        logger.info("Creating all visualizations...")
        
        # 1. Market Overview Dashboard
        filename = self.create_market_overview_dashboard()
        if filename:
            created_files.append(filename)
        
        # 2. Sector Performance Chart
        filename = self.create_sector_performance_chart()
        if filename:
            created_files.append(filename)
        
        # 3. Top Stocks Analysis
        filename = self.create_top_stocks_analysis()
        if filename:
            created_files.append(filename)
        
        # 4. Correlation Heatmap
        filename = self.create_correlation_heatmap()
        if filename:
            created_files.append(filename)
        
        # 5. Technical Analysis for Sample Stocks
        if sample_tickers:
            for ticker in sample_tickers:
                filename = self.create_technical_analysis_chart(ticker)
                if filename:
                    created_files.append(filename)
        else:
            # Create technical analysis for top 5 stocks by market cap
            top_5_tickers = self.summary_df.head(5)['Ticker'].tolist()
            for ticker in top_5_tickers:
                filename = self.create_technical_analysis_chart(ticker)
                if filename:
                    created_files.append(filename)
        
        logger.info(f"Created {len(created_files)} visualizations")
        return created_files

def visualize(enhanced_data: Dict, summary_df: pd.DataFrame, sector_summary: pd.DataFrame, 
              sample_tickers: Optional[List[str]] = None) -> List[str]:
    """
    Main function to create all visualizations.
    
    Args:
        enhanced_data: Enhanced stock data with all metrics
        summary_df: Summary DataFrame
        sector_summary: Sector summary DataFrame
        sample_tickers: Optional list of tickers for detailed technical analysis
        
    Returns:
        List of created visualization filenames
    """
    visualizer = StockVisualizer(enhanced_data, summary_df, sector_summary)
    created_files = visualizer.create_all_visualizations(sample_tickers)
    
    logger.info(f"Visualization creation completed. Created {len(created_files)} files.")
    return created_files

if __name__ == "__main__":
    # Test the module
    print("Testing stock visualizer...")
    
    # Create sample data for testing
    sample_hist_data = pd.DataFrame({
        'High': np.random.uniform(170, 180, 100),
        'Low': np.random.uniform(160, 170, 100),
        'Close': np.random.uniform(165, 175, 100),
        'Volume': np.random.randint(40000000, 80000000, 100)
    }, index=pd.date_range(start='2023-01-01', periods=100))
    
    sample_enhanced_data = {
        'AAPL': {
            'ticker': 'AAPL',
            'company_name': 'Apple Inc.',
            'sector': 'Technology',
            'current_price': 175.0,
            'market_cap': 3000000000000,
            'pe_ratio': 25.0,
            'historical_data': sample_hist_data,
            'RSI': 65.0,
            'MACD': 1.5,
            'BB_upper': 180.0,
            'BB_lower': 170.0
        }
    }
    
    sample_summary = pd.DataFrame([{
        'Ticker': 'AAPL',
        'Company Name': 'Apple Inc.',
        'Sector': 'Technology',
        'Current Price': 175.0,
        'Market Cap': 3000000000000,
        'P/E Ratio': 25.0,
        'YTD Change (%)': 15.5,
        '1D Change (%)': 1.2,
        'Beta': 1.1,
        'Dividend Yield (%)': 0.5,
        'Volume': 60000000,
        'EPS': 6.0,
        'ROE (%)': 25.0
    }])
    
    sample_sector = pd.DataFrame([{
        'Stock Count': 1,
        'Total Market Cap': 3000000000000,
        'Avg 1D Change (%)': 1.2,
        'Avg YTD Change (%)': 15.5
    }], index=['Technology'])
    
    created_files = visualize(sample_enhanced_data, sample_summary, sample_sector, ['AAPL'])
    print(f"Test completed. Created {len(created_files)} visualization files.")
