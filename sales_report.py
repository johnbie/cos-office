#!/usr/bin/env python3
"""
Sales Data Cleaner - Cleans messy sales CSV files and generates reports

Usage: python sales_report.py input.csv [output_folder]
"""

import csv
import json
import os
import re
import sys
from collections import defaultdict, Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation


def clean_price(price_str):
    """Clean and convert price string to float"""
    if not price_str or not isinstance(price_str, str):
        return None
    
    # Remove currency symbols and commas
    cleaned = re.sub(r'[^\d.-]', '', price_str.strip())
    
    try:
        return float(cleaned)
    except ValueError:
        return None


def clean_quantity(quantity_str):
    """Clean and convert quantity string to int"""
    if not quantity_str or not isinstance(quantity_str, str):
        return None
    
    # Remove whitespace
    cleaned = quantity_str.strip()
    
    try:
        return int(float(cleaned))
    except (ValueError, TypeError):
        return None


def parse_date(date_str):
    """Parse date string in multiple formats"""
    if not date_str or not isinstance(date_str, str):
        return None
    
    date_str = date_str.strip()
    
    # Try different date formats
    formats = [
        '%Y-%m-%d',
        '%m/%d/%Y',
        '%m/%d/%y',
        '%B %d, %Y',
        '%b %d, %Y',
        '%d/%m/%Y',
        '%d-%m-%Y'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    # If no format works, return None
    return None


def clean_product_name(product_name):
    """Clean and title-case product name"""
    if not product_name or not isinstance(product_name, str):
        return ""
    
    # Strip whitespace and title case
    cleaned = product_name.strip().title()
    return cleaned


def process_sales_data(input_file, output_folder=None):
    """Process sales CSV data and generate reports"""
    
    if output_folder is None:
        output_folder = os.getcwd()
    
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Initialize counters and data structures
    total_revenue = 0.0
    total_orders = 0
    total_units_sold = 0
    
    product_revenue = defaultdict(float)
    product_units = defaultdict(int) 
    monthly_revenue = defaultdict(float)
    customer_revenue = defaultdict(float)
    
    # Track skipped rows
    skipped_rows = {
        'invalid_order_id': 0,
        'missing_product': 0,
        'invalid_price': 0,
        'invalid_quantity': 0,
        'negative_values': 0,
        'other': 0
    }
    
    deduplicated_rows = 0
    
    # Read input file and process data
    cleaned_data = []
    seen_orders = set()
    
    try:
        with open(input_file, 'r', encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            
            # Get column names (case-insensitive check)
            fieldnames = [name.lower().strip() for name in reader.fieldnames]
            
            # Check required columns
            required_columns = ['order_id', 'date', 'customer', 'product', 'quantity', 'unit_price']
            missing_columns = []
            
            for col in required_columns:
                if not any(col == field for field in fieldnames):
                    missing_columns.append(col)
                    
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
                
            # Process rows
            total_rows_read = 0
            
            for row_num, row in enumerate(reader, start=2):  # Start at 2 since header is row 1
                total_rows_read += 1
                
                # Extract and clean data
                order_id = row.get('order_id', '').strip()
                date_str = row.get('date', '')
                customer = row.get('customer', '').strip()
                product = row.get('product', '').strip()
                quantity_str = row.get('quantity', '')
                unit_price_str = row.get('unit_price', '')
                
                # Check for valid order ID
                if not order_id:
                    skipped_rows['invalid_order_id'] += 1
                    continue
                    
                # Check for missing product
                if not product:
                    skipped_rows['missing_product'] += 1
                    continue
                
                # Clean and validate price
                unit_price = clean_price(unit_price_str)
                if unit_price is None or unit_price <= 0:
                    skipped_rows['invalid_price'] += 1
                    continue
                    
                # Clean and validate quantity
                quantity = clean_quantity(quantity_str)
                if quantity is None or quantity <= 0:
                    skipped_rows['invalid_quantity'] += 1
                    continue
                
                # Check for negative values (should already be handled above, but extra safety)
                if unit_price < 0 or quantity < 0:
                    skipped_rows['negative_values'] += 1
                    continue
                    
                # Check for duplicates
                row_key = (order_id, customer, product, quantity, unit_price)
                if row_key in seen_orders:
                    deduplicated_rows += 1
                    continue
                    
                seen_orders.add(row_key)
                
                # Calculate line total
                line_total = round(unit_price * quantity, 2)
                
                # Parse date and extract month for revenue tracking
                parsed_date = parse_date(date_str)
                if parsed_date is None:
                    # Use current date as fallback (should not happen in practice with good data)
                    parsed_date = datetime.now().date()
                    
                month_key = f"{parsed_date.year}-{parsed_date.month:02d}"
                
                # Update totals
                total_revenue += line_total
                total_orders += 1
                total_units_sold += quantity
                
                product_revenue[product] += line_total
                product_units[product] += quantity
                monthly_revenue[month_key] += line_total
                customer_revenue[customer] += line_total
                
                # Add to cleaned data with normalized fields
                cleaned_row = {
                    'order_id': order_id,
                    'date': parsed_date.strftime('%Y-%m-%d'),
                    'customer': customer,
                    'product': clean_product_name(product),
                    'quantity': quantity,
                    'unit_price': round(unit_price, 2),
                    'line_total': line_total
                }
                
                cleaned_data.append(cleaned_row)
                
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error processing input file: {e}")
        sys.exit(1)
    
    # Sort products by revenue (descending)
    sorted_products = sorted(product_revenue.items(), key=lambda x: x[1], reverse=True)
    
    # Get top 5 customers
    top_customers = sorted(customer_revenue.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Prepare summary data for JSON output
    summary_data = {
        'summary': {
            'total_revenue': round(total_revenue, 2),
            'total_orders': total_orders,
            'total_units_sold': total_units_sold,
            'average_order_value': round(total_revenue / max(total_orders, 1), 2) if total_orders > 0 else 0
        },
        'by_product': [
            {'product': product, 'revenue': round(revenue, 2), 'units': product_units[product]}
            for product, revenue in sorted_products
        ],
        'by_month': {
            month: round(revenue, 2) 
            for month, revenue in sorted(monthly_revenue.items())
        },
        'top_customers': [
            {'customer': customer, 'revenue': round(revenue, 2)}
            for customer, revenue in top_customers
        ],
        'data_quality': {
            'total_rows_read': total_rows_read,
            'skipped_rows': skipped_rows,
            'deduplicated_rows': deduplicated_rows
        }
    }
    
    # Write cleaned CSV file
    output_file = os.path.join(output_folder, 'cleaned_sales.csv')
    if cleaned_data:
        fieldnames = ['order_id', 'date', 'customer', 'product', 'quantity', 'unit_price', 'line_total']
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(cleaned_data)
    
    # Write summary report (text format)
    report_file = os.path.join(output_folder, 'report.txt')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("Sales Report Summary\n")
        f.write("=" * 50 + "\n\n")
        
        summary = summary_data['summary']
        f.write(f"Total Revenue: ${summary['total_revenue']:,.2f}\n")
        f.write(f"Total Orders: {summary['total_orders']}\n")
        f.write(f"Total Units Sold: {summary['total_units_sold']}\n")
        f.write(f"Average Order Value: ${summary['average_order_value']:,.2f}\n\n")
        
        f.write("Revenue by Product (Top 10):\n")
        f.write("-" * 30 + "\n")
        for i, (product, revenue) in enumerate(sorted_products[:10], 1):
            units = product_units[product]
            f.write(f"{i:2d}. {product:<25} ${revenue:>8,.2f} ({units} units)\n")
        
        f.write("\nRevenue by Month:\n")
        f.write("-" * 20 + "\n")
        for month, revenue in sorted(summary_data['by_month'].items()):
            f.write(f"{month}: ${revenue:,.2f}\n")
            
        f.write("\nTop Customers (by Revenue):\n")
        f.write("-" * 25 + "\n")
        for i, (customer, revenue) in enumerate(top_customers, 1):
            f.write(f"{i:2d}. {customer:<20} ${revenue:>8,.2f}\n")
            
        # Data quality section
        f.write("\nData Quality:\n")
        f.write("-" * 15 + "\n")
        quality = summary_data['data_quality']
        f.write(f"Total rows read: {quality['total_rows_read']}\n")
        f.write(f"Deduplicated rows: {quality['deduplicated_rows']}\n")
        
        skipped_total = sum(quality['skipped_rows'].values())
        if skipped_total > 0:
            f.write("Skipped rows by reason:\n")
            for reason, count in quality['skipped_rows'].items():
                if count > 0:
                    f.write(f"  {reason}: {count}\n")
    
    # Write summary report (JSON format)
    json_file = os.path.join(output_folder, 'summary.json')
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2)
        
    return output_file


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python sales_report.py input.csv [output_folder]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_folder = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        cleaned_file = process_sales_data(input_file, output_folder)
        print(f"Successfully processed {input_file}")
        print(f"Cleaned data saved to: {cleaned_file}")
        
        # Show summary
        with open(os.path.join(output_folder or os.getcwd(), 'report.txt'), 'r') as f:
            report_content = f.read()
            
        print("\nSummary Report:")
        print("-" * 30)
        lines = report_content.split('\n')
        for line in lines[:15]:  # Show first 15 lines
            if line.strip():
                print(line)
                
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()