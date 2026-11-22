#!/bin/bash
# PreToolUse context guard.
#
# Hook payloads carry no context_window field, but they carry enough to derive one:
#   - a subagent's tool call includes `agent_id`; the parent's does not
#   - the agent's own transcript is <transcript_path sans .jsonl>/subagents/agent-<agent_id>.jsonl
#   - each assistant entry there records its usage
# Past the threshold we hand the session back a note (PreToolUse additionalContext
# arrives as a <system-reminder>) telling it to write its handoff and return.
set -uo pipefail

THRESHOLD=${CLAUDE_CTX_THRESHOLD:-80}

j=$(cat)

# Context window, most authoritative first:
#   1. CLAUDE_CTX_WINDOW — explicit override
#   2. .claude/.ctx-window — the SESSION's real window, published by statusline.sh from
#      context_window.context_window_size. Not the same as the model's max: the Models API
#      reports max_input_tokens (1M on Opus 5), but a session can run that model on 200k,
#      and --autocompact takes anything from 100k.
#   3. 200000 — Claude Code's default
CTX_MAX=${CLAUDE_CTX_WINDOW:-}
if [ -z "$CTX_MAX" ] && [ -n "${CLAUDE_PROJECT_DIR:-}" ]; then
    CTX_MAX=$(cat "${CLAUDE_PROJECT_DIR}/.claude/.ctx-window" 2>/dev/null)
fi
[[ "$CTX_MAX" =~ ^[0-9]+$ ]] && [ "$CTX_MAX" -ge 1000 ] || CTX_MAX=200000
tp=$(jq -r '.transcript_path // empty' <<<"$j") || exit 0
[ -n "$tp" ] || exit 0

aid=$(jq -r '.agent_id // empty' <<<"$j")
sid=$(jq -r '.session_id // "?"' <<<"$j")
if [ -n "$aid" ]; then
    transcript="${tp%.jsonl}/subagents/agent-${aid}.jsonl"
    who="$aid"
else
    transcript="$tp"
    who="main"
fi
[ -f "$transcript" ] || exit 0

# Last assistant turn's usage IS the context: fresh input + both cache halves.
used=$(tail -n 60 "$transcript" | jq -s '
    [.[] | select(.type == "assistant") | .message.usage] | last // {}
    | (.input_tokens // 0) + (.cache_creation_input_tokens // 0) + (.cache_read_input_tokens // 0)
' 2>/dev/null)
[[ "$used" =~ ^[0-9]+$ ]] && [ "$used" -gt 0 ] || exit 0
pct=$(( used * 100 / CTX_MAX ))

# Subagents also hand off at an absolute size: every turn re-reads the whole context, so on a
# 1M window 80% (800k) never fires and long tickets ran at 300k+ per turn. Cost, not the
# window, is what this cap guards. Override: CLAUDE_CTX_AGENT_MAX.
AGENT_MAX=${CLAUDE_CTX_AGENT_MAX:-200000}
over_cap=0
[ -n "$aid" ] && [ "$used" -ge "$AGENT_MAX" ] && over_cap=1

[ "$pct" -ge "$THRESHOLD" ] || [ "$over_cap" = 1 ] || exit 0

# Warn once per session/agent — a nag every tool call would burn the context it is guarding.
latch="/tmp/claude-ctxguard-${sid}-${who}"
[ -e "$latch" ] && exit 0
: > "$latch"

jq -nc --arg m "Context guard: this session holds ${used} tokens of context (${pct}% of its ${CTX_MAX}-token window, or past the ${AGENT_MAX}-token subagent cap). Take on no new work. Write your handoff file now (tmp/handoffs/), record whatever state belongs on your ticket, then finish and return." \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", additionalContext: $m}}'
