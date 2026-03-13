import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# Constants for file names
USER_FILE = 'users.csv'
BRANCHES_FILE = 'branches.csv'
PRODUCTS_FILE = 'products.csv'
SALES_FILE = 'sales.csv'

############## CSV Loader and Factory ##############

class CSVLoader:
    def __init__(self, file_name):
        self.file_name = file_name

    def load(self):
        with open(self.file_name, mode='r', newline='') as file:
            reader = csv.reader(file)
            next(reader, None)  # Skip header
            return list(reader)

class DataLoaderFactory:
    @staticmethod
    def create_loader(file_name):
        return CSVLoader(file_name)

def load_data(file_name):
    loader = DataLoaderFactory.create_loader(file_name)
    return loader.load()

def save_data(file_name, data, headers=None):
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        if headers:
            writer.writerow(headers)
        writer.writerows(data)

############## Login Function ##############

def login():
    print("===== Login =====")
    username = input("Enter username: ")
    password = input("Enter password: ")
    with open(USER_FILE, mode='r') as file:
        reader = csv.reader(file)
        next(reader, None)  # Skip header
        for row in reader:
            if row[0] == username and row[1] == password:
                return True
    return False

############## Helper Validation Function ##############

def is_valid_sale(sale):
    return len(sale) >= 4 and sale[2].isdigit()

############## Data Analysis Functions ##############

def monthly_sales_analysis(branch_id):
    print(f"\n===== Monthly Sales Analysis - Branch {branch_id} =====")
    sales_data = load_data(SALES_FILE)
    branch_sales = [int(sale[2]) for sale in sales_data if sale[0] == branch_id and is_valid_sale(sale)]

    if not branch_sales:
        print(f"No valid sales data found for Branch ID {branch_id}.")
        return

    plt.figure(figsize=(8, 5))
    plt.hist(branch_sales, bins=10, edgecolor='black')
    plt.title(f'Monthly Sales Analysis - Branch {branch_id}')
    plt.xlabel('Sales Amount (LKR)')
    plt.ylabel('Frequency')
    plt.grid(True)
    plt.show()

def price_analysis(product_id):
    print(f"\n===== Price Analysis - Product {product_id} =====")
    sales_data = load_data(SALES_FILE)
    product_sales = [int(sale[2]) for sale in sales_data if sale[1] == product_id and is_valid_sale(sale)]

    if not product_sales:
        print(f"No valid sales data found for Product ID {product_id}.")
        return

    average_price = np.mean(product_sales)
    max_price = np.max(product_sales)
    min_price = np.min(product_sales)
    median_price = np.median(product_sales)

    print(f"Average Price: {average_price} LKR")
    print(f"Maximum Price: {max_price} LKR")
    print(f"Minimum Price: {min_price} LKR")
    print(f"Median Price: {median_price} LKR")

    plt.figure(figsize=(8, 5))
    plt.boxplot(product_sales, vert=False)
    plt.title(f'Price Distribution - Product {product_id}')
    plt.xlabel('Sales Amount (LKR)')
    plt.grid(True)
    plt.show()

def weekly_sales_analysis():
    print("\n===== Weekly Sales Analysis - Supermarket Network =====")
    sales_data = load_data(SALES_FILE)

    today = datetime.today()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    weekly_sales = []
    for sale in sales_data:
        try:
            sale_date = datetime.strptime(sale[3], '%m/%d/%Y')
            if start_of_week <= sale_date <= end_of_week and is_valid_sale(sale):
                weekly_sales.append(int(sale[2]))
        except (ValueError, IndexError):
            continue

    total_sales = sum(weekly_sales)
    average_sales = np.mean(weekly_sales) if weekly_sales else 0

    print(f"Total Sales for the Week: {total_sales} LKR")
    print(f"Average Daily Sales: {average_sales:.2f} LKR")

def total_sales_amount_analysis():
    print("\n===== Total Sales Amount Analysis =====")
    sales_data = load_data(SALES_FILE)
    total_sales = sum([int(sale[2]) for sale in sales_data if is_valid_sale(sale)])
    print(f"Total Sales Amount: {total_sales} LKR")

