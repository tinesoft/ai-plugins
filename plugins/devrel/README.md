# devrel

Announce your projects without overselling them.

## Install

```sh
# Claude Code
claude plugin install devrel --marketplace tinesoft/ai-plugins@main

# GitHub Copilot CLI
copilot plugin marketplace add tinesoft/ai-plugins#main
copilot plugin install devrel@tinesoft-plugins

# OpenAI Codex CLI
codex plugin marketplace add tinesoft/ai-plugins --ref main
codex plugin add devrel@tinesoft-plugins
```

More in the root README's [Install](../../README.md#install).

## Supported hosts

| Claude Code | GitHub Copilot CLI | OpenAI Codex CLI |
| ----------- | ------------------ | ---------------- |
| ✅          | ✅                 | ✅               |

## What it ships

| Component                                       | What it does                                                                                                                                                                                                                                                                                                                                                                            |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/devrel:post-to-linkedin [post] [angle]` | Drafts a LinkedIn post announcing the project in the current repo. It follows the style of a reference post you give it, as a URL or as its pasted text, opens on the angle you choose (by default, the problem the project solves), checks every claim against the repo, and gives you plain text to paste plus a short list of what to check before you post. It never posts for you. |
| Skill `/devrel:post-to-x [post] [angle]`        | The same for X: a thread of 3 to 6 posts (or one post, if you ask), each within 280 characters as X counts them, with the repo link in the last post. It reads a reference post from its URL through X's public embed endpoint, or from pasted text.                                                                                                                                    |

Both skills follow the same steps, kept once in [`shared/announce.md`](shared/announce.md); each skill holds only its platform's format and default style.

## Setup

None. The skills read a reference post URL with Claude Code's web fetch (pasted text needs nothing), and checks the release with `git` and, when it is there, the [GitHub CLI](https://cli.github.com/).
