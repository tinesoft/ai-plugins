// Reads the `.scratch/` tracker that mattpocock-skills writes (to-tickets, wayfinder), standalone:
//   .scratch/<feature>/spec.md             a spec, with tickets in issues/
//   .scratch/<effort>/map.md               a wayfinder map, with tickets in issues/
//   .scratch/<feature>/issues/NN-slug.md   one ticket per file
// Each file's own `Status:`, `Blocked by:` and `Type:` lines sit near its top, plain or bold.
// The vocabulary matches craftory's Local reader (claude-mods mods/craftory/src/tracker).
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import path from 'node:path'

/** Triage roles, from mattpocock-skills' triage labels. */
export const ROLES = ['needs-triage', 'needs-info', 'ready-for-agent', 'ready-for-human', 'wontfix']
export const FINISHED_STATUSES = ['resolved', 'done', 'closed']
export const WORKING_STATUSES = ['claimed', 'in-progress', 'in progress']
export const ALLOWED_STATUSES = [...ROLES, ...FINISHED_STATUSES, ...WORKING_STATUSES]

/** Finished for good: a finished status, or `wontfix`, which closes an issue. */
export const isFinished = status => FINISHED_STATUSES.includes(status) || status === 'wontfix'

const HEAD_LINES = 60
const head = text => text.split('\n').slice(0, HEAD_LINES).join('\n')
const line = label => new RegExp(`^(?:\\*\\*)?${label}:(?:\\*\\*)?[ \\t]*(.*?)[ \\t]*$`, 'gim')

/** Every `Status:` value in a file's head, lower-cased. More than one is a lint problem. */
export const statusLines = text =>
  [...head(text).matchAll(line('Status'))].map(m => m[1].toLowerCase())

/**
 * `Blocked by: 01, billing/02` → refs. A bare number is a ticket of the same feature; a bracketed
 * title (`01 (Handoff at 80%)`) is dropped; `none` means none.
 */
export function blockersOf(value, feature) {
  if (!value || /none/i.test(value)) return []
  return [
    ...value.replace(/\([^)]*\)/g, ' ').matchAll(/([a-z0-9]+(?:-[a-z0-9]+)*)\/(\d+)|\b(\d+)\b/g),
  ].map(m => (m[3] ? `${feature}/${Number(m[3])}` : `${m[1]}/${Number(m[2])}`))
}

function file(root, location, feature, kind, n) {
  const text = readFileSync(path.join(root, location), 'utf8')
  const statuses = statusLines(text)
  const title = /^# (.+?)\s*$/m.exec(text)?.[1]?.replace(/^\d+:\s*/, '') ?? location
  const blocked = [...head(text).matchAll(line('Blocked by'))][0]?.[1]
  return {
    kind,
    feature,
    ref: kind === 'ticket' ? `${feature}/${n}` : feature,
    location,
    title,
    statuses,
    status: statuses[0] ?? null,
    blockedBy: kind === 'ticket' ? blockersOf(blocked, feature) : [],
  }
}

/**
 * Everything in `<root>/.scratch`: specs, maps, tickets and other top-level notes. Null when there
 * is no `.scratch` folder.
 */
export function readScratch(root) {
  const base = path.join(root, '.scratch')
  if (!existsSync(base)) return null
  const files = []
  for (const dir of readdirSync(base, { withFileTypes: true })) {
    if (!dir.isDirectory()) continue
    const feature = dir.name
    for (const name of readdirSync(path.join(base, feature)).sort()) {
      if (!name.endsWith('.md')) continue
      const kind = name === 'spec.md' ? 'spec' : name === 'map.md' ? 'map' : 'note'
      files.push(file(root, `.scratch/${feature}/${name}`, feature, kind))
    }
    const issues = path.join(base, feature, 'issues')
    if (!existsSync(issues)) continue
    for (const name of readdirSync(issues).sort()) {
      const n = /^(\d+)-.*\.md$/.exec(name)?.[1]
      if (n)
        files.push(file(root, `.scratch/${feature}/issues/${name}`, feature, 'ticket', Number(n)))
    }
  }
  return files
}

/** What is still open, grouped by feature: specs and tickets whose status is not finished. */
export function openItems(files) {
  const groups = new Map()
  for (const f of files) {
    if (f.kind !== 'spec' && f.kind !== 'ticket') continue
    if (f.status && isFinished(f.status)) continue
    const group = files.some(m => m.kind === 'map' && m.feature === f.feature)
      ? `${f.feature} (map)`
      : f.feature
    if (!groups.has(group)) groups.set(group, [])
    groups.get(group).push(f)
  }
  return groups
}
