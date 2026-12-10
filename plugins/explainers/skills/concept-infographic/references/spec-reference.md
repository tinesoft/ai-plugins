# Spec reference

`spec.json` is the only thing you write. `scripts/build_infographic.py` turns it into SVGs. For a complete working example, see `examples/mattpocock-skills.json`.

## Top level

```json
{
  "slug": "ai-tokenomics",
  "eyebrow": "AI ECONOMICS",
  "sources": ["https://…"],
  "link": {"url": "https://github.com/owner/repo", "text": "owner/repo"},
  "images": [ { …image 1… }, { …image 2… } ]
}
```

- `link` is optional.
- Top-level keys apply to every image unless an image overrides them.
- Image N is written to `<slug>-N.svg` next to the spec.
- To rebuild a single image, pass `--only N`.

## Every image

| Key        | Value                                      |
| ---------- | ------------------------------------------ |
| `layout`   | `stack`, `cards` or `workflow`             |
| `animate`  | `none`, `sequence` or `ambient`            |
| `title`    | at most about 32 characters, in Title Case |
| `formula`  | `Part + Part + Part`                       |
| `subtitle` | at most about 80 characters                |
| `desc`     | optional screen-reader text                |
| `link`     | optional per-image override                |

## Text limits

At 12px a character takes about 7px. The generator never shrinks or wraps text, so long text overflows its box.

| Element                   | Max characters |
| ------------------------- | -------------- |
| stack chip                | 16             |
| 3-step flow box           | 11             |
| 4-step flow box           | 7              |
| note line                 | 14             |
| panel bullet              | 13             |
| panel box label           | 14             |
| card chip                 | 11             |
| card takeaway             | 48             |
| workflow chip             | 15             |
| workflow description line | 16             |
| model card line           | 16             |
| strip or kit line         | 14             |
| bar subtitle              | 70             |

## `stack`

```json
{
  "layout": "stack",
  "animate": "sequence",
  "title": "…",
  "formula": "…",
  "subtitle": "…",
  "layer_label": "Layer",
  "layers": [
    {
      "name": "ALIGNMENT",
      "tagline": "The grilling layer",
      "tooltip": "One plain sentence shown on hover",
      "chips": [
        ["/grill-me", "/grill-with-docs"],
        ["grilling", "/to-questionnaire"],
        ["/wayfinder", "/wait-what"]
      ],
      "note": ["Fixes:", "misalignment.", "Too big? Map", "decisions first."]
    },
    {
      "name": "FEEDBACK",
      "tagline": "The testing layer",
      "chips": [
        ["/tdd", "diagnosing-bugs"],
        ["Static types", "Browser access"]
      ],
      "flow": ["Red", "Green", "Refactor", "Repeat"],
      "flow_colors": ["red", "green", null, null],
      "note": ["…", "…", "…", "…"]
    }
  ],
  "left": {
    "title": ["Get the", "skills"],
    "icon": "box",
    "tooltip": "…",
    "bullets": ["Claude Code", "Codex"],
    "footer": ["Then run once:", "/setup-…"]
  },
  "right": {
    "title": ["Two skill", "types"],
    "icon": "circles",
    "tooltip": "…",
    "boxes": [
      { "label": "User-invoked", "sub": "you type /name" },
      { "label": "Model-invoked", "sub": "agent picks them" }
    ],
    "arrows": true,
    "footer": ["Never user-to-", "user calls."]
  },
  "panel_play": { "side": "right" },
  "strip": [
    ["Grill", "align first"],
    ["Glossary", "share language"],
    ["TDD", "get feedback"],
    ["Design", "deep modules"],
    ["Ship", "spec to PR"]
  ]
}
```

**Each layer** (5 or 6 layers):

