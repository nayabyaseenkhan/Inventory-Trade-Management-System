import streamlit as st
import pandas as pd

from database.database import get_connection


def customers_page():

    st.title("👥 Customer Management")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Add Customer",
            "View Customers",
            "Edit Customer",
            "Delete Customer"
        ]
    )

    # =====================================================
    # ADD CUSTOMER
    # =====================================================

    with tab1:

        st.subheader("Add New Customer")

        with st.form("customer_form"):

            customer_name = st.text_input(
                "Customer Name"
            )

            phone = st.text_input(
                "Phone Number"
            )

            address = st.text_area(
                "Address"
            )

            submitted = st.form_submit_button(
                "➕ Add Customer"
            )

            if submitted:

                if not customer_name.strip():

                    st.error(
                        "Customer name is required."
                    )

                else:

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO customers
                        (
                            customer_name,
                            phone,
                            address
                        )
                        VALUES (?, ?, ?)
                        """,
                        (
                            customer_name,
                            phone,
                            address
                        )
                    )

                    connection.commit()
                    connection.close()

                    st.success(
                        f"{customer_name} added successfully!"
                    )


    # =====================================================
    # VIEW CUSTOMERS
    # =====================================================

    with tab2:

        st.subheader("Customer List")

        connection = get_connection()

        df = pd.read_sql_query(
            """
            SELECT
                customer_id,
                customer_name,
                phone,
                address
            FROM customers
            ORDER BY customer_name
            """,
            connection
        )

        connection.close()

        if df.empty:

            st.info(
                "No customers found."
            )

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Customers",
                len(df)
            )


    # =====================================================
    # EDIT CUSTOMER
    # =====================================================

    with tab3:

        st.subheader("Edit Customer")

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

        connection.close()

        if customers.empty:

            st.info(
                "No customers available to edit."
            )

        else:

            customer_options = dict(
                zip(
                    customers["customer_name"],
                    customers["customer_id"]
                )
            )

            selected_customer = st.selectbox(
                "Select Customer",
                list(customer_options.keys())
            )

            customer_id = customer_options[
                selected_customer
            ]

            connection = get_connection()

            customer = pd.read_sql_query(
                """
                SELECT *
                FROM customers
                WHERE customer_id = ?
                """,
                connection,
                params=(customer_id,)
            )

            connection.close()

            current = customer.iloc[0]

            with st.form("edit_customer_form"):

                new_name = st.text_input(
                    "Customer Name",
                    value=current["customer_name"]
                )

                new_phone = st.text_input(
                    "Phone Number",
                    value=current["phone"] or ""
                )

                new_address = st.text_area(
                    "Address",
                    value=current["address"] or ""
                )

                update = st.form_submit_button(
                    "💾 Update Customer"
                )

                if update:

                    if not new_name.strip():

                        st.error(
                            "Customer name cannot be empty."
                        )

                    else:

                        connection = get_connection()
                        cursor = connection.cursor()

                        cursor.execute(
                            """
                            UPDATE customers
                            SET
                                customer_name = ?,
                                phone = ?,
                                address = ?
                            WHERE customer_id = ?
                            """,
                            (
                                new_name,
                                new_phone,
                                new_address,
                                customer_id
                            )
                        )

                        connection.commit()
                        connection.close()

                        st.success(
                            "Customer updated successfully!"
                        )


    # =====================================================
    # DELETE CUSTOMER
    # =====================================================

    with tab4:

        st.subheader("Delete Customer")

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

        connection.close()

        if customers.empty:

            st.info(
                "No customers available."
            )

        else:

            customer_options = dict(
                zip(
                    customers["customer_name"],
                    customers["customer_id"]
                )
            )

            selected_customer = st.selectbox(
                "Select Customer to Delete",
                list(customer_options.keys()),
                key="delete_customer"
            )

            customer_id = customer_options[
                selected_customer
            ]

            st.warning(
                f"You are about to delete: {selected_customer}"
            )

            confirm = st.checkbox(
                "I understand this action cannot be easily undone."
            )

            if confirm:

                if st.button(
                    "🗑️ Delete Customer",
                    type="primary"
                ):

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        DELETE FROM customers
                        WHERE customer_id = ?
                        """,
                        (customer_id,)
                    )

                    connection.commit()
                    connection.close()

                    st.success(
                        f"{selected_customer} deleted successfully!"
                    )