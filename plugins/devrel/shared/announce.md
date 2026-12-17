# Announce a project

The steps behind each devrel `post-to-*` skill. The skill that sent you here names the **platform** and gives its **Format** rules and its **Default style**.

The post is a **pitch** built on **receipts**: every fact in it traces to a file in the repo. You draft; the user posts.

## Steps

1. **Brief.** From the skill's arguments and the conversation, take three things: the **occasion** (a release such as v1.0.0, a launch, a milestone), the **angle** the post opens on, and the **reference post** whose style to follow, given as a URL or as its pasted text. Defaults: the angle is the problem the project solves, told as a moment the reader has lived; the style is the skill's Default style. Ask only when the occasion is unknown. Done when all three have a value.

2. **Style.** Read the reference post: pasted text as given, a URL by fetching it the way the skill's Format says. When it cannot be read, ask the user to paste its text, and use the Default style only if they have none. Record its style as a profile, never its words: the hook, the order of sections (or of posts, in a thread), paragraph length, how emojis mark lists, the calls to action, the number and place of hashtags, the tone, and the length. Done when each of those has a value.

3. **Receipts.** Read the README, the changelog or release notes, the package manifests and the license. Note each fact the post might use, with the file it came from: what the project does, its features and their numbers (how many integrations, platforms, formats), install commands, the repo URL, the roadmap. Then check the occasion against the repo: the tag exists (`git tag --list`, `gh release view <tag>`) and the version in the manifests matches. Done when you hold a receipt list and know whether the occasion is live, pending or unknown.

4. **Draft.** Follow the style profile part by part, within the skill's Format. Open on the angle, in the reader's own words ("you"), before the project is named. Each feature line is one benefit the reader feels, then the fact behind it. Every factual sentence comes from the receipt list. Write every sentence fresh: the reference lends its shape, and its phrases stay its own, even short ones such as a sign-off or a call to action.

5. **Audit.** Read the draft line by line against the receipts. For each claim, name its receipt; rewrite or cut the claim that has none. Rewrite any phrase that also appears in the reference post. Then check every rule in the skill's Format, measuring lengths with a command rather than by eye. Done when every claim has a receipt, no phrase of the reference reappears, and every rule holds.

6. **Deliver.** Give the draft in fenced `text` blocks, one per post the user pastes, ready to copy. Under them, a short **Before you post** list holding only what is true for this draft:
   - the occasion is not live yet (no tag, no published version), and what to do first;
   - a visual to attach, by its path in the repo (a demo GIF or screenshot), since posts with one reach further;
   - anything you assumed that the user must confirm.
