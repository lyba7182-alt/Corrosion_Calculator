import pytest
from calc.weight_loss import calculate_weight_loss_rate, classify_corrosion_resistance
from calc.tafel import faraday_corrosion_rate, stern_geary_icorr
from calc.galvanic import evaluate_galvanic_couple


def test_weight_loss_calculation():
    # Carbon steel (density 7.87 g/cm^3), 0.5 g loss, 25 cm^2, 14 days
    result = calculate_weight_loss_rate(
        initial_mass_g=50.50,
        final_mass_g=50.00,
        area_cm2=25.0,
        exposure_days=14,
        density_g_cm3=7.87
    )
    assert result["mass_loss_g"] == 0.5
    assert result["rate_mm_yr"] > 0
    assert result["rate_mpy"] > 0


def test_negative_mass_loss_raises():
    with pytest.raises(ValueError):
        calculate_weight_loss_rate(49.0, 50.0, 25.0, 14, 7.87)


def test_corrosion_classification():
    assert "Outstanding" in classify_corrosion_resistance(0.01)
    assert "Severe" in classify_corrosion_resistance(6.0) or "Unacceptable" in classify_corrosion_resistance(6.0)


def test_faraday_and_stern_geary():
    sg = stern_geary_icorr(0.08, 0.12, 500.0)
    assert sg["i_corr_a_cm2"] > 0
    rate = faraday_corrosion_rate(sg["i_corr_a_cm2"], 55.85, 2, 7.87)
    assert rate["rate_mm_yr"] > 0


def test_galvanic_couple():
    res = evaluate_galvanic_couple("Zinc", -1.03, "Carbon Steel", -0.68, area_cathode=4.0, area_anode=1.0)
    assert "Zinc" in res["anode"]
    assert "Carbon Steel" in res["cathode"]
    assert res["delta_e_v"] == 0.35