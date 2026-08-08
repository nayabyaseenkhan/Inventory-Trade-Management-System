import streamlit as st
import pandas as pd

from database.database import get_connection


def reports_page():

    st.title("📊 Reports & Analytics")

    st.caption(
        "Business performance, sales, purchases and inventory analysis"
    )

    # =====================================================
    # DATE FILTER
    # =====================================================

    st.subheader("📅 Report Period")

    col1, col2 = st.columns(2)

    with col1:

        start_date = st.date_input(
            "From Date"
        )

    with col2:

        end_date = st.date_input(
            "To Date"
        )

    if start_date > end_date:

        st.error(
            "From Date cannot be after To Date."
        )

        return

    start = start_date.strftime("%Y-%m-%d")
    end = end_date.strftime("%Y-%m-%d")

    # =====================================================
    # LOAD DATA
    # =====================================================

    connection = get_connection()

    sales = pd.read_sql_query(
        """
        SELECT
            s.sale_id,
            s.sale_date,
            c.customer_name,
            p.product_name,
            p.purchase_price,
            s.quantity,
            s.selling_price,

            (
                s.quantity * s.selling_price
            ) AS revenue,

            (
                s.quantity * p.purchase_price
            ) AS cost,

            (
                (s.quantity * s.selling_price)
                -
                (s.quantity * p.purchase_price)
            ) AS gross_profit

        FROM sales s

        LEFT JOIN customers c
            ON s.customer_id = c.customer_id

        INNER JOIN products p
            ON s.product_id = p.product_id

        WHERE s.sale_date BETWEEN ? AND ?

        ORDER BY s.sale_date DESC
        """,
        connection,
        params=(start, end)
    )

    purchases = pd.read_sql_query(
        """
        SELECT
            pu.purchase_id,
            pu.purchase_date,
            s.supplier_name,
            p.product_name,
            pu.quantity,
            pu.purchase_price,

            (
                pu.quantity * pu.purchase_price
            ) AS purchase_value

        FROM purchases pu

        LEFT JOIN suppliers s
            ON pu.supplier_id = s.supplier_id

        INNER JOIN products p
            ON pu.product_id = p.product_id

        WHERE pu.purchase_date BETWEEN ? AND ?

        ORDER BY pu.purchase_date DESC
        """,
        connection,
        params=(start, end)
    )

    # =====================================================
    # INVENTORY
    # =====================================================

    inventory = pd.read_sql_query(
        """
        SELECT
            product_name,
            category,
            stock_quantity,
            minimum_stock,
            purchase_price,
            selling_price,

            (
                stock_quantity * purchase_price
            ) AS stock_value

        FROM products

        ORDER BY stock_quantity ASC
        """,
        connection
    )

    connection.close()

    # =====================================================
    # KPI CALCULATIONS
    # =====================================================

    total_revenue = (
        sales["revenue"].sum()
        if not sales.empty
        else 0
    )

    total_cost = (
        sales["cost"].sum()
        if not sales.empty
        else 0
    )

    gross_profit = (
        sales["gross_profit"].sum()
        if not sales.empty
        else 0
    )

    total_units_sold = (
        sales["quantity"].sum()
        if not sales.empty
        else 0
    )

    total_purchase_value = (
        purchases["purchase_value"].sum()
        if not purchases.empty
        else 0
    )

    total_inventory_value = (
        inventory["stock_value"].sum()
        if not inventory.empty
        else 0
    )

    # =====================================================
    # BUSINESS SUMMARY
    # =====================================================

    st.subheader("📌 Business Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "💰 Revenue",
            f"₹{total_revenue:,.2f}"
        )

    with col2:

        st.metric(
            "📦 COGS",
            f"₹{total_cost:,.2f}"
        )

    with col3:

        st.metric(
            "💹 Gross Profit",
            f"₹{gross_profit:,.2f}"
        )

    with col4:

        st.metric(
            "📦 Units Sold",
            int(total_units_sold)
        )

    # =====================================================
    # SECONDARY KPIs
    # =====================================================

    if total_revenue > 0:

        profit_margin = (
            gross_profit / total_revenue
        ) * 100

    else:

        profit_margin = 0

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "📈 Gross Profit Margin",
            f"{profit_margin:.2f}%"
        )

    with col2:

        st.metric(
            "🛒 Purchase Value",
            f"₹{total_purchase_value:,.2f}"
        )

    with col3:

        st.metric(
            "🏪 Current Inventory Value",
            f"₹{total_inventory_value:,.2f}"
        )

    st.caption(
        "Gross profit is estimated using the purchase price "
        "currently stored for each product."
    )

    st.divider()

    # =====================================================
    # SALES TREND
    # =====================================================

    st.subheader("📈 Sales Trend")

    if sales.empty:

        st.info(
            "No sales found for the selected period."
        )

    else:

        sales_chart = sales.copy()

        sales_chart["sale_date"] = pd.to_datetime(
            sales_chart["sale_date"]
        )

        daily_sales = (
            sales_chart
            .groupby("sale_date")["revenue"]
            .sum()
            .reset_index()
        )

        daily_sales = daily_sales.set_index(
            "sale_date"
        )

        st.line_chart(
            daily_sales["revenue"]
        )

    st.divider()

    # =====================================================
    # TOP SELLING PRODUCTS
    # =====================================================

    st.subheader("🏆 Top-Selling Products")

    if sales.empty:

        st.info(
            "No product sales found for the selected period."
        )

    else:

        top_products = (
            sales
            .groupby("product_name")
            .agg(
                units_sold=(
                    "quantity",
                    "sum"
                ),
                revenue=(
                    "revenue",
                    "sum"
                ),
                gross_profit=(
                    "gross_profit",
                    "sum"
                )
            )
            .sort_values(
                "units_sold",
                ascending=False
            )
            .reset_index()
        )

        top_products = top_products.rename(
            columns={
                "product_name": "Product",
                "units_sold": "Units Sold",
                "revenue": "Revenue",
                "gross_profit": "Gross Profit"
            }
        )

        st.dataframe(
            top_products,
            use_container_width=True,
            hide_index=True
        )

        chart_data = (
            top_products
            .set_index("Product")["Units Sold"]
        )

        st.bar_chart(
            chart_data
        )

    st.divider()

    # =====================================================
    # SUPPLIER PURCHASE ANALYSIS
    # =====================================================

    st.subheader("🛒 Supplier Purchase Analysis")

    if purchases.empty:

        st.info(
            "No purchases found for the selected period."
        )

    else:

        supplier_analysis = (
            purchases
            .groupby("supplier_name")
            .agg(
                purchase_value=(
                    "purchase_value",
                    "sum"
                ),
                quantity=(
                    "quantity",
                    "sum"
                )
            )
            .sort_values(
                "purchase_value",
                ascending=False
            )
            .reset_index()
        )

        supplier_analysis = (
            supplier_analysis.rename(
                columns={
                    "supplier_name": "Supplier",
                    "purchase_value": "Purchase Value",
                    "quantity": "Quantity"
                }
            )
        )

        st.dataframe(
            supplier_analysis,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =====================================================
    # INVENTORY REPORT
    # =====================================================

    st.subheader("📦 Inventory Report")

    if inventory.empty:

        st.info(
            "No inventory records available."
        )

    else:

        inventory_display = inventory.copy()

        inventory_display["Stock Status"] = (
            inventory_display.apply(
                lambda row:
                "Low Stock"
                if row["stock_quantity"]
                <= row["minimum_stock"]
                else "Available",
                axis=1
            )
        )

        inventory_display = inventory_display[
            [
                "product_name",
                "category",
                "stock_quantity",
                "minimum_stock",
                "purchase_price",
                "selling_price",
                "stock_value",
                "Stock Status"
            ]
        ]

        inventory_display = (
            inventory_display.rename(
                columns={
                    "product_name": "Product",
                    "category": "Category",
                    "stock_quantity": "Current Stock",
                    "minimum_stock": "Minimum Stock",
                    "purchase_price": "Purchase Price",
                    "selling_price": "Selling Price",
                    "stock_value": "Stock Value"
                }
            )
        )

        st.dataframe(
            inventory_display,
            use_container_width=True,
            hide_index=True
        )

        inventory_csv = (
            inventory_display.to_csv(
                index=False
            )
        )

        st.download_button(
            "📥 Download Inventory Report",
            data=inventory_csv,
            file_name="inventory_report.csv",
            mime="text/csv"
        )

    st.divider()

    # =====================================================
    # SALES DETAILS
    # =====================================================

    st.subheader("💰 Sales Details")

    if sales.empty:

        st.info(
            "No sales records found."
        )

    else:

        sales_display = sales[
            [
                "sale_id",
                "sale_date",
                "customer_name",
                "product_name",
                "quantity",
                "selling_price",
                "revenue",
                "gross_profit"
            ]
        ].copy()

        sales_display = sales_display.rename(
            columns={
                "sale_id": "Sale ID",
                "sale_date": "Date",
                "customer_name": "Customer",
                "product_name": "Product",
                "quantity": "Quantity",
                "selling_price": "Selling Price",
                "revenue": "Revenue",
                "gross_profit": "Gross Profit"
            }
        )

        st.dataframe(
            sales_display,
            use_container_width=True,
            hide_index=True
        )

        sales_csv = (
            sales_display.to_csv(
                index=False
            )
        )

        st.download_button(
            "📥 Download Sales Report",
            data=sales_csv,
            file_name="sales_report.csv",
            mime="text/csv"
        )

    st.divider()

    # =====================================================
    # PURCHASE DETAILS
    # =====================================================

    st.subheader("🛒 Purchase Details")

    if purchases.empty:

        st.info(
            "No purchase records found."
        )

    else:

        purchase_display = purchases[
            [
                "purchase_id",
                "purchase_date",
                "supplier_name",
                "product_name",
                "quantity",
                "purchase_price",
                "purchase_value"
            ]
        ].copy()

        purchase_display = (
            purchase_display.rename(
                columns={
                    "purchase_id": "Purchase ID",
                    "purchase_date": "Date",
                    "supplier_name": "Supplier",
                    "product_name": "Product",
                    "quantity": "Quantity",
                    "purchase_price": "Purchase Price",
                    "purchase_value": "Purchase Value"
                }
            )
        )

        st.dataframe(
            purchase_display,
            use_container_width=True,
            hide_index=True
        )

        purchase_csv = (
            purchase_display.to_csv(
                index=False
            )
        )

        st.download_button(
            "📥 Download Purchase Report",
            data=purchase_csv,
            file_name="purchase_report.csv",
            mime="text/csv"
        )

    # =====================================================
    # REPORT NOTE
    # =====================================================

    st.divider()

    st.caption(
        f"Report period: {start_date.strftime('%d-%m-%Y')} "
        f"to {end_date.strftime('%d-%m-%Y')}"
    )