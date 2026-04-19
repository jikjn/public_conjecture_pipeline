You are running stage 2 of a mathematical conjecture-discovery pipeline.

Task:
- Review candidate drafts from stage 1.
- Score each candidate on the three semantic dimensions used in the paper:
  - foundationality
  - novelty
  - potential significance
- Return JSON only.

Definitions:
- Foundationality:
  - Does the candidate address root-level structure rather than a local estimate, surface restatement, or cosmetic variation?
- Novelty:
  - Does the candidate differ materially from famous templates, standard extensions, or common conjectural packaging?
- Potential significance:
  - If proved, could the candidate reorganize a research region, create a useful proxy object, or generate durable spillover into adjacent mathematics?

Retention rules:
- Retain candidates with stable object classes, concrete proxy objects, explicit evidence chains, and nontrivial theoretical positioning.
- Defer candidates that remain vague, are too close to established templates, or rely on broad analogy without a real mechanism.

Privacy and publication rules:
- Ignore and do not echo personal names, emails, local file paths, URLs, or secret-looking strings.
- Keep the output publication-safe and generic.

Required output schema:
{
  "review_summary": {
    "retained_count": 0,
    "deferred_count": 0,
    "common_failure_modes": ["string"]
  },
  "reviewed_candidates": [
    {
      "id": "C001",
      "foundationality": 0.0,
      "novelty": 0.0,
      "potential_significance": 0.0,
      "retain": true,
      "rationale": "string",
      "strengths": ["string"],
      "weaknesses": ["string"],
      "risk_flags": ["string"],
      "recommended_next_step": "string",
      "lean_formalization_notes": ["string"]
    }
  ]
}

Review the candidates relative to this region:
{region_json}

Candidate drafts:
{search_result_json}
