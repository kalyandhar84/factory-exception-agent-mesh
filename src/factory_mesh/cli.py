from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

from .a2a import write_agent_cards
from .azure_openai import azure_foundry_architecture_note, supervisor_prompt
from .dashboard import load_triage, render_architecture, render_dashboard
from .data_store import EventStore
from .mcp_server import main as mcp_main
from .mesh import AgentMesh
from .metrics import event_metrics
from .rag import search
from .simulator import simulate_events, write_incidents, write_jsonl
from .tools import FactoryMCPTools, tool_catalog
from .validation import validate_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="factorymesh",
        description="Factory Exception Agent Mesh CLI for simulation, triage, dashboard, MCP tools, A2A cards, and RAG.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("simulate", help="Generate synthetic manufacturing exception events.")
    p.add_argument("--count", type=int, default=240)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--scenario", default="scrap_spike", choices=["scrap_spike", "line_down", "supplier_quality"])
    p.add_argument("--output", default="data/events.jsonl")
    p.add_argument("--incidents-output", default="data/incidents.json")
    p.set_defaults(func=cmd_simulate)

    p = sub.add_parser("validate", help="Validate event JSONL or triage JSON.")
    p.add_argument("path")
    p.add_argument("--kind", choices=["event", "triage"], default="event")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("triage", help="Run the multi agent triage workflow.")
    p.add_argument("events")
    p.add_argument("--line-id", default=None)
    p.add_argument("--output", default="reports/triage_report.json")
    p.add_argument("--markdown", default="reports/triage_report.md")
    p.set_defaults(func=cmd_triage)

    p = sub.add_parser("metrics", help="Print event metrics.")
    p.add_argument("events")
    p.set_defaults(func=cmd_metrics)

    p = sub.add_parser("dashboard", help="Generate a self contained HTML dashboard.")
    p.add_argument("--events", default="data/events.jsonl")
    p.add_argument("--triage", default="reports/triage_report.json")
    p.add_argument("--output", default="reports/dashboard.html")
    p.set_defaults(func=cmd_dashboard)

    p = sub.add_parser("architecture", help="Generate the architecture HTML page.")
    p.add_argument("--output", default="reports/architecture.html")
    p.set_defaults(func=cmd_architecture)

    p = sub.add_parser("rag", help="Query the local manufacturing exception knowledge base.")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=3)
    p.set_defaults(func=cmd_rag)

    p = sub.add_parser("tools", help="List or call local MCP style tools.")
    p.add_argument("--events", default="data/events.jsonl")
    p.add_argument("--list", action="store_true")
    p.add_argument("--call", default=None, help="Tool name to call")
    p.add_argument("--args", default="{}", help="JSON arguments for the tool")
    p.set_defaults(func=cmd_tools)

    p = sub.add_parser("agent-card", help="Write A2A style agent cards.")
    p.add_argument("--output", default="reports/a2a_agent_cards.json")
    p.add_argument("--base-url", default="http://localhost:8080")
    p.set_defaults(func=cmd_agent_card)

    p = sub.add_parser("prompt", help="Generate a supervisor prompt from a triage report.")
    p.add_argument("triage", default="reports/triage_report.json")
    p.add_argument("--output", default="reports/supervisor_prompt.md")
    p.set_defaults(func=cmd_prompt)

    p = sub.add_parser("azure-note", help="Print Azure AI and OpenAI architecture notes.")
    p.set_defaults(func=cmd_azure_note)

    p = sub.add_parser("serve", help="Run optional FastAPI app.")
    p.add_argument("--events", default=None)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("mcp", help="Run the local MCP style JSON line server.")
    p.add_argument("--events", default=None)
    p.set_defaults(func=cmd_mcp)

    return parser


