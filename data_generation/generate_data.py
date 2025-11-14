import csv
import random
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker()

# Set random seed for reproducibility (optional)
random.seed(42)
Faker.seed(42)

# Generate random number of rows between 100-200 for each file
num_customers = random.randint(100, 200)
num_products = random.randint(100, 200)
num_orders = random.randint(100, 200)
num_order_items = random.randint(100, 200)
num_payments = random.randint(100, 200)

print("Generating synthetic e-commerce data...")
print(f"Customers: {num_customers}")
print(f"Products: {num_products}")
print(f"Orders: {num_orders}")
print(f"Order Items: {num_order_items}")
print(f"Payments: {num_payments}")

# Generate customers.csv
print("\nGenerating customers.csv...")
customers = []
for i in range(1, num_customers + 1):
    customers.append({
        'customer_id': i,
        'first_name': fake.first_name(),
        'last_name': fake.last_name(),
        'email': fake.email(),
        'city': fake.city()
    })

with open('data_generation/customers.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['customer_id', 'first_name', 'last_name', 'email', 'city'])
    writer.writeheader()
    writer.writerows(customers)

# Generate products.csv
print("Generating products.csv...")
categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 
              'Toys', 'Beauty', 'Food & Beverages', 'Automotive', 'Health']
products = []
for i in range(1, num_products + 1):
    products.append({
        'product_id': i,
        'name': fake.catch_phrase() + ' ' + random.choice(['Pro', 'Premium', 'Deluxe', 'Standard', 'Basic']),
        'category': random.choice(categories),
        'price': round(random.uniform(10.0, 500.0), 2)
    })

with open('data_generation/products.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['product_id', 'name', 'category', 'price'])
    writer.writeheader()
    writer.writerows(products)

# Generate orders.csv
print("Generating orders.csv...")
start_date = datetime.now() - timedelta(days=365)
orders = []
for i in range(1, num_orders + 1):
    orders.append({
        'order_id': i,
        'customer_id': random.randint(1, num_customers),
        'order_date': fake.date_between(start_date=start_date, end_date='today').strftime('%Y-%m-%d')
    })

with open('data_generation/orders.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['order_id', 'customer_id', 'order_date'])
    writer.writeheader()
    writer.writerows(orders)

# Generate order_items.csv
print("Generating order_items.csv...")
order_items = []
item_id = 1
# Create a set to track which order-product combinations exist
order_product_pairs = set()

for i in range(1, num_order_items + 1):
    order_id = random.randint(1, num_orders)
    product_id = random.randint(1, num_products)
    
    # Ensure unique order_id-product_id combinations (optional, but realistic)
    pair = (order_id, product_id)
    while pair in order_product_pairs and len(order_product_pairs) < num_orders * num_products:
        order_id = random.randint(1, num_orders)
        product_id = random.randint(1, num_products)
        pair = (order_id, product_id)
    
    order_product_pairs.add(pair)
    
    order_items.append({
        'item_id': item_id,
        'order_id': order_id,
        'product_id': product_id,
        'quantity': random.randint(1, 5)
    })
    item_id += 1

with open('data_generation/order_items.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['item_id', 'order_id', 'product_id', 'quantity'])
    writer.writeheader()
    writer.writerows(order_items)

# Generate payments.csv
print("Generating payments.csv...")
payment_methods = ['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer', 'Cash on Delivery']
payments = []
# Get product prices for calculating order amounts
product_prices = {p['product_id']: p['price'] for p in products}
order_items_dict = {}
for item in order_items:
    order_id = item['order_id']
    if order_id not in order_items_dict:
        order_items_dict[order_id] = []
    order_items_dict[order_id].append(item)

for i in range(1, num_payments + 1):
    order_id = random.randint(1, num_orders)
    
    # Calculate order amount based on order items
    amount = 0.0
    if order_id in order_items_dict:
        for item in order_items_dict[order_id]:
            product_id = item['product_id']
            quantity = item['quantity']
            if product_id in product_prices:
                amount += product_prices[product_id] * quantity
    
    # If no items found, generate a random amount
    if amount == 0.0:
        amount = round(random.uniform(20.0, 1000.0), 2)
    
    payments.append({
        'payment_id': i,
        'order_id': order_id,
        'amount': round(amount, 2),
        'payment_method': random.choice(payment_methods)
    })

with open('data_generation/payments.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['payment_id', 'order_id', 'amount', 'payment_method'])
    writer.writeheader()
    writer.writerows(payments)

print("\nAll CSV files generated successfully!")
print("Files saved in 'data_generation/' directory:")
print("  - customers.csv")
print("  - products.csv")
print("  - orders.csv")
print("  - order_items.csv")
print("  - payments.csv")

