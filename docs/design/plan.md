# Plan: one plugin marketplace for the material scattered across ~/Documents/ai

The plan as approved on 2026-11-22, before it was applied. It was made with the `plugins-repo`
skill in ai-home.

## Changes after approval

The approved plan was adjusted while it was applied:

- The repo is `ai-plugins` (GitHub `tinesoft/ai-plugins`), not `tinesoft-plugins`. The marketplace
  keeps the name `tinesoft-plugins`.
- It is an Nx workspace with claude-mods' setup, not plain folders with `tools/validate.sh`:
  - `develop` is the default branch, and `main` is release-only.
  - Each plugin has its own `package.json` and `project.json`.
  - Releases use `nx release`, with `tools/sync-plugin-version.mjs` copying the version into
    `plugin.json`.
  - `tools/claude-pinned.mjs` runs the pinned Claude Code, and CI and release are pinned to 2.1.325
    like claude-mods (Q15 had said 2.1.330).
  - It has claude-mods' `ci.yml` and `release.yml`, and its dev container, minus the GitLab CLI.
- B, D and C were built straight after, not in a later pass:
  - B, the linear-history guard, is in git-flow.
  - D, the open `.scratch` tickets at session start, is in mattpocock-extras.
  - C, the `.scratch` lint on write, is in mattpocock-extras.
- Turning the linear guard off uses the `GIT_FLOW_ALLOW_MERGE_COMMITS=1` env var, not a plugin
  option, because options left at their default never reach the hook.

## Decisions

| #   | Question                               | Answer                                                                                                                                                                                       |
| --- | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Where                                  | A new repo beside claude-mods                                                                                                                                                                |
| 2   | Visibility                             | Public, so claude-mods' public settings can point at it                                                                                                                                      |
| 3   | Marketplace name                       | `tinesoft-plugins`                                                                                                                                                                           |
| 4   | Tooling                                | Plain folders with a validate script. Later changed to an Nx workspace, see above                                                                                                            |
| 5   | Existing plugins                       | `session-activity` and `craftory` stay in `tinesoft-mods`                                                                                                                                    |
| 6   | Grouping                               | `git-flow`, `context-kit`, `mattpocock-extras`. The ctx-guard hook lives with the statusline it reads from, and mattpocock-extras declares context-kit and mattpocock-skills as dependencies |
| 7   | Statusline                             | The plugin ships it, and a SessionStart hook copies it to `${CLAUDE_PLUGIN_DATA}`. Settings point there                                                                                      |
| 8   | First tool to turn into a hook         | A, `worktree-create`                                                                                                                                                                         |
| 9   | Other tools                            | B and D later, C deferred                                                                                                                                                                    |
| 10  | Split                                  | As in Q6                                                                                                                                                                                     |
| 11  | Marketplace source in repo settings    | A GitHub source. Until it is pushed, a local `marketplace add` in `~/.claude` stands in                                                                                                      |
| 12  | Branch base in ai-training-kit and dsh | Stacked on the unmerged `chore/move-to-ai-home`                                                                                                                                              |
| 13  | Enablement                             | Per project, nothing at user level                                                                                                                                                           |
| 14  | claude-mods' worktree hook             | Dropped in favour of git-flow's                                                                                                                                                              |
| 15  | CI pin                                 | 2.1.330. Later changed to 2.1.325, as in claude-mods                                                                                                                                         |

`land-pr` is renamed `land-gh-pr`.

## What a plugin can ship

- **Can ship:** skills, agents, commands, hooks, MCP servers, LSP servers, output styles, themes,
  monitors, `bin/` and userConfig.
- **settings.json:** a plugin's `settings.json` honours only `agent`, and that is deprecated. A probe
  plugin showed that `env` does not apply, and the docs list no `statusLine` or `permissions`
  component.
- **Hence:** `statusLine`, `permissions`, `env` and `model` stay in settings as README setup steps.

## Item table

| #   | Item                                                                       | Type              | Now                                   | Bucket                  | Destination                                                                                          |
| --- | -------------------------------------------------------------------------- | ----------------- | ------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------- |
| 1   | `ctx-guard.sh`                                                             | hook + script     | ai-home, and identical in ATK and DSH | duplicate, so pluggable | `plugins/context-kit/hooks/ctx-guard.sh`                                                             |
| 2   | `statusline.sh`                                                            | statusline script | ai-home (newest), ATK, DSH            | duplicate, so pluggable | `plugins/context-kit/scripts/statusline.sh`, plus `hooks/install-statusline.sh`                      |
| 3   | `statusLine` entries                                                       | setting           | ai-home, ATK, DSH                     | not pluggable           | stay in settings, pointed at `$HOME/.claude/plugins/data/context-kit-tinesoft-plugins/statusline.sh` |
| 4   | `auto-wayfinder`                                                           | skill             | ai-home                               | pluggable               | `plugins/mattpocock-extras/skills/auto-wayfinder/`                                                   |
| 5   | `land-pr`                                                                  | skill             | claude-mods                           | pluggable               | `plugins/git-flow/skills/land-gh-pr/`                                                                |
| 6   | `worktree-create.mjs` and its test                                         | WorktreeCreate    | claude-mods `tools/`                  | pluggable, made general | `plugins/git-flow/hooks/`, `plugins/git-flow/tests/`                                                 |
| 7   | B `check-linear`, D `scratch-status`                                       | future hooks      | claude-mods `tools/`                  | pluggable, later pass   | git-flow, mattpocock-extras                                                                          |
| 8   | C `check-scratch`                                                          | future hook       | claude-mods `tools/`                  | deferred                | stays in claude-mods                                                                                 |
| 9   | `env CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`                                 | setting           | ATK, DSH, claude-mods                 | not pluggable           | stays in settings                                                                                    |
| 10  | `plugins-repo`                                                             | skill             | ai-home                               | repo-specific           | stays in ai-home                                                                                     |
| 11  | 9 skills, 6 agents, `.claude/reference/`                                   | skills, agents    | ATK                                   | repo-specific           | stays in ATK                                                                                         |
| 12  | `screen-recording`, demo fixtures, the rest of `tools/`                    | skill, fixtures   | claude-mods                           | repo-specific           | stays in claude-mods                                                                                 |
| 13  | release-notes, code-reviewer, block-secrets, `.mcp.json`                   | fixtures          | sa-demo-app                           | repo-specific           | stays in sa-demo-app                                                                                 |
| 14  | 4 rea skills                                                               | skills            | rea (third party)                     | repo-specific           | stays in rea                                                                                         |
| 15  | Orca hooks, statusline, theme and keybindings; `orca-cli`, `orchestration` | various           | `~/.claude`, `~/.agents`              | installed               | stays installed                                                                                      |
| 16  | 13 synced Anthropic skills, `mattpocock-skills`                            | skills, plugin    | `~/.claude`                           | installed               | stays installed                                                                                      |
| 17  | user `model`, `permissions`, theme                                         | settings          | `~/.claude`                           | not pluggable           | stays in settings                                                                                    |
| 18  | `session-activity`, `craftory`                                             | plugins           | claude-mods                           | already a plugin        | stays in `tinesoft-mods`                                                                             |

