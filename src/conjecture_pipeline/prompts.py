from __future__ import annotations

from pathlib import Path


def _prompt_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "prompts"


def load_prompt_template(name: str) -> str:
    path = _prompt_dir() / name
    return path.read_text(encoding="utf-8")


def render_prompt(name: str, **replacements: str) -> str:
    template = load_prompt_template(name)
    rendered = template
    for key, value in replacements.items():
        rendered = rendered.replace(f"{{{key}}}", value)
    return rendered
