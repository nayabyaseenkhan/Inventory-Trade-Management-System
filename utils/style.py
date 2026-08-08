import streamlit as st


def apply_custom_css():

    st.markdown(
        """
        <style>

        .main-title {
            font-size: 32px;
            font-weight: 700;
            margin-bottom: 10px;
        }

        .section-title {
            font-size: 24px;
            font-weight: 600;
            margin-top: 20px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )