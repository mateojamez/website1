"""Static checks for the portfolio site. Stdlib only.

Usage: python tests/check_site.py [--selftest]
Prints "PASS name" or "FAIL name: detail" per check; exits 0 only if all pass.
"""
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = {"computeit", "geogebra"}
SLUGS = ["receiptshield", "homelab", "wedding-rsvp", "connexpay", "musicmatcher", "mts-automation"]
NAV_LINKS = ["/#home", "/#about", "/#projects"]
FOOTER_LINKS = ["https://github.com/mateojamez/", "https://www.linkedin.com/in/matthew-rajewski-9422a3261/",
                "/MatthewRajewskiResume_12142026.pdf", "mailto:matthewjrajewski@gmail.com"]
EXTERNAL_OK = ("fonts.googleapis.com", "fonts.gstatic.com", "github.com/mateojamez/", "linkedin.com",
               "mateojamez.com/")
TOKENS = ["bg", "surface", "ink", "deep", "main", "main-text", "accent", "soft", "soft2", "font",
          "radius-lg", "radius-md", "radius-pill", "border-thick", "border",
          "shadow-lg", "shadow-sm", "shadow-sm-deep", "pattern-dots", "pattern-circuit", "ok",
          # role tokens: each theme sets these so dark themes can invert them
          "font-display", "heading", "on-accent", "on-main", "shadow-ink", "line", "focus-ring",
          "label-bg", "label-ink", "heading-weight"]
THEMES = ["tech", "midnight", "snowfall", "webslinger", "victory-lap", "tide-pool"]
# (text token, background token) pairs style.css actually sets, found by auditing every rule:
#   ink: body, .card, .dates, svg .label over bg / surface / soft / soft2
#   heading: h1-h4, .chip icon, .window-tabs a over bg / surface / soft / soft2
#   on-accent: .btn, .tag, .marker over accent
#   on-main: .window-title over main
#   label-ink: .chip::after over label-bg
#   main-text: .nav, .nav a, .contact a over surface / bg
PAIRS = [("ink", "bg"), ("ink", "surface"), ("ink", "soft"), ("ink", "soft2"),
         ("heading", "bg"), ("heading", "surface"), ("heading", "soft"), ("heading", "soft2"),
         ("on-accent", "accent"), ("on-main", "main"), ("label-ink", "label-bg"),
         ("main-text", "surface"), ("main-text", "bg")]
DEMO_SUFFIXES = {".html", ".js", ".css", ".svg"}
DEMO_PAGES = ["projects/wedding-rsvp/demo/rsvp.html", "projects/wedding-rsvp/demo/dashboard/index.html"]
DEMO_FORBIDDEN = ("esm.sh", "supabase.co")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


# ---------- tiny DOM ----------
class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children, self.text = [], ""

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def find_all(self, tag=None, cls=None):
        return [n for n in self.walk() if n is not self
                and (tag is None or n.tag == tag) and (cls is None or cls in n.classes())]

    def full_text(self):
        return (self.text + "".join(c.full_text() for c in self.children)).strip()


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", [])
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.text += data


def parse(html):
    b = _Builder()
    b.feed(html)
    return b.root


# ---------- files ----------
def pages():
    found = sorted(ROOT.glob("index.html")) + sorted(ROOT.glob("projects/*/index.html"))
    return [p for p in found if not (set(p.relative_to(ROOT).parts) & EXCLUDED)]


def rel(p):
    return p.relative_to(ROOT).as_posix()


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def demo_files():
    """Every .html, .js, .css, .svg under projects/*/demo/."""
    found = []
    for d in sorted(ROOT.glob("projects/*/demo")):
        found += [p for p in sorted(d.rglob("*")) if p.is_file() and p.suffix.lower() in DEMO_SUFFIXES]
    return found


def case_pages():
    return [p for p in pages() if p.parent.parent.name == "projects"]


# ---------- checks ----------
def check_theme_attr():
    errs = []
    ps = pages()
    if not ps:
        return ["no pages found"]
    for p in ps:
        dom = parse(read(p))
        html = (dom.find_all("html") or [None])[0]
        if html is None:
            errs.append(f"{rel(p)}: no <html>")
            continue
        if html.attrs.get("data-theme") != "tech":
            errs.append(f'{rel(p)}: <html> missing data-theme="tech"')
        if html.attrs.get("lang") != "en":
            errs.append(f'{rel(p)}: <html> missing lang="en"')
        hrefs = [n.attrs.get("href") for n in dom.find_all("link")]
        for want in ("/style.css", "/themes/tech.css"):
            if want not in hrefs:
                errs.append(f"{rel(p)}: missing <link> to {want}")
    return errs


