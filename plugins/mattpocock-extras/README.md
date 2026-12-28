# mattpocock-extras

Extensions to [Matt Pocock's skills](https://github.com/mattpocock/skills) (`mattpocock-skills`).

## Install

```sh
# Claude Code
claude plugin install mattpocock-extras --marketplace tinesoft/ai-plugins@main
```

More in the root README's [Install](../../README.md#install).

## Supported hosts

| Claude Code | GitHub Copilot CLI                                                                        | OpenAI Codex CLI                                                                          |
| ----------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| ✅          | ❌ depends on context-kit and `mattpocock-skills`, and on parallel subagents in worktrees | ❌ depends on context-kit and `mattpocock-skills`, and on parallel subagents in worktrees |

## What it ships

| Component                                                       | What it does                                                                                                                                                                                                                                          |
| --------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/mattpocock-extras:auto-wayfinder [map]`                 | Drains a wayfinder map autonomously: one subagent per frontier ticket, in parallel, each in its own worktree, with handoff-and-resume at the context limit. The session that runs it only orchestrates.                                               |
| Hook `SessionStart` (`scratch-status.mjs`)                      | Adds what is still open in the project's `.scratch/` tracker to the session's context: each spec and ticket that is not finished, grouped by feature or wayfinder map, with its `Status:`. Silent when there is no `.scratch` or nothing is open.     |
| Hook `PostToolUse` on Edit/Write/MultiEdit (`scratch-lint.mjs`) | When a file under `.scratch/<feature>/` is written, lints that feature: one known `Status:` per spec and ticket, `Blocked by:` refs that exist, no spec left open for an agent once its tickets are done. Problems go straight back to Claude to fix. |

## Setup

Installing it also installs its dependencies: `context-kit` from this marketplace, whose guard makes the handoffs happen, and `mattpocock-skills` from `claude-plugins-official`. Follow context-kit's status line setup step so the guard knows the real window size.
