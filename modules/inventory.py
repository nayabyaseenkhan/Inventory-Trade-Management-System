import streamlit as st
import pandas as pd

from database.database import get_connection


def inventory_page():

    st.title("📦 Inventory Management")

    tab1, tab2, tab3 = st.tabs(
        [
            "Current Stock",
            "Stock Movements",
            "Low Stock"
        ]
    )

    # =========================================================
    # CURRENT STOCK
    # =========================================================

    with tab1:

        st.subheader("📦 Current Inventory")

        connection = get_connection()

        df = pd.read_sql_query(
            """
            SELECT
                product_name,
                category,
                purchase_price,
                selling_price,
                stock_quantity,
                minimum_stock,

                (stock_quantity * purchase_price)
                    AS stock_value,

                CASE
                    WHEN stock_quantity <= minimum_stock
                    THEN '⚠️ Low Stock'
                    ELSE '🟢 Available'
                END AS stock_status

            FROM products

            ORDER BY product_name
            """,
            connection
        )

        connection.close()

        if df.empty:

            st.info("No inventory records found.")

        else:

            # -------------------------------------------------
            # SUMMARY METRICS
            # -------------------------------------------------

            total_products = len(df)

            total_units = int(
                df["stock_quantity"].sum()
            )

            low_stock_count = len(
                df[
                    df["stock_quantity"]
                    <= df["minimum_stock"]
                ]
            )

            total_stock_value = (
                df["stock_value"].sum()
            )

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "📦 Total Products",
                    total_products
                )

            with col2:

                st.metric(
                    "🔢 Total Units",
                    total_units
                )

            with col3:

                st.metric(
                    "⚠️ Low Stock Items",
                    low_stock_count
                )

            with col4:

                st.metric(
                    "💰 Stock Value",
                    f"₹{total_stock_value:,.2f}"
                )

            st.divider()

            # -------------------------------------------------
            # FORMAT TABLE
            # -------------------------------------------------

            display_df = df.copy()

            display_df["purchase_price"] = (
                display_df["purchase_price"]
                .apply(lambda x: f"₹{x:,.2f}")
            )

            display_df["selling_price"] = (
                display_df["selling_price"]
                .apply(lambda x: f"₹{x:,.2f}")
            )

            display_df["stock_value"] = (
                display_df["stock_value"]
                .apply(lambda x: f"₹{x:,.2f}")
            )

            display_df = display_df.rename(
                columns={
                    "product_name": "Product",
                    "category": "Category",
                    "purchase_price": "Purchase Price",
                    "selling_price": "Selling Price",
                    "stock_quantity": "Current Stock",
                    "minimum_stock": "Minimum Stock",
                    "stock_value": "Stock Value",
                    "stock_status": "Status"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )


    # =========================================================
    # STOCK MOVEMENTS
    # =========================================================

    with tab2:

        st.subheader("🔄 Stock Movement History")

        connection = get_connection()

        query = """
            SELECT
                sm.movement_date,

                p.product_name,

                sm.movement_type,

                ABS(sm.quantity) AS quantity,

                CASE
                    WHEN sm.movement_type = 'PURCHASE'
                    THEN '🟢 Stock In'

                    WHEN sm.movement_type = 'SALE'
                    THEN '🔴 Stock Out'

                    ELSE sm.movement_type
                END AS movement,

                CASE
                    WHEN sm.quantity > 0
                    THEN '+' || CAST(
                        sm.quantity AS TEXT
                    )

                    WHEN sm.quantity < 0
                    THEN CAST(
                        sm.quantity AS TEXT
                    )

                    ELSE '0'
                END AS stock_effect,

                CASE
                    WHEN sm.movement_type = 'PURCHASE'
                    THEN s.supplier_name

                    WHEN sm.movement_type = 'SALE'
                    THEN c.customer_name

                    ELSE '-'
                END AS party

            FROM stock_movements sm

            INNER JOIN products p
                ON sm.product_id = p.product_id

            LEFT JOIN purchases pu
                ON sm.movement_type = 'PURCHASE'
                AND sm.reference_id = pu.purchase_id

            LEFT JOIN suppliers s
                ON pu.supplier_id = s.supplier_id

            LEFT JOIN sales sa
                ON sm.movement_type = 'SALE'
                AND sm.reference_id = sa.sale_id

            LEFT JOIN customers c
                ON sa.customer_id = c.customer_id

            ORDER BY
                sm.movement_id DESC
        """

        movements = pd.read_sql_query(
            query,
            connection
        )

        connection.close()

        if movements.empty:

            st.info(
                "No stock movements found."
            )

        else:

            # -------------------------------------------------
            # MOVEMENT SUMMARY
            # -------------------------------------------------

            purchase_count = len(
                movements[
                    movements["movement_type"]
                    == "PURCHASE"
                ]
            )

            sale_count = len(
                movements[
                    movements["movement_type"]
                    == "SALE"
                ]
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "🟢 Stock In Transactions",
                    purchase_count
                )

            with col2:

                st.metric(
                    "🔴 Stock Out Transactions",
                    sale_count
                )

            with col3:

                total_movement = int(
                    movements["quantity"].sum()
                )

                st.metric(
                    "📦 Total Units Moved",
                    total_movement
                )

            st.divider()

            # -------------------------------------------------
            # DISPLAY MOVEMENT TABLE
            # -------------------------------------------------

            display_movements = movements[
                [
                    "movement_date",
                    "product_name",
                    "movement",
                    "quantity",
                    "stock_effect",
                    "party"
                ]
            ].copy()

            display_movements = (
                display_movements.rename(
                    columns={
                        "movement_date": "Date",
                        "product_name": "Product",
                        "movement": "Movement",
                        "quantity": "Quantity",
                        "stock_effect": "Stock Effect",
                        "party": "Supplier / Customer"
                    }
                )
            )

            st.dataframe(
                display_movements,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "🟢 Stock In = Purchase | "
                "🔴 Stock Out = Sale"
            )


    # =========================================================
    # LOW STOCK
    # =========================================================

    with tab3:

        st.subheader("⚠️ Low Stock Products")

        connection = get_connection()

        low_stock = pd.read_sql_query(
            """
            SELECT
                product_name,
                category,
                stock_quantity,
                minimum_stock,

                (
                    minimum_stock
                    - stock_quantity
                ) AS units_needed

            FROM products

            WHERE stock_quantity <= minimum_stock

            ORDER BY stock_quantity ASC
            """,
            connection
        )

        connection.close()

        if low_stock.empty:

            st.success(
                "🎉 All products have sufficient stock."
            )

            st.caption(
                "No products currently require "
                "restocking."
            )

        else:

            st.warning(
                f"⚠️ {len(low_stock)} product(s) "
                "need stock attention."
            )

            display_low_stock = low_stock.copy()

            display_low_stock = (
                display_low_stock.rename(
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
                display_low_stock,
                use_container_width=True,
                hide_index=True
            )