# Release notes — v0.14.2-beta Task 1–3 refinement

- Updated flexural reinforcement factor for the supported 250–460 MPa grades to 0.95fy, based on BS 8110-1:1997 Table 3.1 Note 1 and the foreword's amendment explanation. Grade 500 remains rejected.
- Updated RAG rule records and Q&A entries to explain the Grade 460 amendment note and distinguish it from the generic 0.87fy equation printed in 3.4.4.4.
- Expanded BM005/BM006 regression comparisons to include nodal rotations and all six member local end-action components.
- Added standalone OpenSees Tcl script to export nodal responses, support reactions and member local-force vectors for BM005/BM006.
- Formally excluded automatic frame-to-member RC design from the current prototype scope.
- Validation: 89 pytest tests passed; BM001–BM006 pass; Mosley Example 7.6 flexural area difference is 1.19% under the declared inputs.
- OpenSees nodal comparison uses the user's recorded standalone OpenSees run; member local-force OpenSees comparison remains pending until the new Tcl output is supplied.