| Key           | Value                                                                                                      |
| ------------- | ---------------------------------------------------------------------------------------------------------- |
| `name`        | UPPERCASE, so that "Layer N — NAME" fits in about 30 characters                                            |
| `tagline`     | e.g. "The memory layer"                                                                                    |
| `tooltip`     | one plain sentence, shown on hover                                                                         |
| `chips`       | 2–3 rows of 2                                                                                              |
| `flow`        | optional, 3–4 steps; replaces the third chip row                                                           |
| `flow_colors` | optional, one per flow step: `red`, `green`, `grey`, a ramp name, a hex color, or `null`                   |
| `play`        | `chips` or `flow`: what the layer steps through in sequence mode. Defaults to `flow` when there is a flow. |
| `note`        | 4 lines: 2 bold takeaway lines, then 2 muted lines                                                         |

**Stack options:**

| Key           | Value                                                                                                                           |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `layer_label` | default `Layer`; e.g. `Step`, `Phase`                                                                                           |
| `ramps`       | optional color order. Defaults: 5 layers `green, teal, orange, purple, dgreen`; 6 layers add `blue` before `purple`.            |
| `intro_token` | default `true` when there is a left panel: a token travels from the left panel into layer 1 to start the loop                   |
| `panel_play`  | `{"side": "right"}` or `{"side": "left"}`: that panel's boxes play as steps before the last layer, then a token carries into it |
| `strip`       | one `[word, few words]` pair per layer. In sequence mode, each strip box lights up with its layer.                              |

**Panels** (`left` and `right`):

| Key       | Value                                                                                                                           |
| --------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `title`   | 2 lines                                                                                                                         |
| `icon`    | `box`, `doc`, `dollar`, `calc`, `circles`, `stairs`, `chart`, `folder` or `warn`                                                |
| `tooltip` | one plain sentence                                                                                                              |
| `bullets` | up to 5 items                                                                                                                   |
| `boxes`   | instead of bullets: `[{label, sub?, highlight?}]`, up to 4 short boxes or 3 with a `sub`. `highlight: true` marks a result row. |
| `arrows`  | `true` draws down arrows between boxes                                                                                          |
| `meter`   | optional label; shown as a filling bar in ambient mode                                                                          |
| `footer`  | 1–3 lines; the first is orange                                                                                                  |

## `cards`

```json
{
  "layout": "cards",
  "animate": "ambient",
  "title": "…",
  "formula": "…",
  "subtitle": "…",
  "banner": {
    "left": ["Chat", "One question, one call"],
    "right": ["Agents", "Many calls, growing context"]
  },
  "card_label": "Lever",
  "cards": [
    {
      "name": "TRIM",
      "subtitle": "Send fewer input tokens",
      "chips": [
        ["Short prompts", "Lean tools", "Summaries"],
        ["Retrieve only", "Trim results", "Subagents"]
      ],
      "flow": ["Audit", "Cut", "Measure"],
      "takeaway": "Context you don't need still costs every turn.",
      "tooltip": "…"
    }
  ],
  "section": {
    "label": "WHERE TOKENS GO",
    "phrase": "in a typical agent turn",
    "items": [
      ["System prompt", "sent every call"],
      ["…", "…"],
      ["…", "…"],
      ["…", "…"],
      ["…", "…"]
    ]
  },
  "rule": ["the cheapest token is the one you never send.", "Track cost per finished task."]
}
```

| Key          | Value                                                                                                                                                                                                                              |
| ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `banner`     | `{left: [heading, line], right: [heading, line]}`                                                                                                                                                                                  |
| `card_label` | e.g. `Lever`, `Strategy`, `Model`                                                                                                                                                                                                  |
| `cards`      | exactly 4, each: `name` (UPPERCASE, at most about 12 characters), `subtitle`, `chips` (2 rows of 3), `flow` (3 steps), optional `pills: true` (draws the flow as tags without arrows, good for comparisons), `takeaway`, `tooltip` |
| `section`    | `{label, phrase, items}` with exactly 5 `[title, line]` items                                                                                                                                                                      |
| `rule`       | `[principle, second line]`                                                                                                                                                                                                         |

