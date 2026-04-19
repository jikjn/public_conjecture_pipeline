# Public Conjecture Pipeline

This folder packages the paper's three-stage conjecture workflow into a GitHub-safe public scaffold:

1. Region-driven search from explicit local evidence modules.
2. Reflective semantic validation on foundationality, novelty, and potential significance.
3. Lean-oriented formalization plus optional `exact?` / `aesop` probing.

The implementation is designed for public release:

- API keys are read from environment variables only.
- Raw transcripts are not written to disk by default.
- Public artifacts are redacted before they are saved.
- Example inputs are synthetic and publication-safe.

## Method Mapping

The program follows the paper's structure directly:

- Input region `R = (D, E, P, S)`:
  - `D`: region description
  - `E`: local evidence modules
  - `P`: partial or weak results
  - `S`: optional candidate pool
- Search output:
  - `(domain, proxy, relation, evidence)` plus natural-language statement, object class, invariants, and template fields
- Reflective review output:
  - foundationality, novelty, potential significance
  - rationales, risk flags, retain/defer decision
- Formal output:
  - simplified Lean theorem skeleton
  - optional parse, `exact?`, and `aesop` probe results

## Layout

- [`prompts/stage1_search.md`](./prompts/stage1_search.md)
- [`prompts/stage2_review.md`](./prompts/stage2_review.md)
- [`examples/region_spec.example.json`](./examples/region_spec.example.json)
- [`examples/reviewed_candidates.example.json`](./examples/reviewed_candidates.example.json)
- [`PRIVACY.md`](./PRIVACY.md)

## Install

```powershell
cd C:\Users\33032\Downloads\icml2025_math_conjectures_adapted\public_conjecture_pipeline
pip install -e .
```

## Quick Start

Dry run, prompt generation only:

```powershell
conjecture-pipeline run-pipeline `
  --region examples/region_spec.example.json `
  --out runs\demo `
  --dry-run
```

Formalization only, from the included reviewed-candidate example:

```powershell
conjecture-pipeline formalize `
  --input examples/reviewed_candidates.example.json `
  --out runs\formal-demo `
  --validate-lean
```

Full pipeline against an OpenAI-compatible endpoint:

```powershell
$env:CONJECTURE_PIPELINE_BASE_URL = "https://api.openai.com/v1"
$env:CONJECTURE_PIPELINE_API_KEY = "..."
$env:CONJECTURE_PIPELINE_MODEL = "gpt-5-mini"

conjecture-pipeline run-pipeline `
  --region examples/region_spec.example.json `
  --out runs\demo
```

By default the tool redacts the region input before it is sent to the model. Use `--allow-raw-input-to-model` only when the source material is already safe to share with the model provider.

## Lean Validation

The generated Lean is intentionally simplified and publication-safe. It mirrors the paper's unified placeholder style:

- `Object`
- `InClass`
- `HasProxy`
- `HasInvariant`
- relation predicates such as `PhaseTransitionRel` or `EquivalenceRel`

`--validate-lean` compiles probe files with the local `lean` binary. If `exact?` or `aesop` are unavailable in the current Lean environment, the result is reported as `unavailable` instead of crashing the pipeline.

For a Mathlib-backed project, run the command from that project directory and pass:

```powershell
conjecture-pipeline formalize `
  --input path\to\final_candidates.public.json `
  --out runs\formal-demo `
  --validate-lean `
  --use-lake `
  --lean-project-dir C:\path\to\lean-project `
  --imports Mathlib
```

## Recommended Public Repo Contents

Safe to commit:

- `prompts/`
- `src/`
- `examples/`
- `README.md`
- `PRIVACY.md`

Do not commit:

- `.env`
- raw provider transcripts
- unredacted region descriptions
- private experimental notes
- unpublished candidate corpora with identifying context
