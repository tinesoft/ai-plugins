# explainers

Skills that explain a concept, a tool or a repository visually.

## Install

```sh
# Claude Code
claude plugin install explainers --marketplace tinesoft/ai-plugins@main

# GitHub Copilot CLI
copilot plugin marketplace add tinesoft/ai-plugins#main
copilot plugin install explainers@tinesoft-plugins

# OpenAI Codex CLI
codex plugin marketplace add tinesoft/ai-plugins --ref main
codex plugin add explainers@tinesoft-plugins
```

More in the root README's [Install](../../README.md#install).

## Supported hosts

| Claude Code | GitHub Copilot CLI | OpenAI Codex CLI |
| ----------- | ------------------ | ---------------- |
| ✅          | ✅                 | ✅               |

## What it ships

| Component                                              | What it does                                                                                                                                                                                                                                                                                                                                    |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/explainers:concept-infographic <topic or URL>` | Researches the topic, writes a short content spec to `.infographic/<slug>/spec.json`, and has a bundled generator build one or two infographic SVGs from it: a layered stack, plus a 2x2 card grid or a command workflow. With `animate` the blocks play in sequence or loop gently; with `export=mp4\|gif\|both` it records one loop to video. |

## Setup

The generator needs `python3`. The MP4 and GIF export also needs Chromium or Chrome, the Python `playwright` package and `ffmpeg`:

```sh
pip install playwright && python3 -m playwright install chromium
```

Without them the skill still delivers the SVGs.
