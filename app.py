import streamlit as st

from database.database import initialize_database
from database.seed_data import seed_demo_data

from utils.auth import login_page
from utils.style import apply_custom_css

from modules.products import products_page
from modules.suppliers import suppliers_page
from modules.purchases import purchases_page
from modules.customers import customers_page
from modules.sales import sales_page
from modules.inventory import inventory_page
from modules.billing import billing_page
from modules.dashboard import dashboard_page
from modules.reports import reports_page


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Nexora Traders",
    page_icon="📦",
    layout="wide"
)


# ============================================================
# INITIALIZE DATABASE
# ============================================================

initialize_database()


# ============================================================
# CUSTOM CSS
# ============================================================

apply_custom_css()


# ============================================================
# SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:

    st.session_state.logged_in = False


# ============================================================
# LOGIN
# ============================================================

if not st.session_state.logged_in:

    login_page()

    st.stop()


# ============================================================
# SIDEBAR HEADER
# ============================================================

st.sidebar.title("📦 NEXORA TRADERS")

st.sidebar.caption(
    "Inventory & Trade Management System"
)


# ============================================================
# USER INFORMATION
# ============================================================

st.sidebar.write(
    f"👤 User: {st.session_state.username}"
)

st.sidebar.write(
    f"🔐 Role: {st.session_state.role}"
)

# ============================================================
# DEMO DATA
# ============================================================

if st.session_state.role == "Admin":

    st.sidebar.divider()

    if st.sidebar.button(
        "🌱 Load Demo Data",
        use_container_width=True
    ):

        loaded = seed_demo_data()

        if loaded:

            st.sidebar.success(
                "Demo data loaded!"
            )

            st.rerun()

        else:

            st.sidebar.info(
                "Demo data already exists."
            )

# ============================================================
# LOGOUT
# ============================================================

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    st.session_state.clear()

    st.rerun()


st.sidebar.divider()


# ============================================================
# ROLE-BASED NAVIGATION
# ============================================================

role = st.session_state.role


if role == "Admin":

    menu_options = [
        "Dashboard",
        "Products",
        "Suppliers",
        "Customers",
        "Purchases",
        "Sales",
        "Inventory",
        "Billing",
        "Reports"
    ]


elif role == "Manager":

    menu_options = [
        "Dashboard",
        "Products",
        "Customers",
        "Purchases",
        "Sales",
        "Inventory",
        "Billing",
        "Reports"
    ]


else:

    menu_options = [
        "Dashboard",
        "Customers",
        "Sales",
        "Billing"
    ]


# ============================================================
# NAVIGATION MENU
# ============================================================

menu = st.sidebar.selectbox(
    "📋 Navigation",
    menu_options
)


# ============================================================
# PAGE ROUTING
# ============================================================

if menu == "Dashboard":

    dashboard_page()


elif menu == "Products":

    products_page()


elif menu == "Suppliers":

    suppliers_page()


elif menu == "Customers":

    customers_page()


elif menu == "Purchases":

    purchases_page()


elif menu == "Sales":

    sales_page()


elif menu == "Inventory":

    inventory_page()


elif menu == "Billing":

    billing_page()


elif menu == "Reports":

    reports_page()