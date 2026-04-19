from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _require_keys(data: dict[str, Any], keys: list[str], label: str) -> None:
    missing = [key for key in keys if key not in data]
    if missing:
        raise ValueError(f"{label} is missing required keys: {', '.join(missing)}")


def _ensure_list_of_strings(value: Any) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        return [str(value)]
    return [str(item) for item in value]


def load_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str | Path, data: Any) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def normalize_region_spec(data: dict[str, Any]) -> dict[str, Any]:
    _require_keys(
        data,
        [
            "region_name",
            "description",
            "local_evidence_modules",
            "partial_results",
            "candidate_pool",
            "constraints",
            "candidate_count",
        ],
        "Region spec",
    )
    evidence_modules = []
    for item in data["local_evidence_modules"]:
        if isinstance(item, dict):
            evidence_modules.append(
                {
                    "name": str(item.get("name", "")),
                    "description": str(item.get("description", "")),
                }
            )
        else:
            evidence_modules.append({"name": "", "description": str(item)})
    return {
        "region_name": str(data["region_name"]),
        "description": str(data["description"]),
        "local_evidence_modules": evidence_modules,
        "partial_results": _ensure_list_of_strings(data["partial_results"]),
        "candidate_pool": _ensure_list_of_strings(data["candidate_pool"]),
        "constraints": _ensure_list_of_strings(data["constraints"]),
        "candidate_count": int(data["candidate_count"]),
    }


def normalize_search_result(data: dict[str, Any], candidate_count: int) -> dict[str, Any]:
    candidates = []
    for index, raw in enumerate(data.get("candidates", []), start=1):
        candidate_id = str(raw.get("id", f"C{index:03d}"))
        candidates.append(
            {
                "id": candidate_id,
                "title": str(raw.get("title", "")),
                "natural_language_statement": str(raw.get("natural_language_statement", "")),
                "domain": str(raw.get("domain", "")),
                "proxy_object": str(raw.get("proxy_object", "")),
                "relation_type": str(raw.get("relation_type", "")),
                "evidence_chain": _ensure_list_of_strings(raw.get("evidence_chain")),
                "object_class": str(raw.get("object_class", "")),
                "invariants": _ensure_list_of_strings(raw.get("invariants")),
                "statement_template": str(raw.get("statement_template", "")),
                "why_not_template_migration": str(raw.get("why_not_template_migration", "")),
                "risk_flags": _ensure_list_of_strings(raw.get("risk_flags")),
                "confidence": float(raw.get("confidence", 0.0)),
            }
        )
    if len(candidates) != candidate_count:
        raise ValueError(
            f"Stage 1 returned {len(candidates)} candidates but {candidate_count} were requested."
        )
    return {
        "search_summary": data.get("search_summary", {}),
        "candidates": candidates,
    }


def normalize_review_result(data: dict[str, Any]) -> dict[str, Any]:
    reviewed = []
    for raw in data.get("reviewed_candidates", []):
        reviewed.append(
            {
                "id": str(raw.get("id", "")),
                "foundationality": float(raw.get("foundationality", 0.0)),
                "novelty": float(raw.get("novelty", 0.0)),
                "potential_significance": float(raw.get("potential_significance", 0.0)),
                "retain": bool(raw.get("retain", False)),
                "rationale": str(raw.get("rationale", "")),
                "strengths": _ensure_list_of_strings(raw.get("strengths")),
                "weaknesses": _ensure_list_of_strings(raw.get("weaknesses")),
                "risk_flags": _ensure_list_of_strings(raw.get("risk_flags")),
                "recommended_next_step": str(raw.get("recommended_next_step", "")),
                "lean_formalization_notes": _ensure_list_of_strings(raw.get("lean_formalization_notes")),
            }
        )
    return {
        "review_summary": data.get("review_summary", {}),
        "reviewed_candidates": reviewed,
    }


def merge_candidates(search_result: dict[str, Any], review_result: dict[str, Any]) -> dict[str, Any]:
    review_by_id = {item["id"]: item for item in review_result["reviewed_candidates"]}
    merged = []
    for candidate in search_result["candidates"]:
        review = review_by_id.get(candidate["id"])
        if review is None:
            raise ValueError(f"Missing review record for candidate {candidate['id']}")
        merged.append(
            {
                **candidate,
                "semantic_review": review,
                "retain_for_formalization": review["retain"],
            }
        )
    return {
        "search_summary": search_result.get("search_summary", {}),
        "review_summary": review_result.get("review_summary", {}),
        "candidates": merged,
    }


def extract_candidate_list(data: dict[str, Any]) -> list[dict[str, Any]]:
    if "candidates" in data and isinstance(data["candidates"], list):
        return data["candidates"]
    if "reviewed_candidates" in data and isinstance(data["reviewed_candidates"], list):
        return data["reviewed_candidates"]
    raise ValueError("Input JSON does not contain a candidate list.")
