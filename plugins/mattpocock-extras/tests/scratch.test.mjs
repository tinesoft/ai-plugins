import assert from 'node:assert/strict'
import { mkdirSync, mkdtempSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { test } from 'node:test'
import { blockersOf, openItems, readScratch } from '../hooks/scratch.mjs'
import { statusNote } from '../hooks/scratch-status.mjs'

function tracker(files) {
  const root = realpathSync(mkdtempSync(path.join(tmpdir(), 'scratch-')))
  for (const [rel, text] of Object.entries(files)) {
    mkdirSync(path.dirname(path.join(root, rel)), { recursive: true })
    writeFileSync(path.join(root, rel), text)
  }
  return root
}
const withTracker = (files, fn) => {
  const root = tracker(files)
  try {
    fn(root)
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}

test('Blocked by: bare numbers, cross-feature refs, bracketed titles and none', () => {
  assert.deepEqual(blockersOf('01 (Handoff at 80%), billing/02', 'csv'), ['csv/1', 'billing/2'])
  assert.deepEqual(blockersOf('none', 'csv'), [])
  assert.deepEqual(blockersOf(undefined, 'csv'), [])
})

test('no .scratch folder reads as null, and the status note stays silent', () => {
  withTracker({ 'README.md': 'x' }, root => {
    assert.equal(readScratch(root), null)
    assert.equal(statusNote(root), null)
  })
})

test('only what is open is listed', () => {
  withTracker(
    {
      '.scratch/csv/spec.md': '# CSV export\n\n**Status:** ready-for-agent\n',
      '.scratch/csv/issues/01-format.md': '# 01: Format\n\nStatus: done\n',
      '.scratch/csv/issues/02-errors.md': '# 02: Errors\n\nStatus: needs-triage\nBlocked by: 01\n',
      '.scratch/way/map.md': '# Map\n',
      '.scratch/way/issues/01-q.md': '# Q\n\nType: research\nStatus: claimed\n',
    },
    root => {
      const files = readScratch(root)
      const open = openItems(files)
      assert.deepEqual([...open.keys()], ['csv', 'way (map)'])
      assert.deepEqual(
        open.get('csv').map(f => f.ref),
        ['csv', 'csv/2'],
      )
      assert.match(
        statusNote(root),
        /needs-triage +\.scratch\/csv\/issues\/02-errors\.md {2}Errors/,
      )
    },
  )
})
