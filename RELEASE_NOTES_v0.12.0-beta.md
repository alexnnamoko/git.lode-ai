# LODE.ai / Atlas.ai — v0.12.0-beta

## Phase 1 critical engineering fixes

- Beam link design now uses the BS 8110-1:1997 `0.95 fyv` shear reinforcement factor and applies minimum links throughout the prototype beam.
- Beam design now rejects shear stress above `min(0.8√fcu, 5 N/mm²)` even when the user has not entered `vc`.
- Rectangular beam longitudinal reinforcement is checked against the Table 3.25 minimum, the 4% maximum, and one-layer horizontal clear-spacing requirement.
- Streamlit beam form now requests maximum aggregate size for the bar-fit check.
- 2D frame analysis now performs a normalized stiffness stability check and rejects detected mechanisms / near-singular free stiffness systems.
- BS 8110 knowledge records were aligned with the corrected shear factor and beam shear-link strength limit.

## Validation

- 77 automated tests passed using `python -m pytest -q`.
- BM001–BM006 passed using `python -m benchmarks.run_benchmarks`; BM005–BM006 are cross-implementation checks against the separate NumPy solver, not OpenSees.
- Python compilation passed.
- Knowledge-base JSON validation passed.

## Limitations

This is a limited academic prototype increment, not a complete or certified BS 8110 design package. It does not add full shear table automation, transverse leg spacing checks, compression reinforcement design, complete detailing, nonlinear frame analysis, OpenSees validation or professional approval. See `PHASE_1_CRITICAL_FIXES.md`.
