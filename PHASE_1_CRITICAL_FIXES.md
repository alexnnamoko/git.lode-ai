# Atlas.ai — Phase 1 Critical Engineering Fixes

**Historical build:** 0.12.0-beta (Phase 1 critical-fix increment)  
**Current follow-on:** v0.14.0-beta Phase 2 batch refinement; see `PHASE_2_STATUS.md`  
**Status:** Implemented in source; automated regression suite passes. Not a certified BS 8110 implementation.

## 1. Beam shear reinforcement — minimum links and 0.95 factor

- The beam module now sizes a two-legged link using `0.95 fyv`, not `0.87 fyv`.
- For this prototype, minimum links are retained throughout the beam, including the low-shear range. Where `v > vc + 0.4 N/mm²`, the module sizes links for the excess shear stress `(v - vc)`.
- The calculated spacing is also limited to `0.75d`.
- `fyv` is rejected if greater than 460 N/mm² for this BS 8110 beam workflow.
- The app still requires a verified user-entered `vc` to size links. If `vc` is omitted, link sizing is explicitly marked not checked; the absolute maximum shear-stress check still runs.

**Reference basis:** BS 8110-1:1997 clauses 3.4.5.1–3.4.5.5 and Table 3.7. Clause 3.4.5.3 states that stress in any shear bar should not exceed `0.95 fyv`; Table 3.7 uses the same factor for minimum and designed links. The beam shear-link characteristic strength is limited to 460 N/mm².

## 2. Absolute maximum beam shear stress

The beam module now calculates `v = VEd/(b d)` whether or not `vc` is supplied. It rejects the section if:

`v > min(0.8 sqrt(fcu), 5 N/mm²)`

This is a hard failure. Increasing link reinforcement is not presented as a remedy for exceeding this concrete-section shear-stress ceiling.

**Reference basis:** BS 8110-1:1997 clause 3.4.5.2.

## 3. Beam longitudinal reinforcement limits and bar fit

- Rectangular beam minimum tension steel is checked using Table 3.25: 0.24% at `fy = 250 N/mm²` and 0.13% at `fy = 460 N/mm²`.
- For intermediate `fy` values between 250 and 460 N/mm², the implementation linearly interpolates between the two table entries. This interpolation is an implementation convention and should be confirmed against the project's licensed code copy before a production compliance claim.
- Current v0.14.0 supported beam workflow rejects main reinforcement `fy > 460 N/mm²` instead of silently treating 500 MPa as 460 MPa. The 460 MPa endpoint is the upper grade used by this workflow; confirm bar-grade applicability against the licensed standard.
- The generated tension steel is sized to meet both the calculated flexural demand and the minimum area.
- Provided tension steel above 4% of gross concrete section area is rejected.
- One-layer horizontal bar fit is checked using clear spacing `>= maximum aggregate size + 5 mm`. Maximum aggregate size is now an explicit Streamlit input (default 20 mm).
- The module rejects a one-layer arrangement that does not fit; it does not silently assume multiple layers or generate a detailing drawing.

**Reference basis:** BS 8110-1:1997 Table 3.25 and clauses 3.12.6.1 and 3.12.11.1. The Table 3.25 values for a rectangular section are 0.24% (fy 250) and 0.13% (fy 460); clause 3.12.6.1 limits each of tension and compression reinforcement in beams to 4% of concrete cross-sectional area; clause 3.12.11.1 sets minimum clear distance between bars at aggregate size + 5 mm.

**Scope boundary:** This prototype's supported beam design is singly reinforced. Compression reinforcement design is not supported; the existing singly-reinforced limit continues to reject cases outside that scope. The 4% check in this increment applies to the provided tension bars in the supported workflow.

## 4. Frame instability detection

- The free stiffness matrix is diagonally normalized before stability assessment and solution.
- A normalized eigenvalue check rejects zero/near-zero stiffness modes, including sway or rotation mechanisms and unsupported/disconnected free degrees of freedom.
- The Gaussian elimination is performed on the normalized system to reduce numerical sensitivity from mixed translation/rotation stiffness scales.
- Successful results include a `stability_check` diagnostic with the normalized minimum/maximum eigenvalues and their ratio.

**Scope boundary:** This is a numerical linear-elastic 2D frame stability screen. It is not a full geometric-nonlinear, buckling, P-Delta or foundation stability analysis.

## 5. Knowledge-base consistency

The BS 8110 beam design rules and Q&A records used for beam shear reinforcement were updated from `0.87 fyv` to `0.95 fyv`. The beam shear-link upper characteristic strength reference was corrected from 500 to 460 N/mm². Table 3.25 minimum reinforcement entries were corrected to identify the 460 MPa column rather than 500 MPa. The general material-grade statements in the knowledge datasets must not be interpreted as permitting fy=500 MPa in the current supported beam/slab/column calculation inputs.

## Validation performed

- `python -m pytest -q`: **77 passed**.
- `python -m benchmarks.run_benchmarks`: BM001–BM006 passed under the suite’s documented analytical / independent NumPy reference methods; this is not an OpenSees run.
- `python -m compileall -q app.py lode tests`: passed.
- Both JSON knowledge files parse successfully.
- Added regression tests cover minimum links, 0.95 factor, absolute maximum shear stress rejection, minimum and maximum beam steel, clear bar spacing, shear-link fyv cap, frame mechanism rejection and successful frame stability diagnostics.

## Not performed / remaining review

- No full Streamlit browser smoke test was performed in this environment.
- No live Groq request was made.
- No OpenSees comparison was run as part of this increment.
- No independent engineer sign-off or full clause-by-clause review of the complete BS 8110 knowledge base was performed.
- The `vc` value remains user-entered; the application does not yet derive it from Table 3.8 based on the actual longitudinal reinforcement and section depth.
- No transverse leg-spacing check against the 150 mm bar-distance provision has been added; this increment checks longitudinal link spacing and one-layer longitudinal bar fit only.
