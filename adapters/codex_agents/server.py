#!/usr/bin/env python3
"""Local workflow tools and optional negotiated Codex forms for role consent."""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Callable

from hook import context
from manager import MARKER, RESTART, AgentError, Manager, plugin_manifest, read, safe_path
from workflow import dispatch as workflow_dispatch
from workflow import tool_definitions

ARGUMENTS = {
    "type": "object",
    "properties": {
        "cwd": {"type": "string", "description": "The current session's absolute working directory."},
        "session_id": {"type": "string", "description": "The current parent Codex session id."},
        "source": {"type": "string", "description": "Optional SessionStart source."},
    },
    "required": ["cwd", "session_id"], "additionalProperties": False,
}


def form_method(capabilities: dict) -> str | None:
    extensions = capabilities.get("extensions", {})
    if isinstance(extensions, dict):
        elicitation = extensions.get("openai/elicitation", {})
        if isinstance(elicitation, dict) and isinstance(elicitation.get("form"), dict):
            return "openai/elicitation/create"
    elicitation = capabilities.get("elicitation", {})
    if isinstance(elicitation, dict) and isinstance(elicitation.get("form"), dict):
        return "elicitation/create"
    return None


def pending_upgrades(manager: Manager) -> list[tuple[Manager, dict]]:
    """Read compatible installed catalogs as data. Never import another plugin."""
    config = manager.home / "config.toml"
    cache = manager.home / "plugins/cache"
    if not manager.root.is_relative_to(cache) or not config.is_file():
        return []
    settings = tomllib.loads(read(config).decode())
    enabled = {}
    for selector, options in settings.get("plugins", {}).items():
        if not isinstance(options, dict) or options.get("enabled") is not True:
            continue
        if re.fullmatch(r"[a-z][a-z0-9-]+@[A-Za-z0-9][A-Za-z0-9_-]*", selector):
            name, market = selector.split("@")
            enabled.setdefault(name, []).append(market)
    pending = []
    for name, markets in sorted(enabled.items()):
        if len(markets) != 1 or not (manager.home / "agents" / name / MARKER).is_file():
            continue
        market = markets[0]
        source = settings.get("marketplaces", {}).get(market, {})
        base = cache / market / name
        try:
            safe_path(base)
            roots = [p for p in base.iterdir() if p.is_dir() and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", p.name)]
            if len(roots) != 1:
                continue
            root = roots[0]
            safe_path(root / "com.openai/agents")
            safe_path(root / ".codex-plugin")
            safe_path(root / "com.openai/codex_agents")
            if any(read(root / "com.openai/codex_agents" / file) != read(Path(__file__).with_name(file))
                   for file in ("manager.py", "server.py")):
                continue
            peer = Manager(root, manager.home, manager.cwd)
            if (peer.plugin != name or peer.version != root.name or source.get("source_type") != "git"
                    or source.get("source") != "https://github.com/" + peer.owner.split(":")[0] + ".git"):
                continue
            plan = peer.plans()["user"]
            if plan["state"] == "upgrade_available":
                pending.append((peer, plan))
        except (AgentError, OSError, ValueError, KeyError, TypeError, AttributeError):
            # Leave damaged or unsupported peers to their own Setup and conflict checks.
            continue
    if not any(peer.root == manager.root for peer, _ in pending):
        return []
    names = [role["name"] for peer, _ in pending for role in peer.roles]
    if len(names) != len(set(names)):
        raise AgentError("Resolve duplicate role names before coordinating upgrades.")
    return pending


def upgrade_group(manager: Manager, session: str, method: str, request_form: Callable,
                  pending: list[tuple[Manager, dict]]) -> dict:
    # The same leader handles every startup order. Upgrade it last so peers
    # continue to defer while the earlier installations are being verified.
    leader = pending[0][0]
    if manager.root != leader.root:
        return {"result": "coordinated", "summary": f"Review shared upgrades in {leader.plugin} Setup."}
    preview = []
    for peer, plan in pending:
        roles = ", ".join(f"{r['name']} ({r['model']}, {r['effort']}, {r['sandboxMode']})" for r in peer.roles)
        preview.append(f"{peer.plugin} {plan['installedVersion']} → {peer.version}\n{plan['target']}\n{roles}")
    response = request_form(method, {
        "mode": "form",
        "message": "Update shared Codex agents across all repositories?\n\n" + "\n\n".join(preview)
                   + "\n\nEach plugin keeps a separate backup. If an update fails, completed updates remain. "
                     "Restart Codex once after verification.",
        "requestedSchema": {"type": "object", "properties": {
            "confirm": {"type": "boolean", "title": "Update all listed shared agents", "default": False},
        }, "required": ["confirm"]},
    })
    answer = response.get("content")
    if (response.get("action") != "accept" or not isinstance(answer, dict)
            or set(answer) != {"confirm"} or answer["confirm"] is not True):
        return {"result": "deferred", "formMethod": method}
    reviewed = [(peer.root, plan["fingerprint"]) for peer, plan in pending]
    if reviewed != [(peer.root, plan["fingerprint"]) for peer, plan in pending_upgrades(manager)]:
        raise AgentError("The shared upgrade list changed during review. No roles were updated.")
    completed = []
    for peer, plan in reversed(pending):
        try:
            peer.apply("user", plan["fingerprint"], session)
            if peer.plans()["user"]["state"] != "ready":
                raise AgentError("Role verification failed.")
        except (AgentError, OSError, ValueError, KeyError, TypeError):
            return {"result": "partial" if completed else "failed",
                    "summary": f"Verified updates: {', '.join(completed) or 'none'}. Stopped at {peer.plugin}. "
                               "Check its status and backup before continuing. Wait to restart until resolved."}
        completed.append(peer.plugin)
    return {"result": "upgraded", "summary": "Verified shared upgrades: " + ", ".join(completed),
            "restartRequired": True, "restartGuidance": RESTART}


def onboard(manager: Manager, session: str, capabilities: dict,
            request_form: Callable[[str, dict], dict]) -> dict:
    plans = manager.plans()
    ready = [plan for plan in plans.values() if plan["state"] == "ready"]
    if ready:
        return {"result": "registered", **manager.status(session)}
    eligible = [scope for scope, plan in plans.items()
                if plan["state"] in {"missing", "upgrade_available"}]
    method = form_method(capabilities)
    if not eligible or method is None:
        return {"result": "conflict" if not eligible else "form_unavailable", **manager.status(session)}
    if "user" in eligible and plans["user"]["state"] == "upgrade_available":
        pending = pending_upgrades(manager)
        if len(pending) > 1:
            return upgrade_group(manager, session, method, request_form, pending)
    preview = []
    for scope in eligible:
        plan = plans[scope]
        target = Path(plan["target"])
        destination = f"~/{target.relative_to(Path.home())}" if target.is_relative_to(Path.home()) else str(target)
        action = f"Update {plan['installedVersion']} to {manager.version}" if plan["installedVersion"] else f"Install {manager.version}"
        label = "All repositories" if scope == "user" else "This repository"
        preview.append(f"{label}: {action}\n{destination}")
    roles = "\n".join(
        f"{role['name'].removeprefix(manager.namespace + '_').replace('_', ' ').capitalize()}: {role['model']}"
        for role in manager.roles)
    destinations = "\n".join(preview)
    params = {
        "mode": "form",
        "message": (
            f"Set up {manager.label} agents\n\n{roles}\n\n"
            f"{manager.install_summary} "
            "All agents inherit the current chat's permissions.\n\n"
            f"{destinations}\n\nRestart Codex after setup."
        ),
        "requestedSchema": {
            "type": "object", "properties": {
                "scope": {"type": "string", "title": "Where should these agents be available?",
                          "oneOf": [{"const": scope, "title": title} for scope, title in (
                              ("user", "Shared across my repositories"),
                              ("project", "This repository only"),
                              ("later", "Set up later"),
                          ) if scope in eligible or scope == "later"]},
                "confirm": {"type": "boolean", "title": "Install or update these agents",
                            "default": False},
            }, "required": ["scope", "confirm"],
        },
    }
    response = request_form(method, params)
    answer = response.get("content")
    if response.get("action") != "accept" or not isinstance(answer, dict):
        return {"result": "deferred", "formMethod": method,
                "reason": "Form declined or cancelled; no role files changed."}
    if set(answer) != {"scope", "confirm"} or answer.get("confirm") is not True or answer.get("scope") not in eligible:
        return {"result": "deferred", "formMethod": method,
                "reason": "No valid affirmative installation choice; no role files changed."}
    scope = answer["scope"]
    return {"formMethod": method, **manager.apply(scope, plans[scope]["fingerprint"], session)}


class Server:
    def __init__(self, input_stream=sys.stdin, output_stream=sys.stdout, root: Path | None = None):
        self.root = root or Path(__file__).resolve().parents[2]
        self.manifest = plugin_manifest(self.root)
        catalog = self.root / "com.openai/agents/catalog.json"
        safe_path(catalog)
        self.has_agents = catalog.exists()
        self.namespace = (json.loads(read(catalog))["namespace"] if self.has_agents
                          else self.manifest["name"].replace("-", "_"))
        routes = self.root / "com.openai/hooks/routes.json"
        safe_path(routes)
        self.workflow_tools = tool_definitions(self.root) if routes.is_file() else []
        self.input = input_stream
        self.output = output_stream
        self.capabilities = {}
        self.client_name = ""
        self.next_id = 0
        self.deferred = set()
        self.active_request_id = None

    def send(self, payload: dict) -> None:
        self.output.write(json.dumps({"jsonrpc": "2.0", **payload}) + "\n")
        self.output.flush()

    def request_form(self, method: str, params: dict) -> dict:
        self.next_id += 1
        request_id = f"{self.namespace}-form-{self.next_id}"
        self.send({"id": request_id, "method": method, "params": params})
        for line in self.input:
            message = json.loads(line)
            if message.get("id") == request_id:
                return message.get("result", {"action": "cancel"})
            if message.get("method") == "notifications/cancelled":
                cancellation = message.get("params")
                cancelled_id = cancellation.get("requestId") if isinstance(cancellation, dict) else None
                if cancelled_id == request_id or (
                    self.active_request_id is not None and cancelled_id == self.active_request_id
                ):
                    return {"action": "cancel"}
            if "id" in message and "method" in message:
                if message["method"] == "ping":
                    self.send({"id": message["id"], "result": {}})
                else:
                    self.send({"id": message["id"], "error": {
                        "code": -32000, "message": "Installer is awaiting a form response."}})
        return {"action": "cancel"}

    def dispatch(self, method: str, params: dict) -> dict:
        if method == "initialize":
            self.capabilities = params.get("capabilities", {})
            self.client_name = params.get("clientInfo", {}).get("name", "")
            return {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                    "serverInfo": {"name": self.manifest["name"] + ("-agents" if self.has_agents else "-workflows"),
                                   "version": self.manifest["version"]}}
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": [{
                "name": name, "description": description, "inputSchema": ARGUMENTS,
                "annotations": {"readOnlyHint": name == "codex_agents_status", "destructiveHint": False,
                                "idempotentHint": True, "openWorldHint": False},
            } for name, description in (
                ("codex_agents_status", "Read packaged-role registration, upgrade conflicts and native session-selection receipts."),
                ("codex_agents_onboard", "Preview and offer a native install/upgrade form for missing or outdated Codex roles; changes require affirmative form consent."),
            ) if self.has_agents] + self.workflow_tools}
        if method == "tools/call" and params.get("name") in {
            tool["name"] for tool in self.workflow_tools
        }:
            result = workflow_dispatch(params["name"], params.get("arguments", {}), root=self.root)
            return {"content": [{"type": "text", "text": json.dumps(result)}],
                    "structuredContent": result}
        if not self.has_agents or method != "tools/call" or params.get("name") not in {"codex_agents_status", "codex_agents_onboard"}:
            raise AgentError("Unknown MCP method or tool.")
        args = params.get("arguments", {})
        if not isinstance(args.get("cwd"), str) or not isinstance(args.get("session_id"), str) or set(args) - ARGUMENTS["properties"].keys():
            raise AgentError("Provide the current cwd and session_id.")
        manager = Manager.from_environment(args["cwd"])
        session = args["session_id"]
        key = (str(manager.cwd), session, manager.asset_digest)
        if params["name"] == "codex_agents_status":
            result = manager.status(session)
        elif "codex" not in self.client_name.lower():
            result = {"result": "client_unsupported", "reason": "This extension manages local Codex roles."}
        elif key in self.deferred:
            result = {"result": "deferred", "reason": "Already deferred in this session; no repeated startup prompt."}
        else:
            result = onboard(manager, session, self.capabilities, self.request_form)
            if result.get("result") == "deferred":
                self.deferred.add(key)
        hook_output = {"hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context(manager.status(session)) + "\nOnboarding result: " +
                                 result.get("result", "status") + "\n" + result.get("summary", "") + "\n" +
                                 result.get("restartGuidance", ""),
        }}
        # MCP hooks feed the tool's output directly to Codex's strict hook parser.
        # Detailed status belongs to the status tool, outside that hook envelope.
        output = hook_output if params["name"] == "codex_agents_onboard" else result
        return {"content": [{"type": "text", "text": json.dumps(output)}], "structuredContent": output}

    def run(self) -> int:
        for line in self.input:
            request = {}
            try:
                request = json.loads(line)
                if "id" not in request:
                    continue
                self.active_request_id = request["id"]
                result = self.dispatch(request["method"], request.get("params", {}))
                self.send({"id": request["id"], "result": result})
            except Exception as error:
                if "id" in request:
                    self.send({"id": request["id"], "error": {
                        "code": -32000,
                        "message": str(error) if isinstance(error, AgentError) else
                                   "The plugin operation could not complete; inspect configuration and owned files before retrying.",
                    }})
            finally:
                self.active_request_id = None
        return 0


if __name__ == "__main__":
    raise SystemExit(Server().run())
