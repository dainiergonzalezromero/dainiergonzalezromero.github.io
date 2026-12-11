#!/usr/bin/env python3
"""Genera la web personal (site/*.html) a partir de los JSON de content/.

Uso:  python3 build_site.py

El contenido vive en content/*.json; aquí solo está el diseño (las plantillas).
Solo usa la biblioteca estándar, como generate.py.

Formato de los textos en los JSON:
  - Un texto bilingüe es {"es": "...", "en": "..."}; uno igual en los dos
    idiomas puede ir como cadena simple.
  - Se admite un mini-Markdown: **negrita**, *cursiva* y [texto](url).
    Los enlaces externos se abren en otra pestaña; los de este dominio, no.
  - También se puede escribir HTML directamente si hace falta algo más.
"""
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
LANGS = ("es", "en")

MONTHS = {
    "es": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
}
MONTHS_LONG = {
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
           "septiembre", "octubre", "noviembre", "diciembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
}

# Tipos de noticia: color de la línea de tiempo, icono, clase de la etiqueta y su texto.
# Cada noticia puede cambiar cualquiera de ellos con "color", "icon" o "tag".
NEWS_TYPES = {
    "paper":     {"color": "#3b6fe0", "icon": "fas fa-file-lines",      "cls": "paper", "tag": "Paper"},
    "preprint":  {"color": "#e9711c", "icon": "fas fa-file-lines",      "cls": "paper", "tag": "Preprint"},
    "talk":      {"color": "#e4576a", "icon": "fas fa-microphone",      "cls": "talk",  "tag": {"es": "Charla", "en": "Talk"}},
    "poster":    {"color": "#e4576a", "icon": "fas fa-microphone",      "cls": "talk",  "tag": {"es": "Póster", "en": "Poster"}},
    "teaching":  {"color": "#1f3a93", "icon": "fas fa-chalkboard-user", "cls": "teach", "tag": {"es": "Docencia", "en": "Teaching"}},
    "award":     {"color": "#c98200", "icon": "fas fa-trophy",          "cls": "award", "tag": {"es": "Premio", "en": "Award"}},
    "milestone": {"color": "#0a7fc2", "icon": "fas fa-flask",           "cls": "",      "tag": {"es": "Hito", "en": "Milestone"}},
}
END_WORDS = {
    "present": {"es": "actualidad", "en": "present"},
    "ongoing": {"es": "en curso", "en": "ongoing"},
}

S = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
BASE = S["url"]


# ---------------------------------------------------------------- helpers

def ext(url):
    """Atributos para abrir en otra pestaña los enlaces que salen del sitio."""
    if url.startswith("http") and not url.startswith(BASE):
        return ' target="_blank" rel="noopener"'
    return ""


def a(url, inner, attrs="", tail=""):
    """Enlace; `attrs` va antes de href y `tail` después de target/rel."""
    return f'<a{attrs} href="{url}"{ext(url)}{tail}>{inner}</a>'


def md(s):
    """Mini-Markdown: **negrita**, *cursiva*, [texto](url)."""
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: a(m.group(2), m.group(1)), s)


def t(v, tag="span"):
    """Texto bilingüe en línea: <span lang="es">…</span><span lang="en">…</span>."""
    if isinstance(v, dict):
        return "".join(f'<{tag} lang="{l}">{md(v[l])}</{tag}>' for l in LANGS)
    return md(str(v))


def tp(v, before=None, indent=12):
    """Párrafo bilingüe: un <p lang> por idioma; `before` va dentro, al principio."""
    pad = " " * indent
    if not isinstance(v, dict):
        v = {l: v for l in LANGS}
    out = []
    for l in LANGS:
        pre = "" if before is None else (before[l] if isinstance(before, dict) else before)
        out.append(f'{pad}<p lang="{l}">{pre}{md(v[l])}</p>')
    return "\n".join(out)


def per_lang(v, l):
    return v[l] if isinstance(v, dict) else v


def load(name):
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf-8"))


def social_by(name):
    for s in S["social"]:
        if name in (s["name"], s.get("short")):
            return s
    raise KeyError(f"footer_links: no hay ninguna red social llamada {name!r}")


def nav_label(page):
    return next(n["label"] for n in S["nav"] if n["page"] == page)


