from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from .privacy import redact_for_public
from .schemas import write_json


def relation_predicate_name(relation_type: str) -> str:
    value = relation_type.lower()
    if any(token in value for token in ["phase", "threshold", "transition"]):
        return "PhaseTransitionRel"
    if any(token in value for token in ["equivalence", "correspondence", "holography"]):
        return "EquivalenceRel"
    if "rigidity" in value:
        return "RigidityRel"
    if any(token in value for token in ["propagation", "transfer", "resonance"]):
        return "StructurePropagationRel"
    if "spectral" in value:
        return "SpectralRel"
    return "ConjectureRel"


def generate_scaffold(candidates: list[dict[str, Any]], imports: list[str]) -> str:
    lines: list[str] = []
    if imports:
        for item in imports:
            lines.append(f"import {item}")
        lines.append("")

    lines.extend(
        [
            "set_option autoImplicit false",
            "",
            "abbrev Label := String",
            "",
            "axiom Object : Type",
            "axiom InClass : Label -> Object -> Prop",
            "axiom HasProxy : Label -> Object -> Prop",
            "axiom HasInvariant : Label -> Object -> Prop",
            "axiom SupportsEvidence : Label -> Object -> Prop",
            "axiom PhaseTransitionRel : Label -> Object -> Prop",
            "axiom EquivalenceRel : Label -> Object -> Prop",
            "axiom RigidityRel : Label -> Object -> Prop",
            "axiom SpectralRel : Label -> Object -> Prop",
            "axiom StructurePropagationRel : Label -> Object -> Prop",
            "axiom ConjectureRel : Label -> Object -> Prop",
            "",
        ]
    )

    for candidate in candidates:
        identifier = _lean_identifier(candidate["id"])
        relation_name = relation_predicate_name(candidate.get("relation_type", ""))
        lines.append(f"def {identifier}_prop : Prop :=")
        lines.append("  forall X : Object,")
        lines.append(f"    InClass \"{candidate['id']}.object_class\" X ->")
        lines.append(f"    HasProxy \"{candidate['id']}.proxy_object\" X ->")
        for index, _ in enumerate(candidate.get("invariants", [])):
            lines.append(f"    HasInvariant \"{candidate['id']}.invariant.{index}\" X ->")
        for index, _ in enumerate(candidate.get("evidence_chain", [])):
            lines.append(f"    SupportsEvidence \"{candidate['id']}.evidence.{index}\" X ->")
        lines.append(f"    {relation_name} \"{candidate['id']}.relation\" X")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_probe_source(scaffold: str, candidate: dict[str, Any], mode: str) -> str:
    identifier = _lean_identifier(candidate["id"])
    if mode == "parse":
        proof = _parse_probe(candidate)
    elif mode == "exact":
        proof = f"example : {identifier}_prop := by\n  exact?\n"
    elif mode == "aesop":
        proof = f"example : {identifier}_prop := by\n  aesop\n"
    else:
        raise ValueError(f"Unknown probe mode: {mode}")
    return scaffold + "\n" + proof


def validate_candidates(
    *,
    candidates: list[dict[str, Any]],
    out_dir: Path,
    imports: list[str],
    validate_lean: bool,
    lean_bin: str,
    use_lake: bool,
    lean_project_dir: Path | None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    scaffold = generate_scaffold(candidates, imports)
    scaffold_path = out_dir / "GeneratedCandidates.lean"
    scaffold_path.write_text(scaffold, encoding="utf-8")

    result: dict[str, Any] = {
        "generated_lean_path": str(scaffold_path),
        "validation": [],
    }

    if not validate_lean:
        write_json(out_dir / "lean_validation.public.json", redact_for_public(result))
        return result

    for candidate in candidates:
        candidate_result = {"id": candidate["id"]}
        parse_status = _run_probe(
            out_dir=out_dir,
            candidate=candidate,
            scaffold=scaffold,
            mode="parse",
            lean_bin=lean_bin,
            use_lake=use_lake,
            lean_project_dir=lean_project_dir,
        )
        candidate_result["syntax"] = parse_status

        if parse_status["status"] == "pass":
            candidate_result["exact"] = _run_probe(
                out_dir=out_dir,
                candidate=candidate,
                scaffold=scaffold,
                mode="exact",
                lean_bin=lean_bin,
                use_lake=use_lake,
                lean_project_dir=lean_project_dir,
            )
            candidate_result["aesop"] = _run_probe(
                out_dir=out_dir,
                candidate=candidate,
                scaffold=scaffold,
                mode="aesop",
                lean_bin=lean_bin,
                use_lake=use_lake,
                lean_project_dir=lean_project_dir,
            )
        else:
            candidate_result["exact"] = {"status": "skipped"}
            candidate_result["aesop"] = {"status": "skipped"}

        result["validation"].append(candidate_result)

    write_json(out_dir / "lean_validation.public.json", redact_for_public(result))
    return result


def _parse_probe(candidate: dict[str, Any]) -> str:
    identifier = _lean_identifier(candidate["id"])
    lines = [f"example : {identifier}_prop := by", "  intro X", "  intro hClass", "  intro hProxy"]
    for index, _ in enumerate(candidate.get("invariants", [])):
        lines.append(f"  intro hInv{index}")
    for index, _ in enumerate(candidate.get("evidence_chain", [])):
        lines.append(f"  intro hEvidence{index}")
    lines.append("  sorry")
    return "\n".join(lines) + "\n"


def _lean_identifier(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value.lower())


def _run_probe(
    *,
    out_dir: Path,
    candidate: dict[str, Any],
    scaffold: str,
    mode: str,
    lean_bin: str,
    use_lake: bool,
    lean_project_dir: Path | None,
) -> dict[str, Any]:
    probe_path = out_dir / f"{candidate['id']}.{mode}.lean"
    probe_path.write_text(build_probe_source(scaffold=scaffold, candidate=candidate, mode=mode), encoding="utf-8")
    command = ["lake", "env", lean_bin, str(probe_path)] if use_lake else [lean_bin, str(probe_path)]
    completed = subprocess.run(
        command,
        cwd=str(lean_project_dir) if lean_project_dir else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    stdout = (completed.stdout or "").strip()
    stderr = (completed.stderr or "").strip()
    lowered = (stdout + "\n" + stderr).lower()

    if mode == "parse":
        status = "pass" if completed.returncode == 0 else "error"
    elif completed.returncode == 0:
        status = "closed"
    elif "unknown tactic" in lowered or "unknown constant" in lowered or "unknown module prefix" in lowered:
        status = "unavailable"
    else:
        status = "open"

    return {
        "status": status,
        "return_code": completed.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "probe_file": str(probe_path),
    }
