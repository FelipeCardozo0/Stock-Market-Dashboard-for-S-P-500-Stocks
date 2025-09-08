"""
Stock Market Dashboard - Main Orchestration Script
This script coordinates the entire pipeline from data fetching to dashboard generation.
"""

import sys
import os
import logging
import argparse
from datetime import datetime
from typing import Optional, List

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.fetch_data import fetch_data
from src.process_data import process_data
from src.calculate_metrics import calculate_metrics
from src.generate_dashboard import generate_dashboard
from src.visualize import visualize

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'stock_dashboard_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main(use_cache: bool = True, 
         max_stocks: Optional[int] = None,
         create_visualizations: bool = True,
         sample_tickers: Optional[List[str]] = None):
    """
    Main function to orchestrate the entire stock dashboard creation process.
    
    Args:
        use_cache: Whether to use cached data if available
        max_stocks: Maximum number of stocks to process (for testing)
        create_visualizations: Whether to create visualization files
        sample_tickers: List of tickers for detailed technical analysis
    """
    
    start_time = datetime.now()
    logger.info("=" * 80)
    logger.info("🚀 Starting S&P 500 Stock Market Dashboard Generation")
    logger.info("=" * 80)
    
    try:
        # Step 1: Fetch Data
        logger.info("📊 Step 1: Fetching S&P 500 stock data...")
        raw_data = fetch_data(use_cache=use_cache, max_stocks=max_stocks)
        
        if not raw_data:
            logger.error("❌ No data was fetched. Exiting.")
            return False
        
        logger.info(f"✅ Successfully fetched data for {len(raw_data)} stocks")
        
        # Step 2: Process Data
        logger.info("🔄 Step 2: Processing and cleaning data...")
        processed_data, summary_df, sector_summary = process_data(raw_data)
        
        if processed_data is None or summary_df.empty:
            logger.error("❌ Data processing failed. Exiting.")
            return False
        
        logger.info(f"✅ Successfully processed {len(processed_data)} stocks")
        logger.info(f"✅ Generated summary with {len(summary_df)} rows and {len(summary_df.columns)} columns")
        logger.info(f"✅ Created sector analysis for {len(sector_summary)} sectors")
        
        # Step 3: Calculate Advanced Metrics
        logger.info("📈 Step 3: Calculating advanced metrics and technical indicators...")
        enhanced_data = calculate_metrics(processed_data)
        
        if not enhanced_data:
            logger.error("❌ Metrics calculation failed. Exiting.")
            return False
        
        logger.info(f"✅ Successfully calculated advanced metrics for {len(enhanced_data)} stocks")
        
        # Step 4: Generate Excel Dashboard
        logger.info("📋 Step 4: Generating Excel dashboard...")
        dashboard_filename = generate_dashboard(enhanced_data, summary_df, sector_summary)
        
        if not dashboard_filename:
            logger.error("❌ Dashboard generation failed.")
            return False
        
        logger.info(f"✅ Excel dashboard generated successfully: {dashboard_filename}")
        
        # Step 5: Create Visualizations (Optional)
        visualization_files = []
        if create_visualizations:
            logger.info("📊 Step 5: Creating advanced visualizations...")
            try:
                visualization_files = visualize(
                    enhanced_data, 
                    summary_df, 
                    sector_summary, 
                    sample_tickers
                )
                logger.info(f"✅ Created {len(visualization_files)} visualization files")
                
                if visualization_files:
                    logger.info("📁 Visualization files created:")
                    for file in visualization_files:
                        logger.info(f"   • {file}")
                        
            except Exception as e:
                logger.warning(f"⚠️  Visualization creation encountered issues: {str(e)}")
                logger.info("📋 Dashboard creation completed successfully despite visualization issues")
        
        # Summary Report
        end_time = datetime.now()
        duration = end_time - start_time
        
        logger.info("=" * 80)
        logger.info("🎉 DASHBOARD GENERATION COMPLETED SUCCESSFULLY!")
        logger.info("=" * 80)
        logger.info("📊 SUMMARY REPORT:")
        logger.info(f"   • Total Processing Time: {duration}")
        logger.info(f"   • Stocks Analyzed: {len(enhanced_data)}")
        logger.info(f"   • Sectors Covered: {len(sector_summary)}")
        logger.info(f"   • Excel Dashboard: {dashboard_filename}")
        
        if visualization_files:
            logger.info(f"   • Visualization Files: {len(visualization_files)}")
            logger.info(f"   • Visualizations Folder: visualizations/")
        
        # Display key market statistics
        logger.info("\n📈 KEY MARKET STATISTICS:")
        total_market_cap = summary_df['Market Cap'].sum()
        avg_ytd_change = summary_df['YTD Change (%)'].mean()
        best_performer = summary_df.loc[summary_df['YTD Change (%)'].idxmax()]
        worst_performer = summary_df.loc[summary_df['YTD Change (%)'].idxmin()]
        
        logger.info(f"   • Total Market Cap: ${total_market_cap:,.0f}")
        logger.info(f"   • Average YTD Change: {avg_ytd_change:.2f}%")
        logger.info(f"   • Best YTD Performer: {best_performer['Ticker']} ({best_performer['YTD Change (%)']:.2f}%)")
        logger.info(f"   • Worst YTD Performer: {worst_performer['Ticker']} ({worst_performer['YTD Change (%)']:.2f}%)")
        
        # Top sectors by market cap
        logger.info(f"\n🏢 TOP SECTORS BY MARKET CAP:")
        top_sectors = sector_summary.nlargest(5, 'Total Market Cap')
        for i, (sector, data) in enumerate(top_sectors.iterrows(), 1):
            logger.info(f"   {i}. {sector}: ${data['Total Market Cap']:,.0f} ({data['Stock Count']} stocks)")
        
        logger.info("=" * 80)
        logger.info("✨ Your professional S&P 500 stock market dashboard is ready!")
        logger.info(f"✨ Open '{dashboard_filename}' in Excel to explore the data")
        
        if visualization_files:
            logger.info("✨ Check the 'visualizations/' folder for interactive charts")
        
        logger.info("=" * 80)
        
        return True
        
    except KeyboardInterrupt:
        logger.info("\n⏹️  Process interrupted by user")
        return False
        
    except Exception as e:
        logger.error(f"❌ Unexpected error occurred: {str(e)}")
        logger.error("Please check the log file for detailed error information")
        return False

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate a comprehensive S&P 500 Stock Market Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          # Generate full dashboard with cache
  python main.py --no-cache               # Force fresh data fetch
  python main.py --max-stocks 50          # Process only 50 stocks (testing)
  python main.py --no-visualizations      # Skip visualization creation
  python main.py --sample-tickers AAPL MSFT GOOGL  # Detailed analysis for specific stocks
        """
    )
    
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Force fresh data fetch instead of using cached data'
    )
    
    parser.add_argument(
        '--max-stocks',
        type=int,
        help='Maximum number of stocks to process (useful for testing)'
    )
    
    parser.add_argument(
        '--no-visualizations',
        action='store_true',
        help='Skip creating visualization files'
    )
    
    parser.add_argument(
        '--sample-tickers',
        nargs='*',
        help='Specific tickers for detailed technical analysis (e.g., AAPL MSFT GOOGL)'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set the logging level'
    )
    
    return parser.parse_args()

if __name__ == "__main__":
    # Parse command line arguments
    args = parse_arguments()
    
    # Set logging level
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    # Print banner
    print("\n" + "=" * 80)
    print("🏆 S&P 500 STOCK MARKET DASHBOARD GENERATOR")
    print("=" * 80)
    print("📊 Professional financial analysis and Excel dashboard creation")
    print("🚀 Fetches data for all S&P 500 stocks with advanced metrics")
    print("📈 Generates technical indicators and fundamental analysis")
    print("📋 Creates comprehensive Excel dashboard with multiple sheets")
    print("📊 Produces interactive visualizations and charts")
    print("=" * 80 + "\n")
    
    # Show configuration
    logger.info("🔧 CONFIGURATION:")
    logger.info(f"   • Use Cache: {not args.no_cache}")
    logger.info(f"   • Max Stocks: {args.max_stocks or 'All (~500)'}")
    logger.info(f"   • Create Visualizations: {not args.no_visualizations}")
    logger.info(f"   • Sample Tickers: {args.sample_tickers or 'Top 5 by Market Cap'}")
    logger.info(f"   • Log Level: {args.log_level}")
    logger.info("")
    
    # Run the main process
    success = main(
        use_cache=not args.no_cache,
        max_stocks=args.max_stocks,
        create_visualizations=not args.no_visualizations,
        sample_tickers=args.sample_tickers
    )
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)
