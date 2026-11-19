import numpy as np
import pandas as pd


def faraday_corrosion_rate(
    i_corr_a_cm2: float,
    atomic_weight_g_mol: float,
    valence_n: int,
    density_g_cm3: float
) -> dict:
    """
    Converts corrosion current density (A/cm^2) to penetration rate (mm/yr and mpy)
    using ASTM G102 Faraday's Law.
    """
    i_corr_ua_cm2 = i_corr_a_cm2 * 1e6
    equivalent_weight = atomic_weight_g_mol / valence_n

    # ASTM G102 constants: K1 = 3.27e-3 (mm*g / uA*cm*yr), K2 = 0.1288 (mpy*g / uA*cm)
    rate_mm_yr = 3.27e-3 * i_corr_ua_cm2 * (equivalent_weight / density_g_cm3)
    rate_mpy = 0.1288 * i_corr_ua_cm2 * (equivalent_weight / density_g_cm3)

    return {
        "i_corr_ua_cm2": round(i_corr_ua_cm2, 3),
        "equivalent_weight": round(equivalent_weight, 2),
        "rate_mm_yr": round(rate_mm_yr, 4),
        "rate_mpy": round(rate_mpy, 3)
    }


def stern_geary_icorr(beta_a_v_dec: float, beta_c_v_dec: float, rp_ohm_cm2: float) -> dict:
    """
    Calculates B (Stern-Geary constant) and I_corr from Polarization Resistance (Rp).
    """
    if rp_ohm_cm2 <= 0:
        raise ValueError("Polarization resistance Rp must be greater than 0.")
    b_volts = (beta_a_v_dec * beta_c_v_dec) / (2.303 * (beta_a_v_dec + beta_c_v_dec))
    i_corr_a_cm2 = b_volts / rp_ohm_cm2
    return {
        "stern_geary_b_mv": round(b_volts * 1000, 2),
        "i_corr_a_cm2": i_corr_a_cm2,
        "i_corr_ua_cm2": round(i_corr_a_cm2 * 1e6, 3)
    }


def analyze_tafel_curve(
    df: pd.DataFrame,
    pot_col: str = "potential_v_sce",
    curr_col: str = "current_density_a_cm2",
    tafel_min_offset_v: float = 0.05,
    tafel_max_offset_v: float = 0.18
) -> dict:
    """
    Extracts E_corr, Beta_a, Beta_c, and I_corr from potentiodynamic polarization data.
    """
    clean_df = df[[pot_col, curr_col]].dropna().copy()
    clean_df = clean_df[clean_df[curr_col] != 0].sort_values(by=pot_col)

    # 1. Estimate E_corr where |current| is minimum
    idx_ecorr = clean_df[curr_col].abs().idxmin()
    e_corr = float(clean_df.loc[idx_ecorr, pot_col])

    clean_df["log_i"] = np.log10(clean_df[curr_col].abs())

    # 2. Cathodic branch (E < E_corr)
    cathodic = clean_df[
        (clean_df[pot_col] <= e_corr - tafel_min_offset_v) &
        (clean_df[pot_col] >= e_corr - tafel_max_offset_v)
    ]
    # 3. Anodic branch (E > E_corr)
    anodic = clean_df[
        (clean_df[pot_col] >= e_corr + tafel_min_offset_v) &
        (clean_df[pot_col] <= e_corr + tafel_max_offset_v)
    ]

    if len(cathodic) < 2 or len(anodic) < 2:
        raise ValueError("Not enough points in Tafel linear region. Adjust offset window.")

    # Linear fit: E = m * log10(|i|) + c  => slope m = beta
    slope_c, intercept_c = np.polyfit(cathodic["log_i"], cathodic[pot_col], 1)
    slope_a, intercept_a = np.polyfit(anodic["log_i"], anodic[pot_col], 1)

    beta_c = abs(float(slope_c))
    beta_a = abs(float(slope_a))

    # Intersection of anodic and cathodic Tafel lines gives log10(I_corr)
    log_i_corr = (intercept_c - intercept_a) / (slope_a - slope_c)
    i_corr_a_cm2 = 10 ** log_i_corr

    return {
        "e_corr_v_sce": round(e_corr, 4),
        "beta_a_v_dec": round(beta_a, 4),
        "beta_c_v_dec": round(beta_c, 4),
        "i_corr_a_cm2": i_corr_a_cm2,
        "i_corr_ua_cm2": round(i_corr_a_cm2 * 1e6, 3),
        "slope_a": slope_a,
        "intercept_a": intercept_a,
        "slope_c": slope_c,
        "intercept_c": intercept_c,
        "processed_df": clean_df
    }