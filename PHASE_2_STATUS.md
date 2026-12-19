# Phase 2 implementation and verification status — v0.15.0-beta

This file tracks the **LODE.ai / Atlas.ai Things to Fix** list only. It does not mark the broader development roadmap complete.

## Completed in this refinement batch

- **Beam minimum links / shear ceiling / reinforcement limits:** Phase 1 regression checks retained and rerun. Minimum links are enforced in the supported beam workflow; maximum shear stress rejects undersized sections; minimum/maximum tension steel and single-layer clear bar fit are checked.
- **Worked-example flexure reconciliation:** BS 8110-1:1997 Table 3.1 Note 1 permits a partial factor γm=1.05 for Grade 460 deformed bars; the foreword explains Grade 500 uses γm=1.15. Atlas now uses 0.95fy for its supported 250–460 MPa range; Grade 500 remains rejected. Clause 3.4.4.4's printed generic equation still shows 0.87fy, so the Grade 460 Table 3.1 note must be retained with the calculation and RAG explanation.
- **Textbook beam/shear benchmark:** Example 7.6 flexure is now reconciled to the Grade 460 0.95fy factor. Shear links retain 0.95fyv for the supported grades under the amended 1.05 reinforcement partial factor; the printed 0.87fyv expression corresponds to γm=1.15 and is not applied indiscriminately to Grade 460. Grade 500 remains rejected.
- **Support width:** optional support-width field connected to the Beam Design UI. The engine checks maximum shear stress at the support face and calculates link design at distance d from that face.
- **Link spacing rounding:** spacing now rounds down to a 25 mm practical increment; the Example 7.7 detail is R10 @250 mm.
- **Beam statics:** reported peak bending moment is calculated from analytical candidates (beam ends, point-load positions and roots of V=0), not from plotting samples. Independent external-load equilibrium and end-moment residuals are returned.
- **Meaningful result statuses:** design cards distinguish FAIL, NOT CHECKED, PARTIAL and PASS WITH LIMITATIONS. Beam link design is NOT CHECKED if a verified `vc` is omitted.
- **Beam serviceability:** v0.15.0-beta now implements BS 8110-1 span/effective-depth modification factors and stress-based flexural crack-spacing checks for the supported simply supported rectangular UDL beam. The gross-section immediate estimate remains supplementary only.
- **Slab checks:** existing Phase 2 slab minimum steel, maximum main-bar spacing and optional self-weight/double-count prevention retained.
- **Frame member labels:** removed fictitious ground-level beams. B1 is the first-floor beam and, for a one-storey frame, the roof beam.
- **Frame loads:** added uniform transverse member UDL support and a UI load combination `γG Gk + γQ Qk` for characteristic nodal and beam-load components. A global force/moment equilibrium check is now returned.
- **Column adviser reference:** added `atlas_column_formula_reference.json` and connected it to retrieval. It records the implemented axial formula but explicitly marks its clause attribution as NOT VERIFIED; it is not passed off as a verified code extract.
- **Steel grade limit:** beam, slab and axial-column workflows now reject fy above 460 MPa rather than silently treating 500 MPa steel as 460 MPa. This aligns the supported workflow's input range with the 460 MPa BS 8110 high-yield limit used in the project reference notes; verify material/product applicability against the licensed standard.
- **README:** corrected the scope Markdown filename reference.
- **Groq model:** `qwen/qwen3.8-27b` is currently listed in Groq's supported-model documentation. Availability remains account/rate-limit dependent.
- **Automatic benchmark tests:** the pytest suite invokes BM001–BM006. BM005/BM006 are checked against both the independent NumPy implementation and standalone OpenSees 3.8.0.
- **Audit log:** harness records append to local JSONL and reload after Streamlit refresh on a persistent filesystem. Streamlit-hosted ephemeral disk may be reset on instance replacement; this is not durable cloud storage.

## Remaining release gates / not safe to mark complete

