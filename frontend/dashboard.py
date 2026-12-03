

import streamlit as st

from frontend.components import (
    load_css,
    render_logo,
    section_heading,
    tool_card,
    render_footer
)


def render_dashboard():

    # Load design
    load_css()

    # Sidebar navigation
    with st.sidebar:
        render_logo()
        st.divider()

        st.subheader("Navigation")

        if st.button("Home", use_container_width=True):
            st.session_state.page = "Home"
            st.rerun()

        if st.button("Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()

        if st.button("Analysis Workspace", use_container_width=True):
            st.session_state.page = "Analysis"
            st.rerun()

        st.divider()
        st.subheader("Analysis Modules")

        if st.button("Weight Loss", use_container_width=True):
            st.session_state.page = "Analysis"
            st.rerun()

        if st.button("Tafel Analysis", use_container_width=True):
            st.session_state.page = "Analysis"
            st.rerun()

        if st.button("LPR Analysis", use_container_width=True):
            st.session_state.page = "Analysis"
            st.rerun()

        if st.button("Galvanic Corrosion", use_container_width=True):
            st.session_state.page = "Analysis"
            st.rerun()

    # Main dashboard
    render_logo()

    st.title("Engineering Dashboard")
    st.caption(
        "Welcome to your Corrosion Analysis Workspace."
    )

    st.divider()

    # Overview metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Analysis Tools", "04")

    with col2:
        st.metric("Material Database", "Available")

    with col3:
        st.metric("Platform Status", "Active")

    st.write("")

    # Analysis modules
    section_heading(
        "Analysis Modules",
        "Select a module to explore corrosion assessment tools."
    )

    col1, col2 = st.columns(2)

    with col1:
        tool_card(
            "⚖️",
            "Weight Loss Analysis",
            "Calculate corrosion rate using weight loss measurements."
        )

        st.write("")

        tool_card(
            "📈",
            "LPR Analysis",
            "Evaluate polarization resistance and corrosion behavior."
        )

    with col2:
        tool_card(
            "📊",
            "Tafel Analysis",
            "Analyze electrochemical polarization curves."
        )

        st.write("")

        tool_card(
            "⚡",
            "Galvanic Corrosion",
            "Evaluate galvanic couples between different metals."
        )

    st.write("")

    st.info(
        "Select Analysis Workspace to access the existing "
        "corrosion calculation interface."
    )

    render_footer()
