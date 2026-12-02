from textwrap import dedent
import streamlit as st
from pathlib import Path


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

CSS_FILE = BASE_DIR / "frontend" / "style.css"


# Load CSS
def load_css():

    if CSS_FILE.exists():

        with open(CSS_FILE, "r", encoding="utf-8") as file:

            css = file.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )


# Application logo
def render_logo():

    st.markdown(
        """
        <div class="logo">
            ⚡ CORROTECH
        </div>
        """,
        unsafe_allow_html=True
    )


# Section heading
def section_heading(title, subtitle=""):

    st.markdown(
        f"""
        <h2>{title}</h2>
        <p>{subtitle}</p>
        """,
        unsafe_allow_html=True
    )


# Analysis card
def tool_card(icon, title, description):
    card_html = dedent(f"""
    <div class="tool-card">
        <div class="tool-icon">{icon}</div>
        <h3>{title}</h3>
        <p>{description}</p>
    </div>
    """)

    st.markdown(card_html, unsafe_allow_html=True)

# Footer
def render_footer():
    footer_html = """
<div class="footer">
    <b>⚡ CORROTECH</b>
    <p>Advanced Corrosion Analysis Platform</p>
    <p>Materials Engineering | Corrosion Science</p>
    <small>© 2026 CorroTech. All Rights Reserved.</small>
</div>
"""
    st.markdown(footer_html, unsafe_allow_html=True)