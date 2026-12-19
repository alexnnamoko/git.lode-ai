# Atlas.ai Phase 2 closeout and remaining release gates

**Package:** v0.15.0-beta Serviceability refinement
**Scope:** Only the LODE.ai Things to Fix list; not the wider development roadmap.

## Decisions and completed work

- Grade 460 flexural steel factor reconciled to BS 8110-1:1997 Table 3.1 Note 1: γm=1.05, giving approximately 0.95fy. The foreword explains the return to γm=1.15 for Grade 500; Grade 500 remains outside the current workflow. The generic equations in 3.4.4.4 still print 0.87fy, so the Grade 460 Table 3.1 note must be retained in the RAG explanation.
- Atlas beam flexural calculation and independent arithmetic verifier now use 0.95fy for the supported fy range (250–460 MPa). Mosley Example 7.6 flexural area difference is 1.19% under the current Atlas geometry-derived d and z; benchmark is PASS_WITH_LIMITATIONS.
- BM005/BM006 benchmark runner now includes nodal rotations and all six local end-action components per member in addition to translations and reactions. All 100 automated tests pass.
- BM005/BM006 Atlas nodal translations, rotations and support reactions agree with standalone OpenSees 3.8.0 results within 0.1% relative tolerance for non-zero values and 1e-8 absolute tolerance near zero.
- User executed `benchmarks/opensees_bm005_bm006.tcl` in standalone OpenSees 3.8.0 and supplied the resulting CSV on 2026-12-13. All 48 member local end-action components (2 cases × 4 members × 6 components) pass against Atlas; maximum absolute difference is 7.052e-13.
- OpenSees `localForce` ordering and signs match Atlas `[Ni, Vi, Mi, Nj, Vj, Mj]` for the tested members; no sign remapping was applied.
- The Tcl CSV writer was corrected for an extra empty field in ELEMENT rows. The supplied values remained unambiguous and were compared using the final six force fields.
- Frame-to-member RC design is formally excluded from the current prototype. Frame analysis remains action generation/reporting only; it must not feed the simply-supported UDL beam design function. See `FRAME_TO_MEMBER_DESIGN_SCOPE.md`.

## Remaining release gates

1. **Extended serviceability scope:** the supported BS 8110-1 span/effective-depth and flexural crack-spacing methods have been implemented in v0.15.0-beta. Direct BS 8110-2 curvature deflection, numerical crack widths and excluded cases remain outside scope.
3. **Live UI/provider/deployment:** no live Groq request, Streamlit browser smoke test or hosted deployment check was run.
4. **Independent engineering validation:** no external structural engineer sign-off or real-building validation has been performed.

## Validation evidence

- `python -m pytest -q`: 100 passed.
- `python -m benchmarks.run_benchmarks`: BM001–BM006 passed; BM005/BM006 include translations, rotations, reactions and 48 member end-action components across both cases, compared to the independent NumPy solver.
- `python -m benchmarks.mosley_example_7_6_7_7`: PASS_WITH_LIMITATIONS; flexural area relative difference 1.19%.
- `python -m benchmarks.serviceability_benchmarks`: SLS-BM001 PASS; independent formula comparison for the supported BS 8110-1 serviceability checks.
- OpenSees nodal comparison: recorded standalone values from the user's prior run compared against current Atlas build. No claim is made that OpenSees was freshly executed in this environment.

**Status:** Tasks 1–3 are complete for the defined work items: BM005/BM006 nodal and member-action outputs verified against standalone OpenSees; Grade 460 formula reconciliation documented; frame-to-member RC design formally excluded. Phase 2 engineering closeout remains OPEN because live UI/provider/deployment testing and independent engineering validation remain outstanding; direct BS 8110-2 deflection and numerical crack-width calculations remain excluded from this prototype scope. This prototype is not construction-ready and is not a certificate of BS 8110 compliance.


**OpenSees verification update (2026-12-13):** 42/42 nodal response/reaction comparisons and 48/48 member end-action components PASS against the user-executed standalone OpenSees 3.8.0 CSV. This is limited to idealised linear-elastic 2D frame response.


## Serviceability update — v0.15.0-beta

The supported beam workflow now includes BS 8110-1 simplified span/effective-depth and flexural crack-spacing checks. The direct curvature-based deflection method under BS 8110-2, numerical crack widths and other excluded cases remain outstanding scope limitations. Serviceability verification is complete only for the stated simply-supported rectangular full-span UDL case and the documented assumptions; independent engineering review remains a release gate.
