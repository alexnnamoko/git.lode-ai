# LODE.ai / Atlas.ai

Academic research prototype for multimodal reinforced-concrete design support and structural analysis.

**Status:** prototype v0.11.3-beta  
**Use limitation:** outputs are not construction approval or professional engineering sign-off. All inputs, assumptions, calculations, code references and drawing interpretations require independent review by a qualified engineer.

## Architecture

See [System and harness architecture](docs/architecture.md) for the component diagram, execution sequence and current implementation boundaries.

## Main components

- `app.py` — Streamlit application and workflow integration.
- `lode/ai/` — Groq client and AI conversation context.
- `lode/harness/` — task routing, input contracts, allowlisted tool execution, output assessment and session audit records.
- `lode/analysis/` — beam statics and 2D frame analysis.
- `lode/engine/` — selected reinforced-concrete beam, slab and column calculations.
- `lode/drawing/` and `lode/vision/` — drawing preprocessing, OCR, validation and optional image/text evaluation.
- `lode/knowledge/` — BS 8110 retrieval datasets and retrieval functions.
- `lode/verification/` — selected calculation-result checks.
- `benchmarks/` — structural benchmark cases, reference solver and OpenSees input scripts.
- `tests/` — automated regression and component tests.

## Run locally (Windows)

1. Install Python 3.11 and Tesseract OCR.
2. Run `setup_windows.bat`.
3. Copy `.env.example` to `.env` and set `GROQ_API_KEY`.
4. Run `run_lode.bat`.

The application uses Groq for hosted model inference. The model is not run locally. Never commit `.env`, API keys or confidential drawings.

## Tests

From the repository root:

```powershell
python -m pytest -q
```

Run the structural benchmark suite:

```powershell
python -m benchmarks.run_benchmarks
```

BM005 and BM006 currently compare the Atlas frame solver with a separate NumPy reference implementation. The OpenSees Tcl files are prepared for independent comparison but have not been independently run and verified as part of this release.

## Deployment

The app can be deployed with Streamlit Community Cloud using `app.py` as the entry point. Add `GROQ_API_KEY` through the platform's secret settings; do not store credentials in the repository.

## Scope

See [Prototype scope and operating parameters](LODE_AI_PROTOTYPE_0.1_SCOPE_AND_OPERATING_PARAMETERS.md) for supported workflows, assumptions, exclusions and engineering limitations.
