# Installing the skills as plugins

The skills are published as plugins for Claude Code, Codex, GitHub Copilot (CLI and VS Code), and Google Antigravity.
Claude Code, Codex, and Copilot install them from one marketplace in this repository, and their plugin managers update them.
Antigravity cannot add this repository as a marketplace, because its plugin manager accepts only Google's marketplaces, so it installs each plugin from the plugin's folder URL on GitHub.
A plugin installs a group of skills at once.

## Plugins

| Plugin     | Skills                                                                                                                      |
| ---------- | --------------------------------------------------------------------------------------------------------------------------- |
| `core`     | commit-message, receiving-feedback, subagent-patterns                                                                       |
| `sdd`      | sdd, sdd-apply, sdd-archive, sdd-derive, sdd-explore, sdd-propose, sdd-sync, sdd-translate, sdd-verify, formal-verification |
| `code`     | api-design, changelog, code-review, debugging, jj, refactor, securing-code, shell-scripts, simplify, writing-tests          |
| `python`   | python, python-notebooks-async, interactive-notebook-demo, writing-docstrings                                               |
| `security` | security-scan, security-deep-scan, security-triage-finding, security-fix-finding                                            |
| `thinking` | brainstorming, grill-me, handoff, show-me, teach-me                                                                         |
| `writing`  | alt-text, antislop-writing, editorial-review, proof, synthesize                                                             |
| `research` | deep-research, mcp-research, and the [Jina](https://jina.ai) MCP server                                                     |
| `harness`  | agent-bridge, optimize-skills                                                                                               |

`strudel` is not in a plugin; install it with `npx skills`.

## Installing

Skills in every other plugin call on the skills in `core`, so install `core` alongside any plugin you choose.
Claude Code installs it for you as a dependency; Codex, Copilot, and Antigravity do not.

```bash
# Claude Code (installs core automatically)
claude plugin marketplace add ahgraber/skills
claude plugin install code@ahgraber-skills

# Codex
codex plugin marketplace add ahgraber/skills
codex plugin add core@ahgraber-skills
codex plugin add code@ahgraber-skills

# GitHub Copilot CLI; VS Code picks up plugins installed this way
copilot plugin marketplace add ahgraber/skills
copilot plugin install core@ahgraber-skills
copilot plugin install code@ahgraber-skills

# Antigravity CLI; it installs into ~/.gemini/config/plugins, which every Antigravity surface reads
agy plugin install https://github.com/ahgraber/skills/tree/main/plugins/core
agy plugin install https://github.com/ahgraber/skills/tree/main/plugins/code
```

`agy plugin install https://github.com/ahgraber/skills` installs all nine plugins at once.
Antigravity installs from the `main` branch, so it gets changes as they merge, not at each release.

Use one install method per agent: plugins or `npx skills`, not both.
Claude Code and Codex would list each skill twice, once as `commit-message` and once as `core:commit-message`, and Copilot would silently use the `npx skills` copy.

## Names

Claude Code and Codex prefix a plugin's skills with the plugin name, so `commit-message` from `core` is `/core:commit-message`.
The skills refer to each other by bare name, and Claude Code resolves that name to the prefixed one.

Copilot and VS Code use the bare name and keep only one skill per name.
Antigravity also uses the bare name, so `commit-message` is `/commit-message`.
A skill here can hide, or be hidden by, a same-named skill from another plugin or from your own skill directories.

## Updating

Plugin versions follow the skills collection's release tags.
Claude Code and Codex update an installed plugin only when its version changes, so changes between releases reach plugin users at the next `skills-v` release; `npx skills update` picks them up sooner.

```bash
claude plugin update code@ahgraber-skills
codex plugin marketplace upgrade ahgraber-skills
copilot plugin update code@ahgraber-skills
```

Antigravity has no update command.
Run the install command again for each plugin; it replaces the installed copy.

## The Jina MCP server and its API key

The `research` plugin registers the hosted [Jina](https://jina.ai) MCP server for web search and page reads.
`deep-research` and `mcp-research` work with any docs, search, or reader server you have, such as Context7, Exa, or Perplexity; Jina is a default, not a requirement.

Jina's search tools need an API key; without one, Jina still reads pages but rejects searches.
Set the key in the `JINA_API_KEY` environment variable before you start the harness.
In Claude Code, the plugin reads the key from the `JINA_API_KEY` environment variable when Claude Code starts with it set.
Otherwise it uses the plugin's optional `jina_api_key` setting.
Set it in the `/plugin` menu, at install with `--config jina_api_key=<key>`, or afterwards:

```bash
printf '%s' '{"jina_api_key":"<key>"}' | claude plugin configure research@ahgraber-skills --values-stdin
```

Restart Claude Code to apply it.
Codex and Copilot read the key from `JINA_API_KEY` and have no plugin setting.
Without the variable, Codex does not start the Jina server, and Copilot sends the unfilled `${user_config.jina_api_key}` text, which Jina rejects as an invalid key on every tool, page reads included.

Antigravity does not read environment variables in plugin MCP config, so the plugin runs the Jina server locally through `npx mcp-remote`, which reads `JINA_API_KEY` from its environment.
This needs Node.js.
Without the variable, mcp-remote sends the unfilled `${JINA_API_KEY}` text, which Jina rejects on every tool, as with Copilot.
