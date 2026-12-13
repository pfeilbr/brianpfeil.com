#!/usr/bin/env python3
"""Write /resume-full/ in all nine languages from the job-finder resume.

The master resume is ~/projects/job-finder/resume/resume.json (JSON Resume
schema; job-finder's tailored variants are built from it). This script turns
it into content/resume-full.md and the eight translated pages: the résumé
itself stays in English, while the headings, dates and the page's own lines
are in the page's language. Styles: the "Résumé" block in assets/css/main.css.

Email and phone are never published here; the page links /about/, which has
the ways to reach B.

  python3 tools/resume/sync.py                 # write the nine pages
  python3 tools/resume/sync.py --check         # exit 1 if they are stale
  python3 tools/resume/sync.py --src other.json

Standard library only.
"""
import argparse
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_SRC = pathlib.Path.home() / "projects/job-finder/resume/resume.json"

LANGS = ["en", "zh", "es", "pt", "fr", "de", "it", "ja", "ko"]

T = {
    "en": dict(title="Résumé", experience="Experience", skills="Skills",
               recognition="Recognition", projects="Projects", education="Education",
               present="Current", contact="Get in touch", note="",
               months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",
               desc="Résumé of Brian Pfeil, {label}: experience, skills, recognition and education."),
    "zh": dict(title="完整履历", experience="工作经历", skills="技能",
               recognition="荣誉", projects="项目", education="教育背景",
               present="至今", contact="联系方式", note="以下履历为英文原文。",
               months="1月 2月 3月 4月 5月 6月 7月 8月 9月 10月 11月 12月",
               desc="Brian Pfeil 的履历：{label}。工作经历、技能、荣誉与教育背景。"),
    "es": dict(title="Currículum completo", experience="Experiencia", skills="Habilidades",
               recognition="Reconocimientos", projects="Proyectos", education="Formación",
               present="Actualidad", contact="Contacto", note="El currículum está en inglés.",
               months="ene feb mar abr may jun jul ago sep oct nov dic",
               desc="Currículum de Brian Pfeil, {label}: experiencia, habilidades, reconocimientos y formación."),
    "pt": dict(title="Currículo completo", experience="Experiência", skills="Competências",
               recognition="Reconhecimentos", projects="Projetos", education="Formação",
               present="Atual", contact="Contato", note="O currículo está em inglês.",
               months="jan fev mar abr mai jun jul ago set out nov dez",
               desc="Currículo de Brian Pfeil, {label}: experiência, competências, reconhecimentos e formação."),
    "fr": dict(title="CV complet", experience="Expérience", skills="Compétences",
               recognition="Distinctions", projects="Projets", education="Formation",
               present="Aujourd’hui", contact="Me contacter", note="Le CV ci-dessous est en anglais.",
               months="janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.",
               desc="CV de Brian Pfeil, {label} : expérience, compétences, distinctions et formation."),
    "de": dict(title="Vollständiger Lebenslauf", experience="Berufserfahrung", skills="Kenntnisse",
               recognition="Auszeichnungen", projects="Projekte", education="Ausbildung",
               present="heute", contact="Kontakt", note="Der Lebenslauf ist auf Englisch.",
               months="Jan. Feb. März Apr. Mai Juni Juli Aug. Sept. Okt. Nov. Dez.",
               desc="Lebenslauf von Brian Pfeil, {label}: Berufserfahrung, Kenntnisse, Auszeichnungen und Ausbildung."),
    "it": dict(title="Curriculum completo", experience="Esperienza", skills="Competenze",
               recognition="Riconoscimenti", projects="Progetti", education="Formazione",
               present="oggi", contact="Contatti", note="Il curriculum è in inglese.",
               months="gen feb mar apr mag giu lug ago set ott nov dic",
               desc="Curriculum di Brian Pfeil, {label}: esperienza, competenze, riconoscimenti e formazione."),
    "ja": dict(title="詳細な職務経歴", experience="職歴", skills="スキル",
               recognition="受賞・認定", projects="プロジェクト", education="学歴",
               present="現在", contact="連絡先", note="以下の職務経歴は英語です。",
               months="1月 2月 3月 4月 5月 6月 7月 8月 9月 10月 11月 12月",
               desc="Brian Pfeil の職務経歴（{label}）：職歴、スキル、受賞・認定、学歴。"),
    "ko": dict(title="전체 이력", experience="경력", skills="기술",
               recognition="수상 및 인정", projects="프로젝트", education="학력",
               present="현재", contact="연락하기", note="아래 이력서는 영어로 되어 있습니다.",
               months="1월 2월 3월 4월 5월 6월 7월 8월 9월 10월 11월 12월",
               desc="Brian Pfeil 이력서({label}): 경력, 기술, 수상 및 학력."),
}
YEAR_FIRST = {"zh", "ja", "ko"}  # "2021年5月"-style order: year, then month


