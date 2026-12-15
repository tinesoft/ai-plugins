---
name: post-to-linkedin
description: Draft a LinkedIn post announcing a project or release, in the style of a reference post, with every claim checked against the repo.
argument-hint: '[reference post: URL or pasted text] [angle, e.g. "open on the problem it solves"]'
disable-model-invocation: true
---

# Post to LinkedIn

Turns the project in the current repo into a LinkedIn post the user pastes and publishes. The post is a **pitch** built on **receipts**: every fact in it traces to a file in the repo. You draft; the user posts.

## Steps

1. **Brief.** From `$ARGUMENTS` and the conversation, take three things: the **occasion** (a release such as v1.0.0, a launch, a milestone), the **angle** the post opens on, and the **reference post** whose style to follow, given as a URL or as its pasted text. Defaults: the angle is the problem the project solves, told as a moment the reader has lived; the style is [Default style](#default-style). Ask only when the occasion is unknown. Done when all three have a value.

2. **Style.** Read the reference post: pasted text as given, a URL by fetching it. A LinkedIn post body is usually readable without signing in; when the page is gated or empty, ask the user to paste the post's text, and use the default style only if they have none. Record its style as a profile, never its words: the hook, the order of sections, paragraph length, how emojis mark lists, the calls to action, the number and place of hashtags, the tone, and the word count. Done when each of those has a value.

3. **Receipts.** Read the README, the changelog or release notes, the package manifests and the license. Note each fact the post might use, with the file it came from: what the project does, its features and their numbers (how many integrations, platforms, formats), install commands, the repo URL, the roadmap. Then check the occasion against the repo: the tag exists (`git tag --list`, `gh release view <tag>`) and the version in the manifests matches. Done when you hold a receipt list and know whether the occasion is live, pending or unknown.

4. **Draft.** Follow the style profile section by section, and write the post in [LinkedIn format](#linkedin-format). Open on the angle, in the reader's own words ("you"), before the project is named. Each feature line is one benefit the reader feels, then the fact behind it. Every factual sentence comes from the receipt list.

5. **Audit.** Read the draft line by line against the receipts. For each claim, name its receipt; rewrite or cut the claim that has none. Then check every rule in [LinkedIn format](#linkedin-format). Done when every claim has a receipt and every rule holds.

6. **Deliver.** Give the post in one fenced `text` block, ready to paste. Under it, a short **Before you post** list holding only what is true for this post:
   - the occasion is not live yet (no tag, no published version), and what to do first;
   - a visual to attach, by its path in the repo (a demo GIF or screenshot), since posts with one reach further;
   - anything you assumed that the user must confirm.

## LinkedIn format

- **Plain text.** LinkedIn renders no Markdown, so `**bold**`, backticks and `[text](url)` show as literal characters. Emphasis comes from line breaks, emojis and, rarely, one capitalised word. A command sits on its own line as plain text. Keep to plain letters for emphasis: Unicode "bold" letters are read out one by one by screen readers.
- **The hook lands in about 210 characters.** The feed cuts the post there behind "see more", so the first two lines carry the whole pitch.
- **At most 3,000 characters**, hashtags included. Measure with `wc -m` on the post text, and the hook's cut with `head -c 210`, rather than by eye.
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
