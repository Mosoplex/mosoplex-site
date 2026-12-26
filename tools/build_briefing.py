#!/usr/bin/env python3
"""Build the public AI briefing pages.

  python3 tools/build_briefing.py edition.json   import one edition, then rebuild
  python3 tools/build_briefing.py                rebuild from briefing/data

Only the public news fields listed below are copied into this repository.
Internal commentary in an edition is dropped and must never be committed.
Header, menu and footer come from resources.html, so they stay in step with the site.
"""
import datetime, html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "briefing" / "data", ROOT / "briefing"
INTERNAL = re.compile(r"mosoplex|\bclients?\b|\byour?\b", re.I)
CHECKED = {
    "preview": "Based on a free preview. Read the full article before you quote it.",
    "search": "Written from search results. Check the figures at the source.",
    "secondary": "Based on a secondary report. Confirm it at the primary source.",
}
e = lambda s: html.escape(str(s or ""), quote=True)
day = lambda d: datetime.date.fromisoformat(d)
long = lambda d: f"{day(d):%A, %B} {day(d).day}, {day(d).year}"
short = lambda d: f"{day(d):%b} {day(d).day}"
https = lambda u: u if str(u or "").startswith("https://") else ""


def link(url, text, cls=""):
    if not https(url):
        return e(text)
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(text)}</a>'


def pick(d, keys):
    return {k: d[k] for k in keys if d.get(k)}


def public(ed):
    brief = ed.get("public_brief") or " ".join(
        s for s in re.split(r"(?<=[.!?])\s+", ed["brief"]) if not INTERNAL.search(s))
    out = {"date": day(ed["date"]).isoformat(), "covers": ed.get("covers", ""), "brief": brief,
           "calendar": [pick(c, ("date", "label", "url")) for c in ed.get("calendar", [])[:6]],
           "numbers": [pick(n, ("label", "value", "unit", "change", "source", "url")) for n in ed.get("numbers", [])[:6]],
           "stories": []}
    for s in ed["stories"]:
        p = pick(s, ("topic", "headline", "summary", "checked"))
        p["source"] = pick(s["source"], ("name", "url", "date", "access"))
        p["more"] = [pick(m, ("name", "url", "access")) for m in s.get("more", []) if https(m.get("url"))]
        if not https(p["source"].get("url")):
            raise SystemExit("Story without an https source: " + s["headline"])
        out["stories"].append(p)
    if re.search("mosoplex", json.dumps(out), re.I):
        raise SystemExit("Internal wording found in a public field. Fix the edition first.")
    if not out["stories"] or not brief:
        raise SystemExit("Edition has no stories or no public brief.")
    return out


def leads(ed):
    """Top three: the editor's order, but stories whose source was opened go first."""
    rank = sorted(ed["stories"], key=lambda s: s.get("checked") not in ("full", None))
    top = rank[:3]
    return top, [s for s in ed["stories"] if s not in top]


def minutes(ed):
    words = " ".join([ed["brief"]] + [s["headline"] + " " + s["summary"] for s in ed["stories"]]).split()
    return max(1, round(len(words) / 225))


slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower())


def detail(s):
    src, note = s["source"], CHECKED.get(s.get("checked"))
    meta = ", ".join(x for x in (short(src["date"]) if src.get("date") else "",
                                 "subscription needed" if src.get("access") == "subscription" else "") if x)
    more = ", ".join(link(m["url"], m["name"]) for m in s["more"])
    return f"""<p>{e(s["summary"])}</p>
    {f'<p class="note">{note}</p>' if note else ""}
    <p class="news-src">{link(src["url"], "Read the original at " + src["name"])}{f' <span class="muted">{e(meta)}</span>' if meta else ""}</p>
    {f'<p class="news-also muted">Also covered by {more}</p>' if more else ""}"""


