#!/usr/bin/env node
// WorktreeCreate hook (see hooks.json). Claude Code runs it instead of its own
// `git worktree add`, passes `{ cwd, name }` on stdin, and reads the worktree's path from stdout.
//
// Two things the default does not do, and every implementer subagent met by hand:
//   - base the worktree on the checkout's current HEAD, so an integration branch is the base;
//   - install its dependencies, since git ignores `node_modules`. The lockfile picks the tool.
import { execFileSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import path from 'node:path'
import { text } from 'node:stream/consumers'

const git = (cwd, ...args) => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim()

/** Lockfile → install command, first match wins. */
export const INSTALLERS = [
  ['pnpm-lock.yaml', ['pnpm', 'install', '--frozen-lockfile', '--prefer-offline']],
  ['package-lock.json', ['npm', 'ci']],
  ['yarn.lock', ['yarn', 'install', '--frozen-lockfile']],
  ['bun.lock', ['bun', 'install', '--frozen-lockfile']],
  ['bun.lockb', ['bun', 'install', '--frozen-lockfile']],
]

/** The install command for the checkout at `dir`, or null when it has no known lockfile. */
export function installCommand(dir) {
  const hit = INSTALLERS.find(([lockfile]) => existsSync(path.join(dir, lockfile)))
  return hit ? hit[1] : null
}

function install(dir) {
  const cmd = installCommand(dir)
  if (!cmd) return
  execFileSync(cmd[0], cmd.slice(1), { cwd: dir, stdio: ['ignore', 2, 2] })
}

/**
 * Creates `<repo>/.claude/worktrees/<name>` on `worktree-<name>` from the checkout's HEAD and
 * installs its dependencies. A failed install leaves the worktree in place: it is still usable,
 * and the agent can run the install itself.
 */
export function createWorktree(cwd, name, run = install) {
  const root = git(cwd, 'rev-parse', '--show-toplevel')
  const dir = path.join(root, '.claude', 'worktrees', name)
  git(root, 'worktree', 'add', '-q', '-b', `worktree-${name}`, dir, 'HEAD')
  try {
    run(dir)
  } catch (error) {
    console.error(`dependency install failed in ${dir}: ${error.message}`)
  }
  return dir
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const input = JSON.parse(await text(process.stdin))
  process.stdout.write(`${createWorktree(input.cwd, input.name)}\n`)
}
