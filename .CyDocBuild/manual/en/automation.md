---
id: automation
title: CLI and MCP automation
section: User guide
description: Use the same operations through the native Core transports.
parent: overview
order: 7
revision: 1
---

## Discover operations {#operations}

The interface, CLI and MCP use the same validated operations and scheduler.
Advanced operations exposes the complete business form. Discover the effective
schema instead of guessing parameters. Text generation, video capture, editing,
retargeting, model installation and update operations share the portable contract.

On Linux, from the application directory:

```sh
./CyTools_AnimStudio.sh --cli describe
./CyTools_AnimStudio.sh --cli list-operations
./CyTools_AnimStudio.sh --cli invoke text_to_animation --params-file app/params.json --export-dir /tmp/animstudio-exports
```

On Windows use `runtime/python/Scripts/python app/tool.py` before the same CLI
arguments. `mcp` starts native stdio communication. The desktop also exposes its
loopback HTTP/MCP endpoint, normally `http://127.0.0.1:8797/mcp`; Options displays
the effective address if that port is occupied. A separate service must use its
own `--data-dir` while the desktop is open. Do not share one SQLite store between processes.

## Task lifetime and files {#lifecycle}

Local absolute input paths are automatically imported into a private workspace.
Submit the operation, poll its job to a terminal state and export wanted outputs
with `artifacts.export_job` before `tasks.finish_task`. Finishing removes temporary
imports and generated workspaces only after workers stop. Persistent shared
weights never belong to the task. Standalone sessions explicitly retain their work.

The discovery catalogue supports on-demand schemas and retained result filtering.
Communication uses the native CyMCPSDK library shipped by CyToolsCore; model
execution remains in owned Python workers. See the separate Documentation/DocAI.md
for agent-specific instructions and the JSON schemas in app/schemas for public data formats.
