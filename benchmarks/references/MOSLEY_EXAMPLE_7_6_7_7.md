# Independent beam-design reference: Mosley Examples 7.6 and 7.7

**Source:** Mosley, Bungey & Hulse, *Reinforced Concrete Design*, 5th edition,
Examples 7.6–7.7, printed pages 158–162 (uploaded scanned PDF pages 170–174).

## Example 7.6 — bending reinforcement (printed pp. 158–159)
- Simply supported span: 6.0 m
- Characteristic dead load: 40 kN/m, including self-weight
- Characteristic imposed load: 12 kN/m
- Section width: 300 mm; effective depth: 550 mm
- Concrete strength: 30 N/mm²; reinforcement strength: 460 N/mm²
- Ultimate load: 1.4(40) + 1.6(12) = 75.2 kN/m
- Maximum moment: 75.2 × 6² / 8 = 338.4 kNm (book reports 338 kNm)
- Book reports K=0.124, lever arm 456 mm, required steel 1696 mm², and provides 4T25 (1960 mm²).

## Example 7.7 — shear reinforcement (printed pp. 160–162)
- Uses the same beam; support width 300 mm.
- Total span load: 75.2 × 6 = 451 kN.
- Shear at support face: 214 kN; shear at distance d from face: 173 kN.
- At that section, shear stress is 1.05 N/mm² and Table 5.1 value vc=0.56 N/mm².
- Required Asv/sv = 0.62 mm²/mm; book provides two-legged R10 links at 250 mm centres.
- Nominal links: two-legged R10 at 300 mm centres.
- The worked calculation uses 0.95 fyv in the link formula.

## Current Atlas comparison
Run `python -m benchmarks.mosley_example_7_6_7_7`.
The benchmark passes the shear-section arithmetic with the optional `support_width_mm=300` input: Atlas
computes about 172.8 kN at d from the face and a link spacing of 255 mm (book rounds to 250 mm).
Atlas flexural steel remains about 1829.9 mm² vs the book's 1696 mm², so the overall result remains
REVIEW_REQUIRED. These findings are not proof by themselves that the underlying implementation is unsafe
or that the book replaces BS 8110. Confirm design equations and table values against the licensed standard.
