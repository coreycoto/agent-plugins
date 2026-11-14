"""Bounded execution evidence is separate from model narration and scenario facts."""
from __future__ import annotations

import importlib.util
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "evals/owned-workflows/_review_receipts.py"
spec = importlib.util.spec_from_file_location("review_receipts", MODULE)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def event(output, *, status="completed", exit_code=0, event_type="item.completed"):
    return {"type": event_type, "item": {"type": "command_execution", "status": status,
            "exit_code": exit_code, "command": "cat synthetic", "aggregated_output": output}}


def test_only_complete_body_in_successful_completed_output_is_observed(tmp_path):
    skill = tmp_path / ".agents/skills/review-code/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("complete synthetic skill body\n")
    for events in ([], [event("complete synthetic skill")],
                   [event("complete synthetic skill body", exit_code=1)],
                   [event("complete synthetic skill body", exit_code=False)],
                   [event("complete synthetic skill body", status="in_progress")],
                   [event("complete synthetic skill body", event_type="item.started")],
                   [None, {"item": "malformed"}]):
        assert module.review_receipts(tmp_path, events)["review_skill_body"] == "not_observed"
    actual = module.review_receipts(tmp_path, [event("complete synthetic skill body")])
    assert actual["review_skill_body"] == "body_in_successful_command_output"
    assert actual["native_role_guide_body"] == "not_observed"
    assert actual["workspace_root_agents_at_grading"] == "absent"
    assert "complete synthetic" not in str(actual)


def test_workspace_root_state_and_symlinked_skill_are_not_overclaimed(tmp_path):
    agents = tmp_path / "AGENTS.md"
    agents.write_text("synthetic")
    assert module.review_receipts(tmp_path, [])["workspace_root_agents_at_grading"] == "present"
    agents.unlink()
    agents.symlink_to(tmp_path / "missing")
    assert module.review_receipts(tmp_path, [])["workspace_root_agents_at_grading"] == "unknown"

    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (outside / "SKILL.md").write_text("synthetic body")
    skills = tmp_path / ".agents/skills"
    skills.mkdir(parents=True)
    (skills / "review-code").symlink_to(outside, target_is_directory=True)
    assert module.review_receipts(tmp_path, [event("synthetic body")])["review_skill_body"] == "not_observed"
