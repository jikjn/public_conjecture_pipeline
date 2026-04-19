You are running stage 1 of a mathematical conjecture-discovery pipeline.

Task:
- Work from a mathematical region, not from unconstrained proposition generation.
- Search for candidate drafts only in regions that already exhibit a pre-major-conjecture state.
- Return JSON only.

Operating principles from the paper:
- Prefer region-driven search over proposition-driven brainstorming.
- Look for explicit local evidence modules:
  - stable empirical regularities
  - weak-result chains
  - explicit local obstructions
  - high-fidelity proxy objects
  - tensions of the form "main term or boundary behavior known while the hard residual mechanism remains unresolved"
- Reject template migration:
  - do not restate a famous conjecture with different nouns
  - do not produce a cosmetic extension of known theory
  - do not use vague cross-domain analogy without a checkable proxy object

Privacy and publication rules:
- Ignore and do not echo personal names, emails, local file paths, URLs, or secret-looking strings.
- Do not invent confidential provenance.
- Keep the output publication-safe and generic.

Required output schema:
{
  "search_summary": {
    "region_assessment": "string",
    "why_this_region_is_pre_major_conjecture": ["string"],
    "rejected_patterns": ["string"]
  },
  "candidates": [
    {
      "id": "C001",
      "title": "string",
      "natural_language_statement": "string",
      "domain": "string",
      "proxy_object": "string",
      "relation_type": "string",
      "evidence_chain": ["string"],
      "object_class": "string",
      "invariants": ["string"],
      "statement_template": "string",
      "why_not_template_migration": "string",
      "risk_flags": ["string"],
      "confidence": 0.0
    }
  ]
}

Hard constraints:
- Produce exactly {candidate_count} candidates.
- Every candidate must have a concrete proxy object.
- Every candidate must preserve the evidence chain.
- Every candidate must be specific enough for later Lean placeholder formalization.

Region input:
{region_json}
