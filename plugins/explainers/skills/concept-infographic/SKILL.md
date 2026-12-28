---
name: concept-infographic
description: Generate one or two cream-background, layered infographic SVGs explaining a concept, tool or GitHub repo/URL; optionally animated (blocks play in sequence) with MP4 or GIF export.
argument-hint: '<topic or URL> [count=1|2] [layout=cards|workflow|both|stack] [animate] [export=mp4|gif|both]'
---

# Concept infographic

Turn any concept, tool, method, product doc page or GitHub repository into explainer infographics in one house style. The style has a cream background, a serif title, numbered color-coded layer cards, dashed note boxes, side panels joined by connector arrows, and a summary strip along the bottom.

The style comes from the "Agent Development Kit" reference image. The animation style follows an animated diagram, "How Anthropic verified its Rust rewrite": calm and looping, with nothing jumping around.

**You never write SVG by hand.** You write a short content spec (`spec.json`), and the bundled generator builds the SVGs from it. The generator computes every coordinate, color, animation step, timing link and loop length.

## Bundled files

Paths below are relative to this skill's folder, the one holding this SKILL.md (in Claude Code, `${CLAUDE_PLUGIN_ROOT}/skills/concept-infographic`). Call it `$SKILL`.

| File                              | Use                                                                        |
| --------------------------------- | -------------------------------------------------------------------------- |
| `scripts/build_infographic.py`    | Builds the SVGs: `python3 $SKILL/scripts/build_infographic.py <spec.json>` |
| `scripts/export_svg_video.py`     | Exports MP4 and/or GIF, or a frame sheet for checking                      |
| `references/spec-reference.md`    | Full spec schema and text limits. Read it before writing a spec.           |
| `examples/mattpocock-skills.json` | A working spec (a sequence-mode stack and workflow). Copy its shape.       |

Run the scripts in place; never copy them or rewrite them. If the skill folder is read-only, that's fine: the scripts only write into the working folder.

## Arguments

| Argument           | Default  | Meaning                                                                                                                                                                                                    |
| ------------------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `topic` (required) |          | A concept name ("context engineering"), a tool or a URL (GitHub repo, docs page, article)                                                                                                                  |
| `count`            | `2`      | Number of images to make. Image 1 is always the stack layout.                                                                                                                                              |
| `layout`           | `both`   | Image 2's layout: `cards` (2x2 grid of ideas or trade-offs) or `workflow` (a pipeline of commands calling helper skills). `both` = stack plus whichever of those fits the topic. `stack` = just the stack. |
| `layers`           | `5`      | Number of layers in the stack (5 or 6). Use 6 only for naturally six-step topics, such as a lifecycle.                                                                                                     |
| `eyebrow`          | inferred | Small uppercase label over the title, e.g. `AI ENGINEERING`, `AGENT SKILLS`, `CLAUDE CODE`, `AI ECONOMICS`                                                                                                 |
| `link`             | none     | URL that makes the repo or source name in the subtitle line clickable (with a small generic repo icon)                                                                                                     |
| `animate`          | `false`  | `true` adds motion and picks the mode per image: `sequence` for stacks and workflows, `ambient` for card grids. Force a mode with `animate=sequence` or `animate=ambient`.                                 |
| `export`           | `none`   | `mp4`, `gif` or `both`. MP4 is for LinkedIn, X and Slack; GIF is for READMEs, chat apps, slides and email. Implies `animate=true`. `video=true` means `export=both`.                                       |

Infer anything the user didn't give. "In the same style" means this skill with its defaults. "Animated" or "in action" means `animate=true`. "For LinkedIn" also means `export=mp4`.

## Working folder

Each topic lives in `.infographic/<slug>/` under the current working directory, where `<slug>` is the topic in kebab-case, e.g. `mattpocock-skills` or `ai-tokenomics`. It holds:

- **`spec.json`:** the content spec, and the single source of truth
- **`<slug>-1.svg`, `<slug>-2.svg`:** built by the generator; never edited by hand
- **`<slug>-N.gif` and `<slug>-N.mp4`:** exports
- **`<slug>-N-sheet.png`:** frame checks, for you only

**Follow-up requests** ("export as GIF", "add X to the images", "change this wording"): open the existing `spec.json`, change only what was asked with small edits, then rebuild. Never rewrite the SVGs or start the spec over. If the folder is gone (a new session), rebuild the spec from the conversation, then continue.

## Process

1. **Reuse or research.** If `.infographic/<slug>/spec.json` exists, read it, including its `sources`, and only research what's new.
   - For a new topic, research before planning. If a URL is given, fetch the page; for a GitHub repo, read the README for the skills, commands, workflow and principles.
   - If a fetch is blocked, search the web for the official announcement or a deep-dive article, and tell the user the images are based on that source.
   - For a named product or anything current, search the web first. Stable textbook concepts can come from knowledge.
   - When the user says something is missing, fetch that item's own page (for example the skill's SKILL.md) to place it correctly.