def check_nav():
    errs = []
    ps = pages()
    if not ps:
        return ["no pages found"]
    for p in ps:
        navs = parse(read(p)).find_all("nav")
        if not navs:
            errs.append(f"{rel(p)}: no <nav>")
            continue
        links = [a.attrs.get("href") for a in navs[0].find_all("a")]
        if links != NAV_LINKS:
            errs.append(f"{rel(p)}: nav links {links} != {NAV_LINKS}")
    return errs


def _resolve(path):
    path = path.split("?")[0]
    t = ROOT / path.lstrip("/")
    if path.endswith("/"):
        t = t / "index.html"
    return t if t.is_file() else None


def check_links():
    errs = []
    ps = pages()
    if not ps:
        return ["no pages found"]
    ids_cache = {}

    def ids_of(f):
        if f not in ids_cache:
            ids_cache[f] = {n.attrs["id"] for n in parse(read(f)).walk() if "id" in n.attrs}
        return ids_cache[f]

    for p in ps:
        dom = parse(read(p))
        for n in dom.walk():
            for attr in ("href", "src"):
                v = n.attrs.get(attr)
                if v is None:
                    continue
                where = f"{rel(p)}: {attr}={v!r}"
                if v.startswith("https://"):
                    rest = v[8:]
                    if not any(rest.startswith(h) or rest.startswith("www." + h) for h in EXTERNAL_OK):
                        errs.append(f"{where} external host not allowed")
                elif v.startswith("mailto:"):
                    continue
                elif v.startswith("#"):
                    if v != "#" and v[1:] not in ids_of(p):
                        errs.append(f"{where} no matching id on this page")
                elif v.startswith("/"):
                    path, _, frag = v.partition("#")
                    if path == "":
                        path = "/"
                    f = _resolve(path)
                    if f is None:
                        errs.append(f"{where} target file not found")
                    elif frag and f.suffix == ".html" and frag not in ids_of(f):
                        errs.append(f"{where} id #{frag} not on target")
                else:
                    errs.append(f"{where} must start with /, #, https:// or mailto:")
    return errs


def check_images():
    errs = []
    ps = pages()
    if not ps:
        return ["no pages found"]
    for p in ps:
        for img in parse(read(p)).find_all("img"):
            alt = img.attrs.get("alt")
            src = img.attrs.get("src")
            if alt is None:
                errs.append(f"{rel(p)}: <img {src}> has no alt")
            elif alt.strip() == "" and img.attrs.get("aria-hidden") != "true":
                errs.append(f'{rel(p)}: <img {src}> empty alt needs aria-hidden="true"')
    return errs


def _strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def _token_block(css, theme="tech"):
    pat = r'\[data-theme="' + re.escape(theme) + r'"\]\s*\{'
    m = re.search(pat + r'(.*?)\n\}', css, flags=re.S) or re.search(pat + r'(.*?)\}', css, flags=re.S)
    return m.group(1) if m else None

# Pairings allowed under 4.5:1. Empty: every theme, Circuit included, must pass.
CONTRAST_WAIVERS = set()


def theme_files():
    """(id, path) for each theme file that exists; later themes are skipped until their file lands."""
    return [(t, ROOT / "themes" / f"{t}.css") for t in THEMES if (ROOT / "themes" / f"{t}.css").is_file()]


