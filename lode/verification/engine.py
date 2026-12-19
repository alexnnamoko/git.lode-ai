"""Independent arithmetic checks; not a code-compliance or design-approval engine."""
from math import pi, sqrt, isclose
TOL = 1e-6

def _check(name, actual, expected, unit=""):
    ok = isclose(float(actual), float(expected), rel_tol=TOL, abs_tol=TOL)
    return {"check": name, "status": "PASS" if ok else "FAIL", "actual": float(actual),
            "independently_recalculated": float(expected), "unit": unit}

def _limit_check(name, actual, limit, unit="", relation="<="):
    actual, limit = float(actual), float(limit)
    ok = actual <= limit + TOL if relation == "<=" else actual + TOL >= limit
    return {"check": name, "status": "PASS" if ok else "FAIL", "actual": actual,
            "limit": limit, "relation": relation, "unit": unit}

def verify_design_result(result):
    member = str(result.get("member", "")).lower(); checks = []
    if "beam" in member:
        span=float(result["span_m"]); wu=float(result["wu_kN_m"])
        support_width=float(result.get("support_width_mm") or 0.0)
        checks += [_check("Ultimate UDL",wu,1.4*float(result["Gk_kN_m"])+1.6*float(result["Qk_kN_m"]),"kN/m"),
                   _check("Maximum moment",result["MEd_kNm"],wu*span**2/8,"kN·m"),
                   _check("Support-face shear",result["VEd_kN"],wu*(span/2-support_width/2000.0),"kN")]
        if result.get("VEd_at_d_from_support_face_kN") is not None:
            expected_vd=wu*(span/2-support_width/2000.0-float(result["d_mm"])/1000.0)
            checks.append(_check("Shear at d from support face",result["VEd_at_d_from_support_face_kN"],expected_vd,"kN"))
        if result.get("recommended_link_spacing_mm") is not None:
            checks.append(_limit_check("Recommended link spacing vs strength",result["recommended_link_spacing_mm"],float(result["link_spacing_strength_mm"]),"mm"))
            checks.append(_limit_check("Recommended link spacing vs maximum",result["recommended_link_spacing_mm"],float(result["link_spacing_limit_mm"]),"mm"))
        if result.get("immediate_gross_elastic_deflection_mm") is not None:
            E=float(result["Ecm_assumed_gpa"])*1000.0
            I=float(result["b_mm"])*float(result["h_mm"])**3/12.0
            L=span*1000.0
            expected_delta=5.0*(float(result["Gk_kN_m"])+float(result["Qk_kN_m"]))*L**4/(384.0*E*I)
            checks.append(_check("Immediate gross elastic deflection estimate",result["immediate_gross_elastic_deflection_mm"],expected_delta,"mm"))
        fcu=float(result.get("fcu_nmm2",0)); fy=float(result.get("fy_nmm2",0)); b=float(result["b_mm"]); d=float(result["d_mm"])
        if fcu>0 and fy>0:
            m=float(result["MEd_kNm"])*1e6; k=m/(fcu*b*d*d)
            if k<0.156:
                z=min(d*(0.5+sqrt(0.25-k/0.9)),0.95*d); as_req=m/(0.95*fy*z)
                checks += [_check("Flexural K",result["K"],k),_check("Lever arm",result["z_mm"],z,"mm"),
                           _check("Required tensile steel",result["As_required_mm2"],as_req,"mm²")]
            else: checks.append({"check":"Flexural range","status":"NOT CHECKED","note":"K outside supported singly reinforced range."})
        dia=float(result["main_bar_diameter_mm"]); n=int(result["main_bars_by_area"])
        checks.append(_check("Provided main steel area",result["As_provided_mm2"],n*pi*dia**2/4,"mm²"))
        scope="Selected simply-supported UDL beam arithmetic only. BS 8110-1 span/effective-depth and crack-spacing outputs are separately benchmarked in SLS-BM001 but are not independently recalculated by this arithmetic verifier. Full shear, direct BS 8110-2 deflection, numerical crack width, torsion, anchorage and code compliance are not verified here."
    elif "slab" in member:
        span=float(result["span_m"]); wu=float(result["wu_kN_m2"])
        checks += [_check("Ultimate slab load",wu,1.4*float(result["Gk_kN_m2"])+1.6*float(result["Qk_kN_m2"]),"kN/m²"),
                   _check("One-metre strip moment",result["MEd_kNm_per_m"],wu*span**2/8,"kN·m/m")]
        dia=float(result["main_bar_diameter_mm"]); n=int(result["bars_per_m_by_area"])
        checks.append(_check("Provided main steel area",result["As_provided_mm2"],n*pi*dia**2/4,"mm²"))
        checks.append(_limit_check("Minimum reinforcement",result["As_provided_mm2"],float(result["As_min_mm2_per_m"]),"mm²",relation=">="))
        checks.append(_limit_check("Main bar spacing",result["approx_spacing_mm"],min(3*float(result["d_mm"]),750.0),"mm"))
        scope="Selected one-way slab arithmetic and stated reinforcement screens only; not full two-way, punching, crack or code compliance verification."
    elif "column" in member:
        ag=float(result["Ag_mm2"]); ass=float(result["As_provided_mm2"]); ac=float(result["Ac_mm2"])
        checks += [_check("Gross area",ag,float(result["b_mm"])*float(result["h_mm"]),"mm²"),
                   _check("Concrete area",ac,ag-ass,"mm²")]
        capacity=(0.4*float(result["fcu_nmm2"])*ac+0.75*float(result["fy_nmm2"])*ass)/1000
        checks.append(_check("Axial capacity expression",result["Nu_capacity_kN"],capacity,"kN"))
        scope="Selected axial-capacity arithmetic only; not eccentricity, moments, slenderness, biaxial or code compliance verification."
    else:
        return {"overall_status":"NOT CHECKED","checks":[],"scope":"No verifier registered for this result type."}
    statuses={c["status"] for c in checks}
    overall="FAIL" if "FAIL" in statuses else ("PASS — LIMITED ARITHMETIC CHECKS" if statuses=={"PASS"} else "PARTIAL")
    return {"overall_status":overall,"checks":checks,"scope":scope,"not_a_compliance_certificate":True,
            "required_review":"Qualified structural engineer review remains mandatory."}
