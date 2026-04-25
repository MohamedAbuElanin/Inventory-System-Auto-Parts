import datetime
import json
import os

DATA_FILE = "inventory.json"
SALES_FILE = "sales_history.json"
inventory = {}
sales_history = []
LOW_STOCK_THRESHOLD = 5

def save_data():
    try:
        serializable_inventory = {}
        for name, data in inventory.items():
            serializable_inventory[name] = data.copy()
            serializable_inventory[name]['last_updated'] = data['last_updated'].isoformat()
        
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable_inventory, f, ensure_ascii=False, indent=4)
        
        with open(SALES_FILE, "w", encoding="utf-8") as f:
            json.dump(sales_history, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")

def load_data():
    global inventory, sales_history
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                loaded_data = json.load(f)
                for name, data in loaded_data.items():
                    data['last_updated'] = datetime.datetime.fromisoformat(data['last_updated'])
                inventory = loaded_data
        except Exception as e:
            print(f"Error loading data: {e}")
    
    if os.path.exists(SALES_FILE):
        try:
            with open(SALES_FILE, "r", encoding="utf-8") as f:
                sales_history = json.load(f)
        except Exception as e:
            print(f"Error loading sales history: {e}")

def add_part():
    print("\n--- Add Spare Part ---")
    name = input("Enter part name: ").strip()
    if not name:
        print("Error: Part name cannot be empty.")
        return

    try:
        qty = int(input("Enter quantity: "))
        price = float(input("Enter price: "))
        
        if name in inventory:
            inventory[name]['quantity'] += qty
            inventory[name]['price'] = price
            inventory[name]['last_updated'] = datetime.datetime.now()
            print(f"Updated quantity for {name}. Total: {inventory[name]['quantity']}")
        else:
            inventory[name] = {
                'quantity': qty,
                'price': price,
                'last_updated': datetime.datetime.now()
            }
            print(f"Successfully added {name}.")
        save_data()
    except ValueError:
        print("Error: Invalid numbers.")

def sell_part():
    print("\n--- Sell Spare Part ---")
    name = input("Enter part name to sell: ").strip()
    
    if name in inventory:
        try:
            qty_to_sell = int(input(f"Enter quantity (Available: {inventory[name]['quantity']}): "))
            if qty_to_sell <= 0:
                print("Error: Invalid quantity.")
                return

            if inventory[name]['quantity'] >= qty_to_sell:
                inventory[name]['quantity'] -= qty_to_sell
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                sale_record = {
                    "date": timestamp,
                    "part": name,
                    "quantity": qty_to_sell,
                    "price_each": inventory[name]['price'],
                    "total": qty_to_sell * inventory[name]['price']
                }
                sales_history.append(sale_record)
                inventory[name]['last_updated'] = datetime.datetime.now()
                
                print(f"Sale successful! Total: ${sale_record['total']:.2f}")
                if inventory[name]['quantity'] < LOW_STOCK_THRESHOLD:
                    print(f"LOW STOCK WARNING: {name}!")
                save_data()
            else:
                print("Error: Not enough stock.")
        except ValueError:
            print("Error: Invalid input.")
    else:
        print("Error: Part not found.")

def search_part():
    print("\n--- Search Spare Part ---")
    name = input("Enter part name to search: ").strip()
    
    if name in inventory:
        data = inventory[name]
        status = "Good" if data['quantity'] >= LOW_STOCK_THRESHOLD else "LOW STOCK!"
        print("\n" + "-"*40)
        print(f"Name: {name}")
        print(f"Quantity: {data['quantity']}")
        print(f"Price: ${data['price']:.2f}")
        print(f"Total Value: ${data['quantity'] * data['price']:.2f}")
        print(f"Status: {status}")
        print("-" * 40)
    else:
        print("Sorry, part not found.")

def display_inventory():
    print("\n" + "="*95)
    print(f"{'Part Name':<20} | {'Qty':<8} | {'Price':<10} | {'Total Value':<12} | {'Status'}")
    print("-" * 95)
    
    total_inv_value = 0
    if not inventory:
        print("Inventory is currently empty.")
    else:
        for name, data in inventory.items():
            item_total = data['quantity'] * data['price']
            total_inv_value += item_total
            status = "Good" if data['quantity'] >= LOW_STOCK_THRESHOLD else "LOW STOCK!"
            print(f"{name:<20} | {data['quantity']:<8} | ${data['price']:<9.2f} | ${item_total:<11.2f} | {status}")
    
    print("-" * 95)
    print(f"{'TOTAL INVENTORY VALUE:':<45} ${total_inv_value:,.2f}")
    print("="*95 + "\n")

def display_sales_history():
    print("\n" + "="*95)
    print(f"{'Date & Time':<20} | {'Part Name':<20} | {'Qty':<8} | {'Total Sale'}")
    print("-" * 95)
    
    total_sales_value = 0
    if not sales_history:
        print("No sales recorded yet.")
    else:
        for sale in sales_history:
            total_sales_value += sale['total']
            print(f"{sale['date']:<20} | {sale['part']:<20} | {sale['quantity']:<8} | ${sale['total']:.2f}")
    
    print("-" * 95)
    print(f"{'TOTAL SALES REVENUE:':<45} ${total_sales_value:,.2f}")
    print("="*95 + "\n")

def main():
    load_data()
    while True:
        print("\n=== Spare Parts Management System ===")
        print("1. Add Spare Part")
        print("2. Sell Spare Part")
        print("3. Search Part")
        print("4. View Inventory (Stock & Value)")
        print("5. View Sales History")
        print("6. Exit")
        
        choice = input("Select an option (1-6): ").strip()
        
        if choice == '1':
            add_part()
        elif choice == '2':
            sell_part()
        elif choice == '3':
            search_part()
        elif choice == '4':
            display_inventory()
        elif choice == '5':
            display_sales_history()
        elif choice == '6':
            save_data()
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
