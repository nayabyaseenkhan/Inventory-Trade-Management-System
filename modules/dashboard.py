import streamlit as st
import pandas as pd

from database.database import get_connection


def dashboard_page():

    st.title("📊 Business Dashboard")

    st.caption(
        "Wholesale Inventory & Trade Management System"
    )

    connection = get_connection()

    # =========================================================
    # BUSINESS KPIs
    # =========================================================

    sales_result = pd.read_sql_query(
        """
        SELECT
            COALESCE(
                SUM(quantity * selling_price),
                0
            ) AS total_sales
        FROM sales
        """,
        connection
    )

    total_sales = float(
        sales_result.iloc[0]["total_sales"]
    )

    purchase_result = pd.read_sql_query(
        """
        SELECT
            COALESCE(
                SUM(quantity * purchase_price),
                0
            ) AS total_purchases
        FROM purchases
        """,
        connection
    )

    total_purchases = float(
        purchase_result.iloc[0]["total_purchases"]
    )

    inventory_result = pd.read_sql_query(
        """
        SELECT
            COALESCE(
                SUM(
                    stock_quantity * purchase_price
                ),
                0
            ) AS inventory_value
        FROM products
        """,
        connection
    )

    inventory_value = float(
        inventory_result.iloc[0]["inventory_value"]
    )

    customer_result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total_customers
        FROM customers
        """,
        connection
    )

    total_customers = int(
        customer_result.iloc[0]["total_customers"]
    )

    product_result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total_products
        FROM products
        """,
        connection
    )

    total_products = int(
        product_result.iloc[0]["total_products"]
    )

    supplier_result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total_suppliers
        FROM suppliers
        """,
        connection
    )

    total_suppliers = int(
        supplier_result.iloc[0]["total_suppliers"]
    )

    stock_result = pd.read_sql_query(
        """
        SELECT
            COALESCE(
                SUM(stock_quantity),
                0
            ) AS total_units
        FROM products
        """,
        connection
    )

    total_units = int(
        stock_result.iloc[0]["total_units"]
    )

    low_stock_result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS low_stock
        FROM products
        WHERE stock_quantity <= minimum_stock
        """,
        connection
    )

    low_stock = int(
        low_stock_result.iloc[0]["low_stock"]
    )

    invoice_result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total_invoices
        FROM invoices
        """,
        connection
    )

    total_invoices = int(
        invoice_result.iloc[0]["total_invoices"]
    )

    connection.close()

    # =========================================================
    # BUSINESS OVERVIEW
    # =========================================================

    st.subheader("📈 Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "💰 Total Sales",
            f"₹{total_sales:,.2f}"
        )

    with col2:

        st.metric(
            "🛒 Purchases",
            f"₹{total_purchases:,.2f}"
        )

    with col3:

        st.metric(
            "📦 Inventory Value",
            f"₹{inventory_value:,.2f}"
        )

    with col4:

        st.metric(
            "💵 Invoiced Amount",
            f"₹{total_sales:,.2f}"
        )

    # =========================================================
    # OPERATIONAL OVERVIEW
    # =========================================================

    st.subheader("🏢 Operational Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "📦 Products",
            total_products
        )

    with col2:

        st.metric(
            "🔢 Stock Units",
            total_units
        )

    with col3:

        st.metric(
            "🏢 Suppliers",
            total_suppliers
        )

    with col4:

        st.metric(
            "👥 Customers",
            total_customers
        )

    st.divider()

    # =========================================================
    # FINANCIAL INDICATOR
    # =========================================================

    st.subheader("💹 Financial Overview")

    estimated_difference = (
        total_sales - total_purchases
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Revenue",
            f"₹{total_sales:,.2f}"
        )

    with col2:

        st.metric(
            "Purchase Value",
            f"₹{total_purchases:,.2f}"
        )

    with col3:

        st.metric(
            "Sales − Purchases",
            f"₹{estimated_difference:,.2f}"
        )

    st.caption(
        "Sales − Purchases is a simplified business indicator. "
        "It is not a final accounting profit calculation."
    )

    st.divider()

    # =========================================================
    # INVENTORY ALERTS
    # =========================================================

    st.subheader("📦 Inventory Alerts")

    connection = get_connection()

    low_stock_products = pd.read_sql_query(
        """
        SELECT
            product_name,
            category,
            stock_quantity,
            minimum_stock,

            (
                minimum_stock - stock_quantity
            ) AS units_needed

        FROM products

        WHERE stock_quantity <= minimum_stock

        ORDER BY stock_quantity ASC
        """,
        connection
    )

    connection.close()

    if low_stock_products.empty:

        st.success(
            "🎉 All products have sufficient stock."
        )

    else:

        st.warning(
            f"⚠️ {low_stock} product(s) "
            "require restocking."
        )

        low_stock_products = (
            low_stock_products.rename(
                columns={
                    "product_name": "Product",
                    "category": "Category",
                    "stock_quantity": "Current Stock",
                    "minimum_stock": "Minimum Stock",
                    "units_needed": "Units Needed"
                }
            )
        )

        st.dataframe(
            low_stock_products,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =========================================================
    # RECENT SALES
    # =========================================================

    st.subheader("💰 Recent Sales")

    connection = get_connection()

    recent_sales = pd.read_sql_query(
        """
        SELECT
            c.customer_name,
            p.product_name,
            s.quantity,
            s.selling_price,
            (
                s.quantity * s.selling_price
            ) AS total_amount,
            s.sale_date

        FROM sales s

        LEFT JOIN customers c
            ON s.customer_id = c.customer_id

        INNER JOIN products p
            ON s.product_id = p.product_id

        ORDER BY s.sale_id DESC

        LIMIT 10
        """,
        connection
    )

    connection.close()

    if recent_sales.empty:

        st.info(
            "No sales recorded yet."
        )

    else:

        display_sales = recent_sales.copy()

        display_sales["selling_price"] = (
            display_sales["selling_price"]
            .apply(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_sales["total_amount"] = (
            display_sales["total_amount"]
            .apply(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_sales = display_sales.rename(
            columns={
                "customer_name": "Customer",
                "product_name": "Product",
                "quantity": "Quantity",
                "selling_price": "Selling Price",
                "total_amount": "Total Amount",
                "sale_date": "Date"
            }
        )

        st.dataframe(
            display_sales,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =========================================================
    # RECENT PURCHASES
    # =========================================================

    st.subheader("🛒 Recent Purchases")

    connection = get_connection()

    recent_purchases = pd.read_sql_query(
        """
        SELECT
            s.supplier_name,
            p.product_name,
            pu.quantity,
            pu.purchase_price,
            (
                pu.quantity * pu.purchase_price
            ) AS total_amount,
            pu.purchase_date

        FROM purchases pu

        LEFT JOIN suppliers s
            ON pu.supplier_id = s.supplier_id

        INNER JOIN products p
            ON pu.product_id = p.product_id

        ORDER BY pu.purchase_id DESC

        LIMIT 10
        """,
        connection
    )

    connection.close()

    if recent_purchases.empty:

        st.info(
            "No purchases recorded yet."
        )

    else:

        display_purchases = (
            recent_purchases.copy()
        )

        display_purchases["purchase_price"] = (
            display_purchases["purchase_price"]
            .apply(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_purchases["total_amount"] = (
            display_purchases["total_amount"]
            .apply(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_purchases = (
            display_purchases.rename(
                columns={
                    "supplier_name": "Supplier",
                    "product_name": "Product",
                    "quantity": "Quantity",
                    "purchase_price": "Purchase Price",
                    "total_amount": "Total Amount",
                    "purchase_date": "Date"
                }
            )
        )

        st.dataframe(
            display_purchases,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =========================================================
    # RECENT INVOICES
    # =========================================================

    st.subheader("🧾 Recent Invoices")

    connection = get_connection()

    recent_invoices = pd.read_sql_query(
        """
        SELECT
            i.invoice_number,
            c.customer_name,
            i.invoice_date,
            i.grand_total

        FROM invoices i

        LEFT JOIN customers c
            ON i.customer_id = c.customer_id

        ORDER BY i.invoice_id DESC

        LIMIT 10
        """,
        connection
    )

    connection.close()

    if recent_invoices.empty:

        st.info(
            "No invoices generated yet."
        )

    else:

        display_invoices = (
            recent_invoices.copy()
        )

        display_invoices["grand_total"] = (
            display_invoices["grand_total"]
            .apply(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_invoices = (
            display_invoices.rename(
                columns={
                    "invoice_number": "Invoice",
                    "customer_name": "Customer",
                    "invoice_date": "Date",
                    "grand_total": "Grand Total"
                }
            )
        )

        st.dataframe(
            display_invoices,
            use_container_width=True,
            hide_index=True
        )

    # =========================================================
    # SYSTEM SUMMARY
    # =========================================================

    st.divider()

    st.subheader("📊 System Summary")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "🧾 Total Invoices",
            total_invoices
        )

    with col2:

        st.metric(
            "⚠️ Low Stock Items",
            low_stock
        )

    with col3:

        st.metric(
            "📦 Inventory Units",
            total_units
        )