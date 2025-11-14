import sqlite3
import csv
import os

# Database file path
db_path = 'database/ecom.db'

# CSV file paths
csv_dir = 'data_generation'
csv_files = {
    'customers': f'{csv_dir}/customers.csv',
    'products': f'{csv_dir}/products.csv',
    'orders': f'{csv_dir}/orders.csv',
    'order_items': f'{csv_dir}/order_items.csv',
    'payments': f'{csv_dir}/payments.csv'
}

print("Creating SQLite database and loading CSV data...")
print(f"Database: {db_path}")

# Remove existing database if it exists (optional - comment out if you want to preserve existing data)
if os.path.exists(db_path):
    os.remove(db_path)
    print(f"Removed existing database: {db_path}")

# Connect to SQLite database (creates if doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create customers table
print("\nCreating customers table...")
cursor.execute('''
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL,
        city TEXT
    )
''')

# Create products table
print("Creating products table...")
cursor.execute('''
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT,
        price REAL NOT NULL
    )
''')

# Create orders table
print("Creating orders table...")
cursor.execute('''
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    )
''')

# Create order_items table
print("Creating order_items table...")
cursor.execute('''
    CREATE TABLE order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )
''')

# Create payments table
print("Creating payments table...")
cursor.execute('''
    CREATE TABLE payments (
        payment_id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )
''')

print("\nAll tables created successfully!")

# Function to load CSV data into table
def load_csv_to_table(csv_file, table_name):
    """Load data from CSV file into SQLite table"""
    if not os.path.exists(csv_file):
        print(f"Warning: CSV file not found: {csv_file}")
        return 0
    
    print(f"\nLoading {table_name} from {csv_file}...")
    row_count = 0
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Get column names from CSV
        columns = reader.fieldnames
        
        # Create placeholders for INSERT statement
        placeholders = ','.join(['?' for _ in columns])
        columns_str = ','.join(columns)
        
        # Prepare INSERT statement
        insert_query = f'INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})'
        
        # Insert rows
        for row in reader:
            values = [row[col] for col in columns]
            cursor.execute(insert_query, values)
            row_count += 1
    
    print(f"  Loaded {row_count} rows into {table_name}")
    return row_count

# Load all CSV files
print("\n" + "="*50)
print("Loading CSV data into database...")
print("="*50)

total_rows = 0
for table_name, csv_file in csv_files.items():
    rows = load_csv_to_table(csv_file, table_name)
    total_rows += rows

# Commit all changes
conn.commit()

# Display summary statistics
print("\n" + "="*50)
print("Data Loading Summary")
print("="*50)

for table_name in csv_files.keys():
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f"{table_name}: {count} rows")

# Verify foreign key constraints (optional check)
print("\n" + "="*50)
print("Verifying data integrity...")
print("="*50)

# Check for orphaned orders (orders without valid customers)
cursor.execute('''
    SELECT COUNT(*) FROM orders o
    WHERE NOT EXISTS (
        SELECT 1 FROM customers c WHERE c.customer_id = o.customer_id
    )
''')
orphaned_orders = cursor.fetchone()[0]
print(f"Orphaned orders (invalid customer_id): {orphaned_orders}")

# Check for order items without valid orders
cursor.execute('''
    SELECT COUNT(*) FROM order_items oi
    WHERE NOT EXISTS (
        SELECT 1 FROM orders o WHERE o.order_id = oi.order_id
    )
''')
orphaned_items = cursor.fetchone()[0]
print(f"Orphaned order items (invalid order_id): {orphaned_items}")

# Check for order items without valid products
cursor.execute('''
    SELECT COUNT(*) FROM order_items oi
    WHERE NOT EXISTS (
        SELECT 1 FROM products p WHERE p.product_id = oi.product_id
    )
''')
orphaned_products = cursor.fetchone()[0]
print(f"Orphaned order items (invalid product_id): {orphaned_products}")

# Check for payments without valid orders
cursor.execute('''
    SELECT COUNT(*) FROM payments p
    WHERE NOT EXISTS (
        SELECT 1 FROM orders o WHERE o.order_id = p.order_id
    )
''')
orphaned_payments = cursor.fetchone()[0]
print(f"Orphaned payments (invalid order_id): {orphaned_payments}")

# Close connection
conn.close()

print("\n" + "="*50)
print(f"Database created successfully: {db_path}")
print(f"Total rows loaded: {total_rows}")
print("="*50)

