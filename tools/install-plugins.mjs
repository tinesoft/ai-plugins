#!/usr/bin/env node
// Replace the installed `tinesoft-plugins` marketplace with this repo and install every plugin
// under `plugins/` from it. The plugins are the Nx projects rooted in `plugins/`, so a new one is
// picked up as is. The marketplace is removed once: removing it again between installs would drop
// the earlier plugins.
import { execFileSync } from 'node:child_process'

const MARKETPLACE = 'tinesoft-plugins'
const run = (cmd, args, options = {}) => {
  console.log(`$ ${cmd} ${args.join(' ')}`)
  return execFileSync(cmd, args, { stdio: 'inherit', ...options })
}

const plugins = JSON.parse(
  execFileSync('pnpm', ['nx', 'show', 'projects', '--projects', 'plugins/*', '--json'], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'inherit'],
  }),
)
if (plugins.length === 0) {
  console.error('No Nx projects under plugins/.')
  process.exit(1)
}

try {
  run('claude', ['plugin', 'marketplace', 'remove', MARKETPLACE])
} catch {
  // Not installed yet, nothing to remove.
}
for (const plugin of plugins) run('claude', ['plugin', 'install', plugin, '--marketplace', './'])
