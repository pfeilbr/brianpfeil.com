#!/usr/bin/env bash
# The daily content sync on Brian's Mac (moved off the Windows desktop 2026-12-08, where it was
# tools/refresh/windows/daily-sync.ps1 + daily.sh). Started at 01:00 by the media repo's nightly runner
# (~/projects/media/scripts/mac_nightly.py, LaunchAgent com.brianpfeil.media.nightly), which stops it at 03:00.
#
#   daily.sh run              harvest Instagram in Brian's own Chrome (harvest_chrome.py: his signed-in everyday
#                             profile; B, 2026-12-09), file the capture, make refresh COMMIT=1
#   daily.sh run --dry-run    the same without COMMIT (nothing committed or pushed)
#
# refresh = every content refresher (music, YouTube, Twitch, movies, GitHub, lab notes, courses,
# Instagram archive, /media/), make verify, commit and push. /media/ is skipped while AWS is signed out.
set -uo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/go/bin:$PATH"
SITE="$HOME/projects/brianpfeil.com"
ARCHIVE="$HOME/projects/instagram-archive"
INBOX="$HOME/site-sync/captures"
HARVEST=(python3 "$SITE/tools/refresh/mac/harvest_chrome.py")

case "${1:-}" in
  run)
    commit=1; [ "${2:-}" = "--dry-run" ] && commit=
    mkdir -p "$INBOX"
    # AppleScript can't tell two Chrome instances apart: wait (up to 15 min) while the RedNote Chrome
    # (~/.rednote-chrome-mac, opened by RedNote posting/engage) is up, so the harvest reaches Brian's own Chrome
    for _ in $(seq 90); do pgrep -f "user-data-dir=$HOME/.rednote-chrome-mac" >/dev/null || break; sleep 10; done
    echo "=== $(date '+%F %T') daily sync start${commit:- (dry run: no commit)}"
    git -C "$ARCHIVE" pull --ff-only -q
    # refresh.py snippet also pbcopy's the snippet: keep Brian's clipboard alone at night
    noclip=$(mktemp -d); printf '#!/bin/sh\ncat >/dev/null\n' > "$noclip/pbcopy"; chmod +x "$noclip/pbcopy"
    rm -f "$ARCHIVE/tmp/harvest-snippet.js"
    if PATH="$noclip:$PATH" python3 "$ARCHIVE/scripts/refresh.py" snippet && [ -f "$ARCHIVE/tmp/harvest-snippet.js" ]; then
      echo "harvest: Instagram in Chrome"
      "${HARVEST[@]}" --snippet "$ARCHIVE/tmp/harvest-snippet.js" --out "$INBOX"
      echo "harvest exit $?"
    else
      echo "!! snippet failed; skipping the harvest"
    fi
    rm -rf "$noclip"
    if compgen -G "$INBOX/ig-harvest__*.json" >/dev/null; then
      DOWNLOAD_DIR="$INBOX" make -C "$ARCHIVE" collect || echo "!! collect failed; refreshing without the new capture"
    else
      echo "!! no Instagram capture today; the archive is refreshed from what it has"
    fi
    git -C "$SITE" pull --rebase --autostash -q
    git -C "$HOME/projects/learn" pull --ff-only -q || true
    cd "$SITE" && rm -rf public && make refresh ${commit:+COMMIT=1}
    rc=$?
    echo "=== $(date '+%F %T') daily sync end (refresh exit $rc)"
    exit $rc
    ;;
  check) "${HARVEST[@]}" --check ;;
  *) echo "usage: daily.sh run [--dry-run] | check" >&2; exit 2 ;;
esac
