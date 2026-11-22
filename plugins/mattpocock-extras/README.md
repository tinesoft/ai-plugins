# mattpocock-extras

Extensions to [Matt Pocock's skills](https://github.com/mattpocock/skills) (`mattpocock-skills`).

## Install

```sh
claude plugin install mattpocock-extras --marketplace tinesoft/ai-plugins@main
```

## What it ships

| Component                                       | What it does                                                                                                                                                                                            |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/mattpocock-extras:auto-wayfinder [map]` | Drains a wayfinder map autonomously: one subagent per frontier ticket, in parallel, each in its own worktree, with handoff-and-resume at the context limit. The session that runs it only orchestrates. |

## Setup

Installing it also installs its dependencies: `context-kit` from this marketplace, whose guard makes the handoffs happen, and `mattpocock-skills` from `claude-plugins-official`. Follow context-kit's status line setup step so the guard knows the real window size.