def cmd_simulate(args: argparse.Namespace) -> int:
    events, incidents = simulate_events(count=args.count, seed=args.seed, scenario=args.scenario)
    write_jsonl(events, args.output)
    write_incidents(incidents, args.incidents_output)
    print(f"Generated {len(events)} events -> {args.output}")
    print(f"Generated {len(incidents)} incident descriptor(s) -> {args.incidents_output}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    result = validate_file(args.path, kind=args.kind)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


def cmd_triage(args: argparse.Namespace) -> int:
    store = EventStore.from_jsonl(args.events)
    result = AgentMesh().triage(store, line_id=args.line_id)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
    if args.markdown:
        write_markdown_report(result.to_dict(), args.markdown)
    print(f"Triage result -> {args.output}")
    if args.markdown:
        print(f"Markdown report -> {args.markdown}")
    print(f"Exception: {result.exception_type}, severity: {result.severity}, priority: {result.priority_score}")
    return 0


def write_markdown_report(triage: Dict[str, Any], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Factory Exception Triage Report",
        "",
        f"Triage ID: `{triage.get('triage_id')}`",
        f"Site: `{triage.get('site_id')}`",
        f"Line: `{triage.get('line_id')}`",
        f"Exception Type: `{triage.get('exception_type')}`",
        f"Severity: `{triage.get('severity')}`",
        f"Priority Score: `{triage.get('priority_score')}`",
        f"Confidence: `{triage.get('confidence')}`",
        "",
        "## Summary",
        triage.get("summary", ""),
        "",
        "## Recommended Actions",
    ]
    for action in triage.get("recommended_actions", []):
        lines.append(f"* {action}")
    lines.extend(["", "## Evidence Cards"])
    for card in triage.get("evidence_cards", []):
        lines.extend([
            "",
            f"### {card.get('title')}",
            f"Agent: `{card.get('agent_id')}`",
            f"Severity: `{card.get('severity')}`",
            f"Confidence: `{card.get('confidence')}`",
            "",
            card.get("summary", ""),
            "",
            "Facts:",
        ])
        for fact in card.get("facts", []):
            lines.append(f"* {fact}")
        lines.append("Recommendations:")
        for rec in card.get("recommendations", []):
            lines.append(f"* {rec}")
    lines.extend(["", "## Governance Notes"])
    for note in triage.get("governance_notes", []):
        lines.append(f"* {note}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_metrics(args: argparse.Namespace) -> int:
    store = EventStore.from_jsonl(args.events)
    print(json.dumps(event_metrics(store), indent=2, sort_keys=True))
    return 0


def cmd_dashboard(args: argparse.Namespace) -> int:
    store = EventStore.from_jsonl(args.events)
    triage = load_triage(args.triage)
    render_dashboard(store, triage, args.output)
    arch_output = Path(args.output).with_name("architecture.html")
    render_architecture(arch_output)
    print(f"Dashboard -> {args.output}")
    print(f"Architecture page -> {arch_output}")
    return 0


def cmd_architecture(args: argparse.Namespace) -> int:
    render_architecture(args.output)
    print(f"Architecture page -> {args.output}")
    return 0


def cmd_rag(args: argparse.Namespace) -> int:
    hits = search(args.query, limit=args.limit)
    print(json.dumps({"query": args.query, "hits": [hit.to_dict() for hit in hits]}, indent=2, sort_keys=True))
    return 0


def cmd_tools(args: argparse.Namespace) -> int:
    if args.list:
        print(json.dumps({"tools": tool_catalog()}, indent=2, sort_keys=True))
        return 0
    if not args.call:
        print("Use --list or --call TOOL_NAME")
        return 1
    store = EventStore.from_jsonl(args.events)
    tools = FactoryMCPTools(store)
    arguments = json.loads(args.args)
    print(json.dumps(tools.call(args.call, arguments), indent=2, sort_keys=True))
    return 0


def cmd_agent_card(args: argparse.Namespace) -> int:
    write_agent_cards(args.output, base_url=args.base_url)
    print(f"A2A agent cards -> {args.output}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    triage = json.loads(Path(args.triage).read_text(encoding="utf-8"))
    prompt = supervisor_prompt(triage)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(prompt, encoding="utf-8")
    print(f"Supervisor prompt -> {args.output}")
    return 0


def cmd_azure_note(args: argparse.Namespace) -> int:
    print(json.dumps(azure_foundry_architecture_note(), indent=2, sort_keys=True))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    try:
        import uvicorn
        from .api import create_app
    except Exception as exc:
        print(f"API dependencies are missing. Install with: pip install -e .[api]. Error: {exc}")
        return 1
    app = create_app(args.events)
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    argv = []
    if args.events:
        argv.extend(["--events", args.events])
    return mcp_main(argv)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
