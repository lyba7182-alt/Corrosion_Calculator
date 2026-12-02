import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from frontend.home import render_home
from frontend.dashboard import render_dashboard
from pathlib import Path

from calc.weight_loss import calculate_weight_loss_rate
from calc.tafel import analyze_tafel_curve, faraday_corrosion_rate, stern_geary_icorr
from calc.galvanic import evaluate_galvanic_couple

st.set_page_config(
    page_title="Corrosion Engineering Calculator",
    page_icon="⚙️",
    layout="wide"
)
# ==========================================
# CORROTECH PAGE NAVIGATION
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "selected_tool" not in st.session_state:
    st.session_state.selected_tool = None


# Landing Page
if st.session_state.page == "Home":

    render_home()
    st.stop()


# Dashboard
elif st.session_state.page == "Dashboard":

    render_dashboard()
    st.stop()


# Analysis page:
# Existing corrosion calculators will run below.
DATA_DIR = Path(__file__).parent / "data"


@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / filename)


st.title("⚙️ Corrosion Engineering & Tafel Analysis App")
st.caption("ASTM G1 Weight Loss | ASTM G59/G102 Tafel & Polarization | Galvanic Series")

# Load reference tables
materials_df = load_csv("materials.csv")
env_df = load_csv("environment.csv")
galv_series_df = load_csv("galvanic_series.csv")
galv_couples_df = load_csv("galvanic_couples.csv")
weight_loss_df = load_csv("weight_loss.csv")
tafel_sample_df = load_csv("tafel_sample.csv")
electrochem_df = load_csv("electrochemical.csv")

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tafel & Polarization",
    "⚖️ Weight Loss (ASTM G1)",
    "⚡ Galvanic Couple",
    "📊 Datasets Explorer"
])

# ---------------------------------------------------------
# TAB 1: TAFEL & POLARIZATION
# ---------------------------------------------------------
with tab1:
    st.subheader("Potentiodynamic Tafel Extrapolation & Faraday Rate")

    col_left, col_right = st.columns([1, 2])

    with col_left:
        data_source = st.radio(
            "Select Polarization Data Source:",
            ["Sample Tafel Data (tafel_sample.csv)", "Upload Custom CSV"]
        )

        if data_source == "Upload Custom CSV":
            uploaded_file = st.file_uploader("Upload CSV with Potential & Current Density", type=["csv"])
            if uploaded_file is not None:
                df_tafel = pd.read_csv(uploaded_file)
            else:
                st.info("Using sample dataset until a file is uploaded.")
                df_tafel = tafel_sample_df.copy()
        else:
            df_tafel = tafel_sample_df.copy()

        cols = list(df_tafel.columns)
        pot_col = st.selectbox("Potential Column (V)", cols, index=0)
        curr_col = st.selectbox("Current Density Column (A/cm²)", cols, index=min(1, len(cols) - 1))

        selected_mat = st.selectbox("Select Material for Faraday Rate:", materials_df["material"])
        mat_row = materials_df[materials_df["material"] == selected_mat].iloc[0]

        with st.expander("Tafel Fit Offset Window (V)"):
            min_off = st.slider("Min Offset from E_corr (V)", 0.02, 0.12, 0.05, 0.01)
            max_off = st.slider("Max Offset from E_corr (V)", 0.10, 0.30, 0.18, 0.01)

    with col_right:
        try:
            res = analyze_tafel_curve(
                df_tafel,
                pot_col=pot_col,
                curr_col=curr_col,
                tafel_min_offset_v=min_off,
                tafel_max_offset_v=max_off
            )
            rate_res = faraday_corrosion_rate(
                i_corr_a_cm2=res["i_corr_a_cm2"],
                atomic_weight_g_mol=float(mat_row["atomic_weight_g_mol"]),
                valence_n=int(mat_row["valence_n"]),
                density_g_cm3=float(mat_row["density_g_cm3"])
            )

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("E_corr (V vs SCE)", f"{res['e_corr_v_sce']:+.4f} V")
            m2.metric("I_corr (µA/cm²)", f"{res['i_corr_ua_cm2']:.3f}")
            m3.metric("βa / βc (V/dec)", f"{res['beta_a_v_dec']:.3f} / {res['beta_c_v_dec']:.3f}")
            m4.metric("Corrosion Rate", f"{rate_res['rate_mm_yr']:.4f} mm/yr")

            st.caption(f"Equivalent penetration rate: **{rate_res['rate_mpy']:.3f} mpy** | Equivalent Wt: **{rate_res['equivalent_weight']} g/eq**")

            # Plot Semi-log Tafel Curve
            proc = res["processed_df"]
            fig, ax = plt.subplots(figsize=(7.5, 4.2))
            ax.plot(proc["log_i"], proc[pot_col], "o-", markersize=4, label="Experimental Data")

            # Extrapolation lines
            log_i_range = np.linspace(proc["log_i"].min(), proc["log_i"].max(), 100)
            ax.plot(log_i_range, res["slope_a"] * log_i_range + res["intercept_a"], "--", label="Anodic Tafel Fit")
            ax.plot(log_i_range, res["slope_c"] * log_i_range + res["intercept_c"], "--", label="Cathodic Tafel Fit")
            ax.scatter([np.log10(res["i_corr_a_cm2"])], [res["e_corr_v_sce"]], color="red", zorder=5, label="E_corr, I_corr")

            ax.set_xlabel("log10 |Current Density (A/cm²)|")
            ax.set_ylabel("Potential (V vs SCE)")
            ax.set_title(f"Tafel Plot — {selected_mat}")
            ax.grid(True, linestyle=":", alpha=0.6)
            ax.legend()
            st.pyplot(fig)

        except Exception as e:
            st.error(f"Could not fit Tafel lines: {e}")

