# Atlas.ai v0.14.0-beta — Phase 2 batch refinement

## Main changes
- Retained the BS 8110 reference flexural formula using 0.87fy and flagged the conflicting 0.95fy expression printed in Mosley Example 7.6; the benchmark remains REVIEW_REQUIRED pending authoritative reconciliation.
- Added support-width correction to beam shear checks and connected it to the Streamlit form.
- Added an explicitly limited immediate gross-section elastic deflection estimate.
- Analytical beam peak moment no longer depends on plotting sample density.
- Added independent beam equilibrium/end-moment residuals and frame global force/moment equilibrium.
- Added uniform transverse member loads and explicit G/Q load combination factors in the frame-analysis UI.
- Removed fictitious ground-level frame beams; corrected floor/roof member labels.
- Clarified result statuses and added a column formula retrieval note with unverified clause attribution.
- Restricted fy to 460 MPa in the supported BS 8110 beam/slab/column workflows.
- Added local JSONL audit persistence across refresh on persistent storage.
- Added optional OpenSeesPy comparison script; OpenSeesPy could not be installed in this build environment, so comparison remains NOT_RUN.

## Validation
- Pytest and compileall results are recorded in `TEST_RESULTS.txt`.
- BM001–BM006 are analytical / NumPy cross-implementation benchmarks, not OpenSees validation.
- Mosley Examples 7.6–7.7 benchmark: REVIEW_REQUIRED for flexure; Example 7.7 shear/detail comparison matches R10 @250 mm.
- No live Groq inference, browser smoke test, hosted deployment or external engineer sign-off.

## Limitations
- Frame actions are not automatically transferred into member design because current beam design is only simply-supported UDL.
- Deflection output is an immediate uncracked elastic estimate, not a full BS 8110 serviceability check.
- Complete BS 8110 clause/table verification and OpenSees comparison remain pending.
