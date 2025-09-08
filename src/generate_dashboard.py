"""
Stock Market Dashboard - Excel Dashboard Generation Module
This module creates a comprehensive Excel dashboard with multiple sheets and visualizations.
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment, NamedStyle
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule, DataBarRule
from openpyxl.chart import LineChart, BarChart, PieChart, Reference
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter
import xlsxwriter
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
import io
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExcelDashboardGenerator:
    """Class to generate comprehensive Excel dashboard for stock data."""
    
    def __init__(self, enhanced_data: Dict, summary_df: pd.DataFrame, sector_summary: pd.DataFrame):
        self.enhanced_data = enhanced_data
        self.summary_df = summary_df
        self.sector_summary = sector_summary
        self.workbook = None
        self.filename = f"SP500_Stock_Dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
    def create_styles(self):
        """Create custom styles for the Excel workbook."""
        # Header style
        header_style = NamedStyle(name="header_style")
        header_style.font = Font(bold=True, color="FFFFFF", size=12)
        header_style.fill = PatternFill(start_color="2F5597", end_color="2F5597", fill_type="solid")
        header_style.border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        header_style.alignment = Alignment(horizontal="center", vertical="center")
        
        # Data style
        data_style = NamedStyle(name="data_style")
        data_style.border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        data_style.alignment = Alignment(horizontal="center", vertical="center")
        
        # Currency style
        currency_style = NamedStyle(name="currency_style")
        currency_style.number_format = '"$"#,##0.00'
        currency_style.border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        currency_style.alignment = Alignment(horizontal="right", vertical="center")
        
        # Percentage style
        percentage_style = NamedStyle(name="percentage_style")
        percentage_style.number_format = '0.00%'
        percentage_style.border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        percentage_style.alignment = Alignment(horizontal="right", vertical="center")
        
        # Add styles to workbook
        if self.workbook:
            try:
                self.workbook.add_named_style(header_style)
                self.workbook.add_named_style(data_style)
                self.workbook.add_named_style(currency_style)
                self.workbook.add_named_style(percentage_style)
            except ValueError:
                # Styles already exist
                pass
    
    def create_overview_sheet(self):
        """Create the main overview sheet."""
        try:
            ws = self.workbook.create_sheet("📊 Market Overview", 0)
            
            # Title
            ws['A1'] = "S&P 500 Stock Market Dashboard"
            ws['A1'].font = Font(bold=True, size=20, color="2F5597")
            ws.merge_cells('A1:H1')
            
            # Generation date
            ws['A2'] = f"Generated on: {datetime.now().strftime('%B %d, %Y at %H:%M')}"
            ws['A2'].font = Font(italic=True, size=12)
            ws.merge_cells('A2:H2')
            
            # Key statistics
            row = 4
            ws[f'A{row}'] = "📈 Key Market Statistics"
            ws[f'A{row}'].font = Font(bold=True, size=14)
            
            row += 2
            
            # Calculate key statistics
            total_stocks = len(self.enhanced_data)
            total_market_cap = self.summary_df['Market Cap'].sum()
            avg_pe_ratio = self.summary_df[self.summary_df['P/E Ratio'] > 0]['P/E Ratio'].mean()
            avg_dividend_yield = self.summary_df['Dividend Yield (%)'].mean()
            
            # Top performers
            top_1d_performer = self.summary_df.loc[self.summary_df['1D Change (%)'].idxmax()]
            worst_1d_performer = self.summary_df.loc[self.summary_df['1D Change (%)'].idxmin()]
            
            stats_data = [
                ["Total Stocks Analyzed", total_stocks, ""],
                ["Total Market Cap", f"${total_market_cap:,.0f}", ""],
                ["Average P/E Ratio", f"{avg_pe_ratio:.2f}", ""],
                ["Average Dividend Yield", f"{avg_dividend_yield:.2f}%", ""],
                ["", "", ""],
                ["📊 Today's Performance", "", ""],
                ["Best Performer (1D)", f"{top_1d_performer['Ticker']} ({top_1d_performer['Company Name']})", f"+{top_1d_performer['1D Change (%)']:.2f}%"],
                ["Worst Performer (1D)", f"{worst_1d_performer['Ticker']} ({worst_1d_performer['Company Name']})", f"{worst_1d_performer['1D Change (%)']:.2f}%"],
            ]
            
            for i, (label, value, extra) in enumerate(stats_data, row):
                ws[f'A{i}'] = label
                ws[f'B{i}'] = value
                ws[f'C{i}'] = extra
                
                if label.startswith("📊") or label.startswith("📈"):
                    ws[f'A{i}'].font = Font(bold=True, color="2F5597")
            
            # Sector breakdown
            row += len(stats_data) + 2
            ws[f'A{row}'] = "🏢 Sector Breakdown"
            ws[f'A{row}'].font = Font(bold=True, size=14)
            
            row += 2
            sector_headers = ['Sector', 'Stock Count', 'Total Market Cap', 'Avg 1D Change (%)']
            for col, header in enumerate(sector_headers, 1):
                ws[f'{get_column_letter(col)}{row}'] = header
                ws[f'{get_column_letter(col)}{row}'].style = "header_style"
            
            row += 1
            for _, sector_data in self.sector_summary.head(10).iterrows():
                ws[f'A{row}'] = sector_data.name
                ws[f'B{row}'] = sector_data['Stock Count']
                ws[f'C{row}'] = f"${sector_data['Total Market Cap']:,.0f}"
                ws[f'D{row}'] = f"{sector_data['Avg 1D Change (%)']:.2f}%"
                
                # Color code the change
                change_cell = ws[f'D{row}']
                if sector_data['Avg 1D Change (%)'] > 0:
                    change_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                elif sector_data['Avg 1D Change (%)'] < 0:
                    change_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                
                row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            logger.info("Overview sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating overview sheet: {str(e)}")
    
    def create_stock_summary_sheet(self):
        """Create the main stock summary sheet with all key data."""
        try:
            ws = self.workbook.create_sheet("📋 Stock Summary")
            
            # Add title
            ws['A1'] = "Complete Stock Summary - S&P 500"
            ws['A1'].font = Font(bold=True, size=16, color="2F5597")
            ws.merge_cells('A1:Z1')
            
            # Add data starting from row 3
            start_row = 3
            
            # Write headers
            for col, header in enumerate(self.summary_df.columns, 1):
                cell = ws[f'{get_column_letter(col)}{start_row}']
                cell.value = header
                cell.style = "header_style"
            
            # Write data
            for row_idx, (_, row_data) in enumerate(self.summary_df.iterrows(), start_row + 1):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws[f'{get_column_letter(col_idx)}{row_idx}']
                    cell.value = value
                    cell.style = "data_style"
                    
                    # Apply specific formatting based on column type
                    col_name = self.summary_df.columns[col_idx - 1]
                    
                    if 'Market Cap' in col_name or 'Price' in col_name or 'High' in col_name or 'Low' in col_name:
                        if isinstance(value, (int, float)) and value > 0:
                            cell.style = "currency_style"
                    elif 'Change' in col_name or 'Yield' in col_name or 'ROE' in col_name:
                        if isinstance(value, (int, float)):
                            cell.style = "percentage_style"
                            cell.value = value / 100  # Convert to decimal for percentage format
                            
                            # Color code performance
                            if value > 0:
                                cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                            elif value < 0:
                                cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            # Apply conditional formatting for key metrics
            self._apply_conditional_formatting(ws, start_row + 1, len(self.summary_df) + start_row)
            
            # Add filters
            ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(self.summary_df.columns))}{len(self.summary_df) + start_row}"
            
            # Freeze panes
            ws.freeze_panes = f"C{start_row + 1}"
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 30)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            logger.info("Stock summary sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating stock summary sheet: {str(e)}")
    
    def create_technical_analysis_sheet(self):
        """Create technical analysis sheet with indicators."""
        try:
            ws = self.workbook.create_sheet("📈 Technical Analysis")
            
            # Prepare technical data
            technical_data = []
            for ticker, data in self.enhanced_data.items():
                tech_row = {
                    'Ticker': ticker,
                    'Company Name': data.get('company_name', ''),
                    'Current Price': data.get('current_price', 0),
                    'RSI': data.get('RSI', 0),
                    'RSI Signal': data.get('RSI_signal', ''),
                    'MACD': data.get('MACD', 0),
                    'MACD Signal': data.get('MACD_trend', ''),
                    'SMA 20': data.get('SMA_20', 0),
                    'SMA 50': data.get('SMA_50', 0),
                    'SMA 200': data.get('SMA_200', 0),
                    'EMA 12': data.get('EMA_12', 0),
                    'EMA 26': data.get('EMA_26', 0),
                    'BB Upper': data.get('BB_upper', 0),
                    'BB Lower': data.get('BB_lower', 0),
                    'BB Position (%)': data.get('BB_position', 0),
                    'Stochastic %K': data.get('Stoch_K', 0),
                    'Stochastic Signal': data.get('Stoch_signal', ''),
                    'ATR': data.get('ATR', 0),
                    'ATR %': data.get('ATR_percent', 0),
                    'Volume Ratio': data.get('Volume_ratio', 0),
                }
                technical_data.append(tech_row)
            
            tech_df = pd.DataFrame(technical_data)
            
            # Add title
            ws['A1'] = "Technical Analysis - S&P 500 Stocks"
            ws['A1'].font = Font(bold=True, size=16, color="2F5597")
            ws.merge_cells('A1:T1')
            
            # Add data starting from row 3
            start_row = 3
            
            # Write headers
            for col, header in enumerate(tech_df.columns, 1):
                cell = ws[f'{get_column_letter(col)}{start_row}']
                cell.value = header
                cell.style = "header_style"
            
            # Write data
            for row_idx, (_, row_data) in enumerate(tech_df.iterrows(), start_row + 1):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws[f'{get_column_letter(col_idx)}{row_idx}']
                    cell.value = value
                    cell.style = "data_style"
                    
                    # Apply conditional formatting for signals
                    col_name = tech_df.columns[col_idx - 1]
                    
                    if 'Signal' in col_name:
                        if value == 'Overbought':
                            cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                        elif value == 'Oversold':
                            cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                        elif value == 'Bullish':
                            cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                        elif value == 'Bearish':
                            cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            # Add filters
            ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(tech_df.columns))}{len(tech_df) + start_row}"
            
            # Freeze panes
            ws.freeze_panes = f"C{start_row + 1}"
            
            logger.info("Technical analysis sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating technical analysis sheet: {str(e)}")
    
    def create_fundamental_analysis_sheet(self):
        """Create fundamental analysis sheet with financial metrics."""
        try:
            ws = self.workbook.create_sheet("💰 Fundamental Analysis")
            
            # Prepare fundamental data
            fundamental_data = []
            for ticker, data in self.enhanced_data.items():
                fund_row = {
                    'Ticker': ticker,
                    'Company Name': data.get('company_name', ''),
                    'Sector': data.get('sector', ''),
                    'Market Cap': data.get('market_cap', 0),
                    'P/E Ratio': data.get('pe_ratio', 0),
                    'P/B Ratio': data.get('pb_ratio', 0),
                    'P/S Ratio': data.get('ps_ratio', 0),
                    'EV/Revenue': data.get('EV_Revenue', 0),
                    'Dividend Yield (%)': data.get('dividend_yield', 0) * 100 if data.get('dividend_yield') else 0,
                    'Beta': data.get('beta', 0),
                    'ROE (%)': data.get('roe', 0),
                    'Gross Margin (%)': data.get('Gross_Margin', 0),
                    'Operating Margin (%)': data.get('Operating_Margin', 0),
                    'Net Margin (%)': data.get('Net_Margin', 0),
                    'Debt/Equity': data.get('debt_to_equity', 0),
                    'Cash/Debt': data.get('Cash_to_Debt', 0),
                    'Financial Strength': data.get('Financial_Strength_Score', 0),
                    'Growth Score': data.get('Growth_Score', 0),
                    'Value Score': data.get('Value_Score', 0),
                }
                fundamental_data.append(fund_row)
            
            fund_df = pd.DataFrame(fundamental_data)
            
            # Add title
            ws['A1'] = "Fundamental Analysis - S&P 500 Stocks"
            ws['A1'].font = Font(bold=True, size=16, color="2F5597")
            ws.merge_cells('A1:S1')
            
            # Add data starting from row 3
            start_row = 3
            
            # Write headers
            for col, header in enumerate(fund_df.columns, 1):
                cell = ws[f'{get_column_letter(col)}{start_row}']
                cell.value = header
                cell.style = "header_style"
            
            # Write data
            for row_idx, (_, row_data) in enumerate(fund_df.iterrows(), start_row + 1):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws[f'{get_column_letter(col_idx)}{row_idx}']
                    cell.value = value
                    cell.style = "data_style"
                    
                    # Apply specific formatting
                    col_name = fund_df.columns[col_idx - 1]
                    
                    if 'Market Cap' in col_name:
                        if isinstance(value, (int, float)) and value > 0:
                            cell.style = "currency_style"
                    elif any(term in col_name for term in ['%', 'Ratio', 'Score', 'Beta']):
                        if isinstance(value, (int, float)):
                            if 'Score' in col_name:
                                # Color code scores
                                if value >= 75:
                                    cell.fill = PatternFill(start_color="00B050", end_color="00B050", fill_type="solid")
                                elif value >= 50:
                                    cell.fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
                                elif value >= 25:
                                    cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
                                else:
                                    cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
            
            # Add filters
            ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(fund_df.columns))}{len(fund_df) + start_row}"
            
            # Freeze panes
            ws.freeze_panes = f"D{start_row + 1}"
            
            logger.info("Fundamental analysis sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating fundamental analysis sheet: {str(e)}")
    
    def create_sector_analysis_sheet(self):
        """Create sector analysis sheet."""
        try:
            ws = self.workbook.create_sheet("🏢 Sector Analysis")
            
            # Add title
            ws['A1'] = "Sector Analysis - S&P 500"
            ws['A1'].font = Font(bold=True, size=16, color="2F5597")
            ws.merge_cells('A1:O1')
            
            # Add data starting from row 3
            start_row = 3
            
            # Write headers
            for col, header in enumerate(self.sector_summary.columns, 1):
                cell = ws[f'{get_column_letter(col + 1)}{start_row}']  # +1 to account for sector name
                cell.value = header
                cell.style = "header_style"
            
            # Add sector name header
            ws[f'A{start_row}'] = "Sector"
            ws[f'A{start_row}'].style = "header_style"
            
            # Write data
            for row_idx, (sector_name, row_data) in enumerate(self.sector_summary.iterrows(), start_row + 1):
                ws[f'A{row_idx}'] = sector_name
                ws[f'A{row_idx}'].style = "data_style"
                
                for col_idx, value in enumerate(row_data, 2):  # Start from column B
                    cell = ws[f'{get_column_letter(col_idx)}{row_idx}']
                    cell.value = value
                    cell.style = "data_style"
                    
                    # Apply specific formatting
                    col_name = self.sector_summary.columns[col_idx - 2]
                    
                    if 'Market Cap' in col_name:
                        if isinstance(value, (int, float)) and value > 0:
                            cell.style = "currency_style"
                    elif 'Change' in col_name:
                        if isinstance(value, (int, float)):
                            cell.style = "percentage_style"
                            cell.value = value / 100
                            
                            # Color code performance
                            if value > 0:
                                cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                            elif value < 0:
                                cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            logger.info("Sector analysis sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating sector analysis sheet: {str(e)}")
    
    def create_top_performers_sheet(self):
        """Create sheet with top and bottom performers."""
        try:
            ws = self.workbook.create_sheet("🏆 Top Performers")
            
            # Add title
            ws['A1'] = "Top & Bottom Performers - S&P 500"
            ws['A1'].font = Font(bold=True, size=16, color="2F5597")
            ws.merge_cells('A1:L1')
            
            current_row = 3
            
            # Top performers by different metrics
            performance_metrics = [
                ('1D Change (%)', '📈 Best 1-Day Performers', '📉 Worst 1-Day Performers'),
                ('1W Change (%)', '📈 Best 1-Week Performers', '📉 Worst 1-Week Performers'),
                ('1M Change (%)', '📈 Best 1-Month Performers', '📉 Worst 1-Month Performers'),
                ('YTD Change (%)', '📈 Best YTD Performers', '📉 Worst YTD Performers'),
                ('1Y Change (%)', '📈 Best 1-Year Performers', '📉 Worst 1-Year Performers'),
            ]
            
            for metric, top_title, bottom_title in performance_metrics:
                # Top performers
                ws[f'A{current_row}'] = top_title
                ws[f'A{current_row}'].font = Font(bold=True, size=14, color="00B050")
                
                current_row += 1
                headers = ['Rank', 'Ticker', 'Company Name', 'Sector', metric, 'Current Price']
                for col, header in enumerate(headers, 1):
                    ws[f'{get_column_letter(col)}{current_row}'] = header
                    ws[f'{get_column_letter(col)}{current_row}'].style = "header_style"
                
                current_row += 1
                
                # Get top 10 performers
                top_performers = self.summary_df.nlargest(10, metric)
                for rank, (_, row) in enumerate(top_performers.iterrows(), 1):
                    ws[f'A{current_row}'] = rank
                    ws[f'B{current_row}'] = row['Ticker']
                    ws[f'C{current_row}'] = row['Company Name']
                    ws[f'D{current_row}'] = row['Sector']
                    ws[f'E{current_row}'] = f"{row[metric]:.2f}%"
                    ws[f'F{current_row}'] = f"${row['Current Price']:.2f}"
                    
                    # Color code positive performance
                    if row[metric] > 0:
                        for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                            ws[f'{col}{current_row}'].fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
                    
                    current_row += 1
                
                current_row += 1
                
                # Bottom performers
                ws[f'A{current_row}'] = bottom_title
                ws[f'A{current_row}'].font = Font(bold=True, size=14, color="C00000")
                
                current_row += 1
                for col, header in enumerate(headers, 1):
                    ws[f'{get_column_letter(col)}{current_row}'] = header
                    ws[f'{get_column_letter(col)}{current_row}'].style = "header_style"
                
                current_row += 1
                
                # Get bottom 10 performers
                bottom_performers = self.summary_df.nsmallest(10, metric)
                for rank, (_, row) in enumerate(bottom_performers.iterrows(), 1):
                    ws[f'A{current_row}'] = rank
                    ws[f'B{current_row}'] = row['Ticker']
                    ws[f'C{current_row}'] = row['Company Name']
                    ws[f'D{current_row}'] = row['Sector']
                    ws[f'E{current_row}'] = f"{row[metric]:.2f}%"
                    ws[f'F{current_row}'] = f"${row['Current Price']:.2f}"
                    
                    # Color code negative performance
                    if row[metric] < 0:
                        for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                            ws[f'{col}{current_row}'].fill = PatternFill(start_color="FCE4EC", end_color="FCE4EC", fill_type="solid")
                    
                    current_row += 1
                
                current_row += 3  # Add space between sections
            
            logger.info("Top performers sheet created successfully")
            
        except Exception as e:
            logger.error(f"Error creating top performers sheet: {str(e)}")
    
    def _apply_conditional_formatting(self, ws, start_row: int, end_row: int):
        """Apply conditional formatting to the worksheet."""
        try:
            # Get column indices for percentage columns
            percentage_columns = []
            for col_idx, col_name in enumerate(self.summary_df.columns, 1):
                if 'Change' in col_name:
                    percentage_columns.append(get_column_letter(col_idx))
            
            # Apply color scale for percentage changes
            for col_letter in percentage_columns:
                range_ref = f"{col_letter}{start_row}:{col_letter}{end_row}"
                color_scale_rule = ColorScaleRule(
                    start_type='min', start_color='FFC7CE',  # Light red
                    mid_type='num', mid_value=0, mid_color='FFEB9C',  # Light yellow
                    end_type='max', end_color='C6EFCE'  # Light green
                )
                ws.conditional_formatting.add(range_ref, color_scale_rule)
            
            logger.info("Conditional formatting applied successfully")
            
        except Exception as e:
            logger.error(f"Error applying conditional formatting: {str(e)}")
    
    def generate_dashboard(self) -> str:
        """
        Generate the complete Excel dashboard.
        
        Returns:
            Filename of the generated dashboard
        """
        try:
            logger.info("Starting Excel dashboard generation...")
            
            # Create workbook
            self.workbook = Workbook()
            
            # Remove default sheet
            default_sheet = self.workbook.active
            self.workbook.remove(default_sheet)
            
            # Create custom styles
            self.create_styles()
            
            # Create all sheets
            self.create_overview_sheet()
            self.create_stock_summary_sheet()
            self.create_technical_analysis_sheet()
            self.create_fundamental_analysis_sheet()
            self.create_sector_analysis_sheet()
            self.create_top_performers_sheet()
            
            # Save the workbook
            self.workbook.save(self.filename)
            
            logger.info(f"Excel dashboard generated successfully: {self.filename}")
            return self.filename
            
        except Exception as e:
            logger.error(f"Error generating Excel dashboard: {str(e)}")
            raise

def generate_dashboard(enhanced_data: Dict, summary_df: pd.DataFrame, sector_summary: pd.DataFrame) -> str:
    """
    Main function to generate Excel dashboard.
    
    Args:
        enhanced_data: Enhanced stock data with all metrics
        summary_df: Summary DataFrame
        sector_summary: Sector summary DataFrame
        
    Returns:
        Filename of the generated dashboard
    """
    generator = ExcelDashboardGenerator(enhanced_data, summary_df, sector_summary)
    filename = generator.generate_dashboard()
    
    logger.info(f"Dashboard generation completed: {filename}")
    return filename

if __name__ == "__main__":
    # Test the module
    print("Testing Excel dashboard generator...")
    
    # This would normally use data from previous modules
    # For testing, we'll create minimal sample data
    sample_enhanced_data = {
        'AAPL': {
            'ticker': 'AAPL',
            'company_name': 'Apple Inc.',
            'sector': 'Technology',
            'current_price': 175.0,
            'market_cap': 3000000000000,
            'pe_ratio': 25.0,
            'RSI': 65.0,
            'RSI_signal': 'Neutral',
            'Financial_Strength_Score': 85,
            'Growth_Score': 75,
            'Value_Score': 45
        }
    }
    
    sample_summary = pd.DataFrame([{
        'Ticker': 'AAPL',
        'Company Name': 'Apple Inc.',
        'Sector': 'Technology',
        'Current Price': 175.0,
        'Market Cap': 3000000000000,
        '1D Change (%)': 1.5,
        'YTD Change (%)': 15.5
    }])
    
    sample_sector = pd.DataFrame([{
        'Stock Count': 1,
        'Total Market Cap': 3000000000000,
        'Avg 1D Change (%)': 1.5
    }], index=['Technology'])
    
    filename = generate_dashboard(sample_enhanced_data, sample_summary, sample_sector)
    print(f"Test dashboard created: {filename}")
