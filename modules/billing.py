import streamlit as st
import pandas as pd
from datetime import date, datetime

from database.database import get_connection
from utils.invoice import generate_invoice_pdf


def billing_page():

    st.title("🧾 Billing & Invoice Management")

    tab1, tab2 = st.tabs(
        [
            "Create Invoice",
            "Invoice History"
        ]
    )

    # =====================================================
    # CREATE INVOICE
    # =====================================================

    with tab1:

        st.subheader("Create New Invoice")

        connection = get_connection()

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
                "Please add a customer before creating an invoice."
            )
            return

        if products.empty:

            st.warning(
                "Please add products before creating an invoice."
            )
            return

        customer_options = dict(
            zip(
                customers["customer_name"],
                customers["customer_id"]
            )
        )

        customer_name = st.selectbox(
            "Customer",
            list(customer_options.keys())
        )

        invoice_date = st.date_input(
            "Invoice Date",
            value=date.today()
        )

        st.divider()

        st.subheader("Invoice Items")

        product_names = products["product_name"].tolist()

        selected_product = st.selectbox(
            "Select Product",
            product_names
        )

        product_data = products[
            products["product_name"] == selected_product
        ].iloc[0]

        product_id = int(
            product_data["product_id"]
        )

        selling_price = float(
            product_data["selling_price"]
        )

        available_stock = int(
            product_data["stock_quantity"]
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.write(
                f"Price: ₹{selling_price:,.2f}"
            )

        with col2:

            st.write(
                f"Available: {available_stock}"
            )

        with col3:

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=max(1, available_stock),
                value=1,
                step=1
            )

        if "invoice_items" not in st.session_state:

            st.session_state.invoice_items = []

        if st.button("➕ Add Item"):

            # Check if product already exists
            existing_item = None

            for item in st.session_state.invoice_items:

                if item["product_id"] == product_id:

                    existing_item = item
                    break

            if existing_item:

                new_quantity = (
                    existing_item["quantity"]
                    + quantity
                )

                if new_quantity > available_stock:

                    st.error(
                        f"Insufficient stock for {selected_product}."
                    )

                else:

                    existing_item["quantity"] = new_quantity

                    existing_item["total_amount"] = (
                        new_quantity * selling_price
                    )

                    st.success(
                        "Product quantity updated."
                    )

            else:

                st.session_state.invoice_items.append(
                    {
                        "product_id": product_id,
                        "product_name": selected_product,
                        "quantity": quantity,
                        "selling_price": selling_price,
                        "total_amount":
                            quantity * selling_price
                    }
                )

                st.success(
                    f"{selected_product} added to invoice."
                )

        # =================================================
        # DISPLAY ITEMS
        # =================================================

        if st.session_state.invoice_items:

            st.divider()

            st.subheader("Current Invoice")

            invoice_df = pd.DataFrame(
                st.session_state.invoice_items
            )

            display_df = invoice_df[
                [
                    "product_name",
                    "quantity",
                    "selling_price",
                    "total_amount"
                ]
            ].copy()

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            subtotal = sum(
                item["total_amount"]
                for item in st.session_state.invoice_items
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                discount = st.number_input(
                    "Discount",
                    min_value=0.0,
                    value=0.0,
                    step=10.0
                )

            with col2:

                tax_rate = st.number_input(
                    "Tax (%)",
                    min_value=0.0,
                    value=0.0,
                    step=1.0
                )

            tax_amount = (
                (subtotal - discount)
                * tax_rate
                / 100
            )

            grand_total = (
                subtotal
                - discount
                + tax_amount
            )

            with col3:

                st.metric(
                    "Grand Total",
                    f"₹{grand_total:,.2f}"
                )

            st.write(
                f"**Subtotal:** ₹{subtotal:,.2f}"
            )

            st.write(
                f"**Discount:** ₹{discount:,.2f}"
            )

            st.write(
                f"**Tax:** ₹{tax_amount:,.2f}"
            )

            st.write(
                f"**Grand Total:** ₹{grand_total:,.2f}"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "🗑️ Clear Invoice"
                ):

                    st.session_state.invoice_items = []

                    st.rerun()

            with col2:

                generate_invoice = st.button(
                    "🧾 Generate Invoice",
                    type="primary"
                )

            # =================================================
            # SAVE INVOICE
            # =================================================

            if generate_invoice:

                customer_id = customer_options[
                    customer_name
                ]

                connection = get_connection()

                cursor = connection.cursor()

                try:

                    # -----------------------------------------
                    # FINAL STOCK VALIDATION
                    # -----------------------------------------

                    for item in st.session_state.invoice_items:

                        cursor.execute(
                            """
                            SELECT stock_quantity
                            FROM products
                            WHERE product_id = ?
                            """,
                            (item["product_id"],)
                        )

                        current_stock = cursor.fetchone()[0]

                        if item["quantity"] > current_stock:

                            raise ValueError(
                                f"Insufficient stock for "
                                f"{item['product_name']}. "
                                f"Available: {current_stock}"
                            )

                    # -----------------------------------------
                    # GENERATE INVOICE NUMBER
                    # -----------------------------------------

                    cursor.execute(
                        """
                        SELECT COUNT(*)
                        FROM invoices
                        """
                    )

                    invoice_count = cursor.fetchone()[0] + 1

                    invoice_number = (
                        f"INV-{invoice_count:04d}"
                    )

                    # -----------------------------------------
                    # INSERT INVOICE HEADER
                    # -----------------------------------------

                    cursor.execute(
                        """
                        INSERT INTO invoices
                        (
                            invoice_number,
                            customer_id,
                            invoice_date,
                            subtotal,
                            discount,
                            tax,
                            grand_total
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            invoice_number,
                            customer_id,
                            invoice_date.strftime(
                                "%Y-%m-%d"
                            ),
                            subtotal,
                            discount,
                            tax_amount,
                            grand_total
                        )
                    )

                    invoice_id = cursor.lastrowid

                    # -----------------------------------------
                    # INSERT ITEMS + SALES + STOCK MOVEMENT
                    # -----------------------------------------

                    for item in st.session_state.invoice_items:

                        product_id = item["product_id"]

                        quantity = item["quantity"]

                        price = item["selling_price"]

                        total = item["total_amount"]

                        # Invoice item
                        cursor.execute(
                            """
                            INSERT INTO invoice_items
                            (
                                invoice_id,
                                product_id,
                                quantity,
                                selling_price,
                                total_amount
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                invoice_id,
                                product_id,
                                quantity,
                                price,
                                total
                            )
                        )

                        # Sales record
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
                                price,
                                invoice_date.strftime(
                                    "%Y-%m-%d"
                                )
                            )
                        )

                        sale_id = cursor.lastrowid

                        # Decrease stock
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
                                product_id,
                                "SALE",
                                -quantity,
                                sale_id,
                                datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                )
                            )
                        )

                    connection.commit()

                    st.success(
                        f"🎉 Invoice {invoice_number} "
                        "created successfully!"
                    )

                    st.info(
                        f"Grand Total: "
                        f"₹{grand_total:,.2f}"
                    )

                    # Clear current invoice
                    st.session_state.invoice_items = []

                except Exception as e:

                    connection.rollback()

                    st.error(
                        f"Invoice could not be created: {e}"
                    )

                finally:

                    connection.close()


    # =====================================================
    # INVOICE HISTORY
    # =====================================================

    with tab2:

        st.subheader("Invoice History")

        connection = get_connection()

        invoices = pd.read_sql_query(
            """
            SELECT
                i.invoice_id,
                i.invoice_number,
                c.customer_name,
                i.invoice_date,
                i.subtotal,
                i.discount,
                i.tax,
                i.grand_total

            FROM invoices i

            LEFT JOIN customers c
                ON i.customer_id = c.customer_id

            ORDER BY i.invoice_id DESC
            """,
            connection
        )

        connection.close()

        if invoices.empty:

            st.info(
                "No invoices found."
            )

        else:

            st.dataframe(
                invoices,
                use_container_width=True,
                hide_index=True
            )

            total_revenue = invoices[
                "grand_total"
            ].sum()

            st.metric(
                "Total Invoiced Amount",
                f"₹{total_revenue:,.2f}"
            )

            st.divider()

            st.subheader(
                "📄 Generate Invoice PDF"
            )

            invoice_options = dict(
                zip(
                    invoices["invoice_number"],
                    invoices["invoice_id"]
                )
            )

            selected_invoice = st.selectbox(
                "Select Invoice",
                list(invoice_options.keys())
            )

            selected_invoice_id = invoice_options[
                selected_invoice
            ]

            if st.button(
                "📄 Generate PDF"
            ):

                connection = get_connection()

                # -----------------------------------------
                # Get invoice
                # -----------------------------------------

                invoice_data = pd.read_sql_query(
                    """
                    SELECT
                        i.invoice_number,
                        i.invoice_date,
                        i.subtotal,
                        i.discount,
                        i.tax,
                        i.grand_total,
                        c.customer_name

                    FROM invoices i

                    LEFT JOIN customers c
                        ON i.customer_id = c.customer_id

                    WHERE i.invoice_id = ?
                    """,
                    connection,
                    params=(selected_invoice_id,)
                )

                # -----------------------------------------
                # Get invoice items
                # -----------------------------------------

                items_data = pd.read_sql_query(
                    """
                    SELECT
                        p.product_name,
                        ii.quantity,
                        ii.selling_price,
                        ii.total_amount

                    FROM invoice_items ii

                    INNER JOIN products p
                        ON ii.product_id = p.product_id

                    WHERE ii.invoice_id = ?
                    """,
                    connection,
                    params=(selected_invoice_id,)
                )

                connection.close()

                if invoice_data.empty:

                    st.error(
                        "Invoice not found."
                    )

                else:

                    invoice = invoice_data.iloc[0].to_dict()

                    items = items_data.to_dict(
                        orient="records"
                    )

                    pdf = generate_invoice_pdf(
                        invoice,
                        items
                    )

                    st.download_button(
                        label="⬇️ Download Invoice PDF",
                        data=pdf,
                        file_name=(
                            f"{invoice['invoice_number']}.pdf"
                        ),
                        mime="application/pdf"
                    )