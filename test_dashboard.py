"""
Test Script for S&P 500 Stock Market Dashboard
This script runs a quick test with a small subset of stocks to verify the system works correctly.
"""

import sys
import os
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_dashboard():
    """Run a quick test of the dashboard system with 5 stocks."""
    
    print("🧪 Testing S&P 500 Stock Market Dashboard")
    print("=" * 50)
    print("This test will process 5 stocks to verify the system works correctly.")
    print("Expected runtime: 1-2 minutes")
    print("")
    
    try:
        # Import the main function
        from main import main
        
        # Run with test parameters
        success = main(
            use_cache=False,  # Force fresh data for testing
            max_stocks=5,     # Only process 5 stocks
            create_visualizations=True,  # Test visualizations too
            sample_tickers=['AAPL', 'MSFT']  # Test specific tickers
        )
        
        if success:
            print("\n✅ TEST PASSED!")
            print("The dashboard system is working correctly.")
            print("You can now run 'python main.py' to generate the full dashboard.")
        else:
            print("\n❌ TEST FAILED!")
            print("Please check the error messages above.")
            
        return success
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Please ensure all dependencies are installed: pip install -r requirements.txt")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        print("Please check the error messages and try again.")
        return False

def check_dependencies():
    """Check if all required dependencies are installed."""
    
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'yfinance', 'pandas', 'numpy', 'openpyxl', 'matplotlib', 
        'plotly', 'requests', 'beautifulsoup4', 'ta', 'scipy', 'seaborn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - MISSING")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Please install missing packages:")
        print("pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies are installed!")
        return True

if __name__ == "__main__":
    print("🏆 S&P 500 Stock Market Dashboard - Test Suite")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("")
    
    # Step 1: Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print("")
    
    # Step 2: Run system test
    success = test_dashboard()
    
    print("")
    print("=" * 60)
    
    if success:
        print("🎉 All tests passed! The system is ready to use.")
        print("")
        print("Next steps:")
        print("1. Run 'python main.py' to generate the full dashboard")
        print("2. Check the generated Excel file and visualizations folder")
        print("3. Explore the comprehensive stock analysis!")
    else:
        print("❌ Tests failed. Please review the errors and try again.")
    
    print("=" * 60)
    
    sys.exit(0 if success else 1)
