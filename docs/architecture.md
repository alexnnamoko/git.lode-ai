# Atlas.ai system and harness architecture

## 1. System overview

Atlas.ai is a Streamlit application that combines an AI interface with deterministic engineering functions, drawing-processing utilities and a small application-side harness. The harness controls selected tool calls; it does not replace the underlying calculation engines or make the system an autonomous or certified engineering system.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit application\napp.py]
    UI --> H[Harness controller]
    H --> V[Task input validation\nschemas.py]
    V --> O[Deterministic task orchestrator]
    O --> R[Allowlisted tool router]
    R --> T1[Groq text adviser]
    R --> T2[Groq vision]
    R --> T3[Beam statics]
    R --> T4[2D frame analysis]
    R --> T5[RC beam / slab / column tools]
    R --> T6[Drawing and retrieval workflows]
    T1 --> A[Output assessment]
    T2 --> A
    T3 --> A
    T4 --> A
    T5 --> A
    T6 --> A
    A --> C[Result returned to Streamlit]
    H --> L[Session audit record]
    C --> U
```

## 2. Harness execution sequence

For a harness-wrapped task, the current execution sequence is:

1. The Streamlit workflow selects a named task and a registered application function.
2. `schemas.py` checks the task's required inputs and selected value constraints.
3. `orchestrator.py` maps the task name to its permitted tool name. The requested tool must match this mapping.
4. `tool_router.py` calls a function registered by the application. It does not expose arbitrary shell or Python execution to the language model.
5. The existing application function performs the requested work. AI requests use the configured Groq client; numerical calculations use the relevant Python calculation module.
6. `safety.py` attaches a review status and prototype notice to applicable dictionary results. This is a workflow warning, not a proof that a calculation is correct.
7. `audit.py` creates a record of the task, status, elapsed time and a bounded/redacted input summary. In the current application, records are held in Streamlit session state and can be exported by the user.
8. The result is returned to the relevant Streamlit page.

## 3. Harness modules

| Module | Responsibility |
|---|---|
| `lode/harness/controller.py` | Coordinates validation, routing, execution, output assessment and audit recording. |
| `lode/harness/orchestrator.py` | Maintains the deterministic task-to-tool allowlist. |
| `lode/harness/tool_router.py` | Registers and invokes approved Python callables. |
| `lode/harness/schemas.py` | Defines required inputs and selected validation rules for supported tasks. |
| `lode/harness/context_manager.py` | Builds bounded task context and includes only drawing observations marked `Verified by engineer`. |
| `lode/harness/safety.py` | Adds prototype notices and flags outputs that require review. |
| `lode/harness/audit.py` | Creates bounded audit records and redacts configured sensitive fields. |

## 4. Existing engineering and AI components

| Component | Location | Role |
|---|---|---|
| Streamlit interface | `app.py` | User interaction and workflow coordination. |
| Groq model client | `lode/ai/` | Hosted text and image model requests. |
| Drawing processing | `lode/drawing/`, `lode/vision/` | PDF/image preprocessing, OCR and observation validation. |
| Structural analysis | `lode/analysis/` | Beam statics and 2D frame analysis. |
| RC calculations | `lode/engine/` | Selected beam, one-way slab and short axially loaded column calculations. |
| Knowledge retrieval | `lode/knowledge/` | Retrieval from supplied BS 8110 reference datasets. |
| Result checks | `lode/verification/` | Selected arithmetic and design-result checks. |
| Benchmarks | `benchmarks/` | Repeatable cases and reference calculations. |

## 5. Current implementation boundaries

The current harness is an initial, in-process control layer. It is not a general-purpose agent runtime. In particular:

- It does not provide persistent database-backed audit history; records currently live in the Streamlit session.
- It does not provide user accounts, role-based access control or multi-user project storage.
- It does not independently prove the correctness of every engineering result. The output assessment primarily adds review flags and notices.
- It does not replace the engineering calculation modules, design verification functions or qualified engineering review.
- It does not make AI-proposed drawing observations verified facts. Only observations explicitly marked as verified by an engineer are included in the verified-observation context.
- It does not provide full-building finite-element analysis or establish compliance with all provisions of BS 8110.
- It does not include OpenSees verification results. The Tcl scripts under `benchmarks/opensees/` are prepared inputs; independent execution and comparison remain outstanding.

## 6. Reproducing the checks

Run the automated test suite from the repository root:

```powershell
python -m pytest -q
```

Run the structural benchmark runner:

```powershell
python -m benchmarks.run_benchmarks
```

For the OpenSees comparison, use the model scripts and instructions in `benchmarks/opensees/`. Record the OpenSees version, model assumptions, output files and comparison tolerance before reporting a benchmark as independently verified.