2. **Plan.** Image 1 (stack) answers "what is it, and how does it fit together?": 5 or 6 layers, two side panels and a strip of 5–6 one-word takeaways.
   - Image 2 answers "what are the key ideas?" Use `cards` for 4 strategies, models, levers or principles. Use `workflow` when the topic is a pipeline of commands that call helper skills or tools.
   - When animating, plan the play order: what each block steps through, and whether a side panel plays before the last layer.
3. **Write `spec.json`** in the working folder. Follow `references/spec-reference.md` and keep within its text limits. Record the URLs you used in `sources`.
4. **Build.** Run `python3 $SKILL/scripts/build_infographic.py .infographic/<slug>/spec.json`. It prints each file's layout, mode, loop length and size. Validate the XML with `python3 -c "import xml.dom.minidom,sys;xml.dom.minidom.parse(sys.argv[1])" <file>`.
5. **Check.** Render a frame sheet with `python3 $SKILL/scripts/export_svg_video.py <svg> .infographic/<slug>/<slug>-N --sheet 0.5,2,4,6,8,10`, picking times across the loop. For a static image, use one time such as `--sheet 0`. Read the sheet.
   - Confirm that nothing overflows its box and nothing overlaps.
   - For animated images, also confirm the blocks play in the planned order.
   - If text is too long, shorten it in the spec and rebuild.
6. **Deliver.** If your host has a tool that sends a file to the user and renders it, send the built `.svg` files with it. Don't paste SVG into an inline visualizer, because that writes the whole file a second time. Use a visualizer only when no such tool is available, and then paste the built file's contents exactly. If neither is available (as in a terminal CLI), give each file's path.
   - If `export` is set, run the export (see Video export) and send the `.gif` and/or `.mp4`. Refer to each file by its name.
7. **Close briefly:**
   - the core idea in one or two sentences, citing sources
   - accuracy notes: counts that may change, things simplified or left out
   - for animated images, the play order and where the motion plays: browsers, docs sites and GitHub READMEs (GitHub shows SVGs through `<img>`, so motion plays but hover and links don't); social platforms need the MP4
   - one natural next step, such as an export

## Guardrails

- **No logos or mascots.** Never draw trademarked logos or characters (GitHub Octocat, company logos). If asked, say so in one sentence; `link` uses a generic repo glyph.
- **No invented numbers.** Leave out prices, percentages and benchmarks unless a source states them. Say when a well-known figure is disputed.
- **Show the source's own figures as theirs,** for example "80/20 is Every's guideline", and flag counts that may change.
- **Paraphrase sources.** Don't reproduce text from them beyond short names, commands and file names.

## Animation (built by the generator)

- **Sequence.** Blocks play in order like the process running. The playing block is lit and the others are dimmed; inside it, its items light up one after another (0.7 s each).
  - Tokens travel along connectors between blocks, and the strip box for each layer lights up with it.
  - Each step starts when the previous one ends (chained SMIL timing), so the loop is seamless. After a 1.2 s pause it restarts, and `data-loop` holds the exact loop length.
- **Ambient.** Each card loops gently on its own: flows light up step by step, badges pulse, dots travel along connectors, and the rule box has a moving dashed border. All timings divide 12 s, and `data-loop="12"`.
- **Workflow** images always play in sequence, because a workflow is a process.
- **Both modes:**
  - blocks fade in once on load, and hover shows each block's tooltip
  - with reduced motion turned on in the system settings, the motion stops and everything shows at full strength

## Video export

The export needs headless Chrome or Chromium, Python `playwright` and `ffmpeg`. Check with `which google-chrome chromium ffmpeg` and `python3 -c "import playwright"`. If something is missing, run `pip install playwright --break-system-packages`, then `python3 -m playwright install chromium`. If the network blocks that, say so and deliver the SVGs only.

**Commands:**

- GIF: `python3 $SKILL/scripts/export_svg_video.py .infographic/<slug>/<slug>-1.svg .infographic/<slug>/<slug>-1 --formats gif --fps 20 --scale 1.5`
- MP4: `--formats mp4` (defaults: 25 fps, 2× scale)
- Both from one capture: `--formats mp4,gif`

**How it works.** The script records exactly one loop, using the SVG's `data-loop`. It leaves out the entrance fade so the clip loops cleanly; pass `--keep-entrance` for a one-shot reveal. If a GIF is over about 8 MB, lower `--scale` or `--fps`.

## Changing the design

All coordinates, colors and timing rules are in `scripts/build_infographic.py`. For a one-off visual tweak, copy the script into `.infographic/_tools/`, edit the copy, and build with it. If the user wants the change kept, offer to update the skill package.

## Content voice

- Labels are short and concrete. Chips are nouns or commands; flows are verbs; notes are punchy ("Deterministic. Not AI.").
- Use the topic's real vocabulary: slash commands, file names, role names.
- Uppercase only layer, card and column NAMEs and the eyebrow. Everything else is sentence case, except the serif title, which uses Title Case.
