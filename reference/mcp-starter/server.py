"""An intentionally local, read-only MCP server for synthetic Build Lab tasks."""

from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

server = MCPServer(
    "Build4Real Local Project Explorer",
    description="Read-only example over a small invented project catalog.",
)
PROJECTS = (
    {"id": "csv-quality", "title": "Validate fictional CSV records", "level": "beginner"},
    {"id": "document-qa", "title": "Cite answers from a fictional handbook", "level": "intermediate"},
    {"id": "agent-harness", "title": "Replay deterministic mock-agent steps", "level": "advanced"},
)
LearningLevel = Literal["all", "beginner", "intermediate", "advanced"]
READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False,
                            idempotent_hint=True, open_world_hint=False)


@server.tool(annotations=READ_ONLY)
def list_projects(level: LearningLevel = "all") -> list[dict[str, str]]:
    """List synthetic project briefs; filter using one supported learning level."""
    # Return copies. Never use input as a path, query, command or network target.
    return [dict(project) for project in PROJECTS if level == "all" or project["level"] == level]


@server.tool(annotations=READ_ONLY)
def get_project(project_id: str) -> dict[str, str]:
    """Fetch a single invented project by its exact ID."""
    for project in PROJECTS:
        if project["id"] == project_id:
            return dict(project)
    raise ToolError("Unknown project ID")


if __name__ == "__main__":
    server.run(transport="stdio")