def all_branches_monthly_sales_analysis():
    print("\n===== Monthly Sales Analysis of All Branches =====")
    sales_data = load_data(SALES_FILE)
    branches = load_data(BRANCHES_FILE)

    monthly_sales = {branch[0]: 0 for branch in branches}

    for sale in sales_data:
        branch_id = sale[0]
        if branch_id in monthly_sales and is_valid_sale(sale):
            monthly_sales[branch_id] += int(sale[2])

    if not monthly_sales:
        print("No sales data found.")
        return

    branch_ids, sales_amounts = zip(*monthly_sales.items())

    plt.figure(figsize=(10, 6))
    plt.bar(branch_ids, sales_amounts)
    plt.title('Monthly Sales Analysis of All Branches')
    plt.xlabel('Branch ID')
    plt.ylabel('Total Sales (LKR)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()

############## Command Classes ##############

class AddBranchCommand:
    def __init__(self):
        pass

    def execute(self):
        print("\n===== Add a New Branch =====")
        branch_id = input("Enter Branch ID: ").strip()
        branch_name = input("Enter Branch Name: ").strip()
        location = input("Enter Branch Location: ").strip()

        branches = load_data(BRANCHES_FILE)
        for branch in branches:
            if branch[0] == branch_id:
                print("Branch ID already exists.")
                return

        branches.append([branch_id, branch_name, location])
        save_data(BRANCHES_FILE, branches, headers=['Branch ID', 'Branch Name', 'Location'])
        print("Branch added successfully.")

class AddSaleCommand:
    def __init__(self):
        pass

    def execute(self):
        print("\n===== Add a New Sale =====")
        branch_id = input("Enter Branch ID: ").strip()
        product_id = input("Enter Product ID: ").strip()
        amount_sold = input("Enter Amount Sold (in LKR): ").strip()
        sale_date = input("Enter Sale Date (MM/DD/YYYY): ").strip()

        # Validate date and amount
        try:
            datetime.strptime(sale_date, '%m/%d/%Y')
            int(amount_sold)
        except ValueError:
            print("Invalid input. Please enter numeric amount and correct date format (MM/DD/YYYY).")
            return

        sales = load_data(SALES_FILE)
        sales.append([branch_id, product_id, amount_sold, sale_date])
        save_data(SALES_FILE, sales, headers=['Branch ID', 'Product ID', 'Amount Sold', 'Date'])
        print("Sale added successfully.")

class MonthlySalesAnalysisCommand:
    def __init__(self, branch_id):
        self.branch_id = branch_id

    def execute(self):
        monthly_sales_analysis(self.branch_id)

class PriceAnalysisCommand:
    def __init__(self, product_id):
        self.product_id = product_id

    def execute(self):
        price_analysis(self.product_id)

class WeeklySalesAnalysisCommand:
    def __init__(self):
        pass

    def execute(self):
        weekly_sales_analysis()

class TotalSalesAmountAnalysisCommand:
    def __init__(self):
        pass

    def execute(self):
        total_sales_amount_analysis()

class AllBranchesMonthlySalesAnalysisCommand:
    def __init__(self):
        pass

    def execute(self):
        all_branches_monthly_sales_analysis()

############## Main Program ##############

def main():
    headers_users = ['Username', 'Password']
    if not os.path.exists(USER_FILE):
        save_data(USER_FILE, [], headers=headers_users)

    headers_branches = ['Branch ID', 'Branch Name', 'Location']
    if not os.path.exists(BRANCHES_FILE):
        save_data(BRANCHES_FILE, [], headers=headers_branches)

    headers_products = ['Product ID', 'Product Name']
    if not os.path.exists(PRODUCTS_FILE):
        save_data(PRODUCTS_FILE, [], headers=headers_products)

    headers_sales = ['Branch ID', 'Product ID', 'Amount Sold', 'Date']
    if not os.path.exists(SALES_FILE):
        save_data(SALES_FILE, [], headers=headers_sales)

    while True:
        if login():
            print("Login successful!")
            break
        else:
            print("Invalid credentials. Please try again.")

    commands = {
        '1': AddBranchCommand,
        '2': AddSaleCommand,
        '3': MonthlySalesAnalysisCommand,
        '4': PriceAnalysisCommand,
        '5': WeeklySalesAnalysisCommand,
        '7': TotalSalesAmountAnalysisCommand,
        '8': AllBranchesMonthlySalesAnalysisCommand,
        '9': lambda: print("Logged out.")
    }

    while True:
        print("\n===== Main Menu =====")
        print("1. Add a New Branch")
        print("2. Add a New Sale")
        print("3. Monthly Sales Analysis of a Specific Branch")
        print("4. Price Analysis of a Specific Product")
        print("5. Weekly Sales Analysis of Supermarket Network")
        print("7. Analysis of Total Sales Amounts of Purchases")
        print("8. Monthly Sales Analysis of All Branches")
        print("9. Log out")

        choice = input("Enter your choice (1-9): ")

        if choice in commands:
            if choice == '9':
                commands[choice]()  # Log out directly
                break
            else:
                if choice in ['3', '4']:
                    param = input(f"Enter {'Branch ID' if choice == '3' else 'Product ID'}: ")
                    command = commands[choice](param)
                else:
                    command = commands[choice]()
                command.execute()
        else:
            print("Invalid choice. Please enter a number between 1 and 9.")

############## Run Program ##############

if __name__ == "__main__":
    main()