1. **Extended serviceability scope:** direct curvature-based deflection in BS 8110-2, numerical crack-width calculation, vibration, unusual exposure and non-supported member/loading cases remain unimplemented. The supported BS 8110-1 ratio and spacing checks are implemented and benchmarked.
2. **Live/provider/browser tests:** no live Groq request, Streamlit browser smoke test or hosted deployment test was run because the environment does not have the required live provider credentials and browser session.
3. **Independent engineering review:** no external structural engineer sign-off or real-building validation has been performed.

**Resolved decisions:** Grade 460 flexure uses 0.95fy under BS 8110-1:1997 Table 3.1 Note 1 (γm=1.05); Grade 500 remains excluded. The generic printed 3.4.4.4 equation still shows 0.87fy, so the Grade 460 amendment note is mandatory context. The supported shear-link factor remains 0.95fyv under the amended 1.05 partial factor. Frame-to-member RC design is formally excluded from this prototype; frame actions are analysis-only.

## Test evidence for this package

- `python -m pytest -q`: **100 passed** after the serviceability refinement.
- `python -m compileall -q app.py lode tests benchmarks`: passed.
- `python -m benchmarks.run_benchmarks`: BM001–BM006 PASS. BM005/BM006 compare nodal translations, rotations, support reactions and 48 local member-end-action components per two-case suite against the separately implemented NumPy solver.
- `python -m benchmarks.mosley_example_7_6_7_7`: `PASS_WITH_LIMITATIONS`; flexural steel area difference 1.19% under the stated inputs.
- `python -m benchmarks.serviceability_benchmarks`: SLS-BM001 PASS; independent formula-level comparison for the BS 8110-1 ratio and spacing checks.
- Standalone OpenSees 3.8.0 BM005/BM006 nodal and member-action comparisons: PASS. User-supplied Tcl CSV confirms 48/48 member local end-action components; local-force order/signs match Atlas.

This remains an academic prototype. No result is construction-ready or a certificate of BS 8110 compliance.


## OpenSees member-force verification update — 2026-12-13

- User executed `benchmarks/opensees_bm005_bm006.tcl` in standalone OpenSees 3.8.0 and supplied `opensees_bm005_bm006_results.csv`.
- All 48 local end-action components (2 cases × 4 elements × 6 components) pass against Atlas. Maximum absolute difference: 7.052e-13 in the component's reported unit.
- No sign remapping was needed: the OpenSees `localForce` vectors match Atlas `[Ni, Vi, Mi, Nj, Vj, Mj]` ordering/signs for the tested element orientations.
- BM005/BM006 OpenSees verification is now complete for the idealised linear-elastic 2D frame cases. This does not validate RC design, nonlinear/second-order response, or real-building behaviour.
- The supplied CSV contains an extra empty field in ELEMENT rows relative to its header. The six force values were unambiguous and were read from the final six fields. The Tcl export line has been corrected so future CSV files align exactly with the header.


## Serviceability workstream — v0.15.0-beta

Implemented for simply supported rectangular beams under full-span UDL:
- BS 8110-1 span/effective-depth ratio method, Tables 3.9–3.11.
- Tension reinforcement stress and modification factor (Table 3.10, equations 7–8).
- Compression reinforcement modification factor (Table 3.11, equation 9).
- Long-span factor for spans over 10 m where post-construction deflection limitation is required.
- Adverse creep/shrinkage trigger per clause 3.4.6.7 (>0.00075 free shrinkage strain or creep coefficient >3); user/engineer-selected reduction required.
- Flexural crack spacing check using clause 3.12.11.2.4 stress-based spacing route and 3.12.11.2.5 side-face distance rule.
- Independent SLS-BM001 formula benchmark and automated regression tests.

Limitations: no direct BS 8110-2 curvature/deflection calculation in mm; no numerical crack-width calculation; no vibration assessment; no continuous/frame, flanged, multiple-layer, non-UDL or unusual exposure workflow. This workstream is software-verified for its stated assumptions, not independently approved or certified.
