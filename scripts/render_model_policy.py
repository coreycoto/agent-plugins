"""Check or refresh native role routing from the publisher's shared profiles."""
import argparse
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(root: Path, policy: dict) -> dict[Path, str]:
    bindings = tomllib.loads((root / "config/role-profiles.toml").read_text())
    changes = {}
    seen = set()
    for path in sorted((root / "plugins").glob("*/com.openai/agents/*.toml")):
        text = path.read_text()
        role = tomllib.loads(text)
        name = role["name"]
        if name != path.stem or name in seen or name not in bindings or path.is_symlink():
            raise ValueError(f"Unexpected or duplicate role: {path}")
        seen.add(name)
        profile = policy["profiles"][bindings[name]]
        target = dict(model=policy["models"][profile["model"]], model_reasoning_effort=profile["effort"])
        if not re.fullmatch(r"gpt-[a-z0-9.-]+", target["model"]) or profile["effort"] not in {"high", "medium"}:
            raise ValueError(f"Invalid model or effort for {name}")
        updated = text
        for key, value in target.items():
            updated, count = re.subn(rf'^{key} = "[^"\n]+"$', f"{key} = {json.dumps(value)}",
                                     updated, flags=re.MULTILINE)
            if count != 1:
                raise ValueError(f"Expected one {key} line in {path}")
        if tomllib.loads(updated) != role | target:
            raise ValueError(f"Unexpected change in {path}")
        if updated != text:
            changes[path] = updated
    if not seen or seen != bindings.keys():
        raise ValueError(f"Unmatched role profiles: {sorted(bindings.keys() - seen)}")
    return changes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--write", action="store_true", help="Update only the two routing fields")
    args = parser.parse_args()
    changes = render(args.repo_root, tomllib.loads((ROOT / "config/model-policy.toml").read_text()))
    for path, content in changes.items():
        print(path.relative_to(args.repo_root))
        if args.write:
            path.write_text(content)
    return int(bool(changes) and not args.write)


if __name__ == "__main__":
    raise SystemExit(main())
