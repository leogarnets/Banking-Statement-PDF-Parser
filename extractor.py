import os
from pathlib import Path
import pdfplumber
import re
import csv


def get_pdf_files(folder_path):
    """Get all PDF files from the specified folder."""
    pdf_folder = Path(folder_path)
    return list(pdf_folder.glob("*.pdf"))


def read_pdf(pdf_path):
    """Read a PDF file and extract text content."""
    try:
        text_content = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                text_content.append({
                    'page': page_num,
                    'text': text
                })
        
        return text_content
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return None


def extract_date_range(text):
    """Extract the statement date range."""
    # Try full pattern first: STATEMENT FROM Month Day, Year TO Month Day, Year
    pattern = r'STATEMENT FROM\s+(\w+)\s+(\d+),\s+(\d{4})\s+TO\s+(\w+)\s+(\d+),\s+(\d{4})'
    match = re.search(pattern, text, re.IGNORECASE)
    
    if match:
        return {
            'from': match.group(1) + ' ' + match.group(2) + ', ' + match.group(3),
            'to': match.group(4) + ' ' + match.group(5) + ', ' + match.group(6),
            'from_month': match.group(1),
            'from_year': int(match.group(3)),
            'to_month': match.group(4),
            'to_year': int(match.group(6)),
            'old_format': False
        }
    
    # Try alternate pattern without commas: STATEMENT FROM Month Day Year TO Month Day Year
    pattern2 = r'STATEMENT FROM\s+(\w+)\s+(\d+)\s+(\d{4})\s+TO\s+(\w+)\s+(\d+)\s+(\d{4})'
    match = re.search(pattern2, text, re.IGNORECASE)
    
    if match:
        return {
            'from': match.group(1) + ' ' + match.group(2) + ', ' + match.group(3),
            'to': match.group(4) + ' ' + match.group(5) + ', ' + match.group(6),
            'from_month': match.group(1),
            'from_year': int(match.group(3)),
            'to_month': match.group(4),
            'to_year': int(match.group(6)),
            'old_format': False
        }
    
    # Try single year format: STATEMENT FROM Month Day TO Month Day, Year
    pattern3 = r'STATEMENT FROM\s+(\w+)\s+(\d+)\s+TO\s+(\w+)\s+(\d+),\s+(\d{4})'
    match = re.search(pattern3, text, re.IGNORECASE)
    
    if match:
        year = int(match.group(5))
        return {
            'from': match.group(1) + ' ' + match.group(2) + ', ' + str(year),
            'to': match.group(3) + ' ' + match.group(4) + ', ' + str(year),
            'from_month': match.group(1),
            'from_year': year,
            'to_month': match.group(3),
            'to_year': year,
            'old_format': False
        }
    
    # Try old format without spaces (same year): STATEMENTFROMJAN24TOFEB24,2025
    pattern4 = r'STATEMENTFROM([A-Z]{3})(\d{2})TO([A-Z]{3})(\d{2}),(\d{4})'
    match = re.search(pattern4, text, re.IGNORECASE)
    
    if match:
        year = int(match.group(5))
        return {
            'from': match.group(1) + ' ' + match.group(2) + ', ' + str(year),
            'to': match.group(3) + ' ' + match.group(4) + ', ' + str(year),
            'from_month': match.group(1),
            'from_year': year,
            'to_month': match.group(3),
            'to_year': year,
            'old_format': True
        }
    
    # Try old format without spaces (different years): STATEMENTFROMDEC24,2020TOJAN25,2021
    pattern5 = r'STATEMENTFROM([A-Z]{3})(\d{2}),(\d{4})TO([A-Z]{3})(\d{2}),(\d{4})'
    match = re.search(pattern5, text, re.IGNORECASE)
    
    if match:
        return {
            'from': match.group(1) + ' ' + match.group(2) + ', ' + match.group(3),
            'to': match.group(4) + ' ' + match.group(5) + ', ' + match.group(6),
            'from_month': match.group(1),
            'from_year': int(match.group(3)),
            'to_month': match.group(4),
            'to_year': int(match.group(6)),
            'old_format': True
        }
    
    return None


def extract_transactions(text, old_format=False):
    """Extract transaction lines that start with a 3-letter month."""
    transactions = []
    lines = text.split('\n')
    
    if old_format:
        # Pattern for old format: MONXX (no space between month and day)
        month_pattern = r'^(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\d{2}'
    else:
        # Pattern for new format: MON XX (space between month and day)
        month_pattern = r'^(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s'
    
    for line in lines:
        if re.match(month_pattern, line.strip(), re.IGNORECASE):
            transactions.append(line.strip())
    
    return transactions