def esc(s):
    return html.escape(str(s), quote=True)


def fmt_date(d, lang):
    """'2021-05' -> 'May 2021' in the page's language; '' -> Present."""
    t = T[lang]
    if not d:
        return esc(t["present"])
    parts = str(d).split("-")
    year = parts[0]
    if len(parts) < 2:
        return f'<time datetime="{year}">{year}</time>'
    month = t["months"].split()[int(parts[1]) - 1]
    if lang in ("zh", "ja"):
        text = f"{year}年{month}"
    elif lang == "ko":
        text = f"{year}년 {month}"
    else:
        text = f"{month} {year}"
    return f'<time datetime="{year}-{parts[1]}">{esc(text)}</time>'


def span(start, end, lang):
    return f"{fmt_date(start, lang)} – {fmt_date(end, lang)}"


def body(r, lang):
    t = T[lang]
    b = r["basics"]
    out = []
    if t["note"]:
        out.append(f'<p class="resume-note">{esc(t["note"])}</p>')
    # On a translated page the résumé is English on purpose: say so, for screen
    # readers and browser translators (and tools/i18n-check skips it).
    out.append('<div class="resume">' if lang == "en" else '<div class="resume" lang="en">')
    out.append('<header class="resume-head">')
    out.append(f'<p class="resume-name">{esc(b["name"])}</p>')
    out.append(f'<p class="resume-label">{esc(b["label"])}</p>')
    loc = b.get("location", {})
    links = []
    if loc:
        links.append(f'<span>{esc(loc.get("city", ""))}, {esc(loc.get("region", ""))}</span>')
    for p in b.get("profiles", []):
        links.append(f'<a href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{esc(p["network"])}</a>')
    about = "/about/" if lang == "en" else f"/{lang}/about/"
    links.append(f'<a href="{about}">{esc(t["contact"])}</a>')
    out.append('<p class="resume-links">' + '<span aria-hidden="true"> · </span>'.join(links) + "</p>")
    out.append("</header>")
    out.append(f'<p class="resume-summary">{esc(b["summary"])}</p>')

    # Experience: consecutive roles at one employer under one heading.
    out.append(f'<h2 id="experience">{esc(t["experience"])}</h2>')
    groups = []
    for w in r.get("work", []):
        if groups and groups[-1][0] == w["name"]:
            groups[-1][1].append(w)
        else:
            groups.append((w["name"], [w]))
    for name, roles in groups:
        first = min(x.get("startDate", "") for x in roles)
        ends = [x.get("endDate", "") for x in roles]
        last = "" if "" in ends else max(ends)
        out.append('<section class="resume-org">')
        out.append(f'<div class="resume-org-head"><h3>{esc(name)}</h3>'
                   f'<p class="resume-dates">{span(first, last, lang)}</p></div>')
        out.append('<ol class="resume-roles">')
        for w in roles:
            out.append('<li class="resume-role">')
            out.append(f'<div class="resume-role-head"><h4>{esc(w["position"])}</h4>'
                       f'<p class="resume-dates">{span(w.get("startDate"), w.get("endDate"), lang)}</p></div>')
            if w.get("summary"):
                out.append(f'<p class="resume-role-sum">{esc(w["summary"])}</p>')
            if w.get("highlights"):
                out.append("<ul>" + "".join(f"<li>{esc(h)}</li>" for h in w["highlights"]) + "</ul>")
            out.append("</li>")
        out.append("</ol></section>")

    if r.get("awards"):
        out.append(f'<h2 id="recognition">{esc(t["recognition"])}</h2>')
        for a in r["awards"]:
            out.append('<div class="resume-item"><div class="resume-role-head">'
                       f'<h3>{esc(a["title"])}</h3><p class="resume-dates">{fmt_date(a.get("date"), lang)}</p></div>'
                       f'<p class="resume-by">{esc(a.get("awarder", ""))}</p>'
                       f'<p>{esc(a.get("summary", ""))}</p></div>')

    if r.get("skills"):
        out.append(f'<h2 id="skills">{esc(t["skills"])}</h2>')
        out.append('<dl class="resume-skills">')
        for s in r["skills"]:
            out.append(f'<dt>{esc(s["name"])}</dt><dd><ul>'
                       + "".join(f"<li>{esc(k)}</li>" for k in s.get("keywords", [])) + "</ul></dd>")
        out.append("</dl>")

    if r.get("projects"):
        out.append(f'<h2 id="projects">{esc(t["projects"])}</h2>')
        for p in r["projects"]:
            name = esc(p["name"])
            if p.get("url"):
                name = f'<a href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{name}</a>'
            out.append(f'<div class="resume-item"><h3>{name}</h3><p>{esc(p.get("description", ""))}</p></div>')

    if r.get("education"):
        out.append(f'<h2 id="education">{esc(t["education"])}</h2>')
        for e in r["education"]:
            out.append('<div class="resume-item"><div class="resume-role-head">'
                       f'<h3>{esc(e["studyType"])}, {esc(e["area"])}</h3>'
                       f'<p class="resume-dates">{fmt_date(e.get("startDate"), lang)} – {fmt_date(e.get("endDate"), lang)}</p></div>'
                       f'<p class="resume-by">{esc(e["institution"])}</p></div>')
    out.append("</div>")
    return "\n".join(out) + "\n"


