import pytest
from lode.engine.beam import design_beam
from benchmarks.serviceability_benchmarks import reference_calculation, run as run_serviceability_benchmark


def base_inputs(**overrides):
    values = dict(
        span_m=6.0, width_mm=300, overall_depth_mm=600, cover_mm=25,
        link_diameter_mm=10, main_bar_diameter_mm=25, fcu_nmm2=30,
        fy_nmm2=460, dead_load_kn_m=40, imposed_load_kn_m=12,
        support_width_mm=300, shear_concrete_capacity_n_mm2=0.56,
        link_steel_fy_nmm2=250, normal_exposure=True,
    )
    values.update(overrides)
    return values


def test_serviceability_independent_benchmark_matches_published_formula_fixture():
    result = run_serviceability_benchmark()
    assert result["status"] == "PASS"
    assert max(result["absolute_differences"].values()) < 1e-9
    assert result["atlas"]["deflection"]["status"] == "PASS"
    assert result["atlas"]["crack_control"]["status"] == "PASS"


def test_serviceability_reference_values_are_reproducible():
    r = reference_calculation()
    assert r["effective_depth_mm"] == pytest.approx(552.5)
    assert r["service_steel_stress_N_mm2"] == pytest.approx(261.733666101154)
    assert r["allowable_span_depth_ratio"] == pytest.approx(18.80755675942291)
    assert r["actual_span_depth_ratio"] == pytest.approx(10.85972850678733)
    assert r["maximum_crack_control_spacing_mm"] == pytest.approx(179.57185523789514)


def test_high_creep_trigger_requires_engineer_selected_reduction():
    r = design_beam(**base_inputs(creep_coefficient=3.1))
    assert r["serviceability"]["deflection_check"]["status"] == "NOT_CHECKED"
    assert "engineer must specify" in r["serviceability"]["deflection_check"]["creep_shrinkage_note"]


def test_high_creep_with_entered_reduction_is_explicitly_applied():
    r = design_beam(**base_inputs(creep_coefficient=3.1, adverse_reduction_pct=10.0))
    dc = r["serviceability"]["deflection_check"]
    assert dc["status"] == "PASS"
    assert dc["creep_shrinkage_factor"] == pytest.approx(0.9)
    assert "engineer-entered 10.0%" in dc["creep_shrinkage_note"]


def test_high_shrinkage_strain_triggers_review():
    r = design_beam(**base_inputs(free_shrinkage_strain=0.0008))
    assert r["serviceability"]["deflection_check"]["status"] == "NOT_CHECKED"


def test_long_span_adjustment_is_applied_when_required():
    r = design_beam(**base_inputs(span_m=12.0, dead_load_kn_m=5, imposed_load_kn_m=2, limit_post_construction_deflection=True))
    dc = r["serviceability"]["deflection_check"]
    assert dc["long_span_factor"] == pytest.approx(10.0 / 12.0)
    assert "Applied 10/span" in dc["long_span_note"]


def test_long_span_without_user_decision_is_not_checked():
    r = design_beam(**base_inputs(span_m=12.0, dead_load_kn_m=5, imposed_load_kn_m=2, limit_post_construction_deflection=None))
    assert r["serviceability"]["deflection_check"]["status"] == "NOT_CHECKED"


def test_excessive_tension_bar_spacing_fails_crack_control():
    r = design_beam(**base_inputs(width_mm=1000))
    assert r["serviceability"]["crack_control_check"]["status"] == "FAIL"
    assert r["serviceability_status"] == "FAIL"


def test_non_normal_exposure_does_not_claim_spacing_rule_pass():
    r = design_beam(**base_inputs(normal_exposure=False))
    assert r["serviceability"]["crack_control_check"]["status"] == "NOT_CHECKED"


def test_compression_reinforcement_factor_matches_table_311_equation():
    r0 = design_beam(**base_inputs(compression_steel_area_mm2=0))
    r1 = design_beam(**base_inputs(compression_steel_area_mm2=500))
    f0 = r0["serviceability"]["deflection_check"]["compression_reinforcement_factor"]
    f1 = r1["serviceability"]["deflection_check"]["compression_reinforcement_factor"]
    assert f0 == pytest.approx(1.0)
    assert f1 > f0


def test_beam_crack_spacing_route_is_not_restricted_by_50mm_slab_cover_limit():
    r = design_beam(**base_inputs(width_mm=400, cover_mm=55))
    assert r["serviceability"]["crack_control_check"]["status"] == "PASS"
