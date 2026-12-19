# LODE.ai / Atlas.ai v0.15.0-beta — Serviceability refinement

## Implemented
- BS 8110-1 span/effective-depth check for simply supported rectangular UDL beams.
- Table 3.10 tension reinforcement modification factor using equation 7 and service stress from equation 8.
- Table 3.11 compression reinforcement factor using equation 9.
- Long-span factor for spans >10 m when post-construction deflection limitation is selected.
- Adverse creep/shrinkage review trigger corrected to free shrinkage strain >0.00075 or creep coefficient >3; no universal reduction is invented.
- Flexural crack-spacing control using the stress-based route in 3.12.11.2.4 and side-face check in 3.12.11.2.5.
- Independent SLS-BM001 calculation benchmark and serviceability regression tests.
- Streamlit input and result presentation updated.

## Explicit limitations
- No direct curvature-based deflection calculation under BS 8110-2.
- No numerical crack-width calculation.
- No vibration, lateral deflection, settlement or detailed time-dependent prediction.
- No continuous/frame, flanged, non-UDL, multiple-layer reinforcement or unusual exposure serviceability checks.
- Normal creep/shrinkage assumed unless adverse values are entered; engineer must select any adverse-condition reduction.

## Verification
The benchmark is an independent formula-level implementation against the stated BS 8110-1 equations and the project Mosley Example 7.6 beam geometry. Automated tests verify pass/fail, long-span adjustment, adverse creep/shrinkage handling, crack-spacing failure and input limitations. These are software checks, not independent structural-engineering approval.
