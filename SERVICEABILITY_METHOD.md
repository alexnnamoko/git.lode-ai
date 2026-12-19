# Atlas.ai beam serviceability method — v0.15.0-beta

## Supported application

This implementation is limited to a simply supported, rectangular reinforced-concrete beam carrying a full-span uniformly distributed load. The beam design routine supplies the ultimate mid-span moment, effective depth, required tension steel and provided tension steel. The serviceability routine then applies the BS 8110-1 simplified span/effective-depth method and reinforcement-spacing crack-control method.

This is not a general serviceability engine for continuous frames, flanged sections, non-uniform loading, multiple reinforcement layers or unusual exposure conditions.

## 1. Deflection control by span/effective-depth ratio

**Code basis:** BS 8110-1:1997 clauses 3.4.6.3–3.4.6.7 and Tables 3.9–3.11.

### 1.1 Actual ratio

\[
(L/d)_{actual}=L_{eff}/d
\]

For a simply supported rectangular beam, Table 3.9 gives a basic permissible ratio of 20.

The Table 3.9 ratios are based on limiting total deflection to approximately span/250. For spans up to 10 m, the method normally also aims to limit the part of deflection occurring after finishes and partitions to the lesser of span/500 or 20 mm.

### 1.2 Tension reinforcement factor

The service stress estimate follows Table 3.10 equation 8:

\[
f_s=\frac{2 f_y A_{s,req}}{3 A_{s,prov}\,\beta_b}
\]

For this simply supported workflow, no moment redistribution is performed, so \(\beta_b=1.0\).

The tension reinforcement modification factor follows Table 3.10 equation 7:

\[
\alpha_s=0.55+\frac{477-f_s}{120\left(0.9+M/(bd^2)\right)}\leq 2.0
\]

Here, \(M\) is the design ultimate mid-span moment, \(b\) is the rectangular beam width and \(d\) is effective depth. Consistent N and mm units are used in \(M/(bd^2)\).

### 1.3 Compression reinforcement factor

Where the user supplies compression reinforcement area, Table 3.11 equation 9 is applied:

\[
\alpha'_s=1+\frac{x}{3+x}\leq1.5,
\qquad x=\frac{100A'_{s,prov}}{bd}
\]

If no compression steel area is entered, \(\alpha'_s=1.0\).

### 1.4 Long spans

For spans exceeding 10 m, clause 3.4.6.4 requires the Table 3.9 ratio to be multiplied by \(10/L\) where limitation of the increase in deflection after construction of partitions and finishes is required. The UI records this selection; when the span exceeds 10 m and the selection is missing, the deflection result is NOT CHECKED.

### 1.5 Creep and shrinkage

The tabulated ratios already account for normal creep and shrinkage. Under clause 3.4.6.7, a suitable reduction to the permissible ratio is required where free shrinkage strain is expected to exceed 0.00075, the creep coefficient exceeds 3, or other abnormally adverse conditions apply. The standard says a reduction greater than 15% is unlikely to be required; it does not prescribe one universal reduction percentage.

Atlas therefore does not invent a default adverse-condition reduction. If the trigger is entered, the user must provide an engineer-selected reduction; otherwise the deflection check is NOT CHECKED.

### 1.6 Final comparison

\[
(L/d)_{allowable}=20\times\alpha_s\times\alpha'_s\times\alpha_{long}\times\alpha_{creep/shrinkage}
\]

The ratio check passes when:

\[
(L/d)_{actual}\leq(L/d)_{allowable}
\]

This is the BS 8110-1 simplified ratio method. It does not calculate a direct deflection value in millimetres.

## 2. Flexural crack control by reinforcement spacing

**Code basis:** BS 8110-1:1997 clauses 3.4.7 and 3.12.11.2.1–3.12.11.2.5.

For normal internal/external exposure where a 0.3 mm crack-width limitation is appropriate, the code permits crack control by the prescribed reinforcement-spacing rules. If wider spacing is required, crack widths should be calculated by the relevant BS 8110-2 method.

Atlas implements the stress-based alternative in clause 3.12.11.2.4:

\[
s_{clear,max}=\min\left(\frac{47000}{f_s},300\text{ mm}\right)
\]

The nearest tension bar to the beam side face is limited by clause 3.12.11.2.5 to no more than half the permitted clear spacing.

The current implementation is used for beams when normal internal/external exposure is selected. The 50 mm cover qualification in clause 3.12.11.2.1 applies to slabs, not beams. It assumes one symmetric layer of equal-diameter tension bars. The assumed side-face clear gap is half the clear gap between adjacent bars. The actual reinforcement drawing must be checked against this assumed arrangement.

The program does not calculate a numerical crack width. A spacing-rule PASS must not be described as a predicted crack width or proof that all durability requirements are satisfied.

## 3. Software benchmark

`benchmarks/serviceability_benchmarks.py` contains SLS-BM001. It uses the beam geometry and loading from the project's Mosley & Bungey Example 7.6 case, then independently evaluates the BS 8110-1 equations above. The benchmark compares the independent formula implementation with Atlas outputs. The textbook example is the geometry/load reference; SLS-BM001 is not claimed to be a published textbook serviceability answer.

Automated regression coverage is in `tests/test_serviceability.py` and includes pass/fail cases, long-span adjustment, adverse creep/shrinkage handling, compression reinforcement, crack-spacing failure and conditions where the simplified check must return NOT CHECKED.

## 4. Explicit exclusions

- Direct curvature-based deflection calculation under BS 8110-2.
- Numerical crack-width calculation.
- Vibration, lateral deflection, settlement or detailed construction-sequence/time-dependent prediction.
- Continuous/frame members, flanged beams, non-UDL load patterns, multiple tension-bar layers and unusual exposure conditions.
- Any claim of independent engineering approval, certification or construction readiness.
