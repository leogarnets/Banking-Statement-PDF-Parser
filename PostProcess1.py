import csv
import json

# File paths
TRANSACTIONS_CSV = "transactions.csv"
TRANSACTIONS_DICT_JSON = "transactions_dict.json"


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
        print(f"{TRANSACTIONS_DICT_JSON} not found, creating empty dictionary")
        # Create empty transactions dictionary file
        empty_dict = {}
        save_transactions_dict(empty_dict)
        return empty_dict
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return {}


def save_transactions_dict(data):
    """Save transactions dictionary to JSON file."""
    try:
        with open(TRANSACTIONS_DICT_JSON, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2)
        print(f"Saved transactions dictionary with {len(data)} entries")
    except Exception as e:
        print(f"Error saving JSON: {e}")


def check_transaction_has_rule(description, rules_dict, date=None, amount=None):
    """Check if a transaction description matches any rule in the dictionary."""
    for rule_name, rule_data in rules_dict.items():
        rule_type = rule_data.get('type', '')
        rule_value = rule_data.get('value', '')
        
        if rule_type == 'IS_EQUAL':
            if description == rule_value:
                return True
        elif rule_type == 'CONTAINS':
            if rule_value.upper() in description.upper():
                return True
        elif rule_type == 'EXACT':
            # EXACT rules match description, date, and amount
            if (description == rule_data.get('description', '') and
                date == rule_data.get('date', '') and
                amount == rule_data.get('amount', '')):
                return True
    
    return False


def find_uncategorized_transactions(transactions, rules_dict):
    """Find all transactions that don't have rules and group them by description."""
    uncategorized = {}
    
    for transaction in transactions:
        description = transaction['description']
        date = transaction['date']
        amount = transaction['amount']
        
        if not check_transaction_has_rule(description, rules_dict, date, amount):
            if description not in uncategorized:
                uncategorized[description] = {
                    'count': 0,
                    'examples': []
                }
            
            uncategorized[description]['count'] += 1
            uncategorized[description]['examples'].append({
                'date': date,
                'amount': amount
            })
    
    return uncategorized


def add_rule_to_dict(rules_dict, rule_type, rule_value, category, description=None, date=None, amount=None):
    """Add a new rule to the transactions dictionary."""
    # Generate a unique rule name
    rule_count = len(rules_dict) + 1
    rule_name = f"rule_{rule_count}"
    
    # Ensure unique rule name
    while rule_name in rules_dict:
        rule_count += 1
        rule_name = f"rule_{rule_count}"
    
    if rule_type == 'EXACT':
        rules_dict[rule_name] = {
            'type': rule_type,
            'description': description,
            'date': date,
            'amount': amount,
            'category': category
        }
    else:
        rules_dict[rule_name] = {
            'type': rule_type,
            'value': rule_value,
            'category': category
        }
    
    return rules_dict


