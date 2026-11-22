#!/usr/bin/env node
// PreToolUse hook on Bash: keep history linear by denying the commands that would write a merge
// commit, before they run. Git hooks (pre-merge-commit) catch a merge once git is making it; this
// stops the agent earlier and tells it what to run instead.
//
// Denied: `git merge` and `git pull` that may merge (unless the repo's merge.ff/pull.ff is `only`
// or pull.rebase is on), and `gh pr merge --merge`. Set GIT_FLOW_ALLOW_MERGE_COMMITS=1 to allow.
import { execFileSync } from 'node:child_process'
import { text } from 'node:stream/consumers'

/** Splits a shell command line into simple commands, each a list of words. Quotes are kept out. */
export function commands(line) {
  const out = [[]]
  let word = null
  let quote = null
  const push = () => {
    if (word !== null) out[out.length - 1].push(word)
    word = null
  }
  for (let i = 0; i < line.length; i++) {
    const c = line[i]
    if (quote) {
      if (c === quote) quote = null
      else if (c === '\\' && quote === '"' && i + 1 < line.length) word += line[++i]
      else word += c
    } else if (c === '"' || c === "'") {
      quote = c
      word ??= ''
    } else if (c === '\\' && i + 1 < line.length) {
      word = (word ?? '') + line[++i]
    } else if (/\s/.test(c) && c !== '\n') {
      push()
    } else if (c === '\n' || c === ';' || c === '|' || c === '&' || c === '(' || c === ')') {
      push()
      if (out[out.length - 1].length) out.push([])
    } else {
      word = (word ?? '') + c
    }
  }
  push()
  return out.filter(words => words.length)
}

const GIT_OPTS_WITH_VALUE = new Set(['-C', '-c', '--git-dir', '--work-tree', '--namespace'])

/** `git [global options] <sub> <args>` → { sub, args, dir } or null for anything else. */
function parseGit(words) {
  let i = 0
  while (i < words.length && /^[A-Za-z_][A-Za-z0-9_]*=/.test(words[i])) i++ // FOO=bar git …
  if (words[i] === 'sudo' || words[i] === 'command') i++
  if (words[i] !== 'git') return null
  i++
  let dir = null
  while (i < words.length && words[i].startsWith('-')) {
    if (words[i] === '-C') dir = words[i + 1]
    i += GIT_OPTS_WITH_VALUE.has(words[i]) ? 2 : 1
  }
  return i < words.length ? { sub: words[i], args: words.slice(i + 1), dir } : null
}

const has = (args, ...flags) => args.some(a => flags.includes(a))

/**
 * Why `words` would write a merge commit, or null when it would not. `config(key, dir)` reads a git
 * config value (or null) so the repo's own merge.ff/pull.ff/pull.rebase settings count.
 */
export function mergeReason(words, config) {
  if (words[0] === 'gh' && words[1] === 'pr' && words[2] === 'merge') {
    return has(words, '--merge', '-m')
      ? '`gh pr merge --merge` writes a merge commit. Use `--rebase` (or `--squash`).'
      : null
  }
  const git = parseGit(words)
  if (!git) return null
  const { sub, args, dir } = git
  if (sub === 'merge') {
    if (has(args, '--ff-only', '--squash', '--abort', '--continue', '--quit')) return null
    if (has(args, '--no-ff'))
      return '`git merge --no-ff` writes a merge commit. Rebase onto the target, then `git merge --ff-only`.'
    if (config('merge.ff', dir) === 'only') return null
    return '`git merge` may write a merge commit. Use `git merge --ff-only` after rebasing.'
  }
  if (sub === 'pull') {
    if (
      has(args, '--ff-only', '--rebase', '-r') ||
      args.some(a => /^--rebase=(true|merges|interactive|i)$/.test(a))
    )
      return null
    if (has(args, '--no-ff', '--no-rebase') || args.includes('--rebase=false'))
      return '`git pull` without fast-forward or rebase may write a merge commit. Use `git pull --ff-only` or `git pull --rebase`.'
    if (config('pull.ff', dir) === 'only') return null
    if (/^(true|merges|interactive|i)$/.test(config('pull.rebase', dir) ?? '')) return null
    return '`git pull` may write a merge commit. Use `git pull --ff-only` or `git pull --rebase`.'
  }
  return null
}

function gitConfig(cwd) {
  return (key, dir) => {
    try {
      const args = dir ? ['-C', dir, 'config', '--get', key] : ['config', '--get', key]
      return execFileSync('git', args, {
        cwd,
        encoding: 'utf8',
        stdio: ['ignore', 'pipe', 'ignore'],
      }).trim()
    } catch {
      return null
    }
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  if (process.env.GIT_FLOW_ALLOW_MERGE_COMMITS === '1') process.exit(0)
  const input = JSON.parse(await text(process.stdin))
  const line = input.tool_input?.command
  if (typeof line !== 'string') process.exit(0)
  const config = gitConfig(input.cwd || process.cwd())
  const reason = commands(line)
    .map(words => mergeReason(words, config))
    .find(Boolean)
  if (reason) {
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PreToolUse',
          permissionDecision: 'deny',
          permissionDecisionReason: `git-flow: history is linear here. ${reason}`,
        },
      }),
    )
  }
}
