import streamlit as st
import pandas as pd

from database.database import get_connection


def products_page():

    st.title("📦 Product Management")
    st.caption("Manage products, pricing, inventory levels, and stock status.")

    # ============================================================
    # TABS
    # ============================================================

    tab1, tab2, tab3 = st.tabs(
        [
            "➕ Add Product",
            "📋 Product List",
            "✏️ Manage Product"
        ]
    )

    # ============================================================
    # ADD PRODUCT
    # ============================================================

    with tab1:

        st.subheader("Add New Product")

        col1, col2 = st.columns(2)

        with col1:

            product_name = st.text_input(
                "Product Name",
                placeholder="Example: Basmati Rice 25kg"
            )

            category = st.text_input(
                "Category",
                placeholder="Example: Grocery"
            )

            purchase_price = st.number_input(
                "Purchase Price (₹)",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

        with col2:

            selling_price = st.number_input(
                "Selling Price (₹)",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

            stock_quantity = st.number_input(
                "Initial Stock Quantity",
                min_value=0,
                value=0,
                step=1
            )

            minimum_stock = st.number_input(
                "Minimum Stock Level",
                min_value=0,
                value=5,
                step=1
            )

        if st.button(
            "➕ Add Product",
            type="primary",
            use_container_width=True
        ):

            if not product_name.strip():

                st.error(
                    "Please enter a product name."
                )

            elif purchase_price <= 0:

                st.error(
                    "Purchase price must be greater than 0."
                )

            elif selling_price <= 0:

                st.error(
                    "Selling price must be greater than 0."
                )

            elif selling_price < purchase_price:

                st.warning(
                    "Selling price is lower than purchase price."
                )

            else:

                connection = get_connection()

                cursor = connection.cursor()

                try:

                    cursor.execute(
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
                        (
                            product_name.strip(),
                            category.strip(),
                            purchase_price,
                            selling_price,
                            stock_quantity,
                            minimum_stock
                        )
                    )

                    connection.commit()

                    st.success(
                        f"✅ Product '{product_name}' added successfully."
                    )

                except Exception as e:

                    connection.rollback()

                    st.error(
                        f"Unable to add product: {e}"
                    )

                finally:

                    connection.close()

    # ============================================================
    # PRODUCT LIST
    # ============================================================

    with tab2:

        st.subheader("Product List")

        search = st.text_input(
            "🔎 Search Product",
            placeholder="Search by product name or category..."
        )

        connection = get_connection()

        products = pd.read_sql_query(
            """
            SELECT
                product_id,
                product_name,
                category,
                purchase_price,
                selling_price,
                stock_quantity,
                minimum_stock
            FROM products
            ORDER BY product_id DESC
            """,
            connection
        )

        connection.close()

        # --------------------------------------------------------
        # SEARCH
        # --------------------------------------------------------

        if search:

            search_value = search.strip()

            products = products[
                products["product_name"]
                .str.contains(
                    search_value,
                    case=False,
                    na=False
                )
                |
                products["category"]
                .fillna("")
                .str.contains(
                    search_value,
                    case=False,
                    na=False
                )
            ]

        # --------------------------------------------------------
        # STOCK STATUS
        # --------------------------------------------------------

        if not products.empty:

            def stock_status(row):

                if row["stock_quantity"] <= 0:

                    return "🔴 Out of Stock"

                elif row["stock_quantity"] <= row["minimum_stock"]:

                    return "🟡 Low Stock"

                else:

                    return "🟢 In Stock"

            products["status"] = products.apply(
                stock_status,
                axis=1
            )

        # --------------------------------------------------------
        # DISPLAY
        # --------------------------------------------------------

        if products.empty:

            st.info(
                "No products found."
            )

        else:

            display_products = products[
                [
                    "product_id",
                    "product_name",
                    "category",
                    "purchase_price",
                    "selling_price",
                    "stock_quantity",
                    "minimum_stock",
                    "status"
                ]
            ].copy()

            display_products.columns = [
                "ID",
                "Product",
                "Category",
                "Purchase Price",
                "Selling Price",
                "Stock",
                "Min Stock",
                "Status"
            ]

            st.dataframe(
                display_products,
                use_container_width=True,
                hide_index=True
            )

            # ----------------------------------------------------
            # SUMMARY
            # ----------------------------------------------------

            total_products = len(products)

            low_stock_count = len(
                products[
                    products["stock_quantity"]
                    <= products["minimum_stock"]
                ]
            )

            out_of_stock_count = len(
                products[
                    products["stock_quantity"] <= 0
                ]
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "📦 Total Products",
                    total_products
                )

            with col2:

                st.metric(
                    "🟡 Low Stock",
                    low_stock_count
                )

            with col3:

                st.metric(
                    "🔴 Out of Stock",
                    out_of_stock_count
                )

            # ----------------------------------------------------
            # EXPORT
            # ----------------------------------------------------

            csv = display_products.to_csv(
                index=False
            )

            st.download_button(
                "📥 Export Products CSV",
                data=csv,
                file_name="products.csv",
                mime="text/csv"
            )

    # ============================================================
    # MANAGE PRODUCT
    # ============================================================

    with tab3:

        st.subheader("Edit or Delete Product")

        connection = get_connection()

        products = pd.read_sql_query(
            """
            SELECT
                product_id,
                product_name,
                category,
                purchase_price,
                selling_price,
                stock_quantity,
                minimum_stock
            FROM products
            ORDER BY product_name
            """,
            connection
        )

        connection.close()

        if products.empty:

            st.info(
                "No products available."
            )

        else:

            product_options = dict(
                zip(
                    products["product_name"],
                    products["product_id"]
                )
            )

            selected_product = st.selectbox(
                "Select Product",
                list(product_options.keys())
            )

            selected_product_id = product_options[
                selected_product
            ]

            selected_data = products[
                products["product_id"]
                == selected_product_id
            ].iloc[0]

            st.divider()

            # ----------------------------------------------------
            # EDIT FORM
            # ----------------------------------------------------

            st.write("### ✏️ Edit Product")

            col1, col2 = st.columns(2)

            with col1:

                edit_name = st.text_input(
                    "Product Name",
                    value=selected_data["product_name"]
                )

                edit_category = st.text_input(
                    "Category",
                    value=(
                        selected_data["category"]
                        if pd.notna(
                            selected_data["category"]
                        )
                        else ""
                    )
                )

                edit_purchase_price = st.number_input(
                    "Purchase Price (₹)",
                    min_value=0.0,
                    value=float(
                        selected_data["purchase_price"]
                    ),
                    step=10.0
                )

            with col2:

                edit_selling_price = st.number_input(
                    "Selling Price (₹)",
                    min_value=0.0,
                    value=float(
                        selected_data["selling_price"]
                    ),
                    step=10.0
                )

                edit_stock = st.number_input(
                    "Stock Quantity",
                    min_value=0,
                    value=int(
                        selected_data["stock_quantity"]
                    ),
                    step=1
                )

                edit_minimum_stock = st.number_input(
                    "Minimum Stock",
                    min_value=0,
                    value=int(
                        selected_data["minimum_stock"]
                    ),
                    step=1
                )

            col1, col2 = st.columns(2)

            with col1:

                update_product = st.button(
                    "💾 Update Product",
                    type="primary",
                    use_container_width=True
                )

            with col2:

                delete_product = st.button(
                    "🗑️ Delete Product",
                    use_container_width=True
                )

            # ----------------------------------------------------
            # UPDATE
            # ----------------------------------------------------

            if update_product:

                if not edit_name.strip():

                    st.error(
                        "Product name cannot be empty."
                    )

                elif edit_purchase_price <= 0:

                    st.error(
                        "Purchase price must be greater than 0."
                    )

                elif edit_selling_price <= 0:

                    st.error(
                        "Selling price must be greater than 0."
                    )

                else:

                    connection = get_connection()

                    cursor = connection.cursor()

                    try:

                        cursor.execute(
                            """
                            UPDATE products

                            SET
                                product_name = ?,
                                category = ?,
                                purchase_price = ?,
                                selling_price = ?,
                                stock_quantity = ?,
                                minimum_stock = ?

                            WHERE product_id = ?
                            """,
                            (
                                edit_name.strip(),
                                edit_category.strip(),
                                edit_purchase_price,
                                edit_selling_price,
                                edit_stock,
                                edit_minimum_stock,
                                selected_product_id
                            )
                        )

                        connection.commit()

                        st.success(
                            "✅ Product updated successfully."
                        )

                        st.rerun()

                    except Exception as e:

                        connection.rollback()

                        st.error(
                            f"Unable to update product: {e}"
                        )

                    finally:

                        connection.close()

            # ----------------------------------------------------
            # DELETE
            # ----------------------------------------------------

            if delete_product:

                connection = get_connection()

                cursor = connection.cursor()

                try:

                    cursor.execute(
                        """
                        DELETE FROM products
                        WHERE product_id = ?
                        """,
                        (
                            selected_product_id,
                        )
                    )

                    connection.commit()

                    st.success(
                        f"🗑️ '{selected_product}' "
                        "deleted successfully."
                    )

                    st.rerun()

                except Exception as e:

                    connection.rollback()

                    st.error(
                        "Product cannot be deleted because "
                        "it may be linked to sales, purchases, "
                        "or invoices."
                    )

                finally:

                    connection.close()