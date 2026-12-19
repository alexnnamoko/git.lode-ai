import pytest
from lode.engine.beam import design_beam
from lode.engine.slab import design_one_way_slab
from lode.engine.column import design_short_axially_loaded_column

def test_beam_runs():
    r=design_beam(span_m=4,width_mm=225,overall_depth_mm=450,cover_mm=25,
        link_diameter_mm=8,main_bar_diameter_mm=20,fcu_nmm2=25,fy_nmm2=460,
        dead_load_kn_m=20,imposed_load_kn_m=10)
    assert r["MEd_kNm"]>0 and r["As_required_mm2"]>0

def test_beam_rejects_unsupported_doubly_reinforced_case():
    with pytest.raises(ValueError):
        design_beam(span_m=4,width_mm=150,overall_depth_mm=200,cover_mm=25,
            link_diameter_mm=8,main_bar_diameter_mm=25,fcu_nmm2=20,fy_nmm2=250,
            dead_load_kn_m=200,imposed_load_kn_m=100)

def test_slab_runs():
    r=design_one_way_slab(span_m=3.5,thickness_mm=160,cover_mm=20,
        bar_diameter_mm=10,fcu_nmm2=25,fy_nmm2=460,
        dead_load_kn_m2=4,imposed_load_kn_m2=2)
    assert r["MEd_kNm_per_m"]>0 and r["As_required_mm2"]>0

def test_column_requires_short_column_confirmation():
    with pytest.raises(ValueError):
        design_short_axially_loaded_column(width_mm=300,depth_mm=300,axial_load_kn=800,
            fcu_nmm2=25,fy_nmm2=460,bar_diameter_mm=20,number_of_bars=8)

def test_column_runs_after_confirmation():
    r=design_short_axially_loaded_column(width_mm=300,depth_mm=300,axial_load_kn=800,
        fcu_nmm2=25,fy_nmm2=460,bar_diameter_mm=20,number_of_bars=8,
        confirmed_short_column=True)
    assert r["Nu_capacity_kN"]>0

def test_beam_verifier_recalculates_selected_arithmetic():
    from lode.verification.engine import verify_design_result
    r=design_beam(span_m=4,width_mm=225,overall_depth_mm=450,cover_mm=25,
        link_diameter_mm=8,main_bar_diameter_mm=20,fcu_nmm2=25,fy_nmm2=460,
        dead_load_kn_m=20,imposed_load_kn_m=10)
    v=verify_design_result(r)
    assert v["overall_status"].startswith("PASS")
    assert all(x["status"] == "PASS" for x in v["checks"])
    assert v["not_a_compliance_certificate"] is True

def test_beam_verifier_detects_tampered_moment():
    from lode.verification.engine import verify_design_result
    r=design_beam(span_m=4,width_mm=225,overall_depth_mm=450,cover_mm=25,
        link_diameter_mm=8,main_bar_diameter_mm=20,fcu_nmm2=25,fy_nmm2=460,
        dead_load_kn_m=20,imposed_load_kn_m=10)
    r["MEd_kNm"] += 1
    assert verify_design_result(r)["overall_status"] == "FAIL"

def test_slab_verifier_recalculates_selected_arithmetic():
    from lode.verification.engine import verify_design_result
    r=design_one_way_slab(span_m=3.5,thickness_mm=160,cover_mm=20,
        bar_diameter_mm=10,fcu_nmm2=25,fy_nmm2=460,dead_load_kn_m2=4,imposed_load_kn_m2=2)
    assert verify_design_result(r)["overall_status"].startswith("PASS")

def test_column_verifier_recalculates_axial_expression():
    from lode.verification.engine import verify_design_result
    r=design_short_axially_loaded_column(width_mm=300,depth_mm=300,axial_load_kn=800,
        fcu_nmm2=25,fy_nmm2=460,bar_diameter_mm=20,number_of_bars=8,confirmed_short_column=True)
    assert verify_design_result(r)["overall_status"].startswith("PASS")

def test_beam_rejects_impossible_effective_depth_geometry():
    with pytest.raises(ValueError):
        design_beam(span_m=4,width_mm=225,overall_depth_mm=40,cover_mm=25,
            link_diameter_mm=8,main_bar_diameter_mm=20,fcu_nmm2=25,fy_nmm2=460,
            dead_load_kn_m=20,imposed_load_kn_m=10)


def _phase1_beam_inputs(**overrides):
    values = dict(span_m=4, width_mm=250, overall_depth_mm=600, cover_mm=25,
        link_diameter_mm=8, main_bar_diameter_mm=10, fcu_nmm2=25, fy_nmm2=460,
        dead_load_kn_m=1, imposed_load_kn_m=1)
    values.update(overrides)
    return values


def test_beam_automatically_provides_bs8110_minimum_tension_steel():
    r = design_beam(**_phase1_beam_inputs())
    assert r["As_min_mm2"] == pytest.approx(195.0)
    assert r["As_provided_mm2"] >= r["As_min_mm2"]
    assert r["main_bars_by_area"] == 3  # two 10 mm bars would provide only 157 mm²


def test_beam_rejects_main_steel_above_four_percent_gross_area():
    with pytest.raises(ValueError, match="4% gross section area"):
        design_beam(**_phase1_beam_inputs(width_mm=100, overall_depth_mm=150,
            main_bar_diameter_mm=25, dead_load_kn_m=0.01, imposed_load_kn_m=0.01))


def test_beam_rejects_bars_that_do_not_fit_with_required_clear_spacing():
    with pytest.raises(ValueError, match="do not fit in one layer"):
        design_beam(**_phase1_beam_inputs(width_mm=150, overall_depth_mm=450,
            main_bar_diameter_mm=32))


