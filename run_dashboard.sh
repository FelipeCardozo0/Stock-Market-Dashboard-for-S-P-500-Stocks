#!/bin/bash

echo ""
echo "==============================================="
echo "    S&P 500 Stock Market Dashboard Generator"
echo "==============================================="
echo ""
echo "This will generate a comprehensive stock market dashboard"
echo "Processing time: 5-10 minutes for full dataset"
echo ""
read -p "Press Enter to continue..."

echo ""
echo "Installing/updating dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting dashboard generation..."
python main.py

echo ""
echo "==============================================="
echo "Dashboard generation completed!"
echo "Check for the generated Excel file and visualizations folder."
echo "==============================================="
echo ""
read -p "Press Enter to exit..."
