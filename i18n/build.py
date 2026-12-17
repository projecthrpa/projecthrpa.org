#!/usr/bin/env python3
"""Build every language version of projecthrpa.org from one template.

To change a translation, edit i18n/<code>.txt (one `key = value` per line),
then run this from the repository root:

    python3 i18n/build.py

It rewrites index.html (English) and ar/, zh/, fr/, ru/ and es/index.html.
Only the standard library is needed.

Markers allowed in values: *em*, **strong**, __underline__ and `code`.
In the template, {{key}} inserts a value with those markers turned into
HTML, and {{@key}} inserts it as plain text for an attribute.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N = ROOT / "i18n"
SITE = "https://projecthrpa.org/"

# UN order (alphabetical in English): Arabic, Chinese, English, French, Russian, Spanish.
# code, html lang, direction, folder ("" = site root), name in its own language, Google Fonts
LANGS = [
    ("ar", "ar", "rtl", "ar/", "العربية",
     "family=Noto+Sans+Arabic:wght@400;700&family=Noto+Sans:wght@400;700&family=Oxygen+Mono"),
    ("zh", "zh-Hans", "ltr", "zh/", "中文",
     "family=Noto+Sans+SC:wght@400;700&family=Noto+Sans:wght@400;700&family=Oxygen+Mono"),
    ("en", "en", "ltr", "", "English",
     "family=Oxygen:wght@400;700&family=Oxygen+Mono"),
    ("fr", "fr", "ltr", "fr/", "Français",
     "family=Noto+Sans:wght@400;700&family=Noto+Sans+Mono&family=Oxygen+Mono"),
    ("ru", "ru", "ltr", "ru/", "Русский",
     "family=Noto+Sans:wght@400;700&family=Noto+Sans+Mono&family=Oxygen+Mono"),
    ("es", "es", "ltr", "es/", "Español",
     "family=Noto+Sans:wght@400;700&family=Noto+Sans+Mono&family=Oxygen+Mono"),
]


def load(code):
    values = {}
    for n, line in enumerate((I18N / f"{code}.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        key, sep, value = line.partition(" = ")
        if not sep:
            sys.exit(f"{code}.txt line {n}: expected `key = value`")
        values[key.strip()] = value.strip()
    return values


def marked(text):
    """Escape the text, then turn the markers into HTML."""
    s = html.escape(text, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"__(.+?)__", r"<u>\1</u>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    leftover = re.search(r"[*`]|__", s)
    if leftover:
        sys.exit(f"Unmatched marker in: {text}")
    return s


def plain(text):
    """For attributes (always double-quoted): drop the markers, escape &, <, > and "."""
    return html.escape(re.sub(r"\*\*|__|\*|`", "", text), quote=False).replace('"', "&quot;")


def build():
    template = (I18N / "template.html").read_text(encoding="utf-8")
    english_keys = set(load("en"))
    for code, lang, direction, folder, autonym, fonts in LANGS:
        values = load(code)
        is_translation = code != "en"
        needed = english_keys | ({"notice.ai", "notice.link", "footer.translation"} if is_translation else set())
        missing = needed - set(values)
        if missing:
            sys.exit(f"{code}.txt is missing: {', '.join(sorted(missing))}")

        root = "../" if folder else ""
        alternates = "\n".join(
            f'  <link rel="alternate" hreflang="{l}" href="{SITE}{f}">' for _, l, _, f, _, _ in LANGS
        ) + f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}">'
        links = []
        for c, l, _, f, name, _ in LANGS:
            href = (root + f) or "./"
            current = ' aria-current="page"' if c == code else ""
            links.append(f'          <li><a href="{href}" lang="{l}" hreflang="{l}"{current}>{name}</a></li>')

        page = template
        if is_translation:
            page = re.sub(r"<!--(?:IF|END) translation-->\n?", "", page)
        else:
            page = re.sub(r"<!--IF translation-->.*?<!--END translation-->\n?", "", page, flags=re.S)

        fixed = {
            "lang": lang, "dir": direction, "root": root, "fonts": fonts,
            "canonical": SITE + folder, "alternates": alternates, "langlinks": "\n".join(links),
        }

        def fill(m):
            raw = m.group(1)
            if raw in fixed:
                return fixed[raw]
            if raw.startswith("@"):
                return plain(values[raw[1:]])
            return marked(values[raw])

        page = re.sub(r"\{\{(@?[\w.]+)\}\}", fill, page)
        out = ROOT / folder / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