# ---------------------------------------------------------------- page shell

def head(page, meta, extra=""):
    url = BASE if page == "index" else f"{BASE}{page}.html"
    title, desc = meta["title"], meta["description"]
    og_desc = meta.get("og_description", desc)
    img = BASE + S["image"]
    return f"""<!doctype html>
<html lang="es" data-lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="{S['name']}">
  <link rel="canonical" href="{url}">
  <meta name="google-site-verification" content="{S['google_site_verification']}">
  <meta name="theme-color" content="{S['theme_color']}">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">

  <meta property="og:type" content="profile">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{og_desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{img}">
  <meta name="twitter:card" content="summary">
{extra}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" rel="stylesheet">
  <link href="https://cdn.jsdelivr.net/gh/jpswalsh/academicons@1/css/academicons.min.css" rel="stylesheet">
  <link rel="stylesheet" href="assets/css/style.css">
  <script>
    // pick the language before painting: saved choice, else the browser's
    (function () {{
      var l = null;
      try {{ l = localStorage.getItem('lang'); }} catch (e) {{}}
      l = l || ((navigator.language || 'es').slice(0, 2) === 'es' ? 'es' : 'en');
      document.documentElement.setAttribute('data-lang', l);
      document.documentElement.setAttribute('lang', l);
      document.documentElement.classList.add('js');
    }})();
  </script>
</head>
<body>

  <header class="top">
    <div class="wrap">
      <a class="brand" href="index.html">{S['name']}</a>
      <button class="burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i class="fas fa-bars" aria-hidden="true"></i></button>
      <nav class="menu" id="menu">
{nav(page)}
        <div class="lang" role="group" aria-label="Language">
          <button type="button" data-set-lang="en" aria-pressed="false">EN</button>
          <button type="button" data-set-lang="es" aria-pressed="true">ES</button>
        </div>
      </nav>
    </div>
  </header>
"""


def nav(page):
    rows = []
    for n in S["nav"]:
        cur = ' class="active" aria-current="page"' if n["page"] == page else ""
        rows.append(f'        <a href="{n["page"]}.html"{cur}>{t(n["label"])}</a>')
    return "\n".join(rows)


def foot():
    links = " · ".join(a(social_by(n)["url"], n) for n in S["footer_links"])
    return f"""
  <footer>
    <div class="wrap">
      <span>© {S['copyright_year']} {S['name']}</span>
      <span>{links}</span>
    </div>
  </footer>

  <script src="assets/js/main.js"></script>
</body>
</html>
"""


def page(name, meta, body, extra=""):
    html = head(name, meta, extra) + f'\n  <main id="top">\n{body}\n  </main>\n' + foot()
    (SITE / f"{name}.html").write_text(html, encoding="utf-8")
    return name


def pagehead(name, subtitle):
    label = nav_label(name)
    eyebrow = {l: label[l].upper() for l in LANGS}
    return f"""
    <section class="pagehead">
      <div class="wrap">
        <p class="eyebrow">{t(eyebrow)}</p>
        <h1>{t(label)}</h1>
        <p class="lead">{t(subtitle)}</p>
      </div>
    </section>"""


def social_icons(contact=False, indent=12):
    pad = " " * indent
    rows = []
    for s in S["social"]:
        icon = s.get("contact_icon", s["icon"]) if contact else s["icon"]
        rows.append(f'{pad}<a href="{s["url"]}"{ext(s["url"])} aria-label="{s["name"]}"><i class="{icon}" aria-hidden="true"></i></a>')
    if not contact:
        rows.append(f'{pad}<a href="mailto:{S["email"]}" aria-label="Email"><i class="fas fa-envelope" aria-hidden="true"></i></a>')
    return "\n".join(rows)


def timeline(items, indent=8):
    """Línea de tiempo vertical (.ctl) usada en noticias, experiencia y formación."""
    pad = " " * indent
    out = [f'{pad}<ol class="ctl">', f'{pad}  <li class="ctl-line" aria-hidden="true"><i></i></li>']
    for it in items:
        now = " now" if it.get("now") else ""
        out.append(f"""{pad}  <li class="ctl-item{now}" style="--c:{it['color']}">
{pad}    <div class="ctl-date">{it['date']}</div>
{pad}    <div class="ctl-dot"><i class="{it['icon']}" aria-hidden="true"></i></div>
{pad}    <div class="ctl-card fx">
{it['card']}
{pad}    </div>
{pad}  </li>""")
    out.append(f"{pad}</ol>")
    return "\n".join(out)


