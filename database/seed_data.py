from datetime import datetime, timedelta

from database.database import get_connection


def seed_demo_data():

    connection = get_connection()
    cursor = connection.cursor()

    # ============================================================
    # CHECK IF DATA ALREADY EXISTS
    # ============================================================

    cursor.execute(
        "SELECT COUNT(*) FROM products"
    )

    product_count = cursor.fetchone()[0]

    if product_count > 0:

        connection.close()

        return False

    # ============================================================
    # PRODUCTS
    # ============================================================

    products = [
        (
            "Basmati Rice 25kg",
            "Rice",
            1450,
            1750,
            80,
            15
        ),
        (
            "Wheat Flour 10kg",
            "Flour",
            400,
            475,
            120,
            20
        ),
        (
            "Sunflower Oil 5L",
            "Cooking Oil",
            620,
            720,
            60,
            10
        ),
        (
            "Toor Dal 5kg",
            "Pulses",
            520,
            610,
            75,
            15
        ),
        (
            "Sugar 25kg",
            "Grocery",
            1050,
            1200,
            90,
            20
        ),
        (
            "Tea Powder 1kg",
            "Beverages",
            380,
            450,
            45,
            10
        ),
        (
            "Coffee Powder 500g",
            "Beverages",
            220,
            275,
            35,
            8
        ),
        (
            "Maida 10kg",
            "Flour",
            360,
            430,
            70,
            15
        ),
        (
            "Chana Dal 5kg",
            "Pulses",
            480,
            560,
            55,
            10
        ),
        (
            "Groundnut Oil 5L",
            "Cooking Oil",
            680,
            790,
            40,
            8
        )
    ]

    cursor.executemany(
        """
        INSERT INTO products
        (
            product_name,
            category,
            purchase_price,
            selling_price,
            stock_quantity,
            minimum_stock
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        products
    )

    # ============================================================
    # SUPPLIERS
    # ============================================================

    suppliers = [
        (
            "Sri Balaji Wholesale",
            "9876543210",
            "Bangalore"
        ),
        (
            "National Food Distributors",
            "9876543211",
            "Bangalore"
        ),
        (
            "Kaveri Traders",
            "9876543212",
            "Mysore"
        ),
        (
            "South India Grocery Supply",
            "9876543213",
            "Bangalore"
        ),
        (
            "Shree Ganesh Enterprises",
            "9876543214",
            "Tumkur"
        )
    ]

    cursor.executemany(
        """
        INSERT INTO suppliers
        (
            supplier_name,
            phone,
            address
        )
        VALUES (?, ?, ?)
        """,
        suppliers
    )

    # ============================================================
    # CUSTOMERS
    # ============================================================

    customers = [
        (
            "Sri Lakshmi Stores",
            "9000000001",
            "Bangalore"
        ),
        (
            "Balaji Supermarket",
            "9000000002",
            "Bangalore"
        ),
        (
            "Fresh Mart",
            "9000000003",
            "Mysore"
        ),
        (
            "Ravi General Stores",
            "9000000004",
            "Bangalore"
        ),
        (
            "New City Supermarket",
            "9000000005",
            "Tumkur"
        ),
        (
            "Krishna Wholesale",
            "9000000006",
            "Bangalore"
        ),
        (
            "Metro Daily Needs",
            "9000000007",
            "Mysore"
        ),
        (
            "Green Basket Stores",
            "9000000008",
            "Bangalore"
        )
    ]

    cursor.executemany(
        """
        INSERT INTO customers
        (
            customer_name,
            phone,
            address
        )
        VALUES (?, ?, ?)
        """,
        customers
    )

    # ============================================================
    # GET PRODUCT IDS
    # ============================================================

    cursor.execute(
        """
        SELECT
            product_id,
            product_name,
            purchase_price,
            selling_price
        FROM products
        """
    )

    product_data = cursor.fetchall()

    product_map = {
        row[1]: {
            "id": row[0],
            "purchase_price": row[2],
            "selling_price": row[3]
        }
        for row in product_data
    }

    # ============================================================
    # GET SUPPLIER IDS
    # ============================================================

    cursor.execute(
        """
        SELECT supplier_id, supplier_name
        FROM suppliers
        """
    )

    supplier_data = cursor.fetchall()

    supplier_map = {
        row[1]: row[0]
        for row in supplier_data
    }

    # ============================================================
    # GET CUSTOMER IDS
    # ============================================================

    cursor.execute(
        """
        SELECT customer_id, customer_name
        FROM customers
        """
    )

    customer_data = cursor.fetchall()

    customer_map = {
        row[1]: row[0]
        for row in customer_data
    }

    # ============================================================
    # PURCHASES
    # ============================================================

    purchase_records = [
        (
            "Sri Balaji Wholesale",
            "Basmati Rice 25kg",
            40,
            1450
        ),
        (
            "National Food Distributors",
            "Wheat Flour 10kg",
            60,
            400
        ),
        (
            "Kaveri Traders",
            "Sunflower Oil 5L",
            30,
            620
        ),
        (
            "South India Grocery Supply",
            "Toor Dal 5kg",
            40,
            520
        ),
        (
            "Shree Ganesh Enterprises",
            "Sugar 25kg",
            50,
            1050
        ),
        (
            "Sri Balaji Wholesale",
            "Tea Powder 1kg",
            25,
            380
        ),
        (
            "National Food Distributors",
            "Maida 10kg",
            35,
            360
        )
    ]

    for index, record in enumerate(purchase_records):

        supplier_name = record[0]
        product_name = record[1]
        quantity = record[2]
        purchase_price = record[3]

        purchase_date = (
            datetime.now()
            - timedelta(days=20 - index * 2)
        ).strftime("%Y-%m-%d")

        cursor.execute(
            """
            INSERT INTO purchases
            (
                supplier_id,
                product_id,
                quantity,
                purchase_price,
                purchase_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                supplier_map[supplier_name],
                product_map[product_name]["id"],
                quantity,
                purchase_price,
                purchase_date
            )
        )

        purchase_id = cursor.lastrowid

        # Stock movement
        cursor.execute(
            """
            INSERT INTO stock_movements
            (
                product_id,
                movement_type,
                quantity,
                reference_id,
                movement_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                product_map[product_name]["id"],
                "PURCHASE",
                quantity,
                purchase_id,
                purchase_date
            )
        )

    # ============================================================
    # SALES
    # ============================================================

    sales_records = [
        (
            "Sri Lakshmi Stores",
            "Basmati Rice 25kg",
            8
        ),
        (
            "Balaji Supermarket",
            "Wheat Flour 10kg",
            15
        ),
        (
            "Fresh Mart",
            "Sunflower Oil 5L",
            10
        ),
        (
            "Ravi General Stores",
            "Toor Dal 5kg",
            12
        ),
        (
            "New City Supermarket",
            "Sugar 25kg",
            15
        ),
        (
            "Krishna Wholesale",
            "Tea Powder 1kg",
            7
        ),
        (
            "Metro Daily Needs",
            "Maida 10kg",
            10
        ),
        (
            "Green Basket Stores",
            "Basmati Rice 25kg",
            6
        ),
        (
            "Sri Lakshmi Stores",
            "Wheat Flour 10kg",
            10
        ),
        (
            "Balaji Supermarket",
            "Sunflower Oil 5L",
            8
        ),
        (
            "Fresh Mart",
            "Sugar 25kg",
            10
        ),
        (
            "Ravi General Stores",
            "Tea Powder 1kg",
            5
        )
    ]

    for index, record in enumerate(sales_records):

        customer_name = record[0]
        product_name = record[1]
        quantity = record[2]

        selling_price = product_map[
            product_name
        ]["selling_price"]

        sale_date = (
            datetime.now()
            - timedelta(days=12 - index)
        ).strftime("%Y-%m-%d")

        cursor.execute(
            """
            INSERT INTO sales
            (
                customer_id,
                product_id,
                quantity,
                selling_price,
                sale_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer_map[customer_name],
                product_map[product_name]["id"],
                quantity,
                selling_price,
                sale_date
            )
        )

        sale_id = cursor.lastrowid

        # Stock movement
        cursor.execute(
            """
            INSERT INTO stock_movements
            (
                product_id,
                movement_type,
                quantity,
                reference_id,
                movement_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                product_map[product_name]["id"],
                "SALE",
                -quantity,
                sale_id,
                sale_date
            )
        )

    # ============================================================
    # SAVE
    # ============================================================

    connection.commit()

    connection.close()

    return True