def test_beam_minimum_links_use_095_fyv_and_do_not_exceed_strength_spacing():
    r = design_beam(**_phase1_beam_inputs(width_mm=450, overall_depth_mm=500,
        main_bar_diameter_mm=20, dead_load_kn_m=20, imposed_load_kn_m=10,
        shear_concrete_capacity_n_mm2=0.5, link_steel_fy_nmm2=460))
    # Two-legged 8 mm links: Av / [0.4*b/(0.95*fyv)] = 244.1 mm.
    assert r["link_spacing_strength_mm"] == pytest.approx(244.1, abs=0.2)
    assert r["recommended_link_spacing_mm"] <= r["link_spacing_strength_mm"]
    assert r["recommended_link_spacing_mm"] < 300
    assert "minimum links" in r["link_design_basis"]


def test_beam_rejects_shear_stress_above_absolute_bs8110_limit():
    with pytest.raises(ValueError, match="exceeds the BS 8110-1:1997 clause 3.4.5.2 limit"):
        design_beam(**_phase1_beam_inputs(span_m=1, width_mm=225,
            overall_depth_mm=400, main_bar_diameter_mm=20,
            dead_load_kn_m=571.5, imposed_load_kn_m=0))


def test_beam_rejects_link_steel_strength_above_460_mpa():
    with pytest.raises(ValueError, match="must not be taken greater than 460"):
        design_beam(**_phase1_beam_inputs(shear_concrete_capacity_n_mm2=0.5,
            link_steel_fy_nmm2=500))


def test_beam_rejects_500_mpa_main_steel_outside_bs8110_workflow():
    with pytest.raises(ValueError, match="between 250 and 460"):
        design_beam(**_phase1_beam_inputs(fy_nmm2=500))


def test_beam_rejects_main_steel_grade_above_bs8110_table_31_high_yield_grade():
    with pytest.raises(ValueError, match="between 250 and 460"):
        design_beam(**_phase1_beam_inputs(fy_nmm2=501))


def test_slab_enforces_minimum_steel_and_main_bar_spacing():
    r = design_one_way_slab(span_m=3.5, thickness_mm=160, cover_mm=20,
        bar_diameter_mm=10, fcu_nmm2=25, fy_nmm2=460,
        dead_load_kn_m2=0.2, imposed_load_kn_m2=0)
    assert r["As_provided_mm2"] >= r["As_min_mm2_per_m"]
    assert r["approx_spacing_mm"] <= r["maximum_main_bar_spacing_mm"]
    assert r["minimum_steel_percent"] == pytest.approx(0.13)


def test_slab_optional_self_weight_added_once():
    r = design_one_way_slab(span_m=3.5, thickness_mm=160, cover_mm=20,
        bar_diameter_mm=10, fcu_nmm2=25, fy_nmm2=460,
        dead_load_kn_m2=2, imposed_load_kn_m2=1, include_self_weight=True)
    assert r["self_weight_added_kN_m2"] == pytest.approx(3.84)
    assert r["Gk_kN_m2"] == pytest.approx(5.84)


def test_slab_prevents_self_weight_double_counting():
    with pytest.raises(ValueError, match="double counting prevented"):
        design_one_way_slab(span_m=3.5, thickness_mm=160, cover_mm=20,
            bar_diameter_mm=10, fcu_nmm2=25, fy_nmm2=460,
            dead_load_kn_m2=5.84, imposed_load_kn_m2=1,
            include_self_weight=True, dead_load_includes_self_weight=True)


def test_beam_uses_supported_grade_460_factor_and_gross_deflection_estimate():
    r=design_beam(**_phase1_beam_inputs(elastic_modulus_gpa=25.0))
    expected=r["M_Nmm"]/(0.95*r["fy_nmm2"]*r["z_mm"])
    assert r["As_required_mm2"] == pytest.approx(expected)
    assert r["immediate_gross_elastic_deflection_mm"] > 0
    assert "SUPPLEMENTARY ESTIMATE ONLY" in r["deflection_assessment"]


def test_beam_support_width_reduces_shear_at_face_and_at_d():
    r=design_beam(**_phase1_beam_inputs(span_m=6,width_mm=300,overall_depth_mm=600,
        cover_mm=25,link_diameter_mm=10,main_bar_diameter_mm=25,fcu_nmm2=30,fy_nmm2=460,
        dead_load_kn_m=40,imposed_load_kn_m=12,support_width_mm=300,
        shear_concrete_capacity_n_mm2=0.56,link_steel_fy_nmm2=250))
    assert r["VEd_kN"] == pytest.approx(214.32,abs=0.2)
    assert r["VEd_at_d_from_support_face_kN"] == pytest.approx(172.8,abs=0.2)
    assert r["recommended_link_spacing_mm"] == 250


def test_beam_support_face_shear_verifies_against_support_geometry():
    from lode.verification.engine import verify_design_result
    r=design_beam(**_phase1_beam_inputs(span_m=6,width_mm=300,overall_depth_mm=600,
        cover_mm=25,link_diameter_mm=10,main_bar_diameter_mm=25,fcu_nmm2=30,fy_nmm2=460,
        dead_load_kn_m=40,imposed_load_kn_m=12,support_width_mm=300,
        shear_concrete_capacity_n_mm2=0.56,link_steel_fy_nmm2=250))
    assert verify_design_result(r)["overall_status"].startswith("PASS")


def test_column_rejects_500_mpa_steel_in_bs8110_workflow():
    with pytest.raises(ValueError, match="between 250 and 460"):
        design_short_axially_loaded_column(width_mm=300,depth_mm=300,axial_load_kn=800,
            fcu_nmm2=25,fy_nmm2=500,bar_diameter_mm=20,number_of_bars=8,
            confirmed_short_column=True)
