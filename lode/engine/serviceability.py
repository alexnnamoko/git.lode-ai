"""BS 8110-1:1997 beam serviceability checks for the supported beam case.

Implements the span/effective-depth method in clauses 3.4.6.3-3.4.6.7 and
reinforcement-spacing crack control in clauses 3.4.7 and 3.12.11.2.
Direct curvature-based deflection calculation under BS 8110-2 is not implemented.
"""
from __future__ import annotations


def check_beam_serviceability(
    *, span_m: float, width_mm: float, effective_depth_mm: float,
    ultimate_moment_knm: float, fy_nmm2: float, as_required_mm2: float,
    as_provided_mm2: float, compression_steel_area_mm2: float = 0.0,
    main_bar_count: int, main_bar_diameter_mm: float,
    inside_link_width_mm: float, cover_mm: float,
    normal_exposure: bool = True,
    limit_post_construction_deflection: bool | None = None,
    free_shrinkage_strain: float | None = None,
    creep_coefficient: float | None = None,
    adverse_reduction_pct: float | None = None,
) -> dict:
    """Return transparent span/depth and crack-spacing checks for a beam.

    The supported beam is simply supported, rectangular, singly reinforced in
    flexure, under full-span UDL. beta_b=1.0 because no moment redistribution
    is performed in this workflow.
    """
    vals = {
        "span_m": span_m, "width_mm": width_mm,
        "effective_depth_mm": effective_depth_mm,
        "ultimate_moment_knm": ultimate_moment_knm,
        "fy_nmm2": fy_nmm2, "as_required_mm2": as_required_mm2,
        "as_provided_mm2": as_provided_mm2,
        "main_bar_diameter_mm": main_bar_diameter_mm,
        "inside_link_width_mm": inside_link_width_mm,
    }
    bad = [k for k, v in vals.items() if v is None or v <= 0]
    if bad:
        raise ValueError("Serviceability inputs must be greater than zero: " + ", ".join(bad))
    if compression_steel_area_mm2 < 0 or cover_mm < 0:
        raise ValueError("Compression steel area and cover cannot be negative.")
    if main_bar_count < 2:
        raise ValueError("At least two tension bars are required for this beam serviceability check.")

    beta_b = 1.0  # simply-supported workflow; no redistribution
    fs = (2.0 * fy_nmm2 * as_required_mm2) / (3.0 * as_provided_mm2 * beta_b)
    m_nmm = ultimate_moment_knm * 1.0e6
    m_over_bd2 = m_nmm / (width_mm * effective_depth_mm**2)

    # BS 8110-1:1997 Table 3.10, equations 7 and 8.
    tension_factor_raw = 0.55 + (477.0 - fs) / (120.0 * (0.9 + m_over_bd2))
    tension_factor = min(tension_factor_raw, 2.0)

    # BS 8110-1:1997 Table 3.11, equation 9.
    compression_ratio_pct = 100.0 * compression_steel_area_mm2 / (width_mm * effective_depth_mm)
    compression_factor = min(1.0 + compression_ratio_pct / (3.0 + compression_ratio_pct), 1.5)

    basic_ratio = 20.0  # Table 3.9, simply-supported rectangular beam
    long_span_factor = 1.0
    long_span_note = "Not applicable: span does not exceed 10 m."
    if span_m > 10.0:
        if limit_post_construction_deflection is None:
            long_span_note = "NOT CHECKED: confirm whether post-construction finishes/partitions require the long-span adjustment."
        elif limit_post_construction_deflection:
            long_span_factor = 10.0 / span_m
            long_span_note = "Applied 10/span adjustment because post-construction deflection limitation is required (clause 3.4.6.4)."
        else:
            long_span_note = "Long-span adjustment not applied by user instruction; suitability of finishes/partitions requires engineering confirmation."

    if (free_shrinkage_strain is not None and free_shrinkage_strain < 0) or (creep_coefficient is not None and creep_coefficient < 0):
        raise ValueError("Shrinkage strain and creep coefficient cannot be negative.")
    adverse_creep = free_shrinkage_strain is not None and free_shrinkage_strain > 0.00075
    adverse_creep = adverse_creep or (creep_coefficient is not None and creep_coefficient > 3.0)
    creep_factor = 1.0
    creep_note = "Normal creep and shrinkage assumed; Table 3.9–3.11 ratios include normal effects."
    if adverse_creep:
        if adverse_reduction_pct is None:
            creep_note = ("NOT CHECKED: entered creep/shrinkage exceeds the clause 3.4.6.7 trigger. "
                          "An engineer must specify a suitable reduction to the permissible ratio.")
        else:
            if not 0.0 <= adverse_reduction_pct <= 100.0:
                raise ValueError("Adverse creep/shrinkage reduction must be between 0 and 100 percent.")
            creep_factor = 1.0 - adverse_reduction_pct / 100.0
            creep_note = (f"Applied engineer-entered {adverse_reduction_pct:.1f}% reduction for adverse creep/shrinkage; "
                          "the code does not prescribe one universal reduction value.")
            if adverse_reduction_pct > 15.0:
                creep_note += " Note: BS 8110 says a reduction greater than 15% is unlikely to be required; justify this value."

    allowable_ratio = basic_ratio * tension_factor * compression_factor * long_span_factor * creep_factor
    actual_ratio = span_m * 1000.0 / effective_depth_mm
    deflection_checked = not (span_m > 10.0 and limit_post_construction_deflection is None) and not (adverse_creep and adverse_reduction_pct is None)
    deflection_pass = actual_ratio <= allowable_ratio + 1e-9 if deflection_checked else None
    if deflection_pass is None:
        deflection_status = "NOT_CHECKED"
    else:
        deflection_status = "PASS" if deflection_pass else "FAIL"

    # Reinforcement arrangement model: bars are distributed symmetrically with
    # each side-face clear gap equal to half the clear gap between adjacent bars.
    interbar_clear = (inside_link_width_mm - main_bar_count * main_bar_diameter_mm) / main_bar_count
    side_face_clear = interbar_clear / 2.0
    if interbar_clear <= 0:
        raise ValueError("The selected tension bars do not fit within the beam width.")

    # Clause 3.12.11.2.1 applies these spacing rules to beams; the 50 mm
    # cover qualification in that sentence is for slabs, not beams.
    crack_checked = normal_exposure
    crack_limit = None
    crack_pass = None
    crack_note = ""
    if crack_checked:
        # Clause 3.12.11.2.4 alternative stress-based spacing rule; upper cap 300 mm.
        crack_limit = min(47000.0 / fs, 300.0)
        crack_pass = interbar_clear <= crack_limit + 1e-9 and side_face_clear <= 0.5 * crack_limit + 1e-9
        crack_status = "PASS" if crack_pass else "FAIL"
        crack_note = ("Stress-based spacing route, clause 3.12.11.2.4; side-face distance checked against "
                      "half the permitted clear spacing per 3.12.11.2.5. Assumes normal exposure. The 50 mm cover qualification in 3.12.11.2.1 applies to slabs, not beams.")
    else:
        crack_status = "NOT_CHECKED"
        crack_note = "NOT CHECKED: this simplified spacing route is limited to normal internal/external exposure conditions."

    statuses = [deflection_status, crack_status]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "NOT_CHECKED" in statuses:
        overall = "NOT_CHECKED"
    else:
        overall = "PASS_WITH_LIMITATIONS"

    return {
        "serviceability_status": overall,
        "deflection_check": {
            "status": deflection_status,
            "clause": "BS 8110-1:1997 clauses 3.4.6.3–3.4.6.7; Tables 3.9–3.11",
            "effective_depth_mm": effective_depth_mm,
            "actual_span_effective_depth_ratio": actual_ratio,
            "basic_allowable_ratio": basic_ratio,
            "service_steel_stress_n_mm2": fs,
            "M_over_bd2_n_mm2": m_over_bd2,
            "tension_reinforcement_factor": tension_factor,
            "tension_factor_uncapped": tension_factor_raw,
            "compression_reinforcement_factor": compression_factor,
            "compression_steel_ratio_percent": compression_ratio_pct,
            "long_span_factor": long_span_factor,
            "long_span_note": long_span_note,
            "creep_shrinkage_factor": creep_factor,
            "creep_shrinkage_note": creep_note,
            "allowable_modified_ratio": allowable_ratio,
            "pass_criterion": "actual span/d ≤ modified allowable span/d",
            "deflection_limit_basis": "Table 3.9 ratios target total deflection ≤ span/250 and, for spans up to 10 m, post-finish deflection ≤ min(span/500, 20 mm). This is a ratio-method check, not a direct mm deflection calculation.",
        },
        "crack_control_check": {
            "status": crack_status,
            "clause": "BS 8110-1:1997 clauses 3.4.7 and 3.12.11.2.1–3.12.11.2.5",
            "method": "stress-based maximum clear spacing",
            "service_steel_stress_n_mm2": fs,
            "maximum_permitted_clear_spacing_mm": crack_limit,
            "calculated_interbar_clear_spacing_mm": interbar_clear,
            "calculated_side_face_clear_distance_mm": side_face_clear,
            "maximum_side_face_distance_mm": crack_limit / 2.0 if crack_limit is not None else None,
            "assumed_bar_layout": "single layer; symmetric distribution; side-face clear gap = half adjacent-bar clear gap",
            "note": crack_note,
            "crack_width_calculated": False,
        },
        "serviceability_limitations": [
            "No direct curvature-based deflection calculation under BS 8110-2 is implemented.",
            "No numerical crack-width calculation is implemented; crack control uses the BS 8110-1 spacing provisions.",
            "Simply supported rectangular beam, full-span UDL, one tension-bar layer, no moment redistribution.",
            "Normal creep/shrinkage is assumed unless adverse values are entered; unusual construction sequence, support settlement, vibration and lateral deflection are outside this check.",
        ],
    }
