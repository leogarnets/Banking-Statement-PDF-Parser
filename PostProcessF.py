import csv
import json

# File paths
TRANSACTIONS_CSV = "transactions.csv"
TRANSACTIONS_DICT_JSON = "transactions_dict.json"
PROCESSED_CSV = "processed_transactions.csv"


def load_transactions_csv():
    """Load transactions from CSV file."""
    transactions = []
    try:
        with open(TRANSACTIONS_CSV, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                transactions.append(row)
        print(f"Loaded {len(transactions)} transactions from CSV")
        return transactions
    except FileNotFoundError:
        print(f"Error: {TRANSACTIONS_CSV} not found")
        return []
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return []


def load_transactions_dict():
    """Load transactions dictionary from JSON file."""
    try:
        with open(TRANSACTIONS_DICT_JSON, 'r', encoding='utf-8') as jsonfile:
            data = json.load(jsonfile)
        print(f"Loaded transactions dictionary with {len(data)} entries")
        return data
    except FileNotFoundError:
        print(f"Error: {TRANSACTIONS_DICT_JSON} not found")
        return {}
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return {}


def get_category_for_transaction(description, date, amount, rules_dict):
    """Get the category for a transaction based on rules. Returns (category, subcategory)."""
    matched_category = None
    
    # Check rules in order: EXACT has highest priority, then IS_EQUAL, then CONTAINS
    # First pass: Check for EXACT matches
    for rule_name, rule_data in rules_dict.items():
        rule_type = rule_data.get('type', '')
        
        if rule_type == 'EXACT':
            if (description == rule_data.get('description', '') and
                date == rule_data.get('date', '') and
                amount == rule_data.get('amount', '')):
                matched_category = rule_data.get('category', '')
                break
    
    # Second pass: Check for IS_EQUAL matches if no EXACT match found
    if not matched_category:
        for rule_name, rule_data in rules_dict.items():
            rule_type = rule_data.get('type', '')
            rule_value = rule_data.get('value', '')
            
            if rule_type == 'IS_EQUAL':
                if description == rule_value:
                    matched_category = rule_data.get('category', '')
                    break
    
    # Third pass: Check for CONTAINS matches if no IS_EQUAL match found
    if not matched_category:
        for rule_name, rule_data in rules_dict.items():
            rule_type = rule_data.get('type', '')
            rule_value = rule_data.get('value', '')
            
            if rule_type == 'CONTAINS':
                if rule_value.upper() in description.upper():
                    matched_category = rule_data.get('category', '')
                    break
    
    # Parse category and subcategory
    if matched_category:
        if '-' in matched_category:
            parts = matched_category.split('-', 1)
            return parts[0].strip().upper(), parts[1].strip().upper()
        else:
            return matched_category.strip().upper(), 'N/A'
    
    return 'UNCATEGORIZED', 'N/A'


def process_transactions(transactions, rules_dict):
    """Process transactions and apply categorization rules."""
    processed = []
    uncategorized_count = 0
    
    # Month name to number mapping
    month_map = {
        'JAN': '01', 'FEB': '02', 'MAR': '03', 'APR': '04',
        'MAY': '05', 'JUN': '06', 'JUL': '07', 'AUG': '08',
        'SEP': '09', 'OCT': '10', 'NOV': '11', 'DEC': '12'
    }
    
    for transaction in transactions:
        description = transaction['description']
        date = transaction['date']
        amount = transaction['amount']
        
        category, subcategory = get_category_for_transaction(description, date, amount, rules_dict)
        
        if category == 'UNCATEGORIZED':
            uncategorized_count += 1
        
        # Parse date to extract year-month (format: "MON DD YYYY")
        date_parts = date.split()
        if len(date_parts) >= 3:
            month_abbr = date_parts[0].upper()
            year = str(int(float(date_parts[2])))  # Convert to int to remove decimal
            year_month = f"{month_abbr} {year}"
        else:
            year_month = "UNKNOWN"
        
        processed.append({
            'year_month': year_month,
            'date': date,
            'description': description,
            'amount': amount,
            'category': category,
            'subcategory': subcategory
        })
    
    return processed, uncategorized_count


def save_processed_transactions(processed_transactions):
    """Save processed transactions to CSV file."""
    try:
        with open(PROCESSED_CSV, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['year_month', 'date', 'description', 'amount', 'category', 'subcategory']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(processed_transactions)
        
        print(f"Saved {len(processed_transactions)} processed transactions to '{PROCESSED_CSV}'")
    except Exception as e:
        print(f"Error saving processed transactions: {e}")


def main():
    print("="*80)
    print("Post-Processing Step 2 - Apply Categorization Rules")
    print("="*80)
    
    # Load data
    transactions = load_transactions_csv()
    rules_dict = load_transactions_dict()
    
    if not transactions:
        print("No transactions to process")
        return
    
    # Process transactions
    print("\nApplying categorization rules...")
    processed, uncategorized_count = process_transactions(transactions, rules_dict)
    
    # Save processed transactions
    save_processed_transactions(processed)
    
    # Summary
    print("\n" + "="*80)
    print("Processing Summary:")
    print(f"  Total transactions: {len(processed)}")
    print(f"  Categorized: {len(processed) - uncategorized_count}")
    print(f"  Uncategorized: {uncategorized_count}")
    
    if uncategorized_count > 0:
        print(f"\nNote: Run PostProcess1.py to categorize the remaining {uncategorized_count} transaction(s)")
    
    print("="*80)


if __name__ == "__main__":
    main()
