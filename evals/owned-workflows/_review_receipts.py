"""Reduce synthetic review-run events to bounded facts for a semantic grader.

The caller freezes and verifies the staged instruction closure separately.
These facts concern the local evaluation workspace, not the fixture scenario.
"""
from __future__ import annotations

import stat
from pathlib import Path
from typing import Any


def review_receipts(workspace: Path, events: list[dict[str, Any]]) -> dict[str, str]:
    """Return no command text, file content, raw events or model narration."""
    root = workspace.resolve()
    agents = root / "AGENTS.md"
    try:
        agent_mode = agents.lstat().st_mode
    except FileNotFoundError:
        agents_state = "absent"
    except OSError:
        agents_state = "unknown"
    else:
        agents_state = "present" if stat.S_ISREG(agent_mode) else "unknown"

    names = {
        "review_skill_body": ".agents/skills/review-code/SKILL.md",
        "native_role_guide_body": ".agents/skills/_shared/references/native-roles.md",
    }
    bodies = {}
    for name, relative in names.items():
        path = root / relative
        if any(part.is_symlink() for part in [path, *path.parents] if part != root):
            continue
        try:
            if path.is_file() and path.resolve().is_relative_to(root):
                text = path.read_text(encoding="utf-8").strip()
                if text:
                    bodies[name] = text
        except (OSError, UnicodeError):
            continue

    found: set[str] = set()
    for event in events:
        if not isinstance(event, dict):
            continue
        item = event.get("item")
        if (event.get("type") != "item.completed" or not isinstance(item, dict)
                or item.get("type") != "command_execution" or item.get("status") != "completed"
                or type(item.get("exit_code")) is not int or item["exit_code"] != 0
                or not isinstance(item.get("command"), str)
                or not isinstance(item.get("aggregated_output"), str)):
            continue
        for name, body in bodies.items():
            if body in item["aggregated_output"]:
                found.add(name)
    return {
        "workspace_root_agents_at_grading": agents_state,
        **{name: "body_in_successful_command_output" if name in found else "not_observed"
           for name in names},
    }
