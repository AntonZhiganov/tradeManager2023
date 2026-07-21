import sqlite3
import tkinter as tk
from tkinter import messagebox

conn = sqlite3.connect('store.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS Products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL,
    purchases INTEGER DEFAULT 0,
    purchase_price REAL DEFAULT 0
)
''')
cursor.execute("PRAGMA table_info(Products)")
columns = [col[1] for col in cursor.fetchall()]
if "purchase_price" not in columns:
    cursor.execute("ALTER TABLE Products ADD COLUMN purchase_price REAL DEFAULT 0")
conn.commit()

def add_product():
    name = entry_name.get()
    price = entry_price.get()
    purchase_price = entry_purchase_price.get()
    quantity = entry_quantity.get()

    if not name or not price or not quantity or not purchase_price:
        messagebox.showerror("Error", "All fields must be filled in!")
        return

    try:
        price = float(price)
        quantity = int(quantity)
        purchase_price = float(purchase_price)
    except ValueError:
        messagebox.showerror("Error", "Price and purchase price must be numbers, and quantity must be an integer.")
        return

    cursor.execute('''
    INSERT INTO Products (name, price, quantity, purchase_price)
    VALUES (?, ?, ?, ?)
    ''', (name, price, quantity, purchase_price))
    conn.commit()
    messagebox.showinfo("Success", f"Product '{name}' added to the database.")
    clear_fields()

def buy_product():
    product_id = entry_id.get()

    if not product_id:
        messagebox.showerror("Error", "Product ID must be filled in!")
        return

    try:
        product_id = int(product_id)
    except ValueError:
        messagebox.showerror("Error", "ID must be an integer.")
        return

    cursor.execute('SELECT name, price, purchase_price, quantity, purchases FROM Products WHERE id = ?', (product_id,))
    product = cursor.fetchone()

    if product is None:
        messagebox.showerror("Error", f"Product with ID {product_id} not found in the database.")
        return

    name, price, purchase_price, quantity, purchases = product

    if quantity <= 0:
        messagebox.showerror("Error", f"Product with ID {product_id} is out of stock!")
        return

    initial_profit = (price - purchase_price) * quantity

    cursor.execute('''
    UPDATE Products
    SET quantity = ?, purchases = ?
    WHERE id = ?
    ''', (quantity - 1, purchases + 1, product_id))
    conn.commit()

    updated_profit = initial_profit + (price - purchase_price)

    messagebox.showinfo("Success", f"Product with ID {product_id} bought! New profit: {updated_profit}")
    clear_fields()

def view_products():
    cursor.execute('SELECT * FROM Products')
    products = cursor.fetchall()

    output.delete(1.0, tk.END)
    if products:
        for product in products:
            product_id, name, price, quantity, purchases, purchase_price = product

            initial_loss = -purchase_price * quantity 

            total_profit_from_sales = (price - purchase_price) * purchases  # Прибуток від проданих товарів

            profit = initial_loss + total_profit_from_sales

            output.insert(tk.END, f"ID: {product_id}, Name: {name}, Price: {price}, Quantity: {quantity}, Purchases: {purchases}, Purchase Price: {purchase_price}, Profit: {profit}\n")
    else:
        output.insert(tk.END, "There are no products in the database.")


def update_quantity():
    product_id = entry_id.get()
    quantity = entry_quantity.get()

    if not product_id or not quantity:
        messagebox.showerror("Error", "All fields must be filled in!")
        return

    try:
        product_id = int(product_id)
        quantity = int(quantity)
    except ValueError:
        messagebox.showerror("Error", "ID and count must be integers.")
        return

    cursor.execute('''
    UPDATE Products
    SET quantity = ?
    WHERE id = ?
    ''', (quantity, product_id))
    conn.commit()
    messagebox.showinfo("Success", f"Product quantity with ID {product_id} updated")
    clear_fields()

def delete_product():
    product_id = entry_id.get()

    if not product_id:
        messagebox.showerror("Error", "Product ID must be filled in!")
        return

    try:
        product_id = int(product_id)
    except ValueError:
        messagebox.showerror("Error", "ID must be an integer.")
        return

    cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
    product = cursor.fetchone()

    if product is None:
        messagebox.showerror("Error", f"Product with ID {product_id} not found in the database.")
        return

    cursor.execute('''
    DELETE FROM Products
    WHERE id = ?
    ''', (product_id,))
    conn.commit()

    messagebox.showinfo("Success", f"Product with ID {product_id} successfully deleted.")
    clear_fields()

def calculate_total_profit():
    cursor.execute('SELECT * FROM Products')
    products = cursor.fetchall()

    total_profit = 0  

    if products:
        for product in products:
            product_id, name, price, quantity, purchases, purchase_price = product

            total_sales_profit = (price - purchase_price) * purchases

            # Витрати на закупку (витрати на весь товар)
            total_purchase_cost = purchase_price * quantity

            profit = total_sales_profit - total_purchase_cost

            total_profit += profit  

        messagebox.showinfo("Total Profit", f"Total profit: {total_profit:.2f}")
    else:
        messagebox.showinfo("No Products", "There are no products in the database.")

def clear_fields():
    entry_name.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_quantity.delete(0, tk.END)
    entry_id.delete(0, tk.END)

# Інтерфейс Tkinter
root = tk.Tk()
root.title("Product management")

label_name = tk.Label(root, text="Product name")
label_name.pack()
entry_name = tk.Entry(root)
entry_name.pack()

label_price = tk.Label(root, text="Selling Price")
label_price.pack()
entry_price = tk.Entry(root)
entry_price.pack()

label_purchase_price = tk.Label(root, text="Purchase Price")
label_purchase_price.pack()
entry_purchase_price = tk.Entry(root)
entry_purchase_price.pack()

label_quantity = tk.Label(root, text="Product quantity")
label_quantity.pack()
entry_quantity = tk.Entry(root)
entry_quantity.pack()

label_id = tk.Label(root, text="Item ID to update, delete or buy")
label_id.pack(pady=10)
entry_id = tk.Entry(root)
entry_id.pack()

button_add = tk.Button(root, text="Add product", command=add_product)
button_add.pack(pady=10)

button_buy = tk.Button(root, text="Buy product", command=buy_product)
button_buy.pack(pady=10)

button_update = tk.Button(root, text="Update quantity", command=update_quantity)
button_update.pack(pady=10)

button_view = tk.Button(root, text="View products", command=view_products)
button_view.pack(pady=10)

button_delete = tk.Button(root, text="Delete product", command=delete_product)
button_delete.pack(pady=10)

button_calculate_profit = tk.Button(root, text="Calculate Total Profit", command=calculate_total_profit)
button_calculate_profit.pack(pady=10)

output = tk.Text(root, width=60, height=15)
output.pack(pady=10)

root.mainloop()

conn.close()
