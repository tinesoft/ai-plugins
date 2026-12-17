---
name: post-to-x
description: Draft an X (Twitter) post or thread announcing a project or release, in the style of a reference post, with every claim checked against the repo.
argument-hint: '[reference post: URL or pasted text] [angle, e.g. "open on the problem it solves"]'
disable-model-invocation: true
---

# Post to X

Turns the project in the current repo into an X thread (or a single post, when the user asks for one) that the user pastes and publishes.

Read [`../../shared/announce.md`](../../shared/announce.md) now and follow every step in it, for the platform X, with the Format and Default style below. The arguments are: $ARGUMENTS

## Format

- **Reading a post.** x.com pages need a login. Fetch `https://publish.twitter.com/oembed?url=<post URL>` instead: its `html` field holds the post's text. For a thread, that gives the first post only, so ask the user to paste the rest if its shape matters.
- **The first post stands alone.** Most readers see only it: the hook, what the project is, and the occasion all fit there, and the demo visual attaches to it.
- **280 characters per post**, counted the way X counts: each URL as 23, each emoji and each CJK character as 2, every other character as 1. Measure each post with a short script, never `wc -m` alone, which undercounts emojis.
- **A thread is 3 to 6 posts**, numbered as the reference numbers them (default: 🧵 at the end of the first post, nothing on the rest). Each post is one idea.
- **Plain text.** X renders no Markdown, so `**bold**`, backticks and `[text](url)` show as literal characters. A command sits on its own line as plain text. Keep to plain letters for emphasis: Unicode "bold" letters are read out one by one by screen readers.
- **The repo link goes in the last post.** X shows posts that carry an outside link to fewer people, so the first post carries none.
- **Hashtags: at most two**, inline where the word already sits in the sentence.
- **@ makes a link.** X links any `@word` to that account, scoped package names included (`npx @scope/cli` links `@scope`). Write a handle only when the user gave it, and list the accounts worth tagging under Before you post. For a command, pick one without `@`; when only a scoped one exists, keep it and say under Before you post which account it links to.

## Default style

For when there is no reference post, or it cannot be read. A thread of five posts:

1. Hook: one emoji, a question about the reader's pain, then "So I built <project>. <occasion> is out 🎉" and 🧵.
2. The problem: two or three short lines, second person, concrete.
3. Features: three lines, each led by its own emoji.
4. Try it: 👉 and the one command that gets started, then what is coming next with 🔜.
5. Calls to action: feedback in the replies, a ⭐ on the repo, and its URL.

First person, enthusiastic, concrete. Short lines, a blank line between ideas.
