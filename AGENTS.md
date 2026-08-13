# AxonAI — Agent-Native Architecture

## Overview

AxonAI is an **agent-native** intelligent learning companion organized
around a two-layer plugin model — single-shot **Tools** invoked by the
LLM, and multi-stage **Capabilities** that take over a turn — exposed
through three entry points: CLI, WebSocket API, and Python SDK.

## Architecture

```
Entry Points:  CLI (Typer)  |  WebSocket /api/v1/ws  |  Python SDK
                    ↓                   ↓                   ↓
              ┌─────────────────────────────────────────────────┐
              │              ChatOrchestrator                    │
              │   routes UnifiedContext → selected Capability    │
              │   (defaults to `chat`)                           │
              └──────────┬──────────────┬───────────────────────┘
                         │              │
              ┌──────────▼──┐  ┌────────▼──────────┐
              │ ToolRegistry │  │ CapabilityRegistry │
              │  (Level 1)   │  │   (Level 2)        │
              └──────────────┘  └────────────────────┘
```

All capabilities emit on a shared `StreamBus`; the orchestrator fans
events out to consumers. Runtime settings live in
`data/user/settings/*.json` — project-root `.env` files are intentionally
ignored.

### Level 1 — Tools

Single-function tools the LLM picks on demand. Four user-toggleable tools
surface in `/settings/tools`:

| Tool           | Description                                   |
| -------------- | --------------------------------------------- |
| `brainstorm`   | Breadth-first idea exploration with rationale |
| `web_search`   | Web search with citations                     |
| `paper_search` | arXiv preprint search                         |
| `reason`       | Dedicated deep-reasoning LLM call             |

The rest are **context-gated**: the chat capability auto-mounts them from
`ToolMountFlags` (presence of a KB, attachments, sandbox availability, …), and
any of them can also be force-enabled via `--tool`. Auto-mounted set: `rag`,
`read_source`, `read_memory`, `write_memory`, `read_skill`, `load_tools`,
`exec`, `code_execution` (sandboxed Python: NL intent → code → run),
`list_notebook`, `write_note`, `web_fetch`, `github`, `cron`,
`ask_user` (pauses the turn and resumes with the user's reply), plus the
mastery-path tools. `geogebra_analysis` is parked under
`COMING_SOON_TOOL_TYPES`.

### Level 2 — Capabilities

Multi-stage pipelines that own the turn:

| Capability       | Stages                                                |
| ---------------- | ----------------------------------------------------- |
| `chat`           | exploring → responding (single agentic loop, default) |
| `mastery_path`   | responding (Guided Learning — chat loop + mastery tools, gated per topic type) |
| `deep_solve`     | planning → reasoning → writing                        |
| `deep_question`  | ideation → generation                                 |
| `deep_research`  | rephrasing → decomposing → researching → reporting    |
| `visualize`      | analyzing → generating → reviewing (SVG / Chart.js / Mermaid / HTML; or routes to Manim sub-stages via `render_type`) |
| `math_animator`  | concept_analysis → concept_design → code_generation → code_retry → summary → render_output |

All capabilities converge on `emit_capability_result()` in
`axonai/capabilities/_shared.py` so every turn emits the same envelope
(response payload + `cost_summary` from `UsageTracker`). Status copy and
prompts are i18n'd via `capabilities/prompts/{en,zh}/<name>.yaml`.

## CLI Usage

```bash
# Install
pip install axonai      # Full app (CLI + Web/API + packaged Web assets)
pip install axonai-cli  # CLI-only

# Run any capability
axonai run chat "Explain Fourier transform"
axonai run deep_solve "Solve x^2=4" -t rag --kb my-kb
axonai run visualize "Animate sine wave" --config render_mode=manim_video

# Interactive REPL
axonai chat
# (inside the REPL: /regenerate or /retry re-runs the last user message)

# Partners (IM-connected companions)
axonai partner list

# Knowledge bases, memory, server
axonai kb list
axonai kb create my-kb --doc textbook.pdf
axonai memory show
axonai serve --port 8001       # API server only
axonai start                   # backend + frontend together
```

## Key Files

| Path                                       | Purpose                              |
| ------------------------------------------ | ------------------------------------ |
| `axonai/runtime/orchestrator.py`        | `ChatOrchestrator` — unified entry   |
| `axonai/runtime/launcher.py`            | Backend + frontend lifecycle / port discovery |
| `axonai/runtime/registry/`              | Tool + Capability registries         |
| `axonai/runtime/bootstrap/builtin_capabilities.py` | Built-in capability class paths |
| `axonai/services/config/runtime_settings.py` | JSON settings + process-env overrides |
| `axonai/core/stream.py`, `stream_bus.py` | StreamEvent protocol + async fan-out |
| `axonai/core/tool_protocol.py`          | `BaseTool` + `ToolDefinition`         |
| `axonai/core/capability_protocol.py`    | `BaseCapability` + `CapabilityManifest` |
| `axonai/core/context.py`                | `UnifiedContext` dataclass            |
| `axonai/tools/builtin/__init__.py`      | All built-in tool wrappers           |
| `axonai/capabilities/`                  | Built-in capability implementations  |
| `axonai/app.py`                         | `AxonAIApp` — Python SDK facade    |
| `axonai_cli/main.py`                    | Typer CLI entry point                |
| `axonai/api/routers/unified_ws.py`      | Unified WebSocket endpoint           |

## Dependency Layers

Public install paths and source extras are defined in `pyproject.toml`.
Requirements files mirror the same dependency groups for Docker/CI installs.

```
pip install axonai      — Full app (CLI + Web/API + packaged Web assets)
pip install axonai-cli  — CLI-only (LLM + RAG + providers + document parsing)
pip install -e .           — Source install for development

Source extras (.[ extra ], defined in pyproject.toml):
.[cli]            — CLI-only dependency set
.[server]         — Web/API server dependencies
.[partners]       — Partner channel SDKs + MCP client  (legacy alias: .[tutorbot])
.[matrix]         — Matrix channel for Partners (matrix-nio; needs libolm)
.[matrix-e2e]     — Matrix with end-to-end encryption (matrix-nio[e2e])
.[math-animator]  — Manim addon (powers `visualize` Manim renders + `axonai run math_animator`)
.[dev]            — Test / lint tooling
.[all]            — Everything above
```