# ---------------------------------------------------------------- pages

def build_home():
    c = load("home")
    h, ab, rs, ct = c["hero"], c["about"], c["research"], c["contact"]

    schema = {"@context": "https://schema.org", "@type": "Person", "name": S["name"],
              "url": BASE, "image": BASE + S["image"], **c["schema"],
              "sameAs": [s["url"] for s in S["social"]]}
    ld = json.dumps(schema, ensure_ascii=False, indent=2).replace("\n", "\n  ")
    extra = f'\n  <script type="application/ld+json">\n  {ld}\n  </script>\n'

    WIDE = ' class="wide"'
    orgs = "\n".join(
        f'            <a class="org" style="--c:{o["color"]}" href="{o["url"]}"{ext(o["url"])} title="{o["name"]}">'
        f'<img{WIDE if o.get("wide") else ""} src="{o["logo"]}" alt="{o["alt"]}"></a>'
        for o in h["affiliations"])
    btns = "\n".join(
        f'            <a class="btn{" primary" if b.get("primary") else ""}" href="{b["url"]}">'
        f'<i class="{b["icon"]}" aria-hidden="true"></i>{t(b["label"])}</a>'
        for b in h["buttons"])
    about = "\n".join(
        f'          <div lang="{l}">\n' + "\n".join(f"            <p>{md(p[l])}</p>" for p in ab["paragraphs"]) + "\n          </div>"
        for l in LANGS)
    facts = "\n".join(
        f'            <dt>{t(f["label"])}</dt>\n            <dd>{t(f["value"])}</dd>' for f in ab["facts"])
    cards = "\n".join(f"""          <article class="card fx reveal">
            <div class="ic"><i class="{r['icon']}" aria-hidden="true"></i></div>
            <h3>{t(r['title'])}</h3>
{tp(r['text'])}
          </article>""" for r in rs["lines"])
    mapq = quote(ct["map_query"], safe="")

    body = f"""
    <!-- ============ HERO ============ -->
    <section class="hero">
      <div class="wrap">
        <div>
          <p class="eyebrow">{t(h['eyebrow'])}</p>
          <h1>{h['first_name']} <span>{h['last_name']}</span></h1>
          <p class="interests">
            {t(h['interests'])}
          </p>
          <div class="affil">
{orgs}
          </div>
          <div class="btns">
{btns}
          </div>
        </div>

        <div class="photo">
          <div class="pic">
            <div class="flag" aria-hidden="true"></div>
            <div class="frame">
              <img src="{S['image']}" alt="{S['name']}" width="800" height="840" onerror="this.remove()">
              <span class="initials" aria-hidden="true">{h['initials']}</span>
            </div>
          </div>
          <div class="social">
{social_icons()}
          </div>
        </div>
      </div>
    </section>

    <!-- ============ ABOUT ============ -->
    <section class="block" id="about">
      <div class="wrap about">
        <div class="reveal">
          <h2>{t(ab['title'])}</h2>
{about}
        </div>
        <aside class="facts reveal">
          <dl>
{facts}
          </dl>
        </aside>
      </div>
    </section>

    <!-- ============ RESEARCH ============ -->
    <section class="block alt" id="research">
      <div class="wrap">
        <h2 class="reveal">{t(rs['title'])}</h2>
        <p class="lead reveal">{t(rs['lead'])}</p>
        <div class="grid g4">
{cards}
        </div>
      </div>
    </section>

    <!-- ============ CONTACT ============ -->
    <section class="block" id="contact">
      <div class="wrap">
        <h2 class="reveal">{t(ct['title'])}</h2>
        <div class="contact-card reveal">
          <div class="info">
            <h3>{t(ct['heading'])}</h3>
            <p class="mail"><i class="fas fa-envelope" aria-hidden="true"></i> <a href="mailto:{S['email']}">{S['email']}</a></p>
            <p class="addr"><b>{ct['institute']}</b><br>
              {t(ct['department'])}<br>
              {ct['address']}</p>
            <p class="note">{t(ct['note'])}</p>
            <div class="social inline">
{social_icons(contact=True, indent=14)}
            </div>
          </div>
          <div class="map">
            <iframe title="{ct['map_title']}" src="https://maps.google.com/maps?q={mapq}&amp;z=15&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
          </div>
        </div>
      </div>
    </section>"""
    return page("index", c["meta"], body, extra)


