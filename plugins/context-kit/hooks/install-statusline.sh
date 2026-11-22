#!/bin/bash
# SessionStart: publish the status line script at a path that survives plugin updates.
# Settings cannot point at ${CLAUDE_PLUGIN_ROOT} (it changes on each update), so the plugin copies
# its statusline.sh into ${CLAUDE_PLUGIN_DATA}, and the statusLine setting points there.
set -euo pipefail
[ -n "${CLAUDE_PLUGIN_DATA:-}" ] && [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] || exit 0
mkdir -p "$CLAUDE_PLUGIN_DATA"
src="$CLAUDE_PLUGIN_ROOT/scripts/statusline.sh"
dst="$CLAUDE_PLUGIN_DATA/statusline.sh"
cmp -s "$src" "$dst" 2>/dev/null || { cp "$src" "$dst.tmp" && chmod +x "$dst.tmp" && mv "$dst.tmp" "$dst"; }
