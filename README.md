# ai-plugins

Claude Code plugins by [tinesoft](https://github.com/tinesoft), published as one plugin marketplace, `tinesoft-plugins`. Each plugin is an Nx project under `plugins/`.

## Install

Install a plugin from the `main` branch, which holds released code only. Without `@main` you track `develop`, which is unreleased.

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

CI tests against Claude Code 2.1.325.

## Plugins

| Plugin                                           | What it does                                                                                                                                                                                                                                             |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`git-flow`](plugins/git-flow)                   | `/git-flow:land-gh-pr` lands a GitHub PR by rebase after green CI and your confirmation. A `WorktreeCreate` hook bases worktrees on the current HEAD and installs their dependencies. A Bash guard denies commands that would write a merge commit.      |
| [`context-kit`](plugins/context-kit)             | A status line for model, git, context, cost and rate limits, and a `PreToolUse` guard that tells sessions and subagents to hand off before their context window fills.                                                                                   |
| [`mattpocock-extras`](plugins/mattpocock-extras) | `/mattpocock-extras:auto-wayfinder` drains a wayfinder map with parallel subagents in worktrees. Hooks list what is open in `.scratch` at session start and lint `.scratch` files as they are written. Depends on `context-kit` and `mattpocock-skills`. |
| [`devrel`](plugins/devrel)                       | `/devrel:post-to-linkedin` and `/devrel:post-to-x` draft a LinkedIn post or an X thread announcing a project or release, in the style of a reference post, with every claim checked against the repo.                                                    |
| [`explainers`](plugins/explainers)               | `/explainers:concept-infographic` turns a concept, tool or GitHub repo into one or two layered infographic SVGs in one house style, optionally animated, with MP4 or GIF export. Python 3; the export also needs Chromium, Playwright and ffmpeg.        |

## Setup a plugin cannot do

1. **Status line** (context-kit): add the `statusLine` entry from [context-kit's README](plugins/context-kit/README.md#setup) to your settings, and `.claude/.ctx-window` to each project's `.gitignore`.
2. **Tools**: `jq` (context-kit), `gh` signed in with `gh auth login` (git-flow's `land-gh-pr`), `node` (git-flow's `WorktreeCreate` hook).
3. **Optional tuning** (context-kit), in `env`: `CLAUDE_CTX_THRESHOLD`, `CLAUDE_CTX_WINDOW`, `CLAUDE_CTX_AGENT_MAX`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
