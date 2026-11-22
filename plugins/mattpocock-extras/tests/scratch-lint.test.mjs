import assert from 'node:assert/strict'
import { mkdirSync, mkdtempSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { test } from 'node:test'
import { readScratch } from '../hooks/scratch.mjs'
import { featureOf, lint } from '../hooks/scratch-lint.mjs'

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

test('a clean tracker has no problems', () => {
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
      assert.deepEqual(lint(files), [])
    },
  )
})

test('lint finds bad, missing and doubled statuses, dangling blockers and a stale spec', () => {
  withTracker(
    {
      '.scratch/a/spec.md': '# A\n\nStatus: ready-for-agent\n',
      '.scratch/a/issues/01-x.md': '# X\n\nStatus: done\n',
      '.scratch/a/issues/02-y.md': '# Y\n\nStatus: ready-for-human\n',
      '.scratch/b/issues/01-z.md': '# Z\n\nStatus: finished\nBlocked by: 07\n',
      '.scratch/b/issues/02-w.md': '# W\n\nno status here\n',
      '.scratch/b/issues/03-v.md': '# V\n\nStatus: claimed\n**Status:** resolved\n',
      '.scratch/b/handoff.md': '# Handoff\n\nStatus: someday\n',
    },
    root => {
      const files = readScratch(root)
      assert.deepEqual(lint(files, 'a'), [
        '.scratch/a/spec.md: Status ready-for-agent, but no ticket is left for an agent; set ready-for-human',
      ])
      const b = lint(files, 'b')
      assert.equal(b.length, 5, b.join('\n'))
      assert.ok(b.some(p => p.includes('Status "finished"')))
      assert.ok(b.some(p => p.includes('Blocked by b/7')))
      assert.ok(b.some(p => p.includes('02-w.md: 0 Status lines')))
      assert.ok(b.some(p => p.includes('03-v.md: 2 Status lines')))
      assert.ok(b.some(p => p.includes('handoff.md: Status "someday"')))
    },
  )
})

test('only writes under .scratch/<feature>/ trigger the lint', () => {
  assert.equal(featureOf('/r', '/r/.scratch/csv/issues/01-a.md'), 'csv')
  assert.equal(featureOf('/r', '.scratch/csv/spec.md'), 'csv')
  assert.equal(featureOf('/r', '/r/.scratch/notes.md'), null)
  assert.equal(featureOf('/r', '/r/src/a.ts'), null)
  assert.equal(featureOf('/r', undefined), null)
})
