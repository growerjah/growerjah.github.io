#!/usr/bin/env python3
"""Build the legal pages under legal/ from the app's texts.

The app bundles the four documents in assets/legal/<lang>/<doc>.txt; this
script turns the same files into the site's pages, so the app and the site
always show the same text. Run it with `make legal` after changing a text.

usage: build_legal.py APP_LEGAL_DIR SITE_DIR
"""
import html
import re
import sys
from pathlib import Path

DOCS = ["terms", "privacy", "license", "acceptable_use"]

LANGS = {
    "pt": {
        "html_lang": "pt-BR", "og": "pt_BR", "base": "legal",
        "slugs": {"terms": "termos-de-uso", "privacy": "privacidade",
                  "license": "licenca", "acceptable_use": "uso-aceitavel"},
        "hub_title": "Documentos legais",
        "hub_lead": "As regras de uso do GrowerJah e como seus dados são tratados.",
        "home": "Início", "all": "Documentos legais", "name": "Português",
    },
    "en": {
        "html_lang": "en", "og": "en_US", "base": "legal/en",
        "slugs": {"terms": "terms-of-use", "privacy": "privacy",
                  "license": "license", "acceptable_use": "acceptable-use"},
        "hub_title": "Legal documents",
        "hub_lead": "The rules for using GrowerJah and how your data is handled.",
        "home": "Home", "all": "Legal documents", "name": "English",
    },
    "es": {
        "html_lang": "es", "og": "es_ES", "base": "legal/es",
        "slugs": {"terms": "terminos-de-uso", "privacy": "privacidad",
                  "license": "licencia", "acceptable_use": "uso-aceptable"},
        "hub_title": "Documentos legales",
        "hub_lead": "Las reglas de uso de GrowerJah y cómo se tratan tus datos.",
        "home": "Inicio", "all": "Documentos legales", "name": "Español",
    },
}

STYLE = """
    :root {
      --green: #1F6E4E; --green-deep: #134631; --mint: #DDEFE3;
      --soil: #8A5A2D; --soil-soft: #F3E7D8; --paper: #F2F5EF; --ink: #1F2220;
      --muted: #59625C; --line: #D8E0D6; --card: #FFFFFF; --radius: 22px;
      --serif: "Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif;
      --sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: var(--sans); color: var(--ink); background: var(--paper); line-height: 1.65; -webkit-font-smoothing: antialiased; }
    a { color: var(--green); }
    .wrap { width: min(820px, 100% - 40px); margin-inline: auto; }
    header { border-bottom: 1px solid var(--line); }
    .bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; min-height: 68px; flex-wrap: wrap; }
    .brand { display: flex; align-items: center; gap: 10px; text-decoration: none; color: var(--ink); font-weight: 700; font-size: 1.15rem; }
    .brand img { width: 38px; height: 38px; }
    nav.langs { display: flex; gap: 14px; font-size: .95rem; }
    nav.langs a { color: var(--muted); text-decoration: none; }
    nav.langs a[aria-current] { color: var(--green-deep); font-weight: 700; }
    main { padding: 40px 0 72px; }
    .eyebrow { display: inline-block; font-size: .8rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--soil); background: var(--soil-soft); padding: 6px 12px; border-radius: 999px; text-decoration: none; }
    h1 { font-family: var(--serif); font-size: clamp(2rem, 5vw, 2.8rem); line-height: 1.15; color: var(--green-deep); margin: 16px 0 8px; letter-spacing: -.02em; }
    h2 { font-family: var(--serif); font-size: 1.35rem; color: var(--green-deep); margin: 32px 0 8px; }
    .doc { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 8px 32px 28px; margin-top: 24px; }
    .doc p, .doc li { max-width: 72ch; }
    .doc ul { padding-left: 1.3em; }
    .doc li { margin: 0 0 8px; }
    .version { color: var(--muted); font-size: .95rem; }
    .lead { font-size: 1.1rem; color: var(--muted); margin: 0; }
    ul.hub { list-style: none; padding: 0; margin: 24px 0 0; display: grid; gap: 14px; }
    ul.hub a { display: block; background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 24px; text-decoration: none; color: var(--green-deep); font-family: var(--serif); font-size: 1.25rem; }
    ul.hub a:hover { border-color: var(--green); }
    footer { padding: 36px 0 48px; color: var(--muted); font-size: .92rem; border-top: 1px solid var(--line); }
    @media (max-width: 600px) { .doc { padding: 4px 20px 20px; } }
"""


