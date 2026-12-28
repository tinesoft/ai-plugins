#!/usr/bin/env node
// Install this checkout's marketplace on the Copilot CLI and Codex CLI versions CI pins
// (`COPILOT_CLI_VERSION` and `CODEX_CLI_VERSION` in .github/workflows/ci.yml), each in a throwaway
// HOME, and check what each host sees:
//   - the marketplace lists exactly the plugins whose package.json `hosts` names that host
//   - every one of them installs
//   - Codex offers the model a plugin's skills, except those marked `disable-model-invocation`
// No sign-in is needed. Neither host has a `plugin validate`, so this stands in for one.
//
//   node tools/hosts-smoke.mjs [copilot|codex]
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { pluginHosts, userInvokedOnly } from './sync-hosts.mjs'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const ci = readFileSync(path.join(root, '.github/workflows/ci.yml'), 'utf8')
const pin = name => {
  const v = new RegExp(`${name}:\\s*(\\S+)`).exec(ci)?.[1]
  if (!v) throw new Error(`no ${name} in .github/workflows/ci.yml`)
  return v
}

const { name: marketplace, plugins: all } = JSON.parse(
  readFileSync(path.join(root, '.claude-plugin/marketplace.json'), 'utf8'),
)
const expected = host => all.map(p => p.name).filter(n => pluginHosts(root, n).includes(host))

let failures = 0
const fail = msg => {
  console.error(`  ✗ ${msg}`)
  failures++
}
const ok = msg => console.log(`  ✓ ${msg}`)

/** Run a host CLI in its own HOME; returns stdout and stderr together. */
function runner(pkg, version, home, env = {}) {
  return (...args) => {
    try {
      return execFileSync('npx', ['-y', `${pkg}@${version}`, ...args], {
        cwd: home,
        env: { ...process.env, HOME: home, ...env },
        encoding: 'utf8',
        stdio: ['ignore', 'pipe', 'pipe'],
        timeout: 120_000,
      })
    } catch (e) {
      return `${e.stdout ?? ''}${e.stderr ?? ''}\nEXIT ${e.status ?? e.signal}`
    }
  }
}

function checkListing(host, output) {
  const want = expected(host)
  for (const n of all.map(p => p.name)) {
    const listed = new RegExp(`\\b${n}\\b`).test(output)
    if (want.includes(n) && !listed) fail(`${n} missing from the ${host} marketplace`)
    if (!want.includes(n) && listed) fail(`${n} is listed on ${host}, but its hosts leave it out`)
  }
  ok(`${host} marketplace lists ${want.join(', ')}`)
}

function copilot(home) {
  const run = runner('@github/copilot', pin('COPILOT_CLI_VERSION'), home)
  console.log(`copilot ${pin('COPILOT_CLI_VERSION')}`)
  const added = run('plugin', 'marketplace', 'add', root)
  if (!/added successfully/.test(added)) return fail(`marketplace add: ${added.trim()}`)
  checkListing('copilot', run('plugin', 'marketplace', 'browse', marketplace))
  for (const n of expected('copilot')) {
    const out = run('plugin', 'install', `${n}@${marketplace}`)
    if (/installed successfully/.test(out)) ok(`${n} installs`)
    else fail(`${n} does not install: ${out.trim()}`)
  }
}

function codex(home) {
  mkdirSync(path.join(home, '.codex'))
  const run = runner('@openai/codex', pin('CODEX_CLI_VERSION'), home, {
    CODEX_HOME: path.join(home, '.codex'),
  })
  console.log(`codex ${pin('CODEX_CLI_VERSION')}`)
  const added = run('plugin', 'marketplace', 'add', root)
  if (!/Added marketplace/.test(added)) return fail(`marketplace add: ${added.trim()}`)
  checkListing('codex', run('plugin', 'list'))
  for (const n of expected('codex')) {
    const out = run('plugin', 'add', `${n}@${marketplace}`)
    if (/Added plugin/.test(out)) ok(`${n} installs`)
    else fail(`${n} does not install: ${out.trim()}`)
  }
  const prompt = run('debug', 'prompt-input', 'hi')
  for (const n of expected('codex')) {
    const skillsDir = path.join(root, 'plugins', n, 'skills')
    if (!existsSync(skillsDir)) continue
    for (const skill of readdirSync(skillsDir)) {
      const md = path.join(skillsDir, skill, 'SKILL.md')
      if (!existsSync(md)) continue
      const hidden = userInvokedOnly(readFileSync(md, 'utf8'))
      const shown = prompt.includes(`${n}:${skill}:`)
      if (shown === hidden)
        fail(`${n}:${skill} is ${shown ? 'offered to' : 'hidden from'} the model on Codex`)
      else ok(`${n}:${skill} ${hidden ? 'runs only when asked' : 'is offered to the model'}`)
    }
  }
}

const hosts = { copilot, codex }
const only = process.argv[2]
if (only && !hosts[only]) throw new Error(`unknown host ${only}; use copilot or codex`)
for (const [host, check] of Object.entries(hosts)) {
  if (only && only !== host) continue
  // Outside tmpdir would be nicer for Codex, which warns under /tmp, but the warning is harmless.
  const home = mkdtempSync(path.join(tmpdir(), `hosts-smoke-${host}-`))
  try {
    check(home)
  } finally {
    rmSync(home, { recursive: true, force: true })
  }
}
process.exit(failures ? 1 : 0)
