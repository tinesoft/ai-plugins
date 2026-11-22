import assert from 'node:assert/strict'
import { test } from 'node:test'
import { commands, mergeReason } from '../hooks/linear-guard.mjs'

const none = () => null
const denied = (line, config = none) => commands(line).some(w => mergeReason(w, config))

test('a command line splits into simple commands, quotes kept out of the words', () => {
  assert.deepEqual(commands(`git fetch && git merge "feat/x" ; echo 'a b'|wc`), [
    ['git', 'fetch'],
    ['git', 'merge', 'feat/x'],
    ['echo', 'a b'],
    ['wc'],
  ])
})

test('merges that may write a merge commit are denied', () => {
  for (const line of [
    'git merge feat/x',
    'git merge --no-ff feat/x',
    'git -C ../repo merge origin/develop',
    'cd x && git pull',
    'git pull --no-rebase origin develop',
    'GIT_EDITOR=true git merge feat/x',
    'gh pr merge 12 --merge',
  ])
    assert.ok(denied(line), line)
})

test('linear operations are allowed', () => {
  for (const line of [
    'git merge --ff-only feat/x',
    'git merge --squash feat/x',
    'git merge --abort',
    'git pull --ff-only',
    'git pull --rebase origin develop',
    'git pull --rebase=merges',
    'gh pr merge 12 --rebase --delete-branch',
    'echo "git merge feat/x"',
    'git log --merges',
    'git commit -m "merge the branches"',
  ])
    assert.ok(!denied(line), line)
})

test("the repo's own fast-forward and rebase settings count", () => {
  const cfg = values => key => values[key] ?? null
  assert.ok(!denied('git merge feat/x', cfg({ 'merge.ff': 'only' })))
  assert.ok(!denied('git pull', cfg({ 'pull.ff': 'only' })))
  assert.ok(!denied('git pull', cfg({ 'pull.rebase': 'true' })))
  assert.ok(denied('git merge --no-ff feat/x', cfg({ 'merge.ff': 'only' })))
})

test('-C points the config lookup at that repo', () => {
  const dirs = []
  commands('git -C ../other merge x').forEach(w =>
    mergeReason(w, (key, dir) => {
      dirs.push(dir)
      return null
    }),
  )
  assert.deepEqual(dirs, ['../other'])
})
