
import streamlit as st

from frontend.components import (
    load_css,
    render_logo,
    section_heading,
    tool_card,
    render_footer
)



def render_team_section():

    section_heading(
        "Meet Our Team",
        "The people contributing to the development of CorroTech."
    )

    team = [
        {
            "name": "Laiba Naeem",
            "role": "Project Lead & Full-Stack Developer",
            "icon": "💻"
        },
        {
            "name": "Muhammad Anas",
            "role": "Documentation",
            "icon": "📄"
        },
        {
            "name": "Ayesha",
            "role": "Presentation",
            "icon": "📊"
        },
        {
            "name": "Iram",
            "role": "Team Member",
            "icon": "👩‍🔬"
        },
        {
            "name": "Ibrahim",
            "role": "Team Member",
            "icon": "👨‍🔬"
        }
    ]

    columns = st.columns(3)

    for index, member in enumerate(team):

        with columns[index % 3]:

            card_html = f"""
            <div style="
                background-color: #10243D;
                border: 1px solid #1E3A5F;
                border-radius: 14px;
                padding: 25px 15px;
                text-align: center;
                min-height: 155px;
                margin-bottom: 18px;
            ">

                <div style="font-size: 32px;">
                    {member['icon']}
                </div>

                <h3 style="
                    color: #F1F5F9;
                    font-size: 19px;
                    margin: 12px 0 8px 0;
                ">
                    {member['name']}
                </h3>

                <p style="
                    color: #38BDF8;
                    font-size: 14px;
                    margin: 0;
                ">
                    {member['role']}
                </p>

            </div>
            """

            st.html(card_html)

def render_home():

    # Load design
    load_css()

    # Navigation
    col1, col2 = st.columns([3, 2])

    with col1:
        render_logo()

    with col2:
        nav1, nav2, nav3 = st.columns(3)

        with nav1:
            if st.button("Home", use_container_width=True):
                st.session_state.page = "Home"
                st.rerun()

        with nav2:
            if st.button("Dashboard", use_container_width=True):
                st.session_state.page = "Dashboard"
                st.rerun()

        with nav3:
            if st.button("Analysis", use_container_width=True):
                st.session_state.page = "Analysis"
                st.rerun()

    st.divider()

    # Hero section
    hero_html = """
    <div class="hero">
        <p class="accent">MATERIALS ENGINEERING SOFTWARE</p>
        <h1>Advanced Corrosion
            <span style="color:#38BDF8;">Analysis Platform.</span>
        </h1>
        <p>
            Analyze corrosion behavior, evaluate material
            performance and visualize electrochemical data
            through one integrated engineering platform.
        </p>
    </div>
    """

    st.html(hero_html)

    # Explore button
    if st.button("Explore Analysis Tools →"):
        st.session_state.page = "Analysis"
        st.rerun()

    st.write("")

    # Analysis tools
    section_heading(
        "Our Analysis Tools",
        "Explore our corrosion assessment and electrochemical analysis modules."
    )

    col1, col2 = st.columns(2)

    with col1:
        tool_card(
            "⚖️",
            "Weight Loss Analysis",
            "Calculate material loss and corrosion rate using weight loss measurements."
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
            "Analyze polarization curves and determine corrosion parameters."
        )

        st.write("")

        tool_card(
            "⚡",
            "Galvanic Corrosion",
            "Evaluate galvanic couples and electrode potential differences."
        )

    st.write("")

    # About section
    section_heading(
        "About CorroTech",
        "An integrated platform for corrosion analysis and materials evaluation."
    )

    st.write(
        "CorroTech is designed to simplify corrosion assessment "
        "through scientific calculations, material databases, "
        "electrochemical analysis and interactive visualization. "
        "Our goal is to provide an accessible engineering tool "
        "for students, researchers and materials professionals."
    )

    st.write("")

    # Meet Our Team
    render_team_section()

    st.write("")

    # Footer
    render_footer()
