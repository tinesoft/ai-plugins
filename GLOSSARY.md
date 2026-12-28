# tinesoft-plugins

A marketplace of agent plugins, written for Claude Code first and also installable in other agent CLIs.

## Language

### Hosts

**Host**:
An agent CLI that installs and runs plugins from this marketplace: Claude Code, GitHub Copilot CLI or OpenAI Codex CLI.
_Avoid_: harness, platform, agent, tool, client

**Primary host**:
Claude Code, the host every plugin is designed and tested for first.
_Avoid_: main target, default host

**Host manifest**:
A plugin or marketplace file that a particular host reads to discover and load plugins.
_Avoid_: config, descriptor

**Host-only feature**:
A plugin capability that only one host can run, and which is left out or degraded on the other hosts.
_Avoid_: Claude-only extension, exclusive feature

**Supported hosts**:
The hosts on which a plugin's core purpose works, stated per plugin.
_Avoid_: compatibility list, targets