def check_css():
    errs = []
    sp = ROOT / "style.css"
    if not sp.is_file():
        errs.append("style.css missing")
    else:
        css = _strip_comments(read(sp))
        # Only declaration values: class names and selectors never false-positive.
        values = " ".join(re.findall(r":([^;{}]*)", css))
        values = re.sub(r"var\([^)]*\)", "", values)
        for pat, name in ((r"#[0-9a-fA-F]{3,8}\b", "hex"), (r"rgba?\(", "rgb()"), (r"hsla?\(", "hsl()"),
                          (r"\b(white|black|red|blue|gray|grey)\b", "named color")):
            m = re.search(pat, values)
            if m:
                errs.append(f"style.css has {name} literal: {m.group(0)!r}")
        if re.search(r"(?<![-\w])color\s*:\s*var\(--main\)", css):
            errs.append("style.css uses color: var(--main); use --main-text for blue text")
        if "scroll-margin-top" not in css:
            errs.append("style.css lacks scroll-margin-top")
        if ":focus-visible" not in css:
            errs.append("style.css lacks :focus-visible")
    if not (ROOT / "themes" / "tech.css").is_file():
        errs.append("themes/tech.css missing")
    elif not re.search(r':root\s*,\s*\[data-theme="tech"\]\s*\{', _strip_comments(read(ROOT / "themes" / "tech.css"))):
        errs.append('themes/tech.css selector must be :root, [data-theme="tech"]')
    for t in THEMES:
        if not (ROOT / "themes" / f"{t}.css").is_file():
            errs.append(f"themes/{t}.css missing")
    for t, tp in theme_files():
        block = _token_block(_strip_comments(read(tp)), t)
        if block is None:
            errs.append(f'themes/{t}.css has no [data-theme="{t}"] block')
            continue
        defined = set(re.findall(r"--([a-z0-9-]+)\s*:", block))
        for tok in TOKENS:
            if tok not in defined:
                errs.append(f"themes/{t}.css missing token --{tok}")
    return errs


