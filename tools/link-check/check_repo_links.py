#!/usr/bin/env python3
"""Find posts whose "code for article" link a stranger can't open.

Generated posts link to the GitHub repo they were built from. When a repo
goes private or is deleted, the post stays up and the link quietly 404s for
everyone but the owner. This checks every such link anonymously — as a
visitor would — and lists the ones that are broken.

    python3 tools/link-check/check_repo_links.py          # report
    python3 tools/link-check/check_repo_links.py --json   # machine-readable
    python3 tools/link-check/check_repo_links.py --write  # record them
    python3 tools/link-check/check_repo_links.py --report report.md

Posts whose repo is gone keep their text but lose the link: every repo in
data/repo_gone.json is rendered without one (layouts/_default/single.html).
--write records today's broken set there. Exit status is 1 only when a repo
is broken and not yet recorded, so a newly private repo still gates a
workflow, and one that comes back is reported so it can be dropped.
Standard library only.
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
POSTS = REPO / "content" / "post"
GONE = REPO / "data" / "repo_gone.json"

URL_LINE = re.compile(r'^repoHTMLURL\s*=\s*"([^"]+)"', re.MULTILINE)
# Answers that mean a visitor really can't open the repo. Anything else that isn't 200 (no answer, 429, 5xx) says
# nothing about the repo: 2026-12-10 the nightly refresh got "no response" for all 309 links and recorded every
# repo as gone, failing verify twice.
GONE_STATUSES = {404, 410, 451}
RETRY_STATUSES = {0, 429, 500, 502, 503, 504}

TITLE_LINE = re.compile(r'^title\s*=\s*"((?:[^"\\]|\\.)*)"', re.MULTILINE)


def repo_links(posts_dir: Path) -> list[dict]:
    """Every generated post that names a repo, sorted by file name."""
    links = []
    for path in sorted(posts_dir.glob("generated-*.md")):
        text = path.read_text(encoding="utf-8")
        url = URL_LINE.search(text)
        if not url:
            continue
        title = TITLE_LINE.search(text)
        links.append({
            "file": path.name,
            "title": title.group(1) if title else path.stem,
            "url": url.group(1),
        })
    return links


def status_of(url: str, timeout: float = 15.0, tries: int = 4) -> int:
    """HTTP status an anonymous visitor gets, retried with backoff while there is no real answer.
    0 means no answer at all."""
    status = 0
    for attempt in range(tries):
        if attempt:
            time.sleep(2 ** attempt)
        status = _status_once(url, timeout)
        if status not in RETRY_STATUSES:
            break
    return status


def _status_once(url: str, timeout: float) -> int:
    request = urllib.request.Request(
        url, method="HEAD",
        # No cookies, no token: exactly what a stranger's browser sends.
        headers={"User-Agent": "brianpfeil.com-link-check"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0


def check(links: list[dict], fetch=status_of, workers: int = 8) -> list[dict]:
    """Annotate each link with its status; order is preserved."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        statuses = list(pool.map(lambda link: fetch(link["url"]), links))
    return [{**link, "status": status} for link, status in zip(links, statuses)]


def broken(results: list[dict]) -> list[dict]:
    """GitHub answers 404 for private and deleted repos alike."""
    return [r for r in results if r["status"] in GONE_STATUSES]


def unknown(results: list[dict]) -> list[dict]:
    """No definite answer (network error, rate limit, server error): the repo keeps its recorded state."""
    return [r for r in results if r["status"] != 200 and r["status"] not in GONE_STATUSES]


def full_name(url: str) -> str:
    """"https://github.com/pfeilbr/x" -> "pfeilbr/x"."""
    return url.rstrip("/").split("github.com/", 1)[-1]


def recorded(path: Path = GONE) -> set[str]:
    """Repos already known to be gone (rendered without a link)."""
    if not path.exists():
        return set()
    return set(json.loads(path.read_text(encoding="utf-8")).get("repos", []))


def write_gone(bad: list[dict], path: Path = GONE, keep: set[str] = frozenset()) -> None:
    """Record the broken set, plus `keep` (recorded repos that gave no answer today); sorted so a re-run with no
    change is a no-op."""
    data = {"repos": sorted({full_name(r["url"]) for r in bad} | set(keep))}
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def unrecorded(bad: list[dict], known: set[str]) -> list[dict]:
    return [r for r in bad if full_name(r["url"]) not in known]


def report(new: list[dict], back: list[str]) -> str:
    """Markdown for the weekly issue; empty when nothing needs doing."""
    if not new and not back:
        return ""
    out = []
    if new:
        out += ["These lab notes link to a repo a visitor can no longer open "
                "(private or deleted). Make the repo public again, or record it so "
                "the note is shown without the link:", "",
                "```sh", "python3 tools/link-check/check_repo_links.py --write", "```", ""]
        out += [f"- [{r['title']}]({r['url']}) ({r['file']}, HTTP {r['status'] or 'no response'})" for r in new]
    if back:
        out += ["", "Public again (re-run with `--write` to restore their link):", ""]
        out += [f"- https://github.com/{n}" for n in back]
    return "\n".join(out) + "\n"


def main() -> int:
    args = sys.argv[1:]
    results = check(repo_links(POSTS))
    bad, unsure = broken(results), unknown(results)
    unsure_names = {full_name(r["url"]) for r in unsure}
    if "--write" in args:
        write_gone(bad, keep=recorded() & unsure_names)
    known = recorded()
    new = unrecorded(bad, known)
    back = sorted(known - {full_name(r["url"]) for r in bad} - unsure_names)

    if "--report" in args:
        Path(args[args.index("--report") + 1]).write_text(report(new, back), encoding="utf-8")

    if "--json" in args:
        print(json.dumps({"checked": len(results), "broken": bad,
                          "unrecorded": new, "back": back}, indent=2))
    else:
        print(f"checked {len(results)} repo links, {len(bad)} broken, "
              f"{len(new)} not yet in data/repo_gone.json, {len(unsure)} gave no answer (left as recorded)")
        for r in bad + unsure:
            reason = "no response" if r["status"] == 0 else f"HTTP {r['status']}"
            flag = ("  (no answer: left as recorded)" if r in unsure else
                    "" if r in new else "  (recorded: shown without a link)")
            print(f"  {reason:<12} {r['file']}{flag}\n               {r['url']}")
        for name in back:
            print(f"  public again: {name} (re-run with --write to restore its link)")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
