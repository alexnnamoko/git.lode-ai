# Frame analysis to reinforced-concrete member design — prototype scope decision

**Decision: formally exclude automatic frame-to-member RC design from the current prototype release.**

Atlas may analyse supported planar 2D elastic frames and report nodal displacements, support reactions, member end actions and equilibrium/stability diagnostics. These are analysis outputs only. They must not be passed automatically into the current simply-supported, full-span-UDL beam design routine.

## Why this is excluded

The current beam design routine assumes a simply supported rectangular beam under a full-span UDL. It does not design members for end moments, hogging/sagging envelopes, axial force interaction, pattern loading, moment redistribution, column restraint effects, or multiple load combinations from a frame model. Treating a rigid-frame end-action vector as if it were a simply-supported UDL case would be a mechanically invalid conversion.

## User-facing rule

When frame analysis is run, label the result **FRAME ANALYSIS ONLY — MEMBER DESIGN NOT PERFORMED**. Show the reported member end actions as analysis results for review/export. Do not create reinforcement recommendations from them. A user must not interpret a frame-analysis result as a completed BS 8110 member design.

## Future entry criteria

A separate continuous/frame-member design module may be considered only after it supports and tests: (1) governing load combinations and pattern loading; (2) member action envelopes across each member; (3) axial force plus biaxial/uniaxial moment interaction where applicable; (4) hogging and sagging beam section design; (5) moment redistribution constraints and equilibrium; (6) shear design at governing sections; (7) serviceability; (8) reinforcement continuity, anchorage, laps and detailing; and (9) independent benchmark validation against published examples and a trusted structural analysis/design reference.

**Release limitation:** this exclusion is intentional and is not a defect in the currently supported beam workflow. The prototype remains a limited engineering assistant and requires qualified engineer review.
