"""Preliminary BS 8110-1:1997 rectangular beam design checks.

Scope: simply supported rectangular beam under full-span UDL. This module is
not a complete code implementation or a substitute for engineering review.
"""
import math
from .common import require_positive, flexural_steel_area, bar_area
from .serviceability import check_beam_serviceability

BS8110_FY_MIN_N_MM2 = 250.0
BS8110_FY_MAX_N_MM2 = 460.0
BS8110_LINK_STRESS_FACTOR = 0.95


def _minimum_tension_steel_percentage(fy_nmm2: float) -> float:
    """Table 3.25 rectangular flexural tension steel, interpolated over 250–460 MPa.

    BS 8110-1:1997 Table 3.25 gives 0.24% at fy=250 MPa and 0.13% at
    fy=460 MPa for a rectangular section. Linear interpolation is used only
    between those tabulated endpoints; values outside that range are rejected.
    """
    if not BS8110_FY_MIN_N_MM2 <= fy_nmm2 <= BS8110_FY_MAX_N_MM2:
        raise ValueError("For this BS 8110 beam workflow, main reinforcement fy must be between 250 and 460 N/mm².")
    p250, p460 = 0.24, 0.13
    # Table 3.25 endpoints used by this workflow are 250 and 460 MPa.
    fy_for_table = fy_nmm2
    return p250 + (fy_for_table - 250.0) * (p460 - p250) / (460.0 - 250.0)


