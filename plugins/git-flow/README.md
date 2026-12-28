# git-flow

Land GitHub pull requests by rebase, keep history linear, and get worktrees that are ready to use.

## Install

```sh
# Claude Code
claude plugin install git-flow --marketplace tinesoft/ai-plugins@main

# GitHub Copilot CLI
copilot plugin marketplace add tinesoft/ai-plugins#main
copilot plugin install git-flow@tinesoft-plugins

# OpenAI Codex CLI
codex plugin marketplace add tinesoft/ai-plugins --ref main
codex plugin add git-flow@tinesoft-plugins
```

More in the root README's [Install](../../README.md#install).

## Supported hosts

| Claude Code | GitHub Copilot CLI                          | OpenAI Codex CLI                                                           |
| ----------- | ------------------------------------------- | -------------------------------------------------------------------------- |
| ✅          | ✅ (the `WorktreeCreate` hook does nothing) | ✅ (approve the hooks in `/hooks`; the `WorktreeCreate` hook does nothing) |

## What it ships

| Component                                      | What it does                                                                                                                                                                                                                                                                           |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/git-flow:land-gh-pr [number]`          | Checks out a PR, reports its state, reviews and CI, waits for green checks, asks you to confirm, rebase-merges it into its base branch, deletes the branch and syncs the base.                                                                                                         |
| Hook `WorktreeCreate`                          | Replaces Claude Code's own worktree creation: `<repo>/.claude/worktrees/<name>` on branch `worktree-<name>`, based on the checkout's current HEAD (not the default branch), with dependencies installed. The lockfile picks the tool: pnpm, npm, yarn or bun. No lockfile, no install. |
| Hook `PreToolUse` on Bash (`linear-guard.mjs`) | Keeps history linear: denies `git merge` and `git pull` that may write a merge commit, and `gh pr merge --merge`, and says what to run instead (`--ff-only`, `--rebase`). A repo whose `merge.ff`/`pull.ff` is `only`, or whose `pull.rebase` is on, is not blocked.                   |

## Setup

- `land-gh-pr` needs the [GitHub CLI](https://cli.github.com/), signed in with `gh auth login`.
- Both hooks need `node` on the PATH.
- Both hooks apply in every project where the plugin is enabled. Enable it per project, not at user level, if you only want it in some repositories.
- To allow merge commits in a project where git-flow is enabled, set `GIT_FLOW_ALLOW_MERGE_COMMITS=1` in that project's `env` setting.