def date_key(d):
    """'2026-03' → (2026, 3); '2025' → (2025, 13), es decir, sin mes."""
    y, _, m = str(d).partition("-")
    return (int(y), int(m) if m else 13)


def build_news():
    c = load("news")
    items = []
    # por año, de más nuevo a más viejo; dentro de un año se respeta el orden del JSON
    for n in sorted(c["items"], key=lambda n: date_key(n["date"])[0], reverse=True):
        ty = {**NEWS_TYPES[n["type"]], **{k: n[k] for k in ("color", "icon", "tag", "cls") if k in n}}
        y, m = date_key(n["date"])
        date = f"<b>{y}</b>" if m == 13 else f"<b>{t({l: MONTHS[l][m - 1] for l in LANGS})}</b><span>{y}</span>"
        cls = f'tag {ty["cls"]}'.strip()
        tag = {l: f'<span class="{cls}">{per_lang(ty["tag"], l)}</span>' for l in LANGS}
        items.append({"color": ty["color"], "icon": ty["icon"], "date": date,
                      "card": tp(n["text"], before=tag)})
    body = pagehead("news", c["subtitle"]) + f"""
    <!-- ============ NEWS ============ -->
    <section class="block" id="news">
      <div class="wrap narrow">
{timeline(items)}
      </div>
    </section>
"""
    return page("news", c["meta"], body)


def build_projects():
    c = load("projects")
    cards = []
    for p in c["items"]:
        links = [('fas fa-globe', 'Web', p.get("web")), ('fab fa-github', 'Code', p.get("code")),
                 ('fas fa-file-lines', 'Paper', p.get("paper"))]
        links = "\n".join("                " + a(u, f'<i class="{i}" aria-hidden="true"></i> {lab}')
                           for i, lab, u in links if u)
        main = p.get("web") or p.get("code")
        chips = "".join(f"<span>{x}</span>" for x in p["chips"])
        cards.append(f"""          <article class="card proj2 fx reveal" style="--c:{p['color']}">
            {a(main, f'<img src="{p["image"]}" alt="{p["image_alt"]}" width="900" height="473" loading="lazy">', ' class="pimg"')}
            <div class="body">
              <p class="kicker">{p['kicker']}</p>
              <h3>{a(main, p['title'])}</h3>
{tp(p['text'], indent=14)}
              <div class="chips">{chips}</div>
              <div class="links">
{links}
              </div>
            </div>
          </article>""")
    body = pagehead("projects", c["subtitle"]) + f"""
    <section class="block">
      <div class="wrap">
        <div class="grid g2">
{chr(10).join(cards)}
        </div>
      </div>
    </section>"""
    return page("projects", c["meta"], body)