def design_beam(*, span_m, width_mm, overall_depth_mm, cover_mm, link_diameter_mm,
                main_bar_diameter_mm, fcu_nmm2, fy_nmm2, dead_load_kn_m,
                imposed_load_kn_m, shear_concrete_capacity_n_mm2=None,
                link_steel_fy_nmm2=None, max_aggregate_size_mm=20.0,
                support_width_mm=None, elastic_modulus_gpa=None,
                compression_steel_area_mm2=0.0, normal_exposure=True,
                limit_post_construction_deflection=None, free_shrinkage_strain=None,
                creep_coefficient=None, adverse_reduction_pct=None):
    require_positive(span_m=span_m, width_mm=width_mm, overall_depth_mm=overall_depth_mm,
        link_diameter_mm=link_diameter_mm, main_bar_diameter_mm=main_bar_diameter_mm,
        fcu_nmm2=fcu_nmm2, fy_nmm2=fy_nmm2, max_aggregate_size_mm=max_aggregate_size_mm)
    if dead_load_kn_m < 0 or imposed_load_kn_m < 0:
        raise ValueError("Characteristic loads cannot be negative.")
    if cover_mm < 0:
        raise ValueError("Cover cannot be negative.")
    if support_width_mm is not None:
        if support_width_mm < 0 or support_width_mm >= span_m * 1000.0:
            raise ValueError("Support width must be non-negative and smaller than the beam span.")
    if cover_mm + link_diameter_mm + main_bar_diameter_mm/2 >= overall_depth_mm:
        raise ValueError("Cover, link and bar geometry leave no positive effective depth.")

    d = overall_depth_mm-cover_mm-link_diameter_mm-main_bar_diameter_mm/2
    require_positive(effective_depth_mm=d)
    wu = 1.4*dead_load_kn_m + 1.6*imposed_load_kn_m
    m = wu*span_m**2/8
    v_reaction = wu*span_m/2
    # Optional support-width treatment follows the textbook section locations:
    # shear at support face, then at distance d from that face for link design.
    if support_width_mm is not None:
        v_face = wu*(span_m/2.0-support_width_mm/2000.0)
        v_critical = v_face-wu*d/1000.0
        if v_critical < 0:
            raise ValueError("Distance d from support face reaches beyond the beam midspan.")
        v = v_critical
    else:
        v_face = v_reaction
        v = v_reaction
    flex = flexural_steel_area(m, width_mm, d, fcu_nmm2, fy_nmm2)

    # BS 8110-1:1997 Table 3.25, rectangular section (fy 250–460 MPa).
    gross_area = width_mm * overall_depth_mm
    min_steel_pct = _minimum_tension_steel_percentage(fy_nmm2)
    as_min = gross_area * min_steel_pct / 100.0
    as_max = 0.04 * gross_area  # Clause 3.12.6.1: tension or compression steel.
    as_design_target = max(flex["As_required_mm2"], as_min)
    n_bars = max(2, math.ceil(as_design_target/bar_area(main_bar_diameter_mm)))
    as_provided = n_bars*bar_area(main_bar_diameter_mm)
    if as_provided > as_max + 1e-9:
        raise ValueError(
            f"Provided main steel ({as_provided:.1f} mm²) exceeds the BS 8110 beam maximum "
            f"of 4% gross section area ({as_max:.1f} mm²). Revise the section or bar arrangement."
        )

    # Single-layer horizontal fit check. BS 8110-1:1997 clause 3.12.11.1
    # requires clear horizontal spacing >= maximum aggregate size + 5 mm.
    inside_link_width = width_mm - 2.0*(cover_mm + link_diameter_mm)
    # Symmetric single-layer layout: adjacent-bar clear gap is s and each
    # side-face gap is s/2, consistent with the crack-control face-distance rule.
    clear_bar_spacing = ((inside_link_width - n_bars*main_bar_diameter_mm)/n_bars
                         if n_bars > 0 else float("-inf"))
    side_face_clear_spacing = clear_bar_spacing / 2.0
    required_clear_spacing = max_aggregate_size_mm + 5.0
    if clear_bar_spacing < required_clear_spacing - 1e-9:
        raise ValueError(
            f"The selected {n_bars} × {main_bar_diameter_mm:g} mm bars do not fit in one layer: "
            f"available clear spacing is {clear_bar_spacing:.1f} mm, but at least "
            f"{required_clear_spacing:.1f} mm is required (aggregate size + 5 mm). "
            "Revise the beam width or reinforcement arrangement."
        )

    # Gross-section, immediate elastic deflection under characteristic G+Q.
    # This is intentionally not presented as a final BS 8110 serviceability check.
    deflection_mm = None
    if elastic_modulus_gpa is not None:
        require_positive(elastic_modulus_gpa=elastic_modulus_gpa)
        E_nmm2=float(elastic_modulus_gpa)*1000.0
        I_gross=width_mm*overall_depth_mm**3/12.0
        w_service=dead_load_kn_m+imposed_load_kn_m  # 1 kN/m = 1 N/mm
        L_mm=span_m*1000.0
        deflection_mm=5.0*w_service*L_mm**4/(384.0*E_nmm2*I_gross)

    result = {"member":"Beam", "basis":"Simply supported rectangular beam under UDL",
        "span_m":span_m, "b_mm":width_mm, "h_mm":overall_depth_mm, "d_mm":d,
        "fcu_nmm2":fcu_nmm2, "fy_nmm2":fy_nmm2,
        "Gk_kN_m":dead_load_kn_m, "Qk_kN_m":imposed_load_kn_m, "wu_kN_m":wu,
        "MEd_kNm":m, "VEd_kN":v_face, "VEd_at_d_from_support_face_kN":v if support_width_mm is not None else None,
        "support_width_mm":support_width_mm, "Ecm_assumed_gpa":elastic_modulus_gpa, "immediate_gross_elastic_deflection_mm":deflection_mm, "deflection_assessment":"SUPPLEMENTARY ESTIMATE ONLY: immediate elastic deflection using gross uncracked inertia. The separate BS 8110-1 span/effective-depth serviceability check is reported under serviceability; this estimate is not the code check.", **flex,
        "As_min_mm2":as_min, "As_max_mm2":as_max,
        "minimum_tension_steel_percent":min_steel_pct,
        "minimum_steel_table_basis_fy_nmm2":fy_nmm2,
        "main_bar_diameter_mm":main_bar_diameter_mm, "main_bars_by_area":n_bars,
        "As_provided_mm2":as_provided,
        "main_bar_clear_spacing_mm":clear_bar_spacing,
        "main_bar_side_face_clear_spacing_mm":side_face_clear_spacing,
        "minimum_clear_spacing_mm":required_clear_spacing,
        "max_aggregate_size_mm":max_aggregate_size_mm,
        "reinforcement_assessment":"PASS: minimum/maximum area and single-layer horizontal fit checks passed.",
        "shear_assessment":"NOT CHECKED: provide a verified BS 8110 Table 3.8 concrete shear capacity to calculate link spacing.",
        "design_status":"NOT_CHECKED: shear-link design omitted because verified vc was not supplied; reinforcement geometry checks passed.",
        "calculation_scope":"Preliminary simply-supported rectangular beam under full-span UDL; not a complete BS 8110 design."}

    # The absolute maximum shear stress check does not depend on vc being supplied.
    shear_stress = v*1000.0/(width_mm*d)
    shear_stress_at_face = v_face*1000.0/(width_mm*d)
    shear_stress_limit = min(0.8*math.sqrt(fcu_nmm2), 5.0)
    result.update({"ved_N_mm2":shear_stress, "ved_at_support_face_N_mm2":shear_stress_at_face, "vmax_N_mm2":shear_stress_limit})
    if shear_stress_at_face > shear_stress_limit + 1e-9:
        raise ValueError(
            f"Beam FAIL: design shear stress at support face {shear_stress_at_face:.3f} N/mm² exceeds the BS 8110-1:1997 "
            f"clause 3.4.5.2 limit of {shear_stress_limit:.3f} N/mm² "
            f"(lesser of 0.8√fcu and 5 N/mm²). Increase the section capacity; links cannot cure this failure."
        )

    if shear_concrete_capacity_n_mm2 is not None:
        vc = shear_concrete_capacity_n_mm2
        require_positive(shear_concrete_capacity_n_mm2=vc)
        fyv = link_steel_fy_nmm2 if link_steel_fy_nmm2 is not None else fy_nmm2
        require_positive(link_steel_fy_nmm2=fyv)
        if fyv > BS8110_FY_MAX_N_MM2:
            raise ValueError("BS 8110-1:1997 beam shear-link fyv must not be taken greater than 460 N/mm².")
        if vc >= shear_stress_limit:
            raise ValueError("Entered vc must be below the BS 8110 maximum shear stress limit; verify the Table 3.8 value.")

        # Table 3.7: always provide minimum links in this prototype, including
        # the low-shear region. For v > vc + 0.4, design links for (v - vc).
        if shear_stress > vc + 0.4:
            required_asv_per_spacing = width_mm*(shear_stress-vc)/(BS8110_LINK_STRESS_FACTOR*fyv)
            link_design_basis = "Table 3.7 design links: v > vc + 0.4 N/mm²"
        else:
            required_asv_per_spacing = 0.4*width_mm/(BS8110_LINK_STRESS_FACTOR*fyv)
            link_design_basis = "Table 3.7 minimum links: minimum reinforcement retained throughout"

        av = 2.0*bar_area(link_diameter_mm)  # two-legged closed link assumed
        spacing_strength = av/required_asv_per_spacing
        spacing_limit = 0.75*d  # clause 3.4.5.5
        spacing = min(spacing_strength, spacing_limit)
        recommended_spacing = int(math.floor(spacing/25.0)*25.0)
        if recommended_spacing < 5:
            raise ValueError("Required link spacing is below 5 mm; this section/link combination is not practically detailable in this workflow.")
        result.update({"vc_entered_N_mm2":vc,
            "link_steel_fy_nmm2":fyv,
            "two_leg_link_area_mm2":av,
            "required_Asv_per_sv_mm2_per_mm":required_asv_per_spacing,
            "link_spacing_strength_mm":spacing_strength,
            "link_spacing_limit_mm":spacing_limit,
            "recommended_link_spacing_mm":recommended_spacing,
            "link_design_basis":link_design_basis,
            "shear_assessment":"PASS WITH LIMITATIONS: maximum shear stress is within limit; preliminary two-legged links sized using 0.95fyv. Verify Table 3.8 vc selection and transverse detailing.",
            "design_status":"PASS_WITH_LIMITATIONS: supported beam arithmetic and entered vc/link sizing passed; review all stated limitations."})

    serviceability = check_beam_serviceability(
        span_m=span_m, width_mm=width_mm, effective_depth_mm=d,
        ultimate_moment_knm=m, fy_nmm2=fy_nmm2,
        as_required_mm2=flex["As_required_mm2"], as_provided_mm2=as_provided,
        compression_steel_area_mm2=compression_steel_area_mm2,
        main_bar_count=n_bars, main_bar_diameter_mm=main_bar_diameter_mm,
        inside_link_width_mm=inside_link_width, cover_mm=cover_mm,
        normal_exposure=normal_exposure,
        limit_post_construction_deflection=limit_post_construction_deflection,
        free_shrinkage_strain=free_shrinkage_strain,
        creep_coefficient=creep_coefficient, adverse_reduction_pct=adverse_reduction_pct)
    result["serviceability"] = serviceability
    result["serviceability_status"] = serviceability["serviceability_status"]
    result["serviceability_assessment"] = (
        "Serviceability checks passed with limitations." if serviceability["serviceability_status"] == "PASS_WITH_LIMITATIONS"
        else "Serviceability failed; review the failed check." if serviceability["serviceability_status"] == "FAIL"
        else "Serviceability not fully checked; review the missing inputs or scope limitations.")
    return result