In sequence mode, the banner token plays first, then each card's flow, then the section items, then the rule.

## `workflow`

A workflow is a process, so it always plays in sequence when animated.

```json
{
  "layout": "workflow",
  "animate": "sequence",
  "title": "…",
  "formula": "…",
  "subtitle": "…",
  "bars": [
    {
      "title": "Run once per repo",
      "sub": "Picks your issue tracker · triage labels",
      "chip": "/setup-…",
      "ramp": "accent",
      "tooltip": "…"
    },
    {
      "title": "Too big for one session?",
      "sub": "Map it first, then go to step 1",
      "chip": "/wayfinder · optional",
      "ramp": "green",
      "optional": true,
      "tooltip": "…"
    }
  ],
  "top_label": ["USER-INVOKED", "you type them · they orchestrate"],
  "columns": [
    {
      "name": "ALIGN",
      "chips": ["/grill-with-docs"],
      "desc": ["Get interviewed;", "builds glossary"],
      "calls": [0],
      "tooltip": "…"
    },
    {
      "name": "BUILD",
      "chips": ["/implement", "/implement-spec"],
      "desc": ["or whole spec"],
      "calls": [3, 4],
      "tooltip": "…"
    }
  ],
  "bottom_label": ["MODEL-INVOKED", "the agent reaches for them"],
  "models": [
    { "name": "grilling", "lines": ["Relentless", "interview", "primitive"], "tooltip": "…" },
    null,
    {
      "name": "diagnosing-bugs",
      "lines": ["Repro, minimise,", "hypothesise, fix", "on demand"],
      "on_demand": true
    }
  ],
  "rule": ["a user-invoked skill may call model-invoked skills, never another user-invoked one."],
  "kit": {
    "label": "ALSO IN THE KIT",
    "items": [
      ["/teach", "learn over time"],
      ["…", "…"],
      ["…", "…"],
      ["…", "…"],
      ["…", "…"]
    ]
  }
}
```

| Key           | Value                                                                                                                                                                                                                                                |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bars`        | setup or optional steps above the columns. `ramp`: `accent`, `green`, `teal`, `orange`, `purple` or `dgreen`. `optional: true` draws a dashed border.                                                                                                |
| `columns`     | exactly 5, left to right. `chips`: 1 or 2 commands. `desc`: 2 lines with 1 chip, or 1 line with 2 chips. `calls`: indices (0–4) of the `models` slots this column calls.                                                                             |
| `models`      | 5 slots under the columns. Use `null` for an empty slot. A call to the slot directly below is drawn straight down; any other call is drawn as a diagonal. `on_demand: true` draws a dashed border and an orange last line, and the card never plays. |
| `calls_label` | default `calls`                                                                                                                                                                                                                                      |
| `rule`        | `[principle]`                                                                                                                                                                                                                                        |
| `kit`         | `{label, items}` with exactly 5 `[title, line]` items                                                                                                                                                                                                |

In sequence mode the bars play first. Then each column plays: its chips light up, and a token travels down each `calls` connector to light up the model card it calls. The rule plays last.

## Colors

| Ramp     | Fill      | Stroke    | Text      |
| -------- | --------- | --------- | --------- |
| `green`  | `#F4F7EC` | `#7A9A4A` | `#4E6B22` |
| `teal`   | `#EEF6F6` | `#3E8E95` | `#2A6A70` |
| `orange` | `#FDF4EA` | `#E0893A` | `#B5621C` |
| `blue`   | `#EEF4FB` | `#378ADD` | `#1F5E99` |
| `purple` | `#F5F1FA` | `#7A5BA8` | `#5B3E8A` |
| `dgreen` | `#EEF5F0` | `#3F7A5A` | `#2D5E43` |
| `accent` | `#FDF4EA` | `#D9733A` | `#B5621C` |

Status colors for `flow_colors`: `red` `#C2413B`, `green` `#1F8A5B`, `grey` `#6B6B6B`.