# What the site shows differently from the job-finder master (B, 2026-12-13):
# the headline is only its first part ("Principal Cloud Architect", without
# "· AWS Serverless Specialist"), no location, and the latest role has no end date, so it
# and Merck read "Current". The master stays as it is for applications.
def site_view(r):
    r = json.loads(json.dumps(r))
    r["basics"]["label"] = r["basics"]["label"].split(" · ")[0]
    r["basics"].pop("location", None)  # no location on the site (B, 2026-12-13)
    if r.get("work"):
        r["work"][0]["endDate"] = ""
    return r


def page(r, lang):
    t = T[lang]
    desc = t["desc"].format(label=r["basics"]["label"])
    fm = [
        "+++",
        "# Generated by tools/resume/sync.py from the job-finder resume.json; do not hand-edit.",
        'author = "Brian Pfeil"',
        "date = 2015-01-14T21:37:08Z",
        f"description = {json.dumps(desc, ensure_ascii=False)}",
        "draft = false",
        'slug = "resume-full"',
        f"title = {json.dumps(t['title'], ensure_ascii=False)}",
        'layout = "page"',
        "+++",
        "",
    ]
    return "\n".join(fm) + body(r, lang)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", type=pathlib.Path, default=DEFAULT_SRC)
    ap.add_argument("--check", action="store_true", help="exit 1 if a page is stale")
    a = ap.parse_args()
    r = site_view(json.loads(a.src.read_text()))
    stale = []
    for lang in LANGS:
        path = ROOT / "content" / ("resume-full.md" if lang == "en" else f"resume-full.{lang}.md")
        text = page(r, lang)
        if path.exists() and path.read_text() == text:
            continue
        stale.append(path.relative_to(ROOT))
        if not a.check:
            path.write_text(text)
    for p in stale:
        print(("stale: " if a.check else "wrote ") + str(p))
    if a.check and stale:
        sys.exit(1)


if __name__ == "__main__":
    main()
