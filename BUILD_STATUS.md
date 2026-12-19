# Build status — LODE.ai / Atlas.ai

**Build:** 0.15.0-beta — Serviceability refinement

See `PHASE_2_STATUS.md`, `PHASE_2_CLOSEOUT.md` and `FRAME_TO_MEMBER_DESIGN_SCOPE.md` for item-by-item status, code-source reconciliation and supported scope.

## Validation boundaries
- Automated tests and analytical benchmarks are not a code-compliance certificate.
- BM005/BM006 nodal translations, rotations, support reactions and all 48 member local end-action components agree with user-executed standalone OpenSees 3.8.0 results within the documented tolerances.
- OpenSees element localForce ordering/signs match Atlas `[Ni, Vi, Mi, Nj, Vj, Mj]` for the tested cases. The Tcl export script remains included for reproducibility.
- No live Groq request, Streamlit browser smoke test, hosted deployment test or external structural engineer sign-off was performed.
- Frame actions remain analysis-only and are not automatically transferred to RC member design.
- Beam serviceability now includes the BS 8110-1 simplified span/effective-depth and flexural crack-spacing checks for the explicitly supported beam case; the gross-section elastic estimate remains supplementary and is not a code check.

The prototype is not for construction use. Independent review by a qualified structural engineer remains mandatory.


## Serviceability refinement — v0.15.0-beta

- Implemented BS 8110-1:1997 span/effective-depth verification for the supported simply supported rectangular UDL beam: Tables 3.9–3.11, including tension-steel, compression-steel and long-span modification factors.
- Implemented stress-based flexural crack-control spacing checks under clauses 3.4.7 and 3.12.11.2.4–3.12.11.2.5 for normal internal/external exposure, using an explicit single-layer symmetric bar-layout assumption.
- Corrected the bundled creep/shrinkage trigger from creep coefficient >8 to >3. Adverse conditions require an engineer-selected ratio reduction; the code does not prescribe one universal percentage.
- Direct curvature-based deflection in BS 8110-2 and numerical crack-width calculation remain outside the implemented scope.
- Independent formula benchmark SLS-BM001 and serviceability regression tests added.
