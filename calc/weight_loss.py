def calculate_weight_loss_rate(
    initial_mass_g: float,
    final_mass_g: float,
    area_cm2: float,
    exposure_days: float,
    density_g_cm3: float
) -> dict:
    """
    Calculates corrosion rate in mm/yr and mpy according to ASTM G1.
    """
    mass_loss_g = initial_mass_g - final_mass_g
    if mass_loss_g < 0:
        raise ValueError("Final mass cannot be greater than initial mass.")
    if area_cm2 <= 0 or exposure_days <= 0 or density_g_cm3 <= 0:
        raise ValueError("Area, exposure days, and density must be positive values.")

    # ASTM G1 constants when W=grams, A=cm^2, T=hours, D=g/cm^3
    exposure_hours = exposure_days * 24.0
    k_mm_yr = 8.76e4
    k_mpy = 3.45e6

    rate_mm_yr = (k_mm_yr * mass_loss_g) / (area_cm2 * exposure_hours * density_g_cm3)
    rate_mpy = (k_mpy * mass_loss_g) / (area_cm2 * exposure_hours * density_g_cm3)

    return {
        "mass_loss_g": round(mass_loss_g, 5),
        "mass_loss_mg": round(mass_loss_g * 1000, 2),
        "rate_mm_yr": round(rate_mm_yr, 4),
        "rate_mpy": round(rate_mpy, 3),
        "rating": classify_corrosion_resistance(rate_mm_yr)
    }


def classify_corrosion_resistance(rate_mm_yr: float) -> str:
    """
    Fontana corrosion resistance classification based on mm/yr.
    """
    if rate_mm_yr < 0.02:
        return "Outstanding (< 0.02 mm/yr)"
    elif rate_mm_yr < 0.1:
        return "Excellent (0.02 - 0.1 mm/yr)"
    elif rate_mm_yr < 0.5:
        return "Good (0.1 - 0.5 mm/yr)"
    elif rate_mm_yr < 1.0:
        return "Fair (0.5 - 1.0 mm/yr)"
    elif rate_mm_yr < 5.0:
        return "Poor (1.0 - 5.0 mm/yr)"
    else:
        return "Unacceptable (> 5.0 mm/yr)"