#!/usr/bin/env python3
"""Instagram harvest in Brian's own Chrome on the Mac (his everyday profile, already signed in to Instagram).

B, 2026-12-09: "just use my current macos browser with my logged in. doesnt need to be a sep profile".
Replaces tools/refresh/windows/harvest.mjs (Playwright + a separate profile) on the Mac:

  1. finds a tab on instagram.com/pfeilbr in Chrome, or opens one (and closes it again afterwards); makes it the
     active tab, raises Chrome and reloads it (a hidden tab loads no posts), then gives the previous tab/app back
  2. runs the instagram-archive collector (`scripts/refresh.py snippet`) in the page's main world: AppleScript's
     `execute javascript` runs in an isolated world, and Instagram's CSP blocks a plain injected <script>, so the
     script element carries the nonce of one of the page's own scripts
  3. writes the capture as ig-harvest__<kind>__0001__<stamp>.json into --out, which `make collect` picks up

Needs Chrome > View > Developer > Allow JavaScript from Apple Events (on since 2026-12-09).
The collector keeps session tokens in page memory; only the API responses come back here.

Usage: python3 harvest_chrome.py --snippet <harvest-snippet.js> --out <dir> [--timeout 1200]
       python3 harvest_chrome.py --check      (signed in? main world reachable? changes nothing)
Exit: 0 capture written, 1 error, 2 no capture / signed out / JS from Apple Events off, 3 collector halted.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path

URL = "https://www.instagram.com/pfeilbr/"
MATCH = "instagram.com/pfeilbr"
CHUNK = 400_000


class Fail(Exception):
    pass


def osa(script: str, timeout: float = 120) -> str:
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise Fail(r.stderr.strip())
    return r.stdout.rstrip("\n")


def js_escape(code: str) -> str:
    return code.replace("\\", "\\\\").replace('"', '\\"')


def tab_js(code: str) -> str:
    """Run `code` in the first instagram.com/pfeilbr tab (isolated world); its value as text."""
    return osa(
        'tell application "Google Chrome"\nrepeat with w in windows\nrepeat with t in tabs of w\n'
        f'if URL of t contains "{MATCH}" then return execute t javascript "{js_escape(code)}"\n'
        'end repeat\nend repeat\nreturn "__notab"\nend tell'
    )


def has_tab() -> bool:
    return osa(
        'tell application "Google Chrome"\nrepeat with w in windows\nrepeat with t in tabs of w\n'
        f'if URL of t contains "{MATCH}" then return "yes"\nend repeat\nend repeat\nreturn "no"\nend tell'
    ) == "yes"


def open_tab() -> str:
    """Open the profile in a new tab of Chrome's front window; returns that window's active tab index before."""
    running = osa('application "Google Chrome" is running') == "true"
    if not running:
        subprocess.run(["open", "-a", "Google Chrome"], check=False)
        time.sleep(8)
    before = osa('tell application "Google Chrome"\nif (count of windows) = 0 then make new window\n'
                 'set old to active tab index of window 1\n'
                 f'tell window 1 to make new tab with properties {{URL:"{URL}"}}\nreturn (old as text)\nend tell')
    for _ in range(40):
        time.sleep(1)
        if tab_js("document.readyState") == "complete":
            time.sleep(6)  # let the app mount and load the first posts
            return before
    raise Fail("the Instagram tab did not finish loading")


def close_tab() -> None:
    osa('tell application "Google Chrome"\nrepeat with w in windows\nrepeat with t in tabs of w\n'
        f'if URL of t contains "{MATCH}" then close t\nend repeat\nend repeat\nend tell')


def bring_forward() -> str:
    """Make the Instagram tab its window's active tab, put that window in front and raise Chrome, then reload the tab:
    Instagram only loads more posts (the request the collector copies) in a VISIBLE page, and a hidden tab renders
    nothing (2026-12-09: "the timeline never loaded" with the tab behind a YouTube Music tab). Returns what
    restore() needs to give the previous front app and tab back."""
    prev = osa('tell application "System Events" to get name of first process whose frontmost is true')
    out = osa(
        'tell application "Google Chrome"\nset wi to 0\nrepeat with w in windows\nset wi to wi + 1\nset ti to 0\n'
        'repeat with t in tabs of w\nset ti to ti + 1\n'
        f'if URL of t contains "{MATCH}" then\nset old to active tab index of w\nset active tab index of w to ti\n'
        'set index of w to 1\nactivate\nreload t\nreturn (old as text)\nend if\n'
        'end repeat\nend repeat\nreturn ""\nend tell'
    )
    time.sleep(2)
    for _ in range(40):
        if tab_js("document.readyState") == "complete":
            break
        time.sleep(1)
    time.sleep(6)  # the app mounts and loads the first posts
    return f"{prev}|{out}"


def restore(state: str) -> None:
    """Best effort: a cosmetic restore must never throw away a finished capture (2026-12-10: closing the Instagram
    tab left window 1 with fewer tabs than the saved index, "Invalid tab index entered", and the harvest failed)."""
    prev, _, old = state.partition("|")
    if old.isdigit():
        try:
            osa('tell application "Google Chrome"\nif (count of windows) > 0 then\n'
                f'if (count of tabs of window 1) >= {old} then set active tab index of window 1 to {old}\n'
                'end if\nend tell')
        except Fail as e:
            print(f"harvest: could not restore the previous tab ({e})", file=sys.stderr)
    if prev and prev != "Google Chrome":
        try:
            osa(f'tell application "System Events" to set frontmost of process "{prev}" to true')
        except Fail as e:
            print(f"harvest: could not restore the front app ({e})", file=sys.stderr)


def main_world(body: str) -> None:
    """Inject `body` as a <script> carrying the page's own nonce (CSP), so it runs in the page's main world."""
    out = tab_js(
        "(function(){const n=[...document.querySelectorAll('script')].map(s=>s.nonce).find(Boolean)||'';"
        "const s=document.createElement('script');s.nonce=n;s.textContent=" + json.dumps(body)
        + ";document.head.appendChild(s);s.remove();return n?'ok':'nonce'})()"
    )
    if out != "ok":
        raise Fail(f"could not reach the page's main world ({out})")


def wrap(snippet: str, key: str) -> str:
    """The collector ends in top-level awaits: run it inside an async function, then leave the result in a data-*
    attribute on <html> (the isolated world can read the DOM, not the page's variables)."""
    return (
        "(async()=>{let R;try{R=await (async()=>{\n" + snippet + "\n;return {"
        "armed: window.__IGH.armed ? window.__IGH.armed() : null,"
        "status: window.__IGH.status ? window.__IGH.status() : null,"
        "capture: window.__IGH.lastCapture || null};})()}catch(e){R={error:String(e&&e.message||e)}};"
        f"document.documentElement.dataset.{key}=JSON.stringify(R)}})()"
    )


def read_result(key: str, timeout: float) -> dict:
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(2)
        n = tab_js(f"String((document.documentElement.dataset.{key}||'').length)")
        if n == "__notab":
            raise Fail("the Instagram tab was closed mid-harvest")
        if n != "0":
            break
    else:
        raise Fail(f"no result from the collector in {timeout:.0f} s")
    total = int(n)
    parts = [tab_js(f"document.documentElement.dataset.{key}.slice({i},{i + CHUNK})") for i in range(0, total, CHUNK)]
    tab_js(f"delete document.documentElement.dataset.{key};'ok'")
    return json.loads("".join(parts))


def check() -> int:
    opened = not has_tab()
    try:
        if opened:
            open_tab()
        signed = tab_js("String(document.cookie.includes('ds_user_id'))") == "true"
        key = "ighchk" + uuid.uuid4().hex[:8]
        main_world(f"document.documentElement.dataset.{key}=String(typeof window.require)")
        time.sleep(1)
        mw = tab_js(f"document.documentElement.dataset.{key}||'blocked'")
        print(json.dumps({"signed_in": signed, "main_world": mw == "function"}))
        return 0 if signed and mw == "function" else 2
    finally:
        if opened:
            close_tab()


def harvest(snippet: Path, out: Path, timeout: float) -> int:
    opened, state, before = not has_tab(), "", ""
    front = osa('tell application "System Events" to get name of first process whose frontmost is true')
    try:
        if opened:
            before = open_tab()
        if tab_js("String(document.cookie.includes('ds_user_id'))") != "true":
            print("harvest: Chrome is signed out of Instagram", file=sys.stderr)
            return 2
        state = bring_forward()
        key = "igh" + uuid.uuid4().hex[:10]
        main_world(wrap(snippet.read_text(encoding="utf-8"), key))
        res = read_result(key, timeout)
    finally:
        if opened:
            close_tab()
        if state:
            restore(f"{front}|{before if opened else state.partition('|')[2]}")
    if res.get("error"):
        print(f"harvest: collector error: {res['error']}", file=sys.stderr)
        return 2
    status, capture = res.get("status") or {}, res.get("capture")
    print("harvest:", json.dumps({"armed": res.get("armed"), "outcome": status.get("outcome"),
                                  "pages": status.get("pages"), "items": status.get("items"),
                                  "errors": status.get("errors")}))
    if not capture:
        print("harvest: no capture" + (" (the timeline never loaded)" if res.get("armed") is False else ""),
              file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    f = out / f"ig-harvest__{capture.get('kind', 'posts')}__0001__{stamp}.json"
    f.write_text(json.dumps(capture), encoding="utf-8")
    print(f"harvest: wrote {f} ({(capture.get('meta') or {}).get('items')} items)")
    return 3 if str(status.get("outcome") or "").startswith("halted") else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snippet", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--timeout", type=float, default=1200)
    ap.add_argument("--check", action="store_true", help="signed in + main world reachable; changes nothing")
    a = ap.parse_args(argv)
    try:
        if a.check:
            return check()
        if not (a.snippet and a.out):
            ap.error("--snippet and --out are required")
        return harvest(a.snippet, a.out, a.timeout)
    except Fail as e:
        print(f"harvest: {e}", file=sys.stderr)
        return 2 if "Apple Events" in str(e) else 1


if __name__ == "__main__":
    sys.exit(main())
