#!/usr/bin/env node
// SessionStart hook: tell the session what is still open in the project's `.scratch/` tracker, so it
// starts from the real state instead of grepping for it. Silent when there is no `.scratch` or
// nothing is open.
import { text } from 'node:stream/consumers'
import { openItems, readScratch } from './scratch.mjs'

const MAX_LINES = 40

/** The context note for `root`, or null when there is nothing to say. */
export function statusNote(root) {
  const files = readScratch(root)
  if (!files) return null
  const groups = openItems(files)
  if (groups.size === 0) return null
  const lines = []
  for (const [group, items] of groups) {
    lines.push(`${group}:`)
    for (const f of items)
      lines.push(
        `  ${(f.status ?? '(no status)').padEnd(16)} ${f.location}  ${f.kind === 'spec' ? `spec: ${f.title}` : f.title}`,
      )
  }
  const shown =
    lines.length > MAX_LINES
      ? [...lines.slice(0, MAX_LINES), `  … ${lines.length - MAX_LINES} more lines`]
      : lines
  return `Open in .scratch (mattpocock-extras):\n${shown.join('\n')}`
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const input = JSON.parse((await text(process.stdin)) || '{}')
  const root = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd()
  const note = statusNote(root)
  if (note)
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: note },
      }),
    )
}
