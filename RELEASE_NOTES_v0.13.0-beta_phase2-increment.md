# Atlas.ai v0.13.0-beta — Phase 2 increment

## Implemented in this increment
- One-way slab reinforcement is selected against both calculated flexural demand and a minimum-steel screen based on the stated Table 3.25 endpoint values (0.24% at fy=250 MPa; 0.13% at fy=460 MPa, interpolated between them).
- Main reinforcement spacing is limited to the lesser of 3d and 750 mm in this preliminary workflow.
- Optional slab self-weight can be added using entered concrete unit weight (default 24 kN/m³); an explicit flag prevents accidental double-counting when the entered dead load already includes slab self-weight.
- Slab arithmetic verification now separately checks minimum steel and maximum main-bar spacing.

## Important limits
- This increment is based on the available v0.12.1-beta source archive. The previously referenced v0.13.0-beta archive was not available in the Library, so this release does not claim to include any absent v0.13.0 code.
- Minimum-steel interpretation, bar grade applicability and spacing limits must be confirmed against the licensed BS 8110-1:1997 and project specifications before academic or engineering use.
- Deflection remains a basic span/depth screen; no complete serviceability design is added here.
- No OpenSees execution or textbook worked-example benchmark is claimed in this increment. Those require matching model definitions and source/reference pages.
- Not a certified design tool; engineer review remains mandatory.