def body(ed, archive, pre):
    top, rest = leads(ed)
    topics = list(dict.fromkeys(s["topic"] for s in rest))
    chips = "".join(f'<button class="chip" type="button" data-filter="{slug(t)}" aria-pressed="false">{e(t)}</button>' for t in topics)
    lead = [f'  <article class="news-item">\n    <p class="news-topic">{e(s["topic"])}</p><h2>{e(s["headline"])}</h2>\n    {detail(s)}\n  </article>' for s in top]
    more = "\n".join(f'  <details class="news-item" data-dept="{slug(s["topic"])}"><summary><span><small>{e(s["topic"])}</small>{e(s["headline"])}</span></summary>\n    <div class="stack">{detail(s)}</div>\n  </details>' for s in rest)
    nums = "".join(f'<li><span class="news-l">{e(n["label"])}</span><span class="news-v">{e(n["value"])} <small>{e(n.get("unit"))}</small></span><span>{e(n.get("change"))}</span>{link(n.get("url"), n.get("source"), "muted")}</li>' for n in ed["numbers"])
    cal = "".join(f'<li><time datetime="{e(c["date"])}">{short(c["date"])}</time><span>{link(c.get("url"), c["label"])}</span></li>' for c in ed["calendar"])
    past = "".join(f'<li><a href="{pre}briefing/{x["date"]}.html">{long(x["date"])}</a><span class="muted">{e(leads(x)[0][0]["headline"])}</span></li>' for x in archive)
    return f"""<main id="main">
<section class="news-head"><div class="wrap">
  <p class="news-meta"><b><time datetime="{ed["date"]}">{long(ed["date"])}</time></b><span>{len(ed["stories"])} stories</span><span>{minutes(ed)} minute read</span></p>
  <h1>What changed in AI <span class="hl">for business.</span></h1>
</div></section>
<section class="news-lead"><div class="wrap">
  <div class="news-leads">
  <div>
{lead[0]}
  <div class="news-short"><h2>In short</h2><p>{e(ed["brief"])}</p><p class="muted">{e(ed["covers"])}</p></div>
  </div>
  <div>
{chr(10).join(lead[1:])}
  </div>
  </div>
</div></section>
<section><div class="wrap news-cols">
  {f'<div><h2>More stories</h2><div class="chips" style="margin-top:1rem" role="group" aria-label="Filter by topic"><button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>{chips}</div><div class="news-more">{more}</div></div>' if rest else ""}
  {f'<aside><h2>Dates to know</h2><ul class="news-dates">{cal}</ul></aside>' if cal else ""}
</div></section>
<section><div class="wrap">
  {f'<h2 class="news-h">Key numbers</h2><ul class="news-nums">{nums}</ul>' if nums else ""}
  <div class="news-end"><strong>You are up to date.</strong><p class="muted">An AI agent compiles this briefing from public sources. Open the original and check the figures before you rely on them.</p></div>
</div></section>
<section><div class="wrap split">
  <h2 class="news-h">Every edition</h2>
  <ul class="plain-list news-past">{past}</ul>
</div></section>
</main>"""


def page(ed, archive, path, pre):
    shell = (ROOT / "resources.html").read_text(encoding="utf-8")
    title = f"AI Briefing, {day(ed['date']):%B} {day(ed['date']).day}, {day(ed['date']).year} | Mosoplex" if pre else "AI Briefing for Business Leaders | Mosoplex"
    desc = "AI news that matters to established businesses, in plain language, with a link to every source."
    shell = re.sub(r"<title>.*?</title>", lambda _: f"<title>{e(title)}</title>", shell)
    shell = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + desc, shell)
    shell = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(title), shell)
    shell = shell.replace("https://mosoplex.ai/resources.html", "https://mosoplex.ai/" + path).replace('data-page="resources"', 'data-page="briefing"')
    if pre:
        shell = re.sub(r'(href|src)="(?!https?:|mailto:|#|data:|/)', rf'\1="{pre}', shell)
    shell = re.sub(r"<main id=\"main\">.*?</main>", lambda _: body(ed, archive, pre), shell, flags=re.S)
    (ROOT / path).write_text(shell, encoding="utf-8")


def main():
    if len(sys.argv) > 1:
        ed = public(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
        (DATA / f"{ed['date']}.json").write_text(json.dumps(ed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    eds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(DATA.glob("*.json"), reverse=True)]
    for ed in eds:
        page(ed, eds, f"briefing/{ed['date']}.html", "../")
    page(eds[0], eds, "briefing.html", "")
    latest = {"date": eds[0]["date"], "day": long(eds[0]["date"]), "minutes": minutes(eds[0]),
              "stories": [pick(s, ("topic", "headline")) for s in leads(eds[0])[0]]}
    (OUT / "latest.json").write_text(json.dumps(latest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sm = ROOT / "sitemap.xml"
    keep = [l for l in sm.read_text(encoding="utf-8").splitlines() if "/briefing" not in l and l != "</urlset>"]
    urls = ["briefing.html"] + [f"briefing/{x['date']}.html" for x in eds]
    sm.write_text("\n".join(keep + [f"  <url><loc>https://mosoplex.ai/{u}</loc></url>" for u in urls] + ["</urlset>"]) + "\n", encoding="utf-8")
    print("Built", len(eds), "edition(s); latest", eds[0]["date"])


if __name__ == "__main__":
    main()