CURRENT = ' aria-current="page"'


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\b([\w.+-]+@growerjah\.app)\b", r'<a href="mailto:\1">\1</a>', out)
    return out


def parse(text):
    """Same subset the app's parser reads: title, headings, bullets, paragraphs."""
    title, body, para, bullets = None, [], [], []

    def flush():
        if para:
            body.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if bullets:
            body.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in bullets) + "</ul>")
            bullets.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            body.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("# "):
            flush()
            title = line[2:]
        elif line.startswith("- "):
            if para:
                body.append(f"<p>{inline(' '.join(para))}</p>")
                para.clear()
            bullets.append(line[2:])
        elif not line:
            flush()
        else:
            if bullets:
                flush()
            para.append(line)
    flush()
    return title, body


def page(lang, depth, title, description, canonical, lang_links, content):
    cfg = LANGS[lang]
    up = "../" * depth
    langs = "".join(
        f'<a href="{up}{href}" hreflang="{LANGS[code]["html_lang"]}"'
        f'{CURRENT if code == lang else ""}>{LANGS[code]["name"]}</a>'
        for code, href in lang_links
    )
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{LANGS[code]["html_lang"]}" href="https://growerjah.app/{href}">'
        for code, href in lang_links
    )
    return f"""<!DOCTYPE html>
<html lang="{cfg['html_lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} | GrowerJah</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="canonical" href="https://growerjah.app/{canonical}">
{alternates}
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Grower Jah Club">
  <meta property="og:locale" content="{cfg['og']}">
  <meta property="og:title" content="{html.escape(title)} | GrowerJah">
  <meta property="og:image" content="https://growerjah.app/assets/og-image.png">
  <meta name="theme-color" content="#1F6E4E">
  <link rel="icon" type="image/png" href="{up}assets/favicon.png">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <style>{STYLE}  </style>
</head>
<body>
  <header>
    <div class="wrap bar">
      <a class="brand" href="{up}" aria-label="Grower Jah Club, {cfg['home']}"><img src="{up}assets/logo.png" alt="" width="38" height="38"> Grower Jah Club</a>
      <nav class="langs" aria-label="Idioma / Language">{langs}</nav>
    </div>
  </header>
  <main class="wrap">
{content}
  </main>
  <footer>
    <div class="wrap">GrowerJah, o app do Grower Jah Club. <a href="mailto:contato@growerjah.app">contato@growerjah.app</a><br>Grower Jah Club · CNPJ 43.970.176/0001-89</div>
  </footer>
</body>
</html>
"""


def main(app_dir, site_dir):
    app_dir, site_dir = Path(app_dir), Path(site_dir)
    written = []
    for lang, cfg in LANGS.items():
        hub_links = [(code, LANGS[code]["base"] + "/") for code in LANGS]
        items = []
        for doc in DOCS:
            title, body = parse((app_dir / lang / f"{doc}.txt").read_text(encoding="utf-8"))
            path = f"{cfg['base']}/{cfg['slugs'][doc]}/"
            items.append((title, cfg["slugs"][doc] + "/"))
            version = body[0] if body and body[0].startswith("<p>") else ""
            rest = body[1:] if version else body
            content = (
                f'    <a class="eyebrow" href="../">{cfg["all"]}</a>\n'
                f"    <h1>{html.escape(title)}</h1>\n"
                f'    <div class="version">{version}</div>\n'
                f'    <article class="doc">\n      ' + "\n      ".join(rest) + "\n    </article>"
            )
            links = [(code, f"{LANGS[code]['base']}/{LANGS[code]['slugs'][doc]}/") for code in LANGS]
            depth = path.count("/")
            out = site_dir / path / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(lang, depth, title, f"{title} do GrowerJah." if lang == "pt" else f"GrowerJah {title}.", path, links, content), encoding="utf-8")
            written.append(path)
        hub = (
            f'    <h1>{cfg["hub_title"]}</h1>\n    <p class="lead">{cfg["hub_lead"]}</p>\n'
            '    <ul class="hub">\n' + "".join(f'      <li><a href="{href}">{html.escape(t)}</a></li>\n' for t, href in items) + "    </ul>"
        )
        hub_path = cfg["base"] + "/"
        out = site_dir / hub_path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(lang, hub_path.count("/"), cfg["hub_title"], cfg["hub_lead"], hub_path, hub_links, hub), encoding="utf-8")
        written.append(hub_path)
    for path in written:
        print(path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
