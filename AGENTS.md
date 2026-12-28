# ai-plugins

One Nx workspace and one Claude Code plugin marketplace (`tinesoft-plugins`). Each plugin lives in `plugins/<name>/` and is an Nx project. CONTRIBUTING.md has the full layout and release process.

## Branches and commits

- Branch from `develop` as `feat/...`, `fix/...` or `chore/...`. PRs target `develop`. `main` is release-only.
- History is linear: rebase, then fast-forward (`git merge --ff-only`). A `pre-merge-commit` hook and a CI check reject merge commits.
- Conventional Commits, with the scope a plugin name (`git-flow`) or one of `repo`, `ci`, `deps`, `release`. commitlint rejects anything else.
- Never edit versions or `CHANGELOG.md` by hand. `nx release` owns `package.json` versions and `tools/sync-plugin-version.mjs` copies them into `.claude-plugin/plugin.json`.
- Landing a PR: `/git-flow:land-gh-pr <number>`. Push only when asked.

## Plugin rules

- Paths inside a plugin use `${CLAUDE_PLUGIN_ROOT}`; state that must survive updates goes in `${CLAUDE_PLUGIN_DATA}`.
- No secrets: a config that needs one reads `${VAR}`.
- A plugin cannot set `statusLine`, `permissions` or `env`. Those are README setup steps.
- A hook stays in the plugin whose skills rely on it. Cross-plugin needs go in `dependencies`.
- Adding a plugin: CONTRIBUTING.md "Adding a plugin".

## Hosts

Claude Code is the primary host; plugins whose `package.json` `hosts` lists `copilot` or `codex` also ship to GitHub Copilot CLI or OpenAI Codex CLI (`GLOSSARY.md`, `docs/adr/0001-*`).

- `tools/sync-hosts.mjs` generates `.github/plugin/marketplace.json`, `.agents/plugins/marketplace.json` and `skills/*/agents/openai.yaml`. Rerun it after changing `hosts`, the marketplace or a skill's `disable-model-invocation`.
- A skill on a shared host names actions ("fetch the page", "search the web"), not a host's tool names.
- A hook denies with the nested `hookSpecificOutput` shape alone: Codex fails a hook whose reply has top-level fields. A hook that adds context branches on `COPILOT_CLI`: flat `additionalContext` on Copilot, nested elsewhere.

## Checks

Run after each change, and before pushing:

```sh
pnpm nx affected -t lint typecheck validate test --output-style=static
node tools/sync-plugin-version.mjs --check
node tools/sync-hosts.mjs --check
```

After a change to `hosts`, a marketplace or a hosted plugin's skills or hooks, also run `node tools/hosts-smoke.mjs`: it installs on the Copilot and Codex versions CI pins.

`validate` runs the Claude Code version CI pins (`CLAUDE_CODE_VERSION` in `.github/workflows/ci.yml`) through `tools/claude-pinned.mjs`, whatever the local `claude` is. CI also runs `claude plugin validate . --strict` at the root.
