#!/usr/bin/env python3
"""Render static GitHub Pages HTML from the portfolio's JSON content."""
import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAZY = 'loading="lazy" '


def read(path):
    return json.loads((ROOT / "content" / path).read_text(encoding="utf-8"))


def e(value):
    if not isinstance(value, str):
        raise ValueError(f"Expected text, got {value!r}")
    return escape(value, quote=True)


def asset(path, folder, extensions):
    if not isinstance(path, str) or not path.startswith(folder + "/"):
        raise ValueError(f"Expected a path in {folder}/: {path!r}")
    p = Path(path)
    if p.is_absolute() or ".." in p.parts or p.suffix.lower() not in extensions:
        raise ValueError(f"Invalid asset path: {path}")
    if not (ROOT / p).is_file():
        raise ValueError(f"Missing asset: {path}")
    return e(path)


def img(data, prefix="", attrs=""):
    if data is None:
        return ""
    path = asset(data["path"], "images", {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"})
    if not data["alt"].strip():
        raise ValueError(f"Missing alt text: {path}")
    return f'<img {attrs}src="{prefix}{path}" alt="{e(data["alt"])}">'


def chips(values):
    return "".join(f'<span class="chip">{e(v)}</span>' for v in values)


def bullets(values):
    return "<ul>" + "".join(f"<li>{e(v)}</li>" for v in values) + "</ul>" if values else ""


def para(value):
    return f"<p>{e(value)}</p>"


def project_card(project):
    c = project["card"]
    wide = " wide" if c["wide"] else ""
    return f'''<a class="card glass{wide}" data-project="{project['slug']}" href="projects/{project["slug"]}.html">
        {img(c["cover"], attrs='loading="lazy" ')}
        <h3>{e(c["title"])}</h3>
        <span class="meta">{e(c["meta"])} · {e(project["period"])}</span>
        {para(c["summary"])}
        <div class="tags">{chips(c["tags"])}</div>
        <span class="more">View project</span>
      </a>'''


def role(r):
    return f'''<div class="panel glass prose role">
    <div class="role-head"><h3>{e(r["title"])}</h3><span class="dates">{e(r["dates"])}</span></div>
    <span class="meta">{e(r["organization"])}</span>
    {bullets(r["bullets"])}
    <div class="chips">{chips(r["tags"])}</div>
  </div>'''


def skill(s):
    return f'<div class="group"><div class="meta">{e(s["category"])}</div><div class="chips">{chips(s["skills"])}</div></div>'


def contact_link(link):
    url = link["url"]
    if not url.startswith(("https://", "mailto:")):
        raise ValueError(f"Invalid contact link: {url}")
    target = ' target="_blank" rel="noopener noreferrer"' if url.startswith("https://") else ""
    return f'<a class="btn main" href="{e(url)}"{target}>{e(link["label"])}</a>'


def homepage(projects):
    profile = read("profile.json")
    h, a, c = (profile[k] for k in ("hero", "about", "contact"))
    resume = asset(a["resume"], "resume", {".pdf"})
    return f'''<main id="top">
  <section class="hero">
    <div class="hero-card glass">
      <div class="airfoil" aria-hidden="true">{(ROOT / "templates/wing.html").read_text(encoding="utf-8")}</div>
      <div class="eyebrow">{e(h["chips"][0])}</div>
      <h1>{e(h["title"])}</h1>
      {para(h["description"])}
      <div class="actions">
        <a class="btn main" href="#projects">View projects ↓</a>
        <a class="btn alt" href="{resume}" download>Résumé ↗</a>
      </div>

    </div>
  </section>
  <section id="projects">
    <h2>Selected projects</h2>
    <div class="grid">{''.join(project_card(p) for p in projects)}</div>
  </section>
  <section id="experience">
    <h2>Experience</h2>
    {''.join(role(r) for r in read("experience.json"))}
  </section>
  <section id="skills">
    <h2>Skills</h2>
    <div class="panel glass">{''.join(skill(s) for s in read("skills.json"))}</div>
  </section>
  <section id="about">
    <h2>About</h2>
    <div class="split">
      <div class="panel glass">
        <h3>Background</h3>
        {para(a["background"])}
        <div class="actions"><a class="btn main" href="{resume}" download>Download resume (PDF)</a></div>
      </div>
      <div class="panel glass">
        <h3>Right now</h3>
        {para(a["current"])}
      </div>
    </div>
  </section>
  <section id="contact">
    <div class="contact glass">
      <h2>{e(c["title"])}</h2>
      {para(c["description"])}
      <div class="actions">{''.join(contact_link(l) for l in c["links"])}</div>
    </div>
  </section>
</main>'''


def figure(photo, cover=False):
    if not photo:
        return ""
    caption = e(photo.get("caption") or photo["alt"])
    image = img(photo, "../", attrs="" if cover else LAZY)
    return (f'<figure><button class="shot" type="button" aria-haspopup="dialog">'
            f'{image}</button><figcaption>{caption}</figcaption></figure>')


def project_page(project):
    p = project["page"]
    details = [{"label": "Period", "value": project["period"]}, *p["facts"]]
    facts = "".join(f'<div><dt>{e(f["label"])}</dt><dd>{e(f["value"])}</dd></div>' for f in details)
    sections = []
    for s in p["sections"]:
        body = "".join(para(t) for t in s["paragraphs"]) + bullets(s["bullets"])
        photos = s.get("photos", [])
        layout = " illustrated" if photos else ""
        media = ""
        if photos:
            figures = "".join(figure(photo) for photo in photos)
            media = f'<div class="illustrations">{figures}</div>'
        sections.append(f'<section class="block"><div class="panel glass prose{layout}">'
                        f'<div><h2>{e(s["title"])}</h2>{body}</div>{media}</div></section>')
    if p.get("source"):
        link = contact_link({"label": "View project on MakerRepo ↗", "url": p["source"]})
        sections.append(f'<div class="actions">{link}</div>')
    if p["gallery"]:
        photos = "".join(figure(photo) for photo in p["gallery"])
        sections.append(f'<section class="block" id="gallery-section"><h2>Gallery</h2><div class="gallery">{photos}</div></section>')
    if p["report"]:
        r = p["report"]
        path = asset(r["path"], "reports", {".pdf"})
        sections.append(f'<section class="block" id="reports"><h2>Report</h2><div class="panel glass prose">{para(r["description"])}<div class="actions"><a class="btn main" href="../{path}" download>{e(r["label"])}</a></div></div></section>')
    return f'''<main id="top">
  <a class="back" href="../index.html#projects">All projects</a>
  <section class="phero">
    <div class="hero-card glass">
      <h1 class="ptitle">{e(p["title"])}</h1>
      {para(p["intro"])}
      <div class="stats">{chips(p["tags"])}</div>
      <dl class="facts">{facts}</dl>
    </div>
    {figure(p["cover"], cover=True)}
  </section>
  {chr(10).join(sections)}
</main>'''


def render(template, body, title="", description=""):
    source = (ROOT / "templates" / template).read_text(encoding="utf-8").replace("<!DOCTYPE html>", "<!DOCTYPE html>\n<!-- Generated by scripts/build.py; edit content/ or templates/ instead. -->", 1)
    replacements = {"BODY": body, "TITLE": e(title), "DESCRIPTION": e(description)}
    return re.sub(r"@@(BODY|TITLE|DESCRIPTION)@@", lambda m: replacements[m.group(1)], source)


def build(check=False):
    order = read("project-order.json")
    if not isinstance(order, list) or any(not isinstance(s, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s) for s in order):
        raise ValueError("Invalid project slug in project-order.json")
    if len(order) != len(set(order)):
        raise ValueError("Duplicate project slug")
    actual = {p.stem for p in (ROOT / "content/projects").glob("*.json")}
    if actual != set(order):
        raise ValueError(f"Project-order and project files differ: {actual ^ set(order)}")
    projects = []
    for slug in order:
        p = read(f"projects/{slug}.json")
        if p["slug"] != slug or type(p["card"]["wide"]) is not bool:
            raise ValueError(f"Invalid slug or wide flag: {slug}")
        month = p.get("sort_month")
        if not isinstance(month, str) or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month):
            raise ValueError(f"Invalid sort_month for {slug}, expected YYYY-MM")
        date = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) [0-9]{4}"
        if not re.fullmatch(rf"{date} – (?:{date}|Present)", e(p.get("period"))):
            raise ValueError(f"Use month and year for both dates or Present for {slug}")
        projects.append(p)
    # Stable sorting preserves the configured order within each month.
    projects.sort(key=lambda project: project["sort_month"], reverse=True)
    outputs = {"index.html": render("home.html", homepage(projects))}
    for p in projects:
        outputs[f'projects/{p["slug"]}.html'] = render("project.html", project_page(p), p["page"]["browser_title"], p["page"]["description"])
    for old, target in read("redirects.json").items():
        if not re.fullmatch(r"[a-z0-9-]+", old) or target not in order or old in order:
            raise ValueError(f"Invalid redirect: {old}")
        outputs[f"projects/{old}.html"] = (
            '<!DOCTYPE html><html lang="en"><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0;url={target}.html">'
            f'<title>Project moved</title><a href="{target}.html">View project</a></html>'
        )
    # Never silently leave a deleted project live.
    stale = [p for p in (ROOT / "projects").glob("*.html") if str(p.relative_to(ROOT)) not in outputs and p.read_text(encoding="utf-8").startswith("<!DOCTYPE html>\n<!-- Generated by scripts/build.py;")]
    if stale:
        raise ValueError("Remove stale generated pages: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    for name, content in outputs.items():
        path = ROOT / name
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"Generated file out of date: {name}. Run python scripts/build.py")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"{'Checked' if check else 'Built'} {len(outputs)} pages.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without modifying files")
    args = parser.parse_args()
    try:
        build(args.check)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Build failed: {error}\n")
