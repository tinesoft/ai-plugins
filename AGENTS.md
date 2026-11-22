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

## Checks

Run after each change, and before pushing:

```sh
pnpm nx affected -t lint typecheck validate test --output-style=static
node tools/sync-plugin-version.mjs --check
```

`validate` runs the Claude Code version CI pins (`CLAUDE_CODE_VERSION` in `.github/workflows/ci.yml`) through `tools/claude-pinned.mjs`, whatever the local `claude` is. CI also runs `claude plugin validate . --strict` at the root.
