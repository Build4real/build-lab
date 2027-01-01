# Local MCP starter: Project Explorer

A tiny, MIT-licensed server built on the [official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) v2.4.1. MCP lets compatible hosts discover and call typed capabilities. This exercise exposes two read-only tools over local standard input/output (stdio), without an LLM, hosted service, API key, network listener, database or real user data.

## Run locally

Requires CPython 3.12 or 3.15 (tested on Linux). Install dependencies in an isolated environment; the initial download requires internet access, but running the server and both tests does not. From the Build Lab repository root:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r reference/mcp-starter/requirements.txt
python -m unittest discover -s reference/mcp-starter/tests -v
```

On Windows activate the equivalent environment with `.venv\Scripts\activate` (cmd) or `.venv\Scripts\Activate.ps1` (PowerShell). On an untested platform an unavailable compatible wheel will fail safely; don't bypass hash checking. The requirements lock is generated from `requirements.in` with `uv pip compile --universal --python-version 3.12 --generate-hashes --no-header`, then tested on both supported versions. Review dependency licenses separately.

## Tool contracts

| Tool | Input | Result |
| --- | --- | --- |
| `list_projects` | `level`: all, beginner, intermediate, advanced | Fixed synthetic brief list |
| `get_project` | `project_id`: exact existing ID | One synthetic brief |

An MCP host can launch `/absolute/path/to/.venv/bin/python /absolute/path/to/reference/mcp-starter/server.py` through its documented stdio configuration. Standard output is reserved for protocol messages; no shell or server URL is exposed. The included tests instantiate the official SDK client both in memory and through a real subprocess, discover tool schemas, verify outputs and validate invalid calls. No host-specific configuration is installed automatically.

## Safety boundaries

All records are invented constants. No input becomes a file path, executable, network query or external action. The read-only annotation describes behavior; actual code implements it. Treat untrusted tool output as data, and never treat tool metadata as permission to execute side effects. This is a learning starter, not a production MCP server, security audit or complete protocol conformance test. For HTTP deployments, use the current protocol's authorization/security guidance and independent review before exposure.

Sources: [MCP specification](https://modelcontextprotocol.io/specification), [SDK reference](https://py.sdk.modelcontextprotocol.io/), [PyPI release](https://pypi.org/project/mcp/2.4.1/), and [Agent Skills](../../skills/README.md).
