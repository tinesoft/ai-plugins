# ai-plugins

Agent plugins by [tinesoft](https://github.com/tinesoft), published as one plugin marketplace, `tinesoft-plugins`. They are written for Claude Code first, and the ones that can also run in GitHub Copilot CLI and OpenAI Codex CLI are published for those too. Each plugin is an Nx project under `plugins/`.

## Install

Install from the `main` branch, which holds released code only. Without `main` you track `develop`, which is unreleased. Each host sees only the plugins that work on it: see the Hosts column under [Plugins](#plugins).

<details>
<summary><strong>Claude Code</strong>: every plugin</summary>

```sh
claude plugin install <plugin-name> --marketplace tinesoft/ai-plugins@main
```

Or, to let a project's settings install them for everyone who opens it:

```json
{
  "extraKnownMarketplaces": {
    "tinesoft-plugins": { "source": { "source": "github", "repo": "tinesoft/ai-plugins" } }
  },
  "enabledPlugins": { "context-kit@tinesoft-plugins": true }
}
```

Then follow [Setup a plugin cannot do](#setup-a-plugin-cannot-do). CI tests against Claude Code 2.1.325.

</details>

<details>
<summary><strong>GitHub Copilot CLI</strong>: git-flow, devrel, explainers</summary>

```sh
copilot plugin marketplace add tinesoft/ai-plugins#main
copilot plugin install <plugin-name>@tinesoft-plugins
```

`copilot plugin update <plugin-name>@tinesoft-plugins` updates one later. To try a local checkout, start `copilot --plugin-dir plugins/<plugin-name>`.

- Skills and git-flow's merge-commit guard work as they do in Claude Code. Its `WorktreeCreate` hook does nothing, because Copilot has no such event.

CI tests against Copilot CLI 1.0.129.

</details>

<details>
<summary><strong>OpenAI Codex CLI</strong>: git-flow, devrel, explainers</summary>

```sh
codex plugin marketplace add tinesoft/ai-plugins --ref main
codex plugin add <plugin-name>@tinesoft-plugins
```

Or browse and install from `/plugins` inside Codex. `codex plugin marketplace upgrade` picks up new releases.

- **Approve the hooks.** Codex skips a plugin's hooks until you trust them in `/hooks`, and asks again whenever a hook changes. Until then git-flow's merge-commit guard does not run.
- Skills are named `<plugin>:<skill>`, for example `git-flow:land-gh-pr`. The ones meant to run only when you ask are not offered to the model on its own.
- git-flow's `WorktreeCreate` hook does nothing, because Codex has no such event.

CI tests against Codex CLI 0.180.0.

</details>

## Plugins

| Plugin                                           | Hosts                       | What it does                                                                                                                                                                                                                                             |
| ------------------------------------------------ | --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`git-flow`](plugins/git-flow)                   | Claude Code, Copilot, Codex | `/git-flow:land-gh-pr` lands a GitHub PR by rebase after green CI and your confirmation. A `WorktreeCreate` hook bases worktrees on the current HEAD and installs their dependencies. A Bash guard denies commands that would write a merge commit.      |
| [`context-kit`](plugins/context-kit)             | Claude Code                 | A status line for model, git, context, cost and rate limits, and a `PreToolUse` guard that tells sessions and subagents to hand off before their context window fills.                                                                                   |
| [`mattpocock-extras`](plugins/mattpocock-extras) | Claude Code                 | `/mattpocock-extras:auto-wayfinder` drains a wayfinder map with parallel subagents in worktrees. Hooks list what is open in `.scratch` at session start and lint `.scratch` files as they are written. Depends on `context-kit` and `mattpocock-skills`. |
| [`devrel`](plugins/devrel)                       | Claude Code, Copilot, Codex | `/devrel:post-to-linkedin` and `/devrel:post-to-x` draft a LinkedIn post or an X thread announcing a project or release, in the style of a reference post, with every claim checked against the repo.                                                    |
| [`explainers`](plugins/explainers)               | Claude Code, Copilot, Codex | `/explainers:concept-infographic` turns a concept, tool or GitHub repo into one or two layered infographic SVGs in one house style, optionally animated, with MP4 or GIF export. Python 3; the export also needs Chromium, Playwright and ffmpeg.        |

## Setup a plugin cannot do

1. **Status line** (context-kit): add the `statusLine` entry from [context-kit's README](plugins/context-kit/README.md#setup) to your settings, and `.claude/.ctx-window` to each project's `.gitignore`.
2. **Tools**: `jq` (context-kit), `gh` signed in with `gh auth login` (git-flow's `land-gh-pr`), `node` (git-flow's `WorktreeCreate` hook).
3. **Optional tuning** (context-kit), in `env`: `CLAUDE_CTX_THRESHOLD`, `CLAUDE_CTX_WINDOW`, `CLAUDE_CTX_AGENT_MAX`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
