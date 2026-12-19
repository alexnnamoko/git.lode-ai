# Release notes — v0.14.3-beta OpenSees member verification update

- Completed standalone OpenSees 3.8.0 verification for BM005 and BM006 using the user-executed Tcl script output supplied 2026-12-13.
- 42/42 nodal translation, rotation and support reaction comparisons PASS.
- 48/48 member local end-action components PASS across two cases and four frame elements.
- OpenSees `localForce` vectors match Atlas `[Ni, Vi, Mi, Nj, Vj, Mj]` ordering and signs for the tested element orientations; no sign remapping was required.
- Acceptance criteria: 0.1% relative tolerance for non-zero values; 1e-8 absolute tolerance for near-zero values.
- Corrected an extra empty CSV field in the Tcl ELEMENT-row writer for future runs.
- Phase 2 remains OPEN: complete serviceability checks, live UI/provider/deployment tests and independent engineering review remain outstanding.
- Scope remains limited to idealised 2D linear-elastic frame response; this is not validation of RC design or real-building behaviour.