def parse_transaction(transaction_line, date_range):
    """Parse a transaction line into date, description, and amount."""
    
    old_format = date_range.get('old_format', False) if date_range else False
    
    if old_format:
        # Old format: MONXXMONXX Description $Amount (no spaces in dates)
        pattern = r'^([A-Z]{3})(\d{2})[A-Z]{3}\d{2}\s+(.+?)\s+\$?([\d,]+\.\d{2})'
    else:
        # New format: MON XX MON XX Description $Amount (spaces in dates)
        pattern = r'^([A-Z]{3})\s+(\d{2})\s+[A-Z]{3}\s+\d{2}\s+(.+?)\s+\$?([\d,]+\.\d{2})'
    
    match = re.match(pattern, transaction_line, re.IGNORECASE)
    
    if match:
        month = match.group(1).upper()
        day = match.group(2)
        description = match.group(3).strip()
        amount = match.group(4)
        
        # Clean up description - remove anything after "NEW BALANCE" or "Rewards Website"
        if 'NEW BALANCE' in description.upper():
            description = description[:description.upper().index('NEW BALANCE')].strip()
        if 'REWARDS WEBSITE' in description.upper():
            description = description[:description.upper().index('REWARDS WEBSITE')].strip()
        
        # Determine year based on statement date range
        year = determine_year(month, date_range)
        
        return {
            'date': f"{month} {day} {year}",
            'description': description,
            'amount': amount
        }
    
    # Fallback: if pattern doesn't match, try to extract what we can
    if old_format:
        # Old format fallback: MONXX
        parts_match = re.match(r'^([A-Z]{3})(\d{2})', transaction_line, re.IGNORECASE)
        if parts_match:
            month = parts_match.group(1).upper()
            day = parts_match.group(2)
            year = determine_year(month, date_range)
            date = f"{month} {day} {year}"
            
            # Remove the date parts and find amount
            remaining = transaction_line[6:].strip()  # Skip MONXXMONXX (6 chars for first date)
            remaining = re.sub(r'^[A-Z]{3}\d{2}\s+', '', remaining, flags=re.IGNORECASE)  # Remove posted date
            
            # Find amount
            amount_match = re.search(r'\$?([\d,]+\.\d{2})', remaining)
            if amount_match:
                amount = amount_match.group(1)
                description = remaining[:amount_match.start()].strip()
                
                # Clean up description
                if 'NEW BALANCE' in description.upper():
                    description = description[:description.upper().index('NEW BALANCE')].strip()
                if 'REWARDS WEBSITE' in description.upper():
                    description = description[:description.upper().index('REWARDS WEBSITE')].strip()
                
                return {
                    'date': date,
                    'description': description,
                    'amount': amount
                }
    else:
        # New format fallback
        parts = transaction_line.split()
        if len(parts) >= 2:
            month = parts[0].upper()
            day = parts[1]
            year = determine_year(month, date_range)
            date = f"{month} {day} {year}"
            
            # Find amount (last element with $ or decimal)
            amount = None
            for i in range(len(parts) - 1, -1, -1):
                if '$' in parts[i] or '.' in parts[i]:
                    amount = parts[i].replace('$', '')
                    description = ' '.join(parts[4:i])
                    
                    # Clean up description
                    if 'NEW BALANCE' in description.upper():
                        description = description[:description.upper().index('NEW BALANCE')].strip()
                    if 'REWARDS WEBSITE' in description.upper():
                        description = description[:description.upper().index('REWARDS WEBSITE')].strip()
                    break
            
            if amount:
                return {
                    'date': date,
                    'description': description,
                    'amount': amount
                }
    
    return None


def determine_year(transaction_month, date_range):
    """Determine the year for a transaction based on the statement date range."""
    if not date_range:
        return "UNKNOWN"
    
    from_year = date_range['from_year']
    to_year = date_range['to_year']
    
    # If same year, all transactions are that year
    if from_year == to_year:
        return from_year
    
    # If different years (Dec-Jan statement)
    # December transactions get the earlier year, January transactions get the later year
    month_order = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 
                   'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    
    from_month_idx = month_order.index(date_range['from_month'].upper()[:3])
    to_month_idx = month_order.index(date_range['to_month'].upper()[:3])
    trans_month_idx = month_order.index(transaction_month[:3])
    
    # If transaction month is >= from_month (like DEC), use from_year
    # Otherwise (like JAN), use to_year
    if trans_month_idx >= from_month_idx:
        return from_year
    else:
        return to_year


def main():
    pdf_folder = "Raw PDFs"
    output_csv = "transactions.csv"
    
    # Get all PDFs in the folder
    pdf_files = get_pdf_files(pdf_folder)
    
    if not pdf_files:
        print(f"No PDF files found in '{pdf_folder}' folder.")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s)\n")
    
    all_transactions = []
    
    # Read each PDF
    for pdf_file in pdf_files:
        print(f"{'='*80}")
        print(f"Processing: {pdf_file.name}")
        print('='*80)
        
        content = read_pdf(pdf_file)
        
        if not content:
            continue
        
        # Combine all pages text
        full_text = '\n'.join([page['text'] for page in content if page['text']])
        
        # Extract date range
        date_range = extract_date_range(full_text)
        if date_range:
            print(f"\nStatement Period:")
            print(f"  From: {date_range['from']}")
            print(f"  To:   {date_range['to']}")
        else:
            print("\nStatement Period: Not found")
        
        # Extract transactions
        old_format = date_range.get('old_format', False) if date_range else False
        transactions = extract_transactions(full_text, old_format)
        
        print(f"\nTransactions Found: {len(transactions)}")
        
        if len(transactions) == 0:
            print("\n*** ERROR: No transactions found in this PDF! ***")
            print("This may indicate a parsing issue or an empty statement.")
            print("Please review the PDF format and update the parsing logic if needed.\n")
            return
        
        print(f"\nTransaction Details:")
        print("-" * 80)
        
        for i, transaction in enumerate(transactions, 1):
            parsed = parse_transaction(transaction, date_range)
            if parsed:
                all_transactions.append(parsed)
                print(f"{i}. {parsed['date']} | {parsed['description']} | ${parsed['amount']}")
            else:
                print(f"{i}. [PARSE ERROR] {transaction}")
        
        print(f"\n{'='*80}\n")
    
    # Write to CSV
    if all_transactions:
        with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['date', 'description', 'amount']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(all_transactions)
        
        print(f"Exported {len(all_transactions)} transactions to '{output_csv}'")
    else:
        print("No transactions to export.")


if __name__ == "__main__":
    main()