def build_publications():
    c = load("publications")
    sc = c["scholar"]
    y, m = date_key(sc["as_of"])
    as_of = {"es": f"Datos a {MONTHS_LONG['es'][m - 1]} de {y}.", "en": f"Data as of {MONTHS_LONG['en'][m - 1]} {y}."}
    cpy = sorted(sc["citations_per_year"].items())
    top = max(v for _, v in cpy)
    bars = "".join(f'<div class="b"><span class="v">{v}</span><i style="--h:{round(v * 100 / top)}%"></i><span class="y">{yr}</span></div>'
                   for yr, v in cpy)

    def year_key(p):
        return 10 ** 6 if p["year"] == "preprint" else int(p["year"])

    pubs, last = [], None
    for p in sorted(c["papers"], key=year_key, reverse=True):
        if p["year"] != last:
            last = p["year"]
            pubs.append(f'          <p class="pubs-year">{"PREPRINT" if last == "preprint" else last}</p>')
        cites = (f'<span class="cites"><i class="fas fa-quote-right" aria-hidden="true"></i> {p["citations"]} '
                 f'{t({"es": "citas", "en": "citations"})}</span>') if p.get("citations") else ""
        authors = f'\n            <div class="a">{md(p["authors"])}</div>' if p.get("authors") else ""
        act = ""
        if p.get("doi"):
            d = p["doi"]
            act += a(f"https://doi.org/{d}", '<i class="ai ai-doi" aria-hidden="true"></i>',
                     ' class="doi"', f' title="DOI: {d}" aria-label="DOI"')
        act += a(p["url"], '<i class="fas fa-link" aria-hidden="true"></i>', "", ' title="Link" aria-label="Link"')
        pubs.append(f"""          <div class="pub fx" style="--c:{p['color']}"><div>{a(p['url'], p['title'], ' class="t"')}{cites}{authors}
            <div class="v">{p['venue']}</div></div>
            <div class="act">{act}</div></div>""")

    body = pagehead("publications", c["subtitle"]) + f"""
    <section class="block">
      <div class="wrap">
        <div class="scholar reveal">
          <div>
            <h2 class="noline">{t({"es": "Perfil de Google Scholar", "en": "Google Scholar profile"})}</h2>
            <p class="muted">{t({"es": "Papers, citas y coautores.", "en": "Papers, citations and co-authors."})}</p>
            <div class="stats">
              <div><b>{sc['citations']}</b>{t({"es": "Citas", "en": "Citations"})}</div>
              <div><b>{sc['h_index']}</b>{t({"es": "Índice h", "en": "h-index"})}</div>
              <div><b>{sc['i10_index']}</b>{t({"es": "Índice i10", "en": "i10-index"})}</div>
            </div>
            <p class="muted small">{t(as_of)}</p>
            {a(sc['url'], t({"es": "Abrir Google Scholar", "en": "Open Google Scholar"}) + " →", ' class="btn primary"')}
          </div>
          <div class="cbars">
            <p class="cap">{t({"es": "CITAS POR AÑO", "en": "CITATIONS PER YEAR"})}</p>
            <div class="bars">{bars}</div>
          </div>
        </div>
      </div>
    </section>

    <section class="block alt">
      <div class="wrap">
        <h2 class="reveal">{t({"es": "Todas las publicaciones", "en": "All publications"})}</h2>
        <p class="lead reveal">{t({"es": "Pincha en el título para ir al artículo. También en", "en": "Click a title to open the paper. Also on"})} {a(c['orcid'], 'ORCID')}.</p>
        <div class="reveal">
{chr(10).join(pubs)}
        </div>
      </div>
    </section>"""
    return page("publications", c["meta"], body)


def build_experience():
    c = load("experience")

    def ctl(section):
        items = []
        for e in section["items"]:
            end = e["end"]
            now = end in END_WORDS
            date = f"<b>{e['start']} – {t(END_WORDS[end]) if now else end}</b>"
            card = [f'                <div class="what">{t(e["what"])}</div>',
                    f'                <div class="where">{t(e["where"])}</div>']
            if e.get("details"):
                card.append(f'                <div class="det">{t(e["details"])}</div>')
            items.append({"color": e["color"], "icon": e.get("icon", section["icon"]), "date": date,
                          "now": now, "card": "\n".join(card)})
        return timeline(items)

    aw = c["awards"]
    awards = "\n".join(
        f'          <li><i class="fas fa-star" aria-hidden="true"></i><div><b>{t(x["title"])}</b> <span>· {t(x["where"])}</span></div></li>'
        for x in aw["items"])
    ex, ed = c["experience"], c["education"]
    body = pagehead("experience", c["subtitle"]) + f"""
    <section class="block">
      <div class="wrap narrow">
        <h2 class="reveal">{t(ex['title'])}</h2>
{ctl(ex)}
      </div>
    </section>

    <section class="block alt">
      <div class="wrap narrow">
        <h2 class="reveal">{t(ed['title'])}</h2>
{ctl(ed)}
      </div>
    </section>

    <section class="block">
      <div class="wrap narrow">
        <h2 class="reveal">{t(aw['title'])}</h2>
        <ul class="awards reveal">
{awards}
        </ul>
      </div>
    </section>"""
    return page("experience", c["meta"], body)


if __name__ == "__main__":
    built = [build_home(), build_news(), build_projects(), build_publications(), build_experience()]
    print("site/: " + ", ".join(f"{b}.html" for b in built))
