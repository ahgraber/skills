# research

Sourced research: multi-source reports and current library, API, and version facts from MCP tools.

A plugin from the `ahgraber-skills` marketplace for Claude Code, Codex, GitHub Copilot, and Antigravity.

## Skills

- `deep-research`: Use when the user wants a deep, multi-source, fact-checked web research report on a topic too broad for a single search.
- `mcp-research`: Use when tasks require current, source-backed technical information from MCP tools.

## Install

Skills in this plugin call on the skills in `core`.
Claude Code installs them with this plugin; in Codex, Copilot, and Antigravity, install them yourself as shown.

```bash
# Claude Code
claude plugin marketplace add ahgraber/skills
claude plugin install research@ahgraber-skills

# Codex
codex plugin marketplace add ahgraber/skills
codex plugin add core@ahgraber-skills
codex plugin add research@ahgraber-skills

# GitHub Copilot CLI; VS Code picks up plugins installed this way
copilot plugin marketplace add ahgraber/skills
copilot plugin install core@ahgraber-skills
copilot plugin install research@ahgraber-skills

# Antigravity; run the same commands again to update
agy plugin install https://github.com/ahgraber/skills/tree/main/plugins/core
agy plugin install https://github.com/ahgraber/skills/tree/main/plugins/research
```

## MCP servers

This plugin registers these MCP servers:

- `jina`: https://mcp.jina.ai/v1

Privacy policy of the server provider: https://jina.ai/legal/#privacy-policy

In Claude Code, set these options in the `/plugin` menu or with `claude plugin configure research@ahgraber-skills`:

- `jina_api_key`: Sent as the bearer token to the Jina MCP endpoint. Jina's search tools need a key; page reads work without one. The JINA_API_KEY environment variable takes precedence when set.

Antigravity runs the server through `npx mcp-remote`, which needs Node.js, and reads the key from the `JINA_API_KEY` environment variable of the shell that starts `agy`.

See the [plugin install guide](https://github.com/ahgraber/skills/blob/main/docs/install/plugins.md) for skill names, updates, and API keys.
