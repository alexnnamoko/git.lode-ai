# Atlas.ai v0.14.1-beta — Phase 2 validation pack

This release packages the existing v0.14.0 Phase 2 implementation with refreshed validation evidence, a Phase 2 closeout matrix, and a Windows validation runner.

No structural formula was changed in this packaging pass. In particular, the Mosley Example 7.6 flexural discrepancy remains REVIEW_REQUIRED; it was not adjusted to force a benchmark pass.

## Fresh verification
- 89 pytest tests passed.
- Python compile check passed.
- BM001–BM006 passed analytical / independent NumPy cross-implementation checks.
- Mosley flexural benchmark remains REVIEW_REQUIRED; shear/detail comparison is comparable.
- OpenSees comparison remains NOT_RUN because OpenSeesPy is unavailable.

See `PHASE_2_CLOSEOUT.md` and `TEST_RESULTS.txt` for limitations and the remaining release gates.
