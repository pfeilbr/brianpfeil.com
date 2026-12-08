#!/usr/bin/env bash
# The daily content sync on Brian's Mac (moved off the Windows desktop 2026-12-08, where it was
# tools/refresh/windows/daily-sync.ps1 + daily.sh). Started at 01:00 by the media repo's nightly runner
# (~/projects/media/scripts/mac_nightly.py, LaunchAgent com.brianpfeil.media.nightly), which stops it at 03:00.
#
#   daily.sh setup            Node's playwright-core + harvest.mjs in ~/site-sync (repeatable)
#   daily.sh login            sign in to Instagram once in the sync's own Chrome profile (~/site-sync/chrome-profile)
#   daily.sh run              harvest Instagram in that Chrome, file the capture, make refresh COMMIT=1
#   daily.sh run --dry-run    the same without COMMIT (nothing committed or pushed)
#
# refresh = every content refresher (music, YouTube, Twitch, movies, GitHub, lab notes, courses,
# Instagram archive, /media/), make verify, commit and push. /media/ is skipped while AWS is signed out.
set -uo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/go/bin:$PATH"
SITE="$HOME/projects/brianpfeil.com"
ARCHIVE="$HOME/projects/instagram-archive"
ROOT="$HOME/site-sync"
INBOX="$ROOT/captures"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HARVEST=(node "$ROOT/harvest.mjs" --chrome "$CHROME" --profile "$ROOT/chrome-profile")

setup() {
  mkdir -p "$ROOT" "$INBOX"
  cp "$SITE/tools/refresh/windows/harvest.mjs" "$ROOT/"
  if [ ! -d "$ROOT/node_modules/playwright-core" ]; then
    echo '{"type":"module","private":true}' > "$ROOT/package.json"
    (cd "$ROOT" && npm install --no-audit --no-fund --silent playwright-core@1) || return 1
  fi
}

case "${1:-}" in
  setup) setup ;;
  login) setup && "${HARVEST[@]}" --login ;;
  run)
    commit=1; [ "${2:-}" = "--dry-run" ] && commit=
    setup || { echo "!! setup failed"; exit 1; }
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
  *) echo "usage: daily.sh setup | login | run [--dry-run]" >&2; exit 2 ;;
esac
