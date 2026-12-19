"""Preliminary BS 8110 one-way slab strip calculations.

The module is deliberately limited to a simply-supported 1 m strip under UDL.
Reinforcement limits and self-weight options are transparent screening inputs;
verify values against the licensed standard and project specification.
"""
import math
from .common import require_positive, flexural_steel_area, bar_area


def _minimum_steel_percent(fy_nmm2):
    """Interpolate Table 3.25 endpoint values (250: 0.24%, 460: 0.13%).

    This BS 8110 workflow is restricted to reinforcement fy ≤ 460 MPa; 500 MPa grade is not treated as 460 MPa by silent substitution.
    """
    if not 250 <= fy_nmm2 <= 460:
        raise ValueError("For this slab workflow, reinforcement fy must be between 250 and 460 N/mm².")
    fy = fy_nmm2
    return 0.24 + (fy - 250.0) * (0.13 - 0.24) / (460.0 - 250.0)


def design_one_way_slab(*, span_m, thickness_mm, cover_mm, bar_diameter_mm,
                        fcu_nmm2, fy_nmm2, dead_load_kn_m2, imposed_load_kn_m2,
                        include_self_weight=False, dead_load_includes_self_weight=False,
                        concrete_unit_weight_kn_m3=24.0):
    require_positive(span_m=span_m, thickness_mm=thickness_mm, bar_diameter_mm=bar_diameter_mm,
        fcu_nmm2=fcu_nmm2, fy_nmm2=fy_nmm2)
    if dead_load_kn_m2 < 0 or imposed_load_kn_m2 < 0:
        raise ValueError("Characteristic loads cannot be negative.")
    if cover_mm < 0 or cover_mm + bar_diameter_mm/2 >= thickness_mm:
        raise ValueError("Cover and bar geometry must leave a positive effective depth.")
    if include_self_weight and dead_load_includes_self_weight:
        raise ValueError("Self-weight double counting prevented: remove slab self-weight from the entered dead load or disable automatic self-weight.")
    if include_self_weight:
        require_positive(concrete_unit_weight_kn_m3=concrete_unit_weight_kn_m3)
    d = thickness_mm-cover_mm-bar_diameter_mm/2
    require_positive(effective_depth_mm=d)

    self_weight = thickness_mm/1000.0*concrete_unit_weight_kn_m3 if include_self_weight else 0.0
    gk_total = dead_load_kn_m2+self_weight
    wu = 1.4*gk_total + 1.6*imposed_load_kn_m2
    m = wu*span_m**2/8  # 1 m strip, simply supported
    flex = flexural_steel_area(m, 1000.0, d, fcu_nmm2, fy_nmm2)
    area = bar_area(bar_diameter_mm)

    min_pct = _minimum_steel_percent(fy_nmm2)
    as_min = 1000.0*thickness_mm*min_pct/100.0
    as_design = max(flex["As_required_mm2"], as_min)
    n_by_area = max(1, math.ceil(as_design/area))
    max_spacing = min(3.0*d, 750.0)  # main reinforcement spacing screen
    n_by_spacing = max(1, math.ceil(1000.0/max_spacing))
    n = max(n_by_area, n_by_spacing)
    spacing = 1000.0/n
    provided = n*area
    ratio = span_m*1000/d
    return {"member":"One-way slab (1 m strip)",
        "basis":"Simply supported one-way slab strip, 1,000 mm wide, UDL",
        "span_m":span_m, "strip_width_mm":1000, "thickness_mm":thickness_mm,
        "d_mm":d, "Gk_entered_kN_m2":dead_load_kn_m2,
        "self_weight_added_kN_m2":self_weight, "Gk_kN_m2":gk_total,
        "Qk_kN_m2":imposed_load_kn_m2, "wu_kN_m2":wu,
        "MEd_kNm_per_m":m, **flex,
        "As_min_mm2_per_m":as_min, "minimum_steel_percent":min_pct,
        "As_design_mm2_per_m":as_design,
        "main_bar_diameter_mm":bar_diameter_mm, "bars_per_m_by_area":n,
        "bars_per_m_by_spacing":n_by_spacing, "approx_spacing_mm":spacing,
        "maximum_main_bar_spacing_mm":max_spacing,
        "As_provided_mm2":provided,
        "fcu_nmm2":fcu_nmm2, "fy_nmm2":fy_nmm2,
        "actual_span_depth_ratio":ratio,
        "basic_ratio_screen":"PASS" if ratio <= 20 else "REVIEW",
        "reinforcement_assessment":"PASS: preliminary minimum steel and main-bar spacing screens satisfied.",
        "deflection_note":"Basic span/depth screening only; modification factors and full serviceability checks are not applied.",
        "calculation_scope":"Preliminary simply-supported one-way slab strip under UDL; not a complete BS 8110 slab design."}
