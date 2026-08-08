import streamlit as st
import pandas as pd
from datetime import datetime

from database.database import get_connection


def sales_page():

    st.title("💰 Sales Management")

    tab1, tab2 = st.tabs(
        [
            "Record Sale",
            "Sales History"
        ]
    )

    # =========================================================
    # RECORD SALE
    # =========================================================

    with tab1:

        st.subheader("💰 Record New Sale")

        connection = get_connection()

        # -----------------------------------------------------
        # CUSTOMERS
        # -----------------------------------------------------

        customers = pd.read_sql_query(
            """
            SELECT
                customer_id,
                customer_name
            FROM customers
            ORDER BY customer_name
            """,
            connection
        )

        # -----------------------------------------------------
        # PRODUCTS
        # -----------------------------------------------------

        products = pd.read_sql_query(
            """
            SELECT
                product_id,
                product_name,
                selling_price,
                stock_quantity
            FROM products
            ORDER BY product_name
            """,
            connection
        )

        connection.close()

        if customers.empty:

            st.warning(
                "⚠️ Please add at least one customer first."
            )

            return

        if products.empty:

            st.warning(
                "⚠️ Please add at least one product first."
            )

            return

        customer_options = dict(
            zip(
                customers["customer_name"],
                customers["customer_id"]
            )
        )

        product_options = dict(
            zip(
                products["product_name"],
                products["product_id"]
            )
        )

        # =====================================================
        # SALE FORM
        # =====================================================

        with st.form("sales_form"):

            customer_name = st.selectbox(
                "👤 Customer",
                list(customer_options.keys())
            )

            product_name = st.selectbox(
                "📦 Product",
                list(product_options.keys())
            )

            selected_product = products[
                products["product_name"] == product_name
            ].iloc[0]

            selling_price = float(
                selected_product["selling_price"]
            )

            available_stock = int(
                selected_product["stock_quantity"]
            )

            # -------------------------------------------------
            # STOCK INFORMATION
            # -------------------------------------------------

            st.info(
                f"📦 Available Stock: "
                f"**{available_stock} units**"
            )

            quantity = st.number_input(
                "🔢 Quantity",
                min_value=1,
                value=1,
                step=1
            )

            sale_date = st.date_input(
                "📅 Sale Date"
            )

            # -------------------------------------------------
            # CALCULATIONS
            # -------------------------------------------------

            total_amount = (
                selling_price * quantity
            )

            remaining_stock = (
                available_stock - quantity
            )

            st.divider()

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Selling Price",
                    f"₹{selling_price:,.2f}"
                )

            with col2:

                st.metric(
                    "Sale Total",
                    f"₹{total_amount:,.2f}"
                )

            with col3:

                if quantity <= available_stock:

                    st.metric(
                        "Stock After Sale",
                        f"{remaining_stock} units",
                        delta=f"-{quantity} units"
                    )

                else:

                    st.metric(
                        "Stock After Sale",
                        "Insufficient Stock"
                    )

            st.divider()

            submitted = st.form_submit_button(
                "💰 Record Sale",
                use_container_width=True
            )

            # =================================================
            # SAVE SALE
            # =================================================

            if submitted:

                # -------------------------------------------------
                # STOCK VALIDATION
                # -------------------------------------------------

                if quantity > available_stock:

                    st.error(
                        f"❌ Insufficient stock!\n\n"
                        f"Available quantity: "
                        f"{available_stock} units"
                    )

                else:

                    customer_id = customer_options[
                        customer_name
                    ]

                    product_id = product_options[
                        product_name
                    ]

                    connection = get_connection()

                    cursor = connection.cursor()

                    try:

                        # -----------------------------------------
                        # 1. INSERT SALE
                        # -----------------------------------------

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
                                customer_id,
                                product_id,
                                quantity,
                                selling_price,
                                sale_date.strftime(
                                    "%Y-%m-%d"
                                )
                            )
                        )

                        sale_id = cursor.lastrowid

                        # -----------------------------------------
                        # 2. DECREASE STOCK
                        # -----------------------------------------

                        cursor.execute(
                            """
                            UPDATE products

                            SET stock_quantity =
                                stock_quantity - ?

                            WHERE product_id = ?
                            """,
                            (
                                quantity,
                                product_id
                            )
                        )

                        # -----------------------------------------
                        # 3. RECORD STOCK MOVEMENT
                        # -----------------------------------------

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
                                product_id,
                                "SALE",
                                -quantity,
                                sale_id,
                                sale_date.strftime(
                                    "%Y-%m-%d"
                                )
                            )
                        )

                        # -----------------------------------------
                        # 4. COMMIT
                        # -----------------------------------------

                        connection.commit()

                        # -----------------------------------------
                        # SUCCESS
                        # -----------------------------------------

                        st.success(
                            "✅ Sale recorded successfully!"
                        )

                        st.divider()

                        st.subheader(
                            "📦 Stock Update"
                        )

                        col1, col2, col3 = st.columns(3)

                        with col1:

                            st.metric(
                                "Previous Stock",
                                f"{available_stock} units"
                            )

                        with col2:

                            st.metric(
                                "Stock Sold",
                                f"-{quantity} units"
                            )

                        with col3:

                            st.metric(
                                "Remaining Stock",
                                f"{remaining_stock} units",
                                delta=f"-{quantity}"
                            )

                        st.divider()

                        # -----------------------------------------
                        # SALE DETAILS
                        # -----------------------------------------

                        st.subheader(
                            "🧾 Sale Details"
                        )

                        detail_col1, detail_col2 = (
                            st.columns(2)
                        )

                        with detail_col1:

                            st.write(
                                f"**Customer:** "
                                f"{customer_name}"
                            )

                            st.write(
                                f"**Product:** "
                                f"{product_name}"
                            )

                            st.write(
                                f"**Quantity:** "
                                f"{quantity} units"
                            )

                        with detail_col2:

                            st.write(
                                f"**Selling Price:** "
                                f"₹{selling_price:,.2f}"
                            )

                            st.write(
                                f"**Sale Total:** "
                                f"₹{total_amount:,.2f}"
                            )

                            st.write(
                                f"**Sale Date:** "
                                f"{sale_date.strftime('%d-%m-%Y')}"
                            )

                        st.info(
                            f"📉 Stock decreased from "
                            f"**{available_stock}** to "
                            f"**{remaining_stock} units**."
                        )

                    except Exception as e:

                        connection.rollback()

                        st.error(
                            f"❌ Sale could not be recorded: {e}"
                        )

                    finally:

                        connection.close()


    # =========================================================
    # SALES HISTORY
    # =========================================================

    with tab2:

        st.subheader("📋 Sales History")

        connection = get_connection()

        query = """
            SELECT
                s.sale_date,
                c.customer_name,
                p.product_name,
                s.quantity,
                s.selling_price,
                (
                    s.quantity * s.selling_price
                ) AS total_amount

            FROM sales s

            LEFT JOIN customers c
                ON s.customer_id = c.customer_id

            INNER JOIN products p
                ON s.product_id = p.product_id

            ORDER BY
                s.sale_id DESC
        """

        df = pd.read_sql_query(
            query,
            connection
        )

        connection.close()

        if df.empty:

            st.info(
                "📋 No sales records found."
            )

        else:

            # -------------------------------------------------
            # SUMMARY
            # -------------------------------------------------

            total_sales = df[
                "total_amount"
            ].sum()

            total_units_sold = int(
                df["quantity"].sum()
            )

            total_transactions = len(df)

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "💰 Sales Transactions",
                    total_transactions
                )

            with col2:

                st.metric(
                    "📦 Units Sold",
                    total_units_sold
                )

            with col3:

                st.metric(
                    "💰 Total Sales Value",
                    f"₹{total_sales:,.2f}"
                )

            st.divider()

            # -------------------------------------------------
            # FORMAT SALES TABLE
            # -------------------------------------------------

            display_df = df.copy()

            display_df["selling_price"] = (
                display_df["selling_price"]
                .apply(
                    lambda x:
                    f"₹{x:,.2f}"
                )
            )

            display_df["total_amount"] = (
                display_df["total_amount"]
                .apply(
                    lambda x:
                    f"₹{x:,.2f}"
                )
            )

            display_df["sale_date"] = (
                pd.to_datetime(
                    display_df["sale_date"]
                ).dt.strftime(
                    "%d-%m-%Y"
                )
            )

            display_df = display_df.rename(
                columns={
                    "sale_date": "Date",
                    "customer_name": "Customer",
                    "product_name": "Product",
                    "quantity": "Quantity",
                    "selling_price": "Selling Price",
                    "total_amount": "Total Amount"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Sales history shows all products "
                "sold to customers."
            )