ATK is ai-training-kit and DSH is dsh-design-plugin.

## Plugins

| Plugin              | Description                                                                                                                                             | Category       | Tags                                 |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- | ------------------------------------ |
| `git-flow`          | Land GitHub PRs by rebase, keep history linear, and get worktrees with dependencies installed.                                                          | `productivity` | `git`, `github`, `worktrees`         |
| `context-kit`       | A status line for model, git, context, cost and rate limits, and a guard that tells sessions and subagents to hand off before the context window fills. | `productivity` | `context`, `statusline`, `subagents` |
| `mattpocock-extras` | Extensions to mattpocock-skills: drain a wayfinder map with parallel subagents in worktrees. Depends on context-kit and mattpocock-skills.              | `productivity` | `workflow`, `wayfinder`, `subagents` |

The marketplace sets `metadata.pluginRoot: ./plugins`, and
`allowCrossMarketplaceDependenciesOn: ["claude-plugins-official"]` so that mattpocock-extras can
depend on mattpocock-skills.

## Hooks

- **context-kit:**
  - `SessionStart` runs `install-statusline.sh`, which copies `scripts/statusline.sh` into
    `${CLAUDE_PLUGIN_DATA}`. A path under `${CLAUDE_PLUGIN_ROOT}` changes on every update, and
    settings cannot use it.
  - `PreToolUse *` runs `ctx-guard.sh`, unchanged.
- **git-flow:**
  - `WorktreeCreate` runs `worktree-create.mjs`. It works as claude-mods' version does, except that
    the lockfile picks the install tool (pnpm, npm, yarn or bun), and no lockfile means no install.

## Skill edits

- **`land-gh-pr`:** the description now says it rebase-merges "into its base branch" instead of
  "into develop".
- **`auto-wayfinder` §4:** the ctx-guard hook and `.ctx-window` now come from context-kit, not from
  the home repo.

## Source-repo changes

Each change was made on a new local branch, and nothing was pushed.

| Repo              | Branch                                                          | Removed                                             | Settings                                                                                                                     |
| ----------------- | --------------------------------------------------------------- | --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| ai-home           | `feat/use-tinesoft-plugins`                                     | `auto-wayfinder`, `ctx-guard.sh`, `statusline.sh`   | drop the hook; `statusLine` points at the data path; add the marketplace; enable context-kit, mattpocock-extras and git-flow |
| ai-training-kit   | `chore/use-tinesoft-plugins`, on top of `chore/move-to-ai-home` | `ctx-guard.sh`, `statusline.sh`                     | drop the hook; `statusLine` points at the data path; add the marketplace; enable context-kit                                 |
| dsh-design-plugin | same as ai-training-kit                                         | same as ai-training-kit                             | same as ai-training-kit                                                                                                      |
| claude-mods       | `chore/use-tinesoft-plugins`, from `develop`                    | `land-pr`, `tools/worktree-create.mjs` and its test | drop the WorktreeCreate hook; add the marketplace; enable git-flow; `CLAUDE.md` now says `/git-flow:land-gh-pr`              |
| `~/.claude`       | none; applied only after a yes                                  | nothing                                             | `claude plugin marketplace add ~/Documents/ai/ai-plugins`; nothing enabled at user level                                     |

The marketplace entry added to each repo's settings:

```json
"tinesoft-plugins": { "source": { "source": "github", "repo": "tinesoft/ai-plugins" } }
```

ai-home's AGENTS.md also gets a pointer to this repo, and its claude-mods line now says
`/git-flow:land-gh-pr`.

## README setup steps (what a plugin cannot do)

1. Add the context-kit `statusLine` entry to settings, and `.claude/.ctx-window` to each project's
   `.gitignore`.
2. Install the tools: `jq` for context-kit; `gh`, signed in, for land-gh-pr; `node` for git-flow's
   hooks.
3. Optional: tune the guard in `env` with `CLAUDE_CTX_THRESHOLD`, `CLAUDE_CTX_WINDOW` and
   `CLAUDE_CTX_AGENT_MAX`.
