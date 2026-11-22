import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const pluginsDir = path.join(root, 'plugins')

const args = process.argv.slice(2)
const check = args.includes('--check')
const named = args.filter(a => !a.startsWith('--'))

const readJson = file => JSON.parse(readFileSync(file, 'utf8'))

const allPlugins = () =>
  readdirSync(pluginsDir, { withFileTypes: true })
    .filter(d => d.isDirectory() && existsSync(path.join(pluginsDir, d.name, 'package.json')))
    .map(d => d.name)

const plugins = named.length ? named : allPlugins()
const known = new Set(allPlugins())

let drift = 0
for (const plugin of plugins) {
  if (!known.has(plugin)) continue
  const pkgFile = path.join(pluginsDir, plugin, 'package.json')
  const manifestFile = path.join(pluginsDir, plugin, '.claude-plugin', 'plugin.json')
  const { version } = readJson(pkgFile)
  const manifestText = readFileSync(manifestFile, 'utf8')
  const manifest = JSON.parse(manifestText)
  if (manifest.version === version) continue
  if (check) {
    console.error(`${plugin}: plugin.json is ${manifest.version}, package.json is ${version}`)
    drift++
    continue
  }
  writeFileSync(
    manifestFile,
    manifestText.replace(/("version"\s*:\s*)"[^"]*"/, `$1${JSON.stringify(version)}`),
  )
  console.log(`${plugin}: plugin.json -> ${version}`)
}

process.exit(drift ? 1 : 0)
