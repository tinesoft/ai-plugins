// The guard run as each host runs it: the PreToolUse input each one sends, as recorded from
// Claude Code, Copilot CLI 1.0.129 and Codex CLI 0.180.0. All three accept the nested
// `hookSpecificOutput` deny and show its reason; Codex rejects the flat Copilot-style shape, so
// that shape must not creep in.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const hook = fileURLToPath(new URL('../hooks/linear-guard.mjs', import.meta.url))

const inputs = {
  claude: (cwd, command) => ({
    session_id: 'abc',
    transcript_path: '/tmp/t.jsonl',
    cwd,
    permission_mode: 'default',
    hook_event_name: 'PreToolUse',
    tool_name: 'Bash',
    tool_input: { command, description: 'Run it' },
    tool_use_id: 'toolu_1',
  }),
  copilot: (cwd, command) => ({
    hook_event_name: 'PreToolUse',
    session_id: '132f56b2-2704-4031-922f-19dd9dff6cf6',
    timestamp: '2026-12-28T14:09:39.051Z',
    cwd,
    tool_use_id: 'call_Kls92eIFtkOxYpGOb6VdNsRA',
    tool_name: 'Bash',
    tool_input: { command, description: 'Run it' },
  }),
  codex: (cwd, command) => ({
    session_id: '01a2bd04-d5af-7ff3-9e55-d679f4d6e3a5',
    turn_id: '01a2bd04-dc33-7082-a702-1e5d2de8b3de',
    transcript_path: '/tmp/rollout.jsonl',
    cwd,
    hook_event_name: 'PreToolUse',
    model: 'gpt-6-luna',
    permission_mode: 'default',
    tool_name: 'Bash',
    tool_input: { command },
    tool_use_id: 'exec-8b943277-07f7-47ca-930e-57b3988b45ba',
  }),
}

/** Run the hook in a fresh repo (no merge.ff/pull.ff settings) and return its parsed output. */
function run(input) {
  const repo = mkdtempSync(path.join(tmpdir(), 'linear-guard-'))
  try {
    execFileSync('git', ['init', '-q'], { cwd: repo })
    const env = { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_NOSYSTEM: '1' }
    delete env.GIT_FLOW_ALLOW_MERGE_COMMITS
    const out = execFileSync('node', [hook], {
      input: JSON.stringify(input(repo)),
      cwd: repo,
      env,
      encoding: 'utf8',
    })
    return out ? JSON.parse(out) : null
  } finally {
    rmSync(repo, { recursive: true, force: true })
  }
}

for (const [host, input] of Object.entries(inputs)) {
  test(`${host}: a merge commit is denied in the nested shape, with the reason`, () => {
    const out = run(cwd => input(cwd, 'git merge --no-ff feat/x'))
    assert.equal(out?.hookSpecificOutput?.hookEventName, 'PreToolUse')
    assert.equal(out.hookSpecificOutput.permissionDecision, 'deny')
    assert.match(out.hookSpecificOutput.permissionDecisionReason, /^git-flow: history is linear/)
    assert.deepEqual(
      Object.keys(out),
      ['hookSpecificOutput'],
      'no top-level fields: Codex rejects them',
    )
  })

  test(`${host}: a linear command passes silently`, () => {
    assert.equal(
      run(cwd => input(cwd, 'git merge --ff-only feat/x')),
      null,
    )
  })
}
