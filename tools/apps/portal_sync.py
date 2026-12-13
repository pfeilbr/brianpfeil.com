#!/usr/bin/env python3
"""Put every app of data/apps.json where only B can read it.

apps.brianpfeil.com (layouts/partials/apps-portal.html) is a bare "Sign in
with Google" page: no app, name or hint ships in it (B, 2026-12-13: "remove
all app from public page ... don't let people know it private"). Sign-in goes
through the shared app-platform Supabase project (~/projects/app-platform,
app `apps_portal`); once B is signed in the page reads the apps from the
table apps_portal.apps. Row-level security lets one account read it:
OWNER, B's Google sign-in on that project. Nobody can write it through the
Data API; this script writes it with the Management API (it runs as the
database owner).

Run it after adding, changing or removing any app in data/apps.json:

    make apps-portal-sync            # write the table, then prove who can read it
    make apps-portal-sync DRY=1      # print the SQL instead

The Supabase token is the app-platform one: $SUPABASE_ACCESS_TOKEN, else the
Keychain item app-platform / supabase-access-token. It is never printed.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1].parent
PROJECT = "nbwznhjrpsaiocdjwyvb"   # the app-platform project (its platform.json)
SCHEMA = "apps_portal"
OWNER = "2df3c50c-e82d-4b4d-af5d-5fee1b78c801"   # B's Google sign-in on that project
OTHER = "00000000-0000-4000-8000-000000000000"   # any other account, for the check
SITE = "https://brianpfeil.com"


def rows(data: dict, i18n_en: dict) -> list[dict]:
    """Every app, in data/apps.json order, as table rows."""
    out = []
    for n, a in enumerate(data["apps"]):
        out.append({
            "key": a["key"], "name": a["name"], "url": a["url"], "sort": n,
            "blurb": i18n_en.get(f"apps_blurb_{a['key']}", {}).get("other", ""),
            "icon": SITE + a["icon"],
        })
    return out


def lit(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def sync_sql(items: list[dict], owner: str = OWNER) -> str:
    """Idempotent: table, owner-only read policy, no Data API writes, then exactly these rows."""
    values = ",\n  ".join(
        f"({lit(r['key'])}, {lit(r['name'])}, {lit(r['url'])}, {lit(r['blurb'])}, {lit(r['icon'])}, {int(r['sort'])})"
        for r in items)
    keep = ", ".join(lit(r["key"]) for r in items) or "''"
    upsert = (f"insert into {SCHEMA}.apps (key, name, url, blurb, icon, sort) values\n  {values}\n"
              "on conflict (key) do update set name = excluded.name, url = excluded.url, blurb = excluded.blurb,\n"
              "  icon = excluded.icon, sort = excluded.sort;\n") if items else ""
    return f"""create schema if not exists {SCHEMA};
drop table if exists {SCHEMA}.private_apps;
create table if not exists {SCHEMA}.apps (
  key text primary key,
  name text not null,
  url text not null,
  blurb text not null default '',
  icon text not null,
  sort int not null default 0
);
alter table {SCHEMA}.apps enable row level security;
revoke all on {SCHEMA}.apps from anon, authenticated;
grant select on {SCHEMA}.apps to anon, authenticated;   -- rows only through the policy
drop policy if exists owner_reads on {SCHEMA}.apps;
create policy owner_reads on {SCHEMA}.apps for select to authenticated
  using (auth.uid() = {lit(owner)}::uuid);
{upsert}delete from {SCHEMA}.apps where key not in ({keep});"""


def visible_sql(role: str, sub: str | None) -> str:
    """How many rows `role` (signed in as `sub`) sees, with row-level security on."""
    claims = json.dumps({"role": role, **({"sub": sub} if sub else {})})
    return (f"begin; set local role {role}; "
            f"select set_config('request.jwt.claims', {lit(claims)}, true); "
            f"select count(*)::int as n from {SCHEMA}.apps;")


def token() -> str:
    t = os.environ.get("SUPABASE_ACCESS_TOKEN")
    if t:
        return t
    r = subprocess.run(["security", "find-generic-password", "-s", "app-platform", "-a", "supabase-access-token", "-w"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("No Supabase token: run `app-platform login` (see ~/projects/app-platform).")
    return r.stdout.strip()


def query(sql: str):
    req = urllib.request.Request(
        f"https://api.supabase.com/v1/projects/{PROJECT}/database/query", method="POST",
        data=json.dumps({"query": sql}).encode(),
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json", "User-Agent": "brianpfeil.com/apps"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        sys.exit(f"Supabase query failed: HTTP {e.code} {e.read()[:300].decode(errors='replace')}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print the SQL, change nothing")
    args = ap.parse_args(argv)
    data = json.loads((REPO / "data" / "apps.json").read_text(encoding="utf-8"))
    en = tomllib.loads((REPO / "i18n" / "en.toml").read_text(encoding="utf-8"))
    items = rows(data, en)
    sql = sync_sql(items)
    if args.dry_run:
        print(sql)
        return 0
    query(sql)
    seen = {who: query(visible_sql(role, sub))[0]["n"]
            for who, role, sub in (("owner", "authenticated", OWNER), ("other account", "authenticated", OTHER),
                                   ("signed out", "anon", None))}
    want = {"owner": len(items), "other account": 0, "signed out": 0}
    print(f"{SCHEMA}.apps: {len(items)} apps ({', '.join(r['key'] for r in items)})")
    print("  readable by: " + ", ".join(f"{w} {n}" for w, n in seen.items()))
    if seen != want:
        print(f"apps: row-level security is wrong, expected {want}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
