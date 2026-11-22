import { execFileSync } from 'node:child_process'
import path from 'node:path'

const hasClaude = () => {
  try {
    execFileSync('claude', ['--version'], { stdio: 'ignore' })
    return true
  } catch {
    return false
  }
}

const pluginRoot = file => {
  const rel = path.relative(process.cwd(), file).split(path.sep)
  return rel[0] === 'plugins' && rel.length > 2 ? path.join('plugins', rel[1]) : null
}

const quote = files => files.map(f => JSON.stringify(f)).join(' ')

export default {
  '*.sh': files => files.map(f => `bash -n ${JSON.stringify(f)}`),
  '*.{cjs,mjs,json,md,yml}': files => {
    const cmds = [`prettier --write ${quote(files)}`]
    const lintable = files.filter(f => /\.(cjs|mjs)$/.test(f))
    if (lintable.length) cmds.push(`eslint --fix ${quote(lintable)}`)
    // On the version CI pins, as the `validate` targets run: a local `claude` auto-updates.
    if (hasClaude()) {
      const plugins = new Set(files.map(pluginRoot).filter(Boolean))
      for (const plugin of plugins)
        cmds.push(`node tools/claude-pinned.mjs plugin validate ${plugin} --strict`)
    }
    return cmds
  },
}
