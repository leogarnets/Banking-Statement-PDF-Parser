# Banking Statement PDF Parser

A Python tool for extracting and categorizing transactions from RBC Visa statement PDFs. This tool converts PDF statements into structured CSV data with automatic categorization. The extractor can be extended to work with other PDF statement formats by adding additional parsing cases.

## Features

- 📄 **PDF Extraction**: Automatically extracts transaction data from PDF statements
- 🏷️ **Smart Categorization**: Interactive rule-based transaction categorization
- 📊 **CSV Export**: Generates clean, structured transaction data
- 🔄 **Rule Management**: Persistent categorization rules with multiple matching types
- 🎯 **Flexible Matching**: Supports CONTAINS, IS_EQUAL, and EXACT matching rules

## Setup

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate the virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Step 1: Extract Transactions from PDFs

1. Place your statement PDFs in the `Raw PDFs` folder
2. Run the extractor:
   ```bash
   python extractor.py
   ```
   
This creates `transactions.csv` with all extracted transaction data.

### Step 2: Categorize Transactions (Interactive)

Run the interactive categorization tool:
```bash
python PostProcess1.py
```

This tool will:
- Show you uncategorized transactions (most frequent first)
- Let you create categorization rules:
  - **CONTAINS**: Matches transactions containing specific text
  - **IS_EQUAL**: Matches transactions with exact description
  - **EXACT**: Matches specific transaction (date + description + amount)
- Save rules to `transactions_dict.json` for future use

### Step 3: Apply Rules and Generate Final Output

```bash
python PostProcessF.py
```

This creates `processed_transactions.csv` with categorized transactions including:
- Year/Month grouping
- Category and subcategory assignments
- All original transaction details

## File Structure

```
├── Raw PDFs/              # Place your PDF statements here
├── extractor.py           # Step 1: Extract transactions from PDFs
├── PostProcess1.py        # Step 2: Interactive categorization
├── PostProcessF.py        # Step 3: Apply rules and generate output
├── debug_pdf.py           # Troubleshooting tool for PDF parsing
├── transactions.csv       # Raw extracted transactions
├── transactions_dict.json # Categorization rules
├── processed_transactions.csv # Final categorized output
└── requirements.txt       # Python dependencies
```

## Categorization Rules

### Rule Types

- **CONTAINS**: Matches any transaction description containing the specified text
  - Example: "AMAZON" matches "AMAZON.COM", "AMAZON PRIME", etc.
  
- **IS_EQUAL**: Matches transactions with exactly the same description
  - Example: "STARBUCKS STORE #1234" matches only that exact text
  
- **EXACT**: Matches a specific transaction (description + date + amount)
  - Use for one-off transactions that need unique categorization

### Rule Priority

Rules are applied in priority order:
1. **EXACT** (highest priority) - Matches specific transaction instances
2. **IS_EQUAL** - Matches exact description text  
3. **CONTAINS** (lowest priority) - Matches partial description text

This ensures specific rules override general ones.

### Categories

Use format `CATEGORY-SUBCATEGORY` for detailed classification:
- `FOOD-RESTAURANTS`
- `TRANSPORT-GAS`
- `SHOPPING-CLOTHING`
- `UTILITIES-ELECTRIC`

## Troubleshooting

### PDF Not Parsing Correctly?

Use the debug tool to examine PDF content:
```bash
python debug_pdf.py
```

Edit the `TARGET_PDF` variable in the script to specify which PDF to debug.

### Common Issues

1. **No transactions found**: Check if your PDF format matches the expected RBC Visa statement format
2. **Parsing errors**: Some older statement formats may need pattern adjustments in `extractor.py`
3. **Missing categories**: Run `PostProcess1.py` again to categorize remaining transactions

## Output Format

The final `processed_transactions.csv` contains:
- `year_month`: Month and year (e.g., "JAN 2024")
- `date`: Full transaction date
- `description`: Transaction description
- `amount`: Transaction amount
- `category`: Main category
- `subcategory`: Detailed subcategory

## Requirements

- Python 3.7+
- pdfplumber 0.11.0

## Supported Formats

Currently optimized for RBC Visa credit card statements, with support for:
- Standard format: "MON DD MON DD Description $Amount"
- Older format: "MONDDMONDD Description $Amount" (no spaces in dates)

The extractor can be extended to support other statement formats by adding additional parsing patterns.

## Project Information

**Author**: Leo Garnets  
**Version**: v1.0.0  
**Date**: February 13, 2026  
**License**: MIT

## License

MIT License

Copyright (c) 2026 Leo Garnets

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.