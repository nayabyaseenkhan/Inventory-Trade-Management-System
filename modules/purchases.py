import streamlit as st
import pandas as pd
from datetime import datetime

from database.database import get_connection


def purchases_page():

    st.title("🛒 Purchase Management")

    tab1, tab2 = st.tabs(
        [
            "Record Purchase",
            "Purchase History"
        ]
    )

    # =========================================================
    # RECORD PURCHASE
    # =========================================================

    with tab1:

        st.subheader("🛒 Record New Purchase")

        connection = get_connection()

        # -----------------------------------------------------
        # SUPPLIERS
        # -----------------------------------------------------

        suppliers = pd.read_sql_query(
            """
            SELECT
                supplier_id,
                supplier_name
            FROM suppliers
            ORDER BY supplier_name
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
                purchase_price,
                stock_quantity
            FROM products
            ORDER BY product_name
            """,
            connection
        )

        connection.close()

        if suppliers.empty:

            st.warning(
                "⚠️ Please add at least one supplier first."
            )

            return

        if products.empty:

            st.warning(
                "⚠️ Please add at least one product first."
            )

            return

        # -----------------------------------------------------
        # DROPDOWN OPTIONS
        # -----------------------------------------------------

        supplier_options = dict(
            zip(
                suppliers["supplier_name"],
                suppliers["supplier_id"]
            )
        )

        product_options = dict(
            zip(
                products["product_name"],
                products["product_id"]
            )
        )

        # =====================================================
        # PURCHASE FORM
        # =====================================================

        with st.form("purchase_form"):

            supplier_name = st.selectbox(
                "🏢 Supplier",
                list(supplier_options.keys())
            )

            product_name = st.selectbox(
                "📦 Product",
                list(product_options.keys())
            )

            selected_product = products[
                products["product_name"] == product_name
            ].iloc[0]

            default_price = float(
                selected_product["purchase_price"]
            )

            current_stock = int(
                selected_product["stock_quantity"]
            )

            purchase_price = st.number_input(
                "💰 Purchase Price",
                min_value=0.0,
                value=default_price,
                step=0.01
            )

            quantity = st.number_input(
                "🔢 Quantity",
                min_value=1,
                value=1,
                step=1
            )

            purchase_date = st.date_input(
                "📅 Purchase Date"
            )

            # -------------------------------------------------
            # CALCULATIONS
            # -------------------------------------------------

            total_amount = (
                purchase_price * quantity
            )

            new_stock = (
                current_stock + quantity
            )

            st.divider()

            # -------------------------------------------------
            # PURCHASE SUMMARY
            # -------------------------------------------------

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Purchase Total",
                    f"₹{total_amount:,.2f}"
                )

            with col2:

                st.metric(
                    "Current Stock",
                    f"{current_stock} units"
                )

            with col3:

                st.metric(
                    "Stock After Purchase",
                    f"{new_stock} units",
                    delta=f"+{quantity} units"
                )

            st.divider()

            submitted = st.form_submit_button(
                "🛒 Record Purchase",
                use_container_width=True
            )

            # =================================================
            # SAVE PURCHASE
            # =================================================

            if submitted:

                supplier_id = supplier_options[
                    supplier_name
                ]

                product_id = product_options[
                    product_name
                ]

                connection = get_connection()

                cursor = connection.cursor()

                try:

                    # -----------------------------------------
                    # 1. INSERT PURCHASE
                    # -----------------------------------------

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
                            supplier_id,
                            product_id,
                            quantity,
                            purchase_price,
                            purchase_date.strftime(
                                "%Y-%m-%d"
                            )
                        )
                    )

                    purchase_id = cursor.lastrowid

                    # -----------------------------------------
                    # 2. UPDATE PRODUCT STOCK
                    # -----------------------------------------

                    cursor.execute(
                        """
                        UPDATE products

                        SET stock_quantity =
                            stock_quantity + ?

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
                            "PURCHASE",
                            quantity,
                            purchase_id,
                            purchase_date.strftime(
                                "%Y-%m-%d"
                            )
                        )
                    )

                    # -----------------------------------------
                    # 4. COMMIT
                    # -----------------------------------------

                    connection.commit()

                    # -----------------------------------------
                    # SUCCESS MESSAGE
                    # -----------------------------------------

                    st.success(
                        "✅ Purchase recorded successfully!"
                    )

                    st.divider()

                    st.subheader(
                        "📦 Stock Update"
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:

                        st.metric(
                            "Previous Stock",
                            f"{current_stock} units"
                        )

                    with col2:

                        st.metric(
                            "Stock Added",
                            f"+{quantity} units"
                        )

                    with col3:

                        st.metric(
                            "New Stock",
                            f"{new_stock} units",
                            delta=f"+{quantity}"
                        )

                    st.divider()

                    # -----------------------------------------
                    # PURCHASE DETAILS
                    # -----------------------------------------

                    st.subheader(
                        "🧾 Purchase Details"
                    )

                    detail_col1, detail_col2 = (
                        st.columns(2)
                    )

                    with detail_col1:

                        st.write(
                            f"**Supplier:** "
                            f"{supplier_name}"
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
                            f"**Purchase Price:** "
                            f"₹{purchase_price:,.2f}"
                        )

                        st.write(
                            f"**Purchase Total:** "
                            f"₹{total_amount:,.2f}"
                        )

                        st.write(
                            f"**Purchase Date:** "
                            f"{purchase_date.strftime('%d-%m-%Y')}"
                        )

                    st.info(
                        f"📈 Stock increased from "
                        f"**{current_stock}** to "
                        f"**{new_stock} units**."
                    )

                except Exception as e:

                    connection.rollback()

                    st.error(
                        f"❌ Purchase could not be recorded: {e}"
                    )

                finally:

                    connection.close()


    # =========================================================
    # PURCHASE HISTORY
    # =========================================================

    with tab2:

        st.subheader("📋 Purchase History")

        connection = get_connection()

        query = """
            SELECT
                p.purchase_date,
                s.supplier_name,
                pr.product_name,
                p.quantity,
                p.purchase_price,
                (
                    p.quantity * p.purchase_price
                ) AS total_amount

            FROM purchases p

            LEFT JOIN suppliers s
                ON p.supplier_id = s.supplier_id

            INNER JOIN products pr
                ON p.product_id = pr.product_id

            ORDER BY
                p.purchase_id DESC
        """

        df = pd.read_sql_query(
            query,
            connection
        )

        connection.close()

        if df.empty:

            st.info(
                "📋 No purchase records found."
            )

        else:

            # -------------------------------------------------
            # SUMMARY
            # -------------------------------------------------

            total_purchase_value = df[
                "total_amount"
            ].sum()

            total_units_purchased = int(
                df["quantity"].sum()
            )

            total_transactions = len(df)

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "🛒 Purchase Transactions",
                    total_transactions
                )

            with col2:

                st.metric(
                    "📦 Units Purchased",
                    total_units_purchased
                )

            with col3:

                st.metric(
                    "💰 Total Purchase Value",
                    f"₹{total_purchase_value:,.2f}"
                )

            st.divider()

            # -------------------------------------------------
            # FORMAT HISTORY TABLE
            # -------------------------------------------------

            display_df = df.copy()

            display_df["purchase_price"] = (
                display_df["purchase_price"]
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

            display_df["purchase_date"] = (
                pd.to_datetime(
                    display_df["purchase_date"]
                ).dt.strftime(
                    "%d-%m-%Y"
                )
            )

            display_df = display_df.rename(
                columns={
                    "purchase_date": "Date",
                    "supplier_name": "Supplier",
                    "product_name": "Product",
                    "quantity": "Quantity",
                    "purchase_price": "Purchase Price",
                    "total_amount": "Total Amount"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Purchase history shows all stock "
                "received from suppliers."
            )