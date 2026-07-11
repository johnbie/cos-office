# Sales Data Cleaner

A command-line Python tool that cleans messy sales CSV data and generates summary reports.

## Features

- Cleans inconsistent date formats (supports multiple input formats)
- Normalizes prices (removes currency symbols, commas)
- Removes duplicates and invalid rows
- Generates cleaned CSV output with computed line totals
- Creates human-readable report and machine-readable JSON summary

## Requirements

- Python 3.6 or higher (standard library only - no external dependencies)

## Installation

No installation required! Just download the script and run it.

## Usage

```bash
python sales_report.py input.csv [output_folder]
```

### Parameters:
- `input.csv` (required): Path to your raw sales CSV file
- `output_folder` (optional): Directory where output files will be saved (default: current directory)

## Output Files

After running the script, you'll get these files in the output folder:

1. **cleaned_sales.csv** - Cleaned and normalized data ready for analysis
2. **report.txt** - Human-readable summary report with key metrics
3. **summary.json** - Machine-readable JSON version of the summary

## Example Output

The script will process your messy CSV like this:
- Convert dates to ISO format (YYYY-MM-DD)
- Normalize prices ($1,299.00 → 1299.00)
- Clean whitespace from text fields
- Remove duplicates and invalid rows
- Calculate line totals (quantity × unit_price)

## Sample Data

This repository includes a `sample_sales.csv` file you can use to test the script before running it on your real data.

## Running the Example

To test with the sample data:

```bash
python3 sales_report.py sample_sales.csv
```

This will process the sample file and create output files in the current directory.

For a custom output folder:
```bash
python3 sales_report.py sample_sales.csv /path/to/output/folder
```