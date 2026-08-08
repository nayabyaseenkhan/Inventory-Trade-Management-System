import streamlit as st
import pandas as pd

from database.database import get_connection


def suppliers_page():

    st.title("🚚 Supplier Management")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Add Supplier",
            "View Suppliers",
            "Edit Supplier",
            "Delete Supplier"
        ]
    )

    # =====================================================
    # ADD SUPPLIER
    # =====================================================

    with tab1:

        st.subheader("Add New Supplier")

        with st.form("supplier_form"):

            supplier_name = st.text_input(
                "Supplier Name"
            )

            phone = st.text_input(
                "Phone Number"
            )

            address = st.text_area(
                "Address"
            )

            submitted = st.form_submit_button(
                "➕ Add Supplier"
            )

            if submitted:

                if not supplier_name.strip():

                    st.error(
                        "Supplier name is required."
                    )

                else:

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO suppliers
                        (
                            supplier_name,
                            phone,
                            address
                        )
                        VALUES (?, ?, ?)
                        """,
                        (
                            supplier_name,
                            phone,
                            address
                        )
                    )

                    connection.commit()
                    connection.close()

                    st.success(
                        f"{supplier_name} added successfully!"
                    )


    # =====================================================
    # VIEW SUPPLIERS
    # =====================================================

    with tab2:

        st.subheader("Supplier List")

        connection = get_connection()

        df = pd.read_sql_query(
            """
            SELECT
                supplier_id,
                supplier_name,
                phone,
                address
            FROM suppliers
            ORDER BY supplier_name
            """,
            connection
        )

        connection.close()

        if df.empty:

            st.info(
                "No suppliers found."
            )

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Suppliers",
                len(df)
            )


    # =====================================================
    # EDIT SUPPLIER
    # =====================================================

    with tab3:

        st.subheader("Edit Supplier")

        connection = get_connection()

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

        connection.close()

        if suppliers.empty:

            st.info(
                "No suppliers available to edit."
            )

        else:

            supplier_options = dict(
                zip(
                    suppliers["supplier_name"],
                    suppliers["supplier_id"]
                )
            )

            selected_supplier = st.selectbox(
                "Select Supplier",
                list(supplier_options.keys())
            )

            supplier_id = supplier_options[
                selected_supplier
            ]

            connection = get_connection()

            supplier = pd.read_sql_query(
                """
                SELECT *
                FROM suppliers
                WHERE supplier_id = ?
                """,
                connection,
                params=(supplier_id,)
            )

            connection.close()

            current = supplier.iloc[0]

            with st.form("edit_supplier_form"):

                new_name = st.text_input(
                    "Supplier Name",
                    value=current["supplier_name"]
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
                    "💾 Update Supplier"
                )

                if update:

                    if not new_name.strip():

                        st.error(
                            "Supplier name cannot be empty."
                        )

                    else:

                        connection = get_connection()
                        cursor = connection.cursor()

                        cursor.execute(
                            """
                            UPDATE suppliers
                            SET
                                supplier_name = ?,
                                phone = ?,
                                address = ?
                            WHERE supplier_id = ?
                            """,
                            (
                                new_name,
                                new_phone,
                                new_address,
                                supplier_id
                            )
                        )

                        connection.commit()
                        connection.close()

                        st.success(
                            "Supplier updated successfully!"
                        )


    # =====================================================
    # DELETE SUPPLIER
    # =====================================================

    with tab4:

        st.subheader("Delete Supplier")

        connection = get_connection()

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

        connection.close()

        if suppliers.empty:

            st.info(
                "No suppliers available."
            )

        else:

            supplier_options = dict(
                zip(
                    suppliers["supplier_name"],
                    suppliers["supplier_id"]
                )
            )

            selected_supplier = st.selectbox(
                "Select Supplier",
                list(supplier_options.keys()),
                key="delete_supplier"
            )

            supplier_id = supplier_options[
                selected_supplier
            ]

            st.warning(
                f"You are about to delete: {selected_supplier}"
            )

            confirm = st.checkbox(
                "I understand this action cannot be easily undone."
            )

            if confirm:

                if st.button(
                    "🗑️ Delete Supplier",
                    type="primary"
                ):

                    connection = get_connection()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        DELETE FROM suppliers
                        WHERE supplier_id = ?
                        """,
                        (supplier_id,)
                    )

                    connection.commit()
                    connection.close()

                    st.success(
                        f"{selected_supplier} deleted successfully!"
                    )