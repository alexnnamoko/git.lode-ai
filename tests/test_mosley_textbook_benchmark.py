import pytest
from benchmarks.mosley_example_7_6_7_7 import run


def test_mosley_example_7_6_7_7_grade_460_flexure_factor_is_reconciled():
    result = run()
    assert result["textbook_flexure_reference"]["MEd_kNm"] == 338.0
    assert result["atlas_current_result"]["flexural_steel_stress_factor"] == 0.95
    assert result["status"].startswith("PASS_WITH_LIMITATIONS")
    assert result["flexural_area_relative_error_percent"] < 3.0
    assert any("Grade 460" in finding for finding in result["findings"])
    assert result["textbook_shear_reference"]["link_strength_factor"] == 0.95
    assert result["atlas_current_result"]["VEd_at_d_from_support_face_kN"] == pytest.approx(173.0, abs=0.5)
