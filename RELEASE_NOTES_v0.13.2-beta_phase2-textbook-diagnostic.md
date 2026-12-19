# Atlas.ai v0.13.2-beta — Phase 2 textbook diagnostic

- Added a sourced benchmark for Mosley, Bungey & Hulse, 5th edition, Examples 7.6 and 7.7.
- Added optional support-width treatment to the beam engine: shear at the support face for the maximum shear-stress screen and at distance d from the face for link design. Existing behavior is retained when no support width is entered.
- Added a regression test for the textbook benchmark and a transparent REVIEW_REQUIRED result for the flexural mismatch.
- Beam flexure is not changed in this increment. Atlas requires approximately 1829.9 mm² in this input case versus the textbook’s 1696 mm²; verify the formula against licensed BS 8110 before revising it.
- Shear comparison is closer: Atlas computes approximately 172.8 kN at d from the support face and recommends 255 mm R10 links; the textbook rounds to 173 kN and provides 250 mm. Check rounding/detailing conventions before release.
- 81 tests pass; compileall passes. BM001–BM006 remain closed-form / independent NumPy checks; no OpenSees execution is claimed.
