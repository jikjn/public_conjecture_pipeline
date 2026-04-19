from __future__ import annotations

import argparse
from pathlib import Path

from .lean_validation import validate_candidates
from .pipeline import run_pipeline
from .privacy import redact_for_public
from .schemas import extract_candidate_list, load_json, normalize_region_spec, write_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="conjecture-pipeline",
        description="Privacy-safe conjecture search, review, and Lean formalization scaffold.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    pipeline_parser = subparsers.add_parser("run-pipeline", help="Run stage 1 and stage 2.")
    pipeline_parser.add_argument("--region", required=True, help="Path to a region spec JSON file.")
    pipeline_parser.add_argument("--out", required=True, help="Output directory.")
    pipeline_parser.add_argument("--dry-run", action="store_true", help="Write prompts only.")
    pipeline_parser.add_argument(
        "--allow-raw-input-to-model",
        action="store_true",
        help="Send the raw region spec to the model instead of a redacted version.",
    )

    formalize_parser = subparsers.add_parser("formalize", help="Generate Lean scaffolding and optional probes.")
    formalize_parser.add_argument("--input", required=True, help="Path to candidate JSON.")
    formalize_parser.add_argument("--out", required=True, help="Output directory.")
    formalize_parser.add_argument("--imports", default="", help="Comma-separated Lean imports, for example Mathlib.")
    formalize_parser.add_argument("--validate-lean", action="store_true", help="Run Lean probes.")
    formalize_parser.add_argument("--lean-bin", default="lean", help="Lean executable name or path.")
    formalize_parser.add_argument("--use-lake", action="store_true", help="Run probes with `lake env`.")
    formalize_parser.add_argument(
        "--lean-project-dir",
        default="",
        help="Lean project directory to use when `--use-lake` is enabled.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "run-pipeline":
        region_spec = normalize_region_spec(load_json(args.region))
        result = run_pipeline(
            region_spec=region_spec,
            out_dir=Path(args.out),
            dry_run=args.dry_run,
            allow_raw_input_to_model=args.allow_raw_input_to_model,
        )
        print(f"status={result['status']}")
        for key, value in result.items():
            if key != "status":
                print(f"{key}={value}")
        return 0

    if args.command == "formalize":
        raw_data = load_json(args.input)
        candidates = extract_candidate_list(raw_data)
        imports = [item.strip() for item in args.imports.split(",") if item.strip()]
        result = validate_candidates(
            candidates=candidates,
            out_dir=Path(args.out),
            imports=imports,
            validate_lean=args.validate_lean,
            lean_bin=args.lean_bin,
            use_lake=args.use_lake,
            lean_project_dir=Path(args.lean_project_dir) if args.lean_project_dir else None,
        )
        write_json(Path(args.out) / "input_candidates.public.json", redact_for_public({"candidates": candidates}))
        print(f"generated_lean_path={result['generated_lean_path']}")
        if args.validate_lean:
            print(f"validation_records={len(result['validation'])}")
        return 0

    parser.error("Unknown command")
    return 2