# ---------------------------------------------------------
# TAB 2: WEIGHT LOSS CALCULATOR
# ---------------------------------------------------------
with tab2:
    st.subheader("ASTM G1 Immersion Weight Loss Calculator")

    c1, c2 = st.columns(2)
    with c1:
        wl_mat = st.selectbox("Material", materials_df["material"], key="wl_mat")
        mrow = materials_df[materials_df["material"] == wl_mat].iloc[0]
        density = st.number_input("Density (g/cm³)", value=float(mrow["density_g_cm3"]), min_value=0.1, step=0.05)
        area = st.number_input("Exposed Surface Area (cm²)", value=25.0, min_value=0.1, step=1.0)
        days = st.number_input("Exposure Time (days)", value=14.0, min_value=0.1, step=1.0)

    with c2:
        w_init = st.number_input("Initial Mass (g)", value=50.420, min_value=0.001, format="%.4f")
        w_final = st.number_input("Final Mass After Cleaning (g)", value=49.810, min_value=0.000, format="%.4f")

        if st.button("Calculate Corrosion Rate", type="primary"):
            try:
                out = calculate_weight_loss_rate(w_init, w_final, area, days, density)
                st.success(f"**Classification:** {out['rating']}")
                r1, r2, r3 = st.columns(3)
                r1.metric("Mass Loss", f"{out['mass_loss_mg']:.2f} mg")
                r2.metric("Corrosion Rate (mm/yr)", f"{out['rate_mm_yr']:.4f}")
                r3.metric("Corrosion Rate (mpy)", f"{out['rate_mpy']:.3f}")
            except ValueError as err:
                st.error(str(err))

    st.markdown("#### Reference Coupon Dataset (`weight_loss.csv`)")
    st.dataframe(weight_loss_df, use_container_width=True)

# ---------------------------------------------------------
# TAB 3: GALVANIC COUPLE EVALUATOR
# ---------------------------------------------------------
with tab3:
    st.subheader("Galvanic Series & Bimetallic Couple Assessment")

    g1, g2, g3 = st.columns(3)
    with g1:
        m_a = st.selectbox("Metal A", galv_series_df["material"], index=36)
        pot_a = float(galv_series_df[galv_series_df["material"] == m_a]["potential_v_sce"].iloc[0])
        st.info(f"Potential A: **{pot_a:+.2f} V vs SCE**")

    with g2:
        m_b = st.selectbox("Metal B", galv_series_df["material"], index=23)
        pot_b = float(galv_series_df[galv_series_df["material"] == m_b]["potential_v_sce"].iloc[0])
        st.info(f"Potential B: **{pot_b:+.2f} V vs SCE**")

    with g3:
        area_c = st.number_input("Cathode Area (cm²)", value=100.0, min_value=0.1)
        area_a = st.number_input("Anode Area (cm²)", value=25.0, min_value=0.1)

    g_res = evaluate_galvanic_couple(m_a, pot_a, m_b, pot_b, area_cathode=area_c, area_anode=area_a)
    gc1, gc2, gc3, gc4 = st.columns(4)
    gc1.metric("Anode (Corrodes)", g_res["anode"])
    gc2.metric("Cathode (Protected)", g_res["cathode"])
    gc3.metric("ΔE (V)", f"{g_res['delta_e_v']:.3f} V")
    gc4.metric("Severity (Ratio)", f"{g_res['severity']} ({g_res['area_ratio']}x)")
    st.warning(f"**Engineering Recommendation:** {g_res['recommendation']}")

    st.markdown("#### Industrial Galvanic Couples Reference (`galvanic_couples.csv`)")
    st.dataframe(galv_couples_df, use_container_width=True)

# ---------------------------------------------------------
# TAB 4: DATASETS EXPLORER
# ---------------------------------------------------------
with tab4:
    st.subheader("Project Datasets Explorer")
    dataset_choice = st.selectbox("Choose Dataset", [
        "materials.csv",
        "environment.csv",
        "galvanic_series.csv",
        "galvanic_couples.csv",
        "weight_loss.csv",
        "tafel_sample.csv",
        "electrochemical.csv"
    ])
    st.dataframe(load_csv(dataset_choice), use_container_width=True)