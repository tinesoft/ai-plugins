# Contributing

This repository is one Nx workspace and one plugin marketplace, `tinesoft-plugins`. Each plugin lives in `plugins/<name>/` and is an Nx project.

## Set up

Requires Node 22.18 or later, pnpm, and the `claude` CLI on the PATH.

```sh
pnpm install
```

`pnpm install` also installs the Git hooks (Husky) and sets `merge.ff` and `pull.ff` to `only`.

## Repository layout

| Path                              | What it holds                                                                                                                                                       |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/<name>/`                 | One plugin: `.claude-plugin/plugin.json`, `package.json`, `project.json`, `README.md`, and any of `skills/`, `agents/`, `commands/`, `hooks/`, `scripts/`, `tests/` |
| `.claude-plugin/marketplace.json` | The `tinesoft-plugins` marketplace, which lists every plugin                                                                                                        |
| `tools/sync-plugin-version.mjs`   | Copies each plugin's `package.json` version into its `plugin.json`                                                                                                  |
| `tools/claude-pinned.mjs`         | Runs `claude` on the version CI pins                                                                                                                                |
| `tools/install-plugins.mjs`       | Replaces the installed `tinesoft-plugins` marketplace with this checkout and installs every plugin from it                                                          |
| `tools/release/`                  | Nx release hooks                                                                                                                                                    |

## Development

```sh
pnpm gf:dev                        # claude --plugin-dir plugins/git-flow (ck:dev, mx:dev, dr:dev for the others)
pnpm gf:install                    # install it from this checkout (ck:install, mx:install, dr:install)
pnpm plugins:install               # install every plugin from this checkout
pnpm check                         # nx affected -t lint typecheck validate test
pnpm format                        # prettier --write .
```

Targets per plugin: `lint` (ESLint on `.mjs`/`.cjs`, `bash -n` on `.sh`) where it has code, `validate` (`claude plugin validate . --strict`), `test` (`node --test`, which finds the `*.test.mjs` files) where it has tests, `dev` and `install`.

## Writing plugins

- Paths inside a plugin use `${CLAUDE_PLUGIN_ROOT}`. State that must survive updates goes in `${CLAUDE_PLUGIN_DATA}`.
- No secrets in the repository. A config that needs one reads an environment variable (`${VAR}`).
- A plugin cannot set `statusLine`, `permissions` or `env`. Document those as setup steps in the plugin's README and in the root README's "Setup a plugin cannot do".
- Keep a hook with the skills that rely on it. When one plugin needs another, declare it in `dependencies`.

## Adding a plugin

1. Create `plugins/<name>/` with `package.json`, `project.json` and `.claude-plugin/plugin.json`. Copy the shape of `plugins/git-flow`.
2. Give `package.json` and `plugin.json` the same `version` (`0.1.0`), or `pnpm sync:check` fails.
3. Add the plugin to `plugins` in `.claude-plugin/marketplace.json`.
4. Add a row to the Plugins table in `README.md`.
5. Add `<short>:dev` and `<short>:install` scripts to the root `package.json`.

The new Nx project name becomes a valid commit scope, and `nx release` picks up the plugin from `plugins/*`.

## Updating the pinned Claude Code version

Change `CLAUDE_CODE_VERSION` in `.github/workflows/ci.yml` and `.github/workflows/release.yml`, and the "CI tests against" line in `README.md`. Then run `pnpm nx run-many -t lint validate test`.

## Branches and commits

- Branch from `develop` as `feat/...`, `fix/...` or `chore/...`, and open a PR to `develop`. `main` is release-only.
- Commits follow Conventional Commits. The scope is a project name (`git-flow`) or one of `repo`, `ci`, `deps`, `release`. CI also checks the PR title.
- Do not edit versions or `CHANGELOG.md` by hand. `nx release` owns them.
- History is linear: rebase, then fast-forward. A `pre-merge-commit` hook and a CI check reject merge commits.
- Releases come from `main`. Fast-forward it with `git push origin develop:main`.

## Before you push

```sh
pnpm check
pnpm sync:check
```

CI runs the same, plus `claude plugin validate . --strict` at the root, on the pinned Claude Code version.

## Releases

Each plugin versions independently and is tagged `<plugin>@<version>`.

- Push to `main`: `release.yml` runs `nx release --skip-publish`, which bumps each plugin with releasable commits, updates its changelog, syncs the version into `plugin.json`, commits, tags and creates a GitHub Release. It then back-merges `main` into `develop`.
- One plugin by hand: run the `Release` workflow with `project` and an optional `specifier`. The first release must be run this way with specifier `0.1.0`: until a release tag exists, the automatic run on `main` skips.
- Preview locally: `pnpm nx release --projects=git-flow --dry-run`.
