# devrel

Announce your projects without overselling them.

## Install

```sh
claude plugin install devrel --marketplace tinesoft/ai-plugins@main
```

## What it ships

| Component                                       | What it does                                                                                                                                                                                                                                                                                                                                                                            |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Skill `/devrel:post-to-linkedin [post] [angle]` | Drafts a LinkedIn post announcing the project in the current repo. It follows the style of a reference post you give it, as a URL or as its pasted text, opens on the angle you choose (by default, the problem the project solves), checks every claim against the repo, and gives you plain text to paste plus a short list of what to check before you post. It never posts for you. |

## Setup

None. The skill reads a reference post URL with Claude Code's web fetch (pasted text needs nothing), and checks the release with `git` and, when it is there, the [GitHub CLI](https://cli.github.com/).
