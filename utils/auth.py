import streamlit as st

from database.database import get_connection


def authenticate(username, password):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            user_id,
            username,
            role
        FROM users
        WHERE username = ?
        AND password = ?
        """,
        (
            username,
            password
        )
    )

    user = cursor.fetchone()

    connection.close()

    return user


def login_page():

    st.title("🔐 Nexora Traders")

    st.subheader(
        "Inventory & Trade Management System"
    )

    st.write("Please login to continue.")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button(
        "Login",
        type="primary"
    ):

        user = authenticate(
            username,
            password
        )

        if user:

            st.session_state.logged_in = True

            st.session_state.user_id = user[0]

            st.session_state.username = user[1]

            st.session_state.role = user[2]

            st.rerun()

        else:

            st.error(
                "Invalid username or password."
            )