#!/usr/bin/env bash
# The WSL half of the Windows desktop's daily sync (daily-sync.ps1 calls it).
#
#   daily.sh snippet <dest>   write the Instagram collector and copy it to <dest> (a Windows path under /mnt/c)
#   daily.sh refresh <dir>    file captures from <dir>, then make refresh COMMIT=1
#
# refresh = every content refresher (music, YouTube, Twitch, movies, GitHub, lab notes,
# courses, Instagram archive, /media/), make verify, commit and push. /media/ is skipped
# while AWS credentials are missing; everything else still runs.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
SITE="$HOME/projects/brianpfeil.com"
ARCHIVE="$HOME/projects/instagram-archive"

case "${1:-}" in
  snippet)
    git -C "$ARCHIVE" pull --ff-only -q
    python3 "$ARCHIVE/scripts/refresh.py" snippet && cp "$ARCHIVE/tmp/harvest-snippet.js" "${2:?dest}"
    ;;
  refresh)
    dir="${2:?capture dir}"
    if compgen -G "$dir/ig-harvest__*.json" >/dev/null; then
      DOWNLOAD_DIR="$dir" make -C "$ARCHIVE" collect || echo "!! collect failed; refreshing without the new capture"
    else
      echo "!! no Instagram capture today; the archive is refreshed from what it has"
    fi
    git -C "$SITE" pull --rebase -q
    git -C "$HOME/projects/learn" pull --ff-only -q || true
    cd "$SITE" && rm -rf public && make refresh COMMIT=1
    ;;
  *) echo "usage: daily.sh snippet <dest> | refresh <capture dir>" >&2; exit 2 ;;
esac
