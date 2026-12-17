---
name: post-to-linkedin
description: Draft a LinkedIn post announcing a project or release, in the style of a reference post, with every claim checked against the repo.
argument-hint: '[reference post: URL or pasted text] [angle, e.g. "open on the problem it solves"]'
disable-model-invocation: true
---

# Post to LinkedIn

Turns the project in the current repo into a LinkedIn post the user pastes and publishes.

Read [`../../shared/announce.md`](../../shared/announce.md) now and follow every step in it, for the platform LinkedIn, with the Format and Default style below. The arguments are: $ARGUMENTS

## Format

- **Reading a post.** A LinkedIn post body is usually readable from its URL without signing in.
- **Plain text.** LinkedIn renders no Markdown, so `**bold**`, backticks and `[text](url)` show as literal characters. Emphasis comes from line breaks, emojis and, rarely, one capitalised word. A command sits on its own line as plain text. Keep to plain letters for emphasis: Unicode "bold" letters are read out one by one by screen readers.
- **The hook lands in about 210 characters.** The feed cuts the post there behind "see more", so the first two lines carry the whole pitch. Check with `head -c 210`.
- **At most 3,000 characters**, hashtags included. Check with `wc -m`.
- **Bare URLs.** LinkedIn turns the first one into a preview card, so the first URL in the post is the repo's.
- **Hashtags** go in a block at the end, as many as the reference uses (default 5 to 10), the project's domain first.

## Default style

For when there is no reference post, or it cannot be read:

1. Hook: one emoji, then a question about the reader's pain.
2. The problem: two or three short paragraphs, second person, concrete.
3. Pain points: three lines, each led by 🔹.
4. The turn: "So I built <project>. Today I'm happy to announce <occasion> 🎉"
5. What it is, in one sentence.
6. Features: one line each, each led by its own emoji.
7. Try it: 👉 and the one command that gets started.
8. Coming next: one line per roadmap item, each led by 🔜.
9. Calls to action: feedback in the comments, then a ⭐ on the repo, with its URL.
10. Hashtags.

First person, enthusiastic, concrete. 300 to 400 words.
