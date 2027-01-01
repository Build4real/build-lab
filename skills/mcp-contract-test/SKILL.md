---
name: mcp-contract-test
description: Review a local Model Context Protocol (MCP) server tool contract, permissions, input validation, and deterministic tests.
license: MIT
compatibility: Local isolated checkout and the repository's pinned test environment. Use synthetic inputs and no live credentials.
---

# MCP contract testing

1. Identify the protocol and SDK versions, transport, declared tools, resources, prompts, input and output schemas.
2. Classify capabilities as read-only, state-changing, destructive, or network-facing. Tool annotations are hints, not authorization enforcement.
3. Verify the caller's authorization before any side effect. For testing, use an in-memory server, a local stdio process, or a disposable loopback server with synthetic fixtures and no real credentials.
4. Cover discovery, valid calls, wrong types, missing and unknown identifiers, bounded output, repeated calls, cancellation or timeout where applicable, failure redaction, and malicious instructions treated as data.
5. Use an official SDK client to exercise the actual tool interface; a directly called Python function alone is not protocol conformance evidence.
6. Report exact test commands and results, version and transport, errors not exercised, and remaining gaps. No automated installation, production calls, secret access, network exposure or remote changes unless specifically authorized.

## Output

A contract table, test matrix, observed outcomes, and a go/no-go recommendation. For a safe example see Build Lab's local MCP starter.
