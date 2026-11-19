def evaluate_galvanic_couple(
    metal_a_name: str,
    metal_a_pot_v: float,
    metal_b_name: str,
    metal_b_pot_v: float,
    area_cathode: float = 1.0,
    area_anode: float = 1.0
) -> dict:
    """
    Determines Anode, Cathode, Potential Difference (Delta E),
    Cathode-to-Anode Area Ratio, and Galvanic Corrosion Risk.
    """
    if area_anode <= 0 or area_cathode <= 0:
        raise ValueError("Surface areas must be greater than zero.")

    delta_e = abs(metal_a_pot_v - metal_b_pot_v)

    if metal_a_pot_v < metal_b_pot_v:
        anode, anode_pot = metal_a_name, metal_a_pot_v
        cathode, cathode_pot = metal_b_name, metal_b_pot_v
    elif metal_b_pot_v < metal_a_pot_v:
        anode, anode_pot = metal_b_name, metal_b_pot_v
        cathode, cathode_pot = metal_a_name, metal_a_pot_v
    else:
        return {
            "anode": "None (Identical Potentials)",
            "cathode": "None",
            "delta_e_v": 0.0,
            "area_ratio": round(area_cathode / area_anode, 2),
            "severity": "Negligible",
            "recommendation": "Safe to couple; no galvanic driving force."
        }

    area_ratio = area_cathode / area_anode
    effective_severity_index = delta_e * (area_ratio ** 0.5)

    if delta_e < 0.05:
        severity = "Negligible"
        rec = "Compatible metals; standard joint design is acceptable."
    elif effective_severity_index < 0.25:
        severity = "Low"
        rec = "Minimal galvanic acceleration; monitor in high-conductivity electrolytes."
    elif effective_severity_index < 0.55:
        severity = "Moderate"
        rec = "Use dielectric isolation washers/gaskets or coat the cathode (never only the anode)."
    elif effective_severity_index < 0.90:
        severity = "High"
        rec = "Avoid direct coupling in conductive media; apply full isolation or sacrificial anodes."
    else:
        severity = "Severe / Catastrophic"
        rec = "Unfavorable large cathode-to-anode ratio & high ΔE. Rapid anode perforation expected."

    return {
        "anode": f"{anode} ({anode_pot:+.2f} V)",
        "cathode": f"{cathode} ({cathode_pot:+.2f} V)",
        "delta_e_v": round(delta_e, 3),
        "area_ratio": round(area_ratio, 2),
        "severity": severity,
        "recommendation": rec
    }