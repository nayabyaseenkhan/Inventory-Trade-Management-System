import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_NAME = BASE_DIR / "inventory.db"


def get_connection():

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # ============================================================
    # PRODUCTS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT,
            purchase_price REAL NOT NULL,
            selling_price REAL NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            minimum_stock INTEGER DEFAULT 5
        )
    """)

    # ============================================================
    # CUSTOMERS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT,
            address TEXT
        )
    """)

    # ============================================================
    # SUPPLIERS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_name TEXT NOT NULL,
            phone TEXT,
            address TEXT
        )
    """)

    # ============================================================
    # PURCHASES TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            purchase_price REAL NOT NULL,
            purchase_date TEXT NOT NULL,

            FOREIGN KEY (supplier_id)
                REFERENCES suppliers(supplier_id),

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # ============================================================
    # SALES TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            selling_price REAL NOT NULL,
            sale_date TEXT NOT NULL,

            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id),

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # ============================================================
    # STOCK MOVEMENTS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_movements (
            movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            reference_id INTEGER,
            movement_date TEXT NOT NULL,

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # ============================================================
    # INVOICES TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            customer_id INTEGER,
            invoice_date TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL DEFAULT 0,
            tax REAL DEFAULT 0,
            grand_total REAL NOT NULL,

            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    # ============================================================
    # INVOICE ITEMS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            selling_price REAL NOT NULL,
            total_amount REAL NOT NULL,

            FOREIGN KEY (invoice_id)
                REFERENCES invoices(invoice_id),

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # ============================================================
    # USERS TABLE
    # ============================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    # ============================================================
    # DEFAULT USERS
    # ============================================================

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "admin",
        "admin123",
        "Admin"
    ))

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "manager",
        "manager123",
        "Manager"
    ))

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, (
        "staff",
        "staff123",
        "Staff"
    ))

    # ============================================================
    # SAVE DATABASE
    # ============================================================

    connection.commit()

    connection.close()