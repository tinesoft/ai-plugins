#!/usr/bin/env node
// PostToolUse hook on Edit/Write/MultiEdit: when a file under `.scratch/` is written, lint that
// feature's tracker files and hand any problem straight back to Claude to fix (a `block` decision
// on PostToolUse reaches Claude as feedback; the write itself already happened).
import path from 'node:path'
import { text } from 'node:stream/consumers'
import { ALLOWED_STATUSES, isFinished, readScratch } from './scratch.mjs'

/**
 * Lint problems in `files` (from readScratch in scratch.mjs), limited to `feature` when given:
 * - a spec or ticket has exactly one `Status:` line, with a known value; a note's, if any, is known;
 * - every `Blocked by:` ref names a ticket that exists;
 * - a spec is not left `needs-triage`/`ready-for-agent` once no ticket is left for an agent.
 */
export function lint(files, feature = null) {
  const problems = []
  const refs = new Set(files.filter(f => f.kind === 'ticket').map(f => f.ref))
  const known = s => ALLOWED_STATUSES.includes(s)
  for (const f of files) {
    if (feature && f.feature !== feature) continue
    if (f.kind === 'spec' || f.kind === 'ticket') {
      if (f.statuses.length !== 1)
        problems.push(`${f.location}: ${f.statuses.length} Status lines, want 1`)
      else if (!known(f.status))
        problems.push(
          `${f.location}: Status "${f.status}" is not one of ${ALLOWED_STATUSES.join(', ')}`,
        )
    } else if (f.kind === 'note') {
      for (const s of f.statuses)
        if (!known(s))
          problems.push(`${f.location}: Status "${s}" is not one of ${ALLOWED_STATUSES.join(', ')}`)
    }
    for (const b of f.blockedBy)
      if (!refs.has(b)) problems.push(`${f.location}: Blocked by ${b}, which has no file`)
    if (f.kind === 'spec' && ['needs-triage', 'ready-for-agent'].includes(f.status)) {
      const tickets = files
        .filter(t => t.kind === 'ticket' && t.feature === f.feature)
        .map(t => t.status)
      if (tickets.length && tickets.every(t => isFinished(t) || t === 'ready-for-human')) {
        const next = tickets.every(isFinished) ? 'resolved' : 'ready-for-human'
        problems.push(
          `${f.location}: Status ${f.status}, but no ticket is left for an agent; set ${next}`,
        )
      }
    }
  }
  return problems
}

/** The `.scratch` feature a written path belongs to, or null. */
export function featureOf(root, filePath) {
  if (!filePath) return null
  const rel = path.relative(root, path.resolve(root, filePath)).split(path.sep)
  return rel[0] === '.scratch' && rel.length >= 3 ? rel[1] : null
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const input = JSON.parse(await text(process.stdin))
  const root = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd()
  const feature = featureOf(root, input.tool_input?.file_path)
  if (!feature) process.exit(0)
  const files = readScratch(root)
  const problems = files ? lint(files, feature) : []
  if (problems.length)
    process.stdout.write(
      JSON.stringify({
        decision: 'block',
        reason: `mattpocock-extras: .scratch/${feature} has ${problems.length} tracker problem(s) to fix:\n${problems.map(p => `- ${p}`).join('\n')}`,
      }),
    )
}