def _lum(hexcolor):
    h = hexcolor.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    ch = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def _ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check_contrast():
    files = theme_files()
    if not any(t == "tech" for t, _ in files):
        return ["themes/tech.css missing"]
    errs = []
    for t, tp in files:
        block = _token_block(_strip_comments(read(tp)), t)
        if block is None:
            errs.append(f'themes/{t}.css has no [data-theme="{t}"] block')
            continue
        colors = dict(re.findall(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b", block))
        for fg, bg in PAIRS:
            if fg not in colors or bg not in colors:
                errs.append(f"{t}: missing hex token for {fg}/{bg}")
                continue
            r = _ratio(colors[fg], colors[bg])
            if r < 4.5 and (t, fg, bg) not in CONTRAST_WAIVERS:
                errs.append(f"{t}: {fg}/{bg} contrast {r:.2f} < 4.5")
    return errs


BANNED_PATTERNS = [
    (r"\b\d{1,3}(\.\d{1,3}){3}\b", "IPv4 address"),
    (r"(?i)([0-9a-f]{2}[:-]){5}[0-9a-f]{2}", "MAC address"),
    (r"\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}", "phone number"),
    (r"(?i)localhost", "localhost"),
    (r"(?i)\.(lan|local|internal|ts\.net)\b", "internal domain suffix"),
    (r"(?i)[a-z0-9-]+\.mateojamez\.com", "mateojamez.com subdomain"),
]


def _banned_literals():
    f = ROOT / "tests" / "banned.local.txt"
    if not f.is_file():
        return None, ["tests/banned.local.txt is missing"]
    lits = [l.strip() for l in read(f).splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if len(lits) < 5:
        return None, [f"tests/banned.local.txt has only {len(lits)} entries (need 5+)"]
    return lits, []


def scan_banned(text, label, literals):
    """Scan raw text (comments, attributes, SVG labels included)."""
    errs = []
    low = text.lower()
    for lit in literals:
        if lit.lower() in low:
            errs.append(f"{label}: contains a banned literal (local list)")
    for pat, name in BANNED_PATTERNS:
        if re.search(pat, text):
            errs.append(f"{label}: matches {name}")
    return errs


def check_banned():
    literals, errs = _banned_literals()
    if errs:
        return errs
    files = pages() + [ROOT / "style.css", ROOT / "themes" / "tech.css"] + demo_files()
    files += [p for p in ROOT.rglob("*.svg")
              if not (set(p.relative_to(ROOT).parts) & (EXCLUDED | {".git", ".superpowers"}))]
    for f in files:
        if f.is_file():
            errs += scan_banned(read(f), rel(f), literals)
    errs += _scan_docs(literals)
    return errs


TEXT_SUFFIXES = {".md", ".txt", ".html", ".css", ".svg", ".py", ".json", ".yaml", ".yml"}


def _scan_docs(literals):
    """Scan every git-tracked text file under docs/ with the local literal list."""
    try:
        out = subprocess.run(["git", "ls-files", "docs"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        return [f"docs scan: git ls-files failed ({e})"]
    errs = []
    for name in out.splitlines():
        f = ROOT / name
        if f.suffix.lower() in TEXT_SUFFIXES and f.is_file():
            low = read(f).lower()
            for i, line in enumerate(low.splitlines(), 1):
                if any(lit.lower() in line for lit in literals):
                    errs.append(f"{name}:{i}: contains a banned literal (local list)")
    return errs


def _section_ids(dom):
    return [(s.attrs.get("id"), s) for s in dom.find_all("section") if s.attrs.get("id")]


def check_case_studies():
    errs = []
    order = ["header", "problem", "built", "hard-part", "results", "links"]
    have = {p.parent.name for p in case_pages()}
    for s in SLUGS:
        if s not in have:
            errs.append(f"missing case study page projects/{s}/index.html")
    for p in case_pages():
        dom = parse(read(p))
        secs = _section_ids(dom)
        ids = [i for i, _ in secs if i in order]
        if ids != sorted(ids, key=order.index):
            errs.append(f"{rel(p)}: sections out of order: {ids}")
        for must in ("header", "links"):
            if must not in ids:
                errs.append(f"{rel(p)}: missing section #{must}")
        by = dict(secs)
        h = by.get("header")
        if h is not None:
            if not h.find_all("h1"):
                errs.append(f"{rel(p)}: header lacks <h1>")
            for c in ("role", "dates", "tags"):
                if not h.find_all(cls=c):
                    errs.append(f"{rel(p)}: header lacks .{c}")
            glances = h.find_all("dl", cls="glance")
            if len(glances) != 1:
                errs.append(f"{rel(p)}: header needs exactly one dl.glance, found {len(glances)}")
            for g in glances:
                labels = [d.full_text().strip() for d in g.find_all("dt")]
                if labels != ["Role", "Team", "Time"]:
                    errs.append(f"{rel(p)}: .glance labels {labels} != ['Role', 'Team', 'Time']")
            tags = h.find_all(cls="tags")
            if tags and not tags[0].find_all("li"):
                errs.append(f"{rel(p)}: .tags is not a list")
        b = by.get("built")
        if b is not None:
            svgs = b.find_all("svg")
            if len(svgs) != 1:
                errs.append(f"{rel(p)}: #built has {len(svgs)} <svg>, need exactly 1")
            else:
                s = svgs[0]
                if s.attrs.get("role") != "img":
                    errs.append(f'{rel(p)}: svg lacks role="img"')
                if not (s.attrs.get("aria-label") or s.find_all("title")):
                    errs.append(f"{rel(p)}: svg lacks aria-label or <title>")
        l = by.get("links")
        if l is not None:
            errs += _pager_errors(p, l)
        if dom.find_all("img"):
            errs.append(f"{rel(p)}: case study pages must not contain <img>")
    return errs


def _pager_errors(p, links):
    """Case studies form a list in SLUGS order: each links to its neighbors, ends have one link."""
    errs = []
    slug = p.parent.name
    if slug not in SLUGS:
        return errs
    i = SLUGS.index(slug)
    want = []
    if i > 0:
        want.append(("prev", f"/projects/{SLUGS[i - 1]}/"))
    if i < len(SLUGS) - 1:
        want.append(("next", f"/projects/{SLUGS[i + 1]}/"))
    got = [(a.attrs.get("rel"), a.attrs.get("href")) for a in links.find_all("a")]
    if got != want:
        errs.append(f"{rel(p)}: #links (rel, href) {got} != {want}")
    if "Back to projects" in links.full_text():
        errs.append(f"{rel(p)}: #links still has Back to projects")
    return errs


def check_footer():
    errs = []
    for p in pages():
        raw = read(p)
        foots = parse(raw).find_all("footer")
        if len(foots) != 1:
            errs.append(f"{rel(p)}: needs exactly one <footer>, found {len(foots)}")
            continue
        got = [a.attrs.get("href") for a in foots[0].find_all("a")]
        if got != FOOTER_LINKS:
            errs.append(f"{rel(p)}: footer links {got} != {FOOTER_LINKS}")
        if not (0 <= raw.find("</main>") < raw.find("<footer")):
            errs.append(f"{rel(p)}: <footer> must come after </main>")
    return errs


def check_home():
    f = ROOT / "index.html"
    if not f.is_file():
        return ["index.html missing"]
    errs = []
    raw = read(f)
    dom = parse(raw)
    byid = {n.attrs["id"]: n for n in dom.walk() if "id" in n.attrs}
    for need in ("home", "about", "projects"):
        if need not in byid:
            errs.append(f"missing #{need}")
    if errs:
        return errs
    hero = byid["home"]
    if not hero.find_all("h2"):
        errs.append("#home lacks <h2>")
    if not any(a.attrs.get("href") == "/projects/receiptshield/" for a in hero.find_all("a")):
        errs.append("#home lacks feature card linking /projects/receiptshield/")
    if not any("mateo.jpg" in (i.attrs.get("src") or "") for i in hero.find_all("img")):
        errs.append("#home lacks mateo.jpg")
    pitch = hero.find_all(cls="pitch")
    ptext = " ".join(pitch[0].full_text().split()) if pitch else ""
    for line in ("Software developer · M.S. in Computer Science, Arizona State University, December 2026",
                 "Open to software developer and engineer roles in the Phoenix area or remote, starting January 2027."):
        if line not in ptext:
            errs.append(f"#home .pitch lacks: {line}")
    strip = hero.find_all(cls="contact-strip")
    want_strip = ["/MatthewRajewskiResume_12142026.pdf", "https://www.linkedin.com/in/matthew-rajewski-9422a3261/",
                  "https://github.com/mateojamez/", "mailto:matthewjrajewski@gmail.com"]
    got_strip = [a.attrs.get("href") for a in strip[0].find_all("a")] if strip else None
    if got_strip != want_strip:
        errs.append(f"#home .contact-strip hrefs {got_strip} != {want_strip}")
    s_pos = raw.find('class="contact-strip"')
    c_pos = raw.find('href="/projects/receiptshield/"')
    if s_pos < 0 or c_pos < 0 or s_pos > c_pos:
        errs.append("contact strip must come before the feature card link")
    pos = {k: raw.find(f'id="{k}"') for k in ("home", "about", "projects")}
    label = raw.lower().find("featured projects")
    if label < 0:
        errs.append("missing Featured Projects label")
    elif not (pos["home"] < pos["about"] < label < pos["projects"]):
        errs.append("order must be #home, #about, Featured Projects label, #projects")
    got = [a.attrs.get("href") for a in byid["projects"].find_all("a", cls="card")]
    want = [f"/projects/{s}/" for s in SLUGS[1:]]
    if got != want:
        errs.append(f"#projects cards {got} != {want}")
    sides = [c for c in byid["about"].children if "side" in (c.attrs.get("class") or "").split()]
    if len(sides) != 2 or any(c.attrs.get("aria-hidden") != "true" for c in sides):
        errs.append("#about needs exactly two .side children with aria-hidden=\"true\"")
    else:
        want_labels = (
            ["Mesa, Arizona", "B.S. and M.S. in Computer Science, Arizona State University",
             "Open to work, January 2027"],
            ["C# and .NET", "TypeScript and React", "Python", "SQL and PostgreSQL"],
        )
        for name, side, want_l in zip(("left", "right"), sides, want_labels):
            trace = side.find_all("svg", cls="side-trace")
            if not trace or not trace[0].find_all("path", cls="trace") or not trace[0].find_all("path", cls="pulse"):
                errs.append(f"{name} .side lacks svg.side-trace with path.trace and path.pulse")
            got_l = [c.attrs.get("data-label") for c in side.find_all(cls="chip")]
            if got_l != want_l:
                errs.append(f"{name} .side chip labels {got_l} != {want_l}")
            for n in side.walk():
                if n.tag in ("a", "button") or "tabindex" in n.attrs:
                    errs.append(f"{name} .side contains focusable <{n.tag}>")
    return errs


def check_demo():
    errs = []
    for want in DEMO_PAGES:
        if not (ROOT / want).is_file():
            errs.append(f"missing {want}")
    literals, lerrs = _banned_literals()
    errs += lerrs
    for f in demo_files():
        text = read(f)
        low = text.lower()
        for bad in DEMO_FORBIDDEN:
            if bad in low:
                errs.append(f"{rel(f)}: contains {bad}")
        if f.suffix.lower() == ".html":
            robots = [n for n in parse(text).find_all("meta")
                      if (n.attrs.get("name") or "").lower() == "robots"
                      and (n.attrs.get("content") or "").lower() == "noindex"]
            if not robots:
                errs.append(f'{rel(f)}: missing <meta name="robots" content="noindex">')
            if "Demo with fictional guests" not in text:
                errs.append(f'{rel(f)}: missing text "Demo with fictional guests"')
        if literals:
            errs += scan_banned(text, rel(f), literals)
    return errs


def check_windows():
    f = ROOT / "projects" / "wedding-rsvp" / "index.html"
    if not f.is_file():
        return ["projects/wedding-rsvp/index.html missing"]
    errs = []
    dom = parse(read(f))
    secs = [n for n in dom.walk() if n.tag == "section"]
    ids = [n.attrs.get("id") for n in secs]
    if "header" not in ids or "demo" not in ids or ids.index("demo") != ids.index("header") + 1:
        errs.append("section#demo must come directly after section#header")
    demo = next((n for n in secs if n.attrs.get("id") == "demo"), None)
    if demo is not None:
        frames = demo.find_all("iframe")
        if not frames:
            errs.append("#demo has no iframe")
        for fr in frames:
            if not (fr.attrs.get("title") or "").strip():
                errs.append("#demo iframe has no title")
            src = fr.attrs.get("src") or ""
            if not src.startswith("/") or _resolve(src) is None:
                errs.append(f"#demo iframe src {src!r} does not resolve")
        hrefs = [a.attrs.get("href") for a in demo.find_all("a")]
        for want in ("/projects/wedding-rsvp/demo/rsvp.html", "/projects/wedding-rsvp/demo/dashboard/"):
            if want not in hrefs:
                errs.append(f"#demo lacks a tab link to {want}")
        for a in demo.find_all("a"):
            if a.attrs.get("role") == "tab" and "tabindex" in a.attrs:
                errs.append("#demo tab links must not carry a static tabindex (no-JS keyboard access)")
        if not [n for n in demo.walk() if "data-window-open" in n.attrs]:
            errs.append("#demo lacks [data-window-open]")
        if not [n for n in demo.walk() if "data-window-reset" in n.attrs]:
            errs.append("#demo lacks [data-window-reset]")
    home = parse(read(ROOT / "index.html"))
    card = next((a for a in home.find_all("a", cls="card")
                 if a.attrs.get("href") == "/projects/wedding-rsvp/"), None)
    if card is None or not any(m.full_text() == "Live demo" for m in card.find_all(cls="marker")):
        errs.append('home wedding card lacks a .marker reading "Live demo"')
    return errs


SITE = "https://mateojamez.com/"


def check_previews():
    errs = []
    ps = pages()
    if not ps:
        return ["no pages found"]
    for p in ps:
        dom = parse(read(p))
        label = rel(p)
        links = {(n.attrs.get("rel") or ""): n.attrs for n in dom.find_all("link")}
        metas = {}
        for n in dom.find_all("meta"):
            key = n.attrs.get("property") or n.attrs.get("name")
            if key:
                metas[key] = n.attrs.get("content")
        icon = links.get("icon")
        if not icon or not icon.get("href", "").startswith("/") or _resolve(icon["href"]) is None:
            errs.append(f"{label}: icon link missing or does not resolve")
        want = SITE if p.parent == ROOT else f"{SITE}projects/{p.parent.name}/"
        canon = links.get("canonical", {}).get("href")
        if canon != want:
            errs.append(f"{label}: canonical {canon!r} != {want!r}")
        if metas.get("og:url") != want:
            errs.append(f"{label}: og:url {metas.get('og:url')!r} != {want!r}")
        titles = dom.find_all("title")
        title = titles[0].full_text() if titles else None
        if metas.get("og:title") != title:
            errs.append(f"{label}: og:title != <title>")
        if metas.get("og:description") != metas.get("description"):
            errs.append(f"{label}: og:description != meta description")
        img = metas.get("og:image") or ""
        if not img.startswith(SITE) or _resolve("/" + img[len(SITE):]) is None:
            errs.append(f"{label}: og:image {img!r} missing or does not resolve")
        if not metas.get("og:type"):
            errs.append(f"{label}: og:type missing")
        if not metas.get("twitter:card"):
            errs.append(f"{label}: twitter:card missing")
    return errs


def check_resume():
    f = ROOT / "MatthewRajewskiResume_12142026.pdf"
    if not f.is_file():
        return ["MatthewRajewskiResume_12142026.pdf is missing"]
    exe = shutil.which("pdftotext")
    if not exe:
        return ["install pdftotext to scan the résumé"]
    literals, errs = _banned_literals()
    if errs:
        return errs
    r = subprocess.run([exe, str(f), "-"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        return [f"pdftotext failed ({r.returncode}): {r.stderr.strip()}"]
    if len(r.stdout.strip()) < 200:
        return ["MatthewRajewskiResume_12142026.pdf has no text layer to scan (image-only PDF?)"]
    return scan_banned(r.stdout, "MatthewRajewskiResume_12142026.pdf", literals)


def _cut_motion_blocks(css):
    """Remove every @media (prefers-reduced-motion: no-preference) block; return (rest, blocks)."""
    head = re.compile(r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{")
    rest, blocks, pos = "", [], 0
    while True:
        m = head.search(css, pos)
        if not m:
            return rest + css[pos:], blocks
        depth, i = 1, m.end()
        while i < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        rest += css[pos:m.start()]
        blocks.append(css[m.end():i - 1])
        pos = i


def check_motion():
    errs = []
    css = _strip_comments(read(ROOT / "style.css"))
    rest, _ = _cut_motion_blocks(css)
    for m in re.finditer(r"(?<![-\w])(animation|transition)(-[a-z-]+)?\s*:", rest):
        errs.append(f"style.css: {m.group(0).strip()} outside prefers-reduced-motion: no-preference")
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", rest):
        if ":hover" in m.group(1) and re.search(r"(?<![-\w])transform\s*:", m.group(2)):
            errs.append(f"style.css: hover transform outside prefers-reduced-motion: {m.group(1).strip()}")
    if re.search(r"scroll-behavior\s*:", rest):
        errs.append("style.css: scroll-behavior outside prefers-reduced-motion: no-preference")
    if not re.search(r"scroll-behavior\s*:\s*smooth", css):
        errs.append("style.css: nav links need scroll-behavior: smooth")
    if "@keyframes" not in css:
        errs.append("style.css: no @keyframes")
    if re.search(r"animation-fill-mode\s*:[^;}]*\b(both|forwards)\b", css) \
            or re.search(r"(?<![-\w])animation\s*:[^;}]*\b(both|forwards)\b", css):
        errs.append("style.css: animation fill mode must be backwards, not both or forwards")
    dom = parse(read(ROOT / "index.html"))
    avail = dom.find_all(cls="availability")
    if not avail:
        errs.append("index.html: missing .availability")
    else:
        kids = avail[0].children
        first = kids[0] if kids else None
        if not (first and first.tag == "span" and "status-dot" in first.classes()
                and first.attrs.get("aria-hidden") == "true"):
            errs.append('index.html: .availability must start with span.status-dot aria-hidden="true"')
    byid = {n.attrs["id"]: n for n in dom.walk() if "id" in n.attrs}
    targets = []
    if "about" in byid:
        targets.append(("#about", byid["about"]))
    targets += [(".box.label", n) for n in dom.find_all("div", "label") if "box" in n.classes()]
    if "projects" in byid:
        targets += [("a.card", n) for n in byid["projects"].find_all("a", "card")]
    if not targets:
        errs.append("index.html: no reveal targets found")
    for name, n in targets:
        if "data-reveal" not in n.attrs:
            errs.append(f"index.html: {name} missing data-reveal")
    if not (ROOT / "js" / "motion.js").exists():
        errs.append("js/motion.js is missing")
    if not any(n.tag == "script" and n.attrs.get("src") == "/js/motion.js" and "defer" in n.attrs
               for n in dom.walk()):
        errs.append('index.html: missing <script src="/js/motion.js" defer>')
    for pg in pages():
        if rel(pg) != "index.html" and "motion.js" in read(pg):
            errs.append(f"{rel(pg)}: references motion.js")
    return errs


HEAD_SCRIPT = ('<script>(function(){var t;try{t=localStorage.getItem("theme")}catch(e){}'
               'if(!t&&window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches)t="midnight";'
               'if(["midnight","snowfall","webslinger","victory-lap","tide-pool"].indexOf(t)<0)return;'
               'document.documentElement.setAttribute("data-theme",t);'
               "document.write('<link rel=\"stylesheet\" id=\"theme-css\" href=\"/themes/'+t+'.css\">')})();</script>")
STYLE_LINK = '<link rel="stylesheet" href="/style.css">'
TECH_LINK = '<link rel="stylesheet" href="/themes/tech.css">'


def check_themes():
    errs = []
    for p in pages():
        html = read(p)
        if TECH_LINK not in html:
            errs.append(f"{rel(p)}: no tech.css link")
        i = html.find(STYLE_LINK)
        if i < 0:
            errs.append(f"{rel(p)}: no style.css link")
        else:
            before = html[:i].rstrip()
            if not before.endswith(HEAD_SCRIPT):
                errs.append(f"{rel(p)}: head script missing, altered, or not right before style.css link")
        if html.count(HEAD_SCRIPT) != 1:
            errs.append(f"{rel(p)}: head script must appear exactly once")
        if not re.search(r'<script\s+src="/js/themes\.js"\s+defer\s*>', html):
            errs.append(f'{rel(p)}: missing <script src="/js/themes.js" defer>')
    if not (ROOT / "js" / "themes.js").is_file():
        errs.append("js/themes.js is missing")
    else:
        js = read(ROOT / "js" / "themes.js")
        for m in re.finditer(r'\{\s*id:\s*"([a-z-]+)".*?main:\s*"(#[0-9a-fA-F]+)".*?accent:\s*"(#[0-9a-fA-F]+)"', js):
            tid, jm, ja = m.groups()
            tp = ROOT / "themes" / f"{tid}.css"
            if not tp.is_file():
                continue
            css = _strip_comments(read(tp))
            for tok, jv in (("main", jm), ("accent", ja)):
                mm = re.search(r"--" + tok + r"\s*:\s*(#[0-9a-fA-F]+)", css)
                if not mm or mm.group(1).lower() != jv.lower():
                    errs.append(f"js/themes.js {tid} {tok} {jv} != themes/{tid}.css --{tok} {mm.group(1) if mm else None}")
        # A theme that swaps its dot's halves (--dot-a: var(--accent)) needs flip: true on its bubble.
        for line in re.findall(r'\{\s*id:\s*"[a-z-]+".*', js):
            tid = re.search(r'id:\s*"([a-z-]+)"', line).group(1)
            tp = ROOT / "themes" / f"{tid}.css"
            if tp.is_file():
                css_flip = bool(re.search(r"--dot-a\s*:\s*var\(--accent\)", _strip_comments(read(tp))))
                if css_flip != ("flip: true" in line):
                    errs.append(f"js/themes.js {tid}: bubble flip {'flip: true' in line} != dot flip {css_flip}")
        if len(re.findall(r'\{\s*id:\s*"', js)) != len(THEMES):
            errs.append("js/themes.js THEMES entry count differs from THEMES")
    others = [ROOT / "img" / "og-card.html"] + [p for p in demo_files() if p.suffix.lower() == ".html"]
    for p in others:
        if p.is_file():
            t = read(p)
            if "themes.js" in t or 'getItem("theme")' in t:
                errs.append(f"{rel(p)}: must not load the theme script")
    for t in THEMES:
        if not (ROOT / "themes" / f"{t}.css").is_file():
            errs.append(f"themes/{t}.css missing")
    return errs


CHECKS = [check_theme_attr, check_nav, check_links, check_images, check_css,
          check_contrast, check_banned, check_case_studies, check_home, check_demo, check_windows, check_previews,
          check_resume, check_motion, check_themes, check_footer]


def selftest():
    errs = scan_banned("<!-- 10.0.0.1 -->", "fixture", ["x1", "x2", "x3", "x4", "x5"])
    if errs:
        print("PASS selftest: banned scan catches an IPv4 address inside an HTML comment")
        return 0
    print("FAIL selftest: banned scan missed an IPv4 address inside an HTML comment")
    return 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    bad = 0
    for fn in CHECKS:
        name = fn.__name__.removeprefix("check_")
        errs = fn()
        if errs:
            bad += 1
            shown = "; ".join(errs[:5]) + (f" (+{len(errs) - 5} more)" if len(errs) > 5 else "")
            print(f"FAIL {name}: {shown}")
        else:
            print(f"PASS {name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
