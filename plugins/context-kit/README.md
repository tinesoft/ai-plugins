# context-kit

A status line that shows model, git, context, cost and rate limits, and a guard that tells a session, or any of its subagents, to write a handoff and stop before its context window fills.

## Install

```sh
# Claude Code
claude plugin install context-kit --marketplace tinesoft/ai-plugins@main
```

More in the root README's [Install](../../README.md#install).

## Supported hosts

| Claude Code | GitHub Copilot CLI                                         | OpenAI Codex CLI                                           |
| ----------- | ---------------------------------------------------------- | ---------------------------------------------------------- |
| ✅          | ❌ needs the Claude Code status line and transcript layout | ❌ needs the Claude Code status line and transcript layout |

## What it ships

| Component                                     | What it does                                                                                                                                                                                                                                  |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hook `PreToolUse` (`ctx-guard.sh`)            | Works out each session's and each subagent's context use from its transcript. Past 80% of the window, or past 200k tokens for a subagent, it tells that session once to take on no new work, write its handoff to `tmp/handoffs/` and return. |
| Hook `SessionStart` (`install-statusline.sh`) | Copies the status line script to the plugin's data folder, a path that survives plugin updates.                                                                                                                                               |
| Script `statusline.sh`                        | Model, directory, git branch, context bar, cost, duration and rate limits. It also writes the session's real window size to `<project>/.claude/.ctx-window`, which the guard reads.                                                           |

## Setup

A plugin cannot set `statusLine`, so add it to the project's or your user `.claude/settings.json`:

```json
"statusLine": {
  "type": "command",
  "command": "$HOME/.claude/plugins/data/context-kit-tinesoft-plugins/statusline.sh",
  "padding": 1
}
```

Without it the guard assumes a 200k window. The script appears after the first session with the plugin enabled.

- Add `.claude/.ctx-window` to each project's `.gitignore`.
- Requires `jq`.
- Optional, in `env`: `CLAUDE_CTX_THRESHOLD` (percent, default 80), `CLAUDE_CTX_WINDOW` (override the window, for example when subagents run on a model with a smaller one), `CLAUDE_CTX_AGENT_MAX` (subagent cap in tokens, default 200000).
