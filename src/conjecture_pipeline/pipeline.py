from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .llm_client import OpenAICompatibleClient
from .privacy import redact_for_public
from .prompts import render_prompt
from .schemas import merge_candidates, normalize_review_result, normalize_search_result, write_json


SYSTEM_PROMPT = (
    "You are a mathematical conjecture-discovery assistant. "
    "Return JSON only. Preserve publication safety and do not echo secrets or identifiers."
)


def run_pipeline(
    *,
    region_spec: dict[str, Any],
    out_dir: Path,
    dry_run: bool,
    allow_raw_input_to_model: bool,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    prompts_dir = out_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)

    region_for_model = region_spec if allow_raw_input_to_model else redact_for_public(region_spec)
    region_json = json.dumps(region_for_model, indent=2, ensure_ascii=False)

    stage1_prompt = render_prompt(
        "stage1_search.md",
        candidate_count=str(region_spec["candidate_count"]),
        region_json=region_json,
    )
    (prompts_dir / "stage1_search.prompt.txt").write_text(stage1_prompt, encoding="utf-8")

    if dry_run:
        return {
            "status": "dry_run",
            "saved_prompts": [str(prompts_dir / "stage1_search.prompt.txt")],
        }

    client = OpenAICompatibleClient.from_env()
    raw_search_result = client.chat_json(SYSTEM_PROMPT, stage1_prompt)
    search_result = normalize_search_result(raw_search_result, region_spec["candidate_count"])
    write_json(out_dir / "stage1_search.public.json", redact_for_public(search_result))

    stage2_prompt = render_prompt(
        "stage2_review.md",
        region_json=region_json,
        search_result_json=json.dumps(redact_for_public(search_result), indent=2, ensure_ascii=False),
    )
    (prompts_dir / "stage2_review.prompt.txt").write_text(stage2_prompt, encoding="utf-8")

    raw_review_result = client.chat_json(SYSTEM_PROMPT, stage2_prompt)
    review_result = normalize_review_result(raw_review_result)
    write_json(out_dir / "stage2_review.public.json", redact_for_public(review_result))

    merged = merge_candidates(search_result, review_result)
    write_json(out_dir / "final_candidates.public.json", redact_for_public(merged))
    write_json(out_dir / "region_spec.public.json", redact_for_public(region_spec))

    return {
        "status": "completed",
        "search_result_path": str(out_dir / "stage1_search.public.json"),
        "review_result_path": str(out_dir / "stage2_review.public.json"),
        "final_result_path": str(out_dir / "final_candidates.public.json"),
    }
