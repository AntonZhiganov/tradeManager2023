import sqlite3
import tkinter as tk
from tkinter import messagebox

conn = sqlite3.connect('store.db')
cursor = conn.cursor()

try:
    cursor.execute('''
    ALTER TABLE Products ADD COLUMN purchases INTEGER DEFAULT 0
    ''')
    conn.commit()
except sqlite3.OperationalError:
    pass 

def buy_product(product_id, current_quantity):
    if current_quantity <= 0:
        messagebox.showerror("Error", "This product is out of stock!")
        return

    new_quantity = current_quantity - 1

    cursor.execute('''
    UPDATE Products
    SET quantity = ?
    WHERE id = ?
    ''', (new_quantity, product_id))

    cursor.execute('''
    UPDATE Products
    SET purchases = purchases + 1
    WHERE id = ?
    ''', (product_id,))
    
    conn.commit()
    messagebox.showinfo("Success", f"Product with ID {product_id} bought!")
    update_products()

def update_products():
    for widget in frame.winfo_children():
        widget.destroy()

    cursor.execute("SELECT id, name, quantity FROM Products")
    products = cursor.fetchall()

    if not products:
        lbl = tk.Label(frame, text="No products available", font=("Arial", 14))
        lbl.pack()
        return

    for product in products:
        product_id, name, quantity = product

        item_frame = tk.Frame(frame)
        item_frame.pack(fill=tk.X, pady=5)

        lbl = tk.Label(item_frame, text=f"{name} - {quantity} шт.", font=("Arial", 14))
        lbl.pack(side=tk.LEFT, padx=10)

        btn_buy = tk.Button(item_frame, text="Купити", command=lambda id=product_id, qty=quantity: buy_product(id, qty))
        btn_buy.pack(side=tk.RIGHT, padx=10)

root = tk.Tk()
root.title("Product List")

frame = tk.Frame(root)
frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)

update_products()

root.mainloop()

conn.close()
