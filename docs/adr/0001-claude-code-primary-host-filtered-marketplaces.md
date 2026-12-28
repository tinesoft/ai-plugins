---
status: accepted
---

# Claude Code is the primary host; other hosts get filtered marketplaces, not a separate build

Plugins are written for Claude Code first and keep `.claude-plugin/` as their only hand-written host manifest. GitHub Copilot CLI and OpenAI Codex CLI already read Claude-format plugins, but both also fall back to `.claude-plugin/marketplace.json`, which would list plugins that only work in Claude Code. So each plugin declares its supported hosts in its `package.json` (`"hosts"`), and a tool script generates committed, filtered marketplaces for the other hosts: `.github/plugin/marketplace.json` for Copilot, `.agents/plugins/marketplace.json` for Codex. CI fails if they drift. A plugin's host-only features (such as `WorktreeCreate` hooks or the status line) stay in place and simply do nothing on hosts that lack them.

## Considered Options

- **Generated per-host build (`dist/` or a release branch)**: rejected. It doubles the release path, and the hosts read the source layout as it is.
- **Agent Plugins 1.0 root `plugin.json` as the source of truth**: deferred. Claude Code does not read it, and no host needs it yet.
- **Every plugin on every host**: rejected. context-kit and mattpocock-extras depend on Claude Code internals (transcript layout, `agent_id`, cross-marketplace dependencies) and would install but not work.
