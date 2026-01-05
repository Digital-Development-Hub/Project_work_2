# app/utils.py

import json
import ast
from typing import Any, List
from .schemas import ValidationError


def safe_parse_json(text: str) -> Any:
    """
    Try to parse a JSON-like string returned by the LLM.
    1. First try json.loads
    2. Fallback to ast.literal_eval for Python dict-style output

    Raises ValueError if parsing fails.
    """
    text = text.strip()

    # Some models wrap JSON in code fences ```json ... ```
    if text.startswith("```"):
        # Remove first and last code fences
        lines = text.splitlines()
        # Drop the first and last ``` lines if present
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    # Try standard JSON first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fallback: Python literal dict style
    try:
        return ast.literal_eval(text)
    except Exception as e:
        raise ValueError(f"Failed to parse LLM output as JSON: {e}\nRaw: {text}")


def format_validation_errors(errors: List[ValidationError]) -> str:
    """
    Turn a list of ValidationError objects into a human-readable string
    that can be passed back into the LLM during reflection.
    """
    if not errors:
        return "No validation errors."

    lines = []
    for err in errors:
        lines.append(
            f"Field '{err.field}': {err.message} (value={repr(err.value)})"
        )
    return "\n".join(lines)