def interactive_categorization(sorted_uncategorized, rules_dict):
    """Interactively categorize transactions with user input."""
    total_processed = 0
    
    for description, data in sorted_uncategorized:
        # Reload rules_dict to get any updates from this session
        rules_dict = load_transactions_dict()
        
        # Check if this transaction now has a rule (from previous iterations)
        # For this check, we need to see if ANY of the examples are uncategorized
        has_uncategorized = False
        for example in data['examples']:
            if not check_transaction_has_rule(description, rules_dict, example['date'], example['amount']):
                has_uncategorized = True
                break
        
        if not has_uncategorized:
            print(f"\n[SKIPPED] All instances of this transaction now have rules: {description}")
            continue
        
        print("\n" + "="*80)
        print(f"Transaction: {description}")
        print(f"Frequency: {data['count']} occurrence(s)")
        print(f"Example: {data['examples'][0]['date']} - ${data['examples'][0]['amount']}")
        print("="*80)
        
        # Ask for rule type
        print("\nChoose rule type:")
        print("1. CONTAINS")
        print("2. IS_EQUAL")
        print("3. Skip this transaction")
        print("4. EXACT (categorize each occurrence individually)")
        
        choice = input("\nEnter choice (1/2/3/4): ").strip()
        
        if choice == '3':
            print("Skipping this transaction...")
            continue
        elif choice == '1':
            rule_type = 'CONTAINS'
            contains_value = input("Enter the text to match (CONTAINS): ").strip()
            if not contains_value:
                print("Invalid input. Skipping this transaction...")
                continue
            rule_value = contains_value
            
            # Ask for category
            category = input("Enter category name: ").strip()
            if not category:
                print("Invalid category. Skipping this transaction...")
                continue
            
            # Add rule to dictionary
            rules_dict = add_rule_to_dict(rules_dict, rule_type, rule_value, category)
            save_transactions_dict(rules_dict)
            print(f"\n✓ Rule added: {rule_type} '{rule_value}' -> Category: '{category}'")
            total_processed += 1
            
        elif choice == '2':
            rule_type = 'IS_EQUAL'
            rule_value = description
            
            # Ask for category
            category = input("Enter category name: ").strip()
            if not category:
                print("Invalid category. Skipping this transaction...")
                continue
            
            # Add rule to dictionary
            rules_dict = add_rule_to_dict(rules_dict, rule_type, rule_value, category)
            save_transactions_dict(rules_dict)
            print(f"\n✓ Rule added: {rule_type} '{rule_value}' -> Category: '{category}'")
            total_processed += 1
            
        elif choice == '4':
            # EXACT - categorize each occurrence individually
            print("\nCategorizing each occurrence individually...")
            
            for idx, example in enumerate(data['examples'], 1):
                # Reload rules to check latest state
                rules_dict = load_transactions_dict()
                
                # Check if this specific occurrence already has a rule
                if check_transaction_has_rule(description, rules_dict, example['date'], example['amount']):
                    print(f"\n[{idx}/{data['count']}] Already categorized: {example['date']} - ${example['amount']}")
                    continue
                
                print(f"\n[{idx}/{data['count']}] Transaction: {description}")
                print(f"Date: {example['date']}")
                print(f"Amount: ${example['amount']}")
                
                category = input("Enter category name (or 's' to skip): ").strip()
                if category.lower() == 's':
                    print("Skipping this occurrence...")
                    continue
                if not category:
                    print("Invalid category. Skipping this occurrence...")
                    continue
                
                # Add EXACT rule
                rules_dict = add_rule_to_dict(
                    rules_dict, 
                    'EXACT', 
                    None, 
                    category,
                    description=description,
                    date=example['date'],
                    amount=example['amount']
                )
                save_transactions_dict(rules_dict)
                print(f"✓ EXACT rule added for this occurrence -> Category: '{category}'")
            
            total_processed += 1
            
        else:
            print("Invalid choice. Skipping this transaction...")
            continue
    
    return rules_dict, total_processed


def main():
    print("="*80)
    print("Post-Processing Step 1 - Transaction Categorization")
    print("="*80)
    
    # Load data
    transactions = load_transactions_csv()
    transactions_dict = load_transactions_dict()
    
    if not transactions:
        print("No transactions to process")
        return
    
    # Find uncategorized transactions
    uncategorized = find_uncategorized_transactions(transactions, transactions_dict)
    
    if not uncategorized:
        print("\n✓ All transactions have rules! Nothing to categorize.")
        return
    
    # Sort by frequency (most to least)
    sorted_uncategorized = sorted(uncategorized.items(), key=lambda x: x[1]['count'], reverse=True)
    
    print(f"\nFound {len(sorted_uncategorized)} unique uncategorized transactions")
    print(f"Total uncategorized: {sum(d['count'] for _, d in sorted_uncategorized)} transaction(s)")
    print("\nStarting interactive categorization...")
    
    # Interactive categorization
    updated_dict, processed_count = interactive_categorization(sorted_uncategorized, transactions_dict)
    
    print("\n" + "="*80)
    print(f"Session complete! Processed {processed_count} transaction type(s)")
    print("="*80)


if __name__ == "__main__":
    main()
