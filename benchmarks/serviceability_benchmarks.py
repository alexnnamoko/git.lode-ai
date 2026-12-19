"""Independent BS 8110-1 beam serviceability benchmark calculations.

Reference case geometry and loads follow the project's Mosley & Bungey
Example 7.6 beam (6 m, 300 x 600 mm, Gk=40, Qk=12, fcu=30, fy=460,
300 mm supports, 25 mm cover, R10 links, 4T25 tension steel). Expected
serviceability values are calculated independently from the published
BS 8110-1 clauses and equations; this is not a direct-deflection benchmark.
"""
from __future__ import annotations
import json
from math import pi, sqrt
from pathlib import Path
from lode.engine.beam import design_beam


def reference_calculation():
    span_m = 6.0
    b = 300.0
    h = 600.0
    cover = 25.0
    link_d = 10.0
    main_d = 25.0
    n_bars = 4
    fcu = 30.0
    fy = 460.0
    gk = 40.0
    qk = 12.0
    d = h - cover - link_d - main_d / 2.0
    wu = 1.4 * gk + 1.6 * qk
    m_knm = wu * span_m**2 / 8.0
    m_nmm = m_knm * 1.0e6
    k = m_nmm / (fcu * b * d**2)
    z = min(d * (0.5 + sqrt(0.25 - k / 0.9)), 0.95 * d)
    as_req = m_nmm / (0.95 * fy * z)
    as_prov = n_bars * pi * main_d**2 / 4.0
    beta_b = 1.0
    fs = 2.0 * fy * as_req / (3.0 * as_prov * beta_b)
    m_over_bd2 = m_nmm / (b * d**2)
    tension_factor = min(0.55 + (477.0 - fs) / (120.0 * (0.9 + m_over_bd2)), 2.0)
    compression_factor = 1.0
    allowable_ratio = 20.0 * tension_factor * compression_factor
    actual_ratio = span_m * 1000.0 / d
    inside_width = b - 2.0 * (cover + link_d)
    clear_spacing = (inside_width - n_bars * main_d) / n_bars
    crack_spacing_limit = min(47000.0 / fs, 300.0)
    return {
        "effective_depth_mm": d,
        "ultimate_moment_kNm": m_knm,
        "tension_steel_required_mm2": as_req,
        "tension_steel_provided_mm2": as_prov,
        "service_steel_stress_N_mm2": fs,
        "M_over_bd2_N_mm2": m_over_bd2,
        "tension_factor": tension_factor,
        "compression_factor": compression_factor,
        "actual_span_depth_ratio": actual_ratio,
        "allowable_span_depth_ratio": allowable_ratio,
        "interbar_clear_spacing_mm": clear_spacing,
        "maximum_crack_control_spacing_mm": crack_spacing_limit,
        "deflection_ratio_status": "PASS" if actual_ratio <= allowable_ratio else "FAIL",
        "crack_spacing_status": "PASS" if clear_spacing <= crack_spacing_limit else "FAIL",
    }


def run():
    ref = reference_calculation()
    atlas = design_beam(
        span_m=6.0, width_mm=300, overall_depth_mm=600, cover_mm=25,
        link_diameter_mm=10, main_bar_diameter_mm=25, fcu_nmm2=30,
        fy_nmm2=460, dead_load_kn_m=40, imposed_load_kn_m=12,
        support_width_mm=300, shear_concrete_capacity_n_mm2=0.56,
        link_steel_fy_nmm2=250, normal_exposure=True,
    )
    dc = atlas["serviceability"]["deflection_check"]
    cc = atlas["serviceability"]["crack_control_check"]
    comparisons = {
        "actual_span_depth_ratio": abs(dc["actual_span_effective_depth_ratio"] - ref["actual_span_depth_ratio"]),
        "allowable_span_depth_ratio": abs(dc["allowable_modified_ratio"] - ref["allowable_span_depth_ratio"]),
        "service_steel_stress": abs(dc["service_steel_stress_n_mm2"] - ref["service_steel_stress_N_mm2"]),
        "tension_factor": abs(dc["tension_reinforcement_factor"] - ref["tension_factor"]),
        "interbar_clear_spacing": abs(cc["calculated_interbar_clear_spacing_mm"] - ref["interbar_clear_spacing_mm"]),
        "crack_spacing_limit": abs(cc["maximum_permitted_clear_spacing_mm"] - ref["maximum_crack_control_spacing_mm"]),
    }
    passed = (all(v <= 1e-9 for v in comparisons.values())
              and dc["status"] == ref["deflection_ratio_status"]
              and cc["status"] == ref["crack_spacing_status"])
    return {
        "benchmark_id": "SLS-BM001",
        "description": "Simply supported rectangular beam; BS 8110-1 span/depth and crack-spacing rules",
        "reference_basis": "Independent implementation of BS 8110-1:1997 clauses 3.4.6.3–3.4.6.7, Tables 3.9–3.11 and clauses 3.12.11.2.4–3.12.11.2.5, using the project's Mosley Example 7.6 beam geometry and loading.",
        "status": "PASS" if passed else "FAIL",
        "reference": ref,
        "atlas": {"serviceability_status": atlas["serviceability_status"], "deflection": dc, "crack_control": cc},
        "absolute_differences": comparisons,
        "interpretation": "Formula-level independent check of the BS 8110-1 simplified methods. It is not an experimental validation, direct deflection-in-mm calculation, or crack-width calculation.",
    }


if __name__ == "__main__":
    result = run()
    out = Path(__file__).with_name("serviceability_benchmark_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
