#!/usr/bin/env python3
"""
build_catalog2026_page.py
Builds products.html (the Products page) from web_assets/catalog2026/products.json (made by
build_catalog2026_blocks.py): one section per catalogue chapter, each product
shown as its catalogue block with its item numbers, plus an item-number search.
Header, footer and styles are taken from products.html so the page matches the site.
"""
import html, json, re

SRC = "products_old.html"   # header, footer and styles are taken from this page
DATA = "web_assets/catalog2026/products.json"
OUT = "products.html"
PILOT = False  # True keeps search engines off the page (used for the pilot)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

base = open(SRC, encoding="utf-8").read()
products = json.load(open(DATA, encoding="utf-8"))

# spelling fixes for the web text (the catalogue pictures stay as printed)
CHAPTER_NAMES = {"Bits & Bits Set": "Bits & Bit Sets", "Socket & Accessary": "Sockets & Accessories",
                 "Masonry Dirlls": "Masonry Drills", "Cutiing and Grinding Disc": "Cutting and Grinding Discs",
                 "Flashlight": "Flashlights", "Drill and Hole Saw": "Drills and Hole Saws",
                 "Drawer Tool Cabinet": "Drawer Tool Cabinets",
                 "Ratchet Socket Set": "Ratchet Socket Sets", "Thread Tool": "Thread Tools",
                 "Multi Purpose Drill": "Multi-Purpose Drills", "Vise And Clamps": "Vises & Clamps",
                 "Jigsaw And Reciprocating Saw Blade": "Jigsaw & Reciprocating Saw Blades"}
WORD_FIXES = [(r"\bRACHET\b", "RATCHET"), (r"\bRAWERS\b", "DRAWERS"), (r"\bDiamound\b", "Diamond"),
              (r"\bDIRLLS\b", "DRILLS"), (r"\bDirlls\b", "Drills"), (r"\bACCESSARY\b", "ACCESSORY"),
              (r"\bLABORSAVING\b", "LABOR-SAVING"), (r"\bTITANNIUM\b", "TITANIUM"),
              (r"\bEXTENSTION\b", "EXTENSION"), (r"\bFEXIBLE\b", "FLEXIBLE"), (r"\bDrun\b", "Drum"),
              (r"\bConner\b", "Corner"), (r"\bClearn\b", "Clean"), (r"\bBunder\b", "Bender"),
              (r"\bPTEF\b", "PTFE"), (r"\bSwidish\b", "Swedish"), (r"\bPipw\b", "Pipe"),
              (r"\bDiameterst\b", "Diameters"), (r" -(?=[A-Z])", " - "),
              (r"^S Type$", "Swedish Type Pipe Wrench, S Type")]
def fix(s):
    for a, b in WORD_FIXES: s = re.sub(a, b, s)
    return s
for p_ in products:
    p_["chapter"] = CHAPTER_NAMES.get(p_["chapter"], p_["chapter"])
    p_["name"] = fix(p_["name"]) + (" (continued)" if p_.get("continued") else "")

head = base[:base.index("</head>")]
title = "Products - 2026 Catalogue | CPOWER TOOLS"
desc = "CPOWER Tools 2026 catalogue by chapter: every product with its item numbers (CP codes), specifications and packing data."
head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head)
head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + desc, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>" + title, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + desc, head)
if PILOT:
    head = head.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n  <meta name="viewport"', 1)

extra_css = """
  <style>
    .layout-grid > .sidebar { max-height: calc(100vh - 110px); overflow-y: auto; }
    @media (max-width: 1024px) { .layout-grid > .sidebar { max-height: none; } }
    .chapter-list a { display: flex; justify-content: space-between; align-items: center; text-decoration: none; color: var(--text-main); font-size: 0.95rem; font-weight: 500; padding: 0.55rem 0.5rem; border-radius: 6px; transition: var(--transition); }
    .chapter-list a:hover, .chapter-list a.active { background: var(--bg-body); color: var(--primary); }
    .chapter-list .count { font-size: 0.75rem; color: var(--text-light); font-weight: 600; }
    .item-search { width: 100%; padding: 0.7rem 0.9rem; border: 1px solid var(--border); border-radius: 8px; font: inherit; font-size: 0.95rem; margin-bottom: 0.5rem; }
    .item-search:focus { outline: 2px solid var(--primary); border-color: transparent; }
    .search-status { font-size: 0.8rem; color: var(--text-light); min-height: 1.2rem; margin-bottom: 1rem; }
    .catalogue-chapter { scroll-margin-top: 90px; margin-bottom: 3rem; }
    .chapter-head { display: flex; align-items: baseline; justify-content: space-between; border-bottom: 2px solid var(--dark); padding-bottom: 0.5rem; margin-bottom: 1.5rem; }
    .chapter-head h2 { font-size: 1.6rem; font-weight: 800; color: var(--dark); }
    .chapter-head span { font-size: 0.85rem; color: var(--text-light); }
    .catalogue-item { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 1rem; margin-bottom: 1.5rem; scroll-margin-top: 100px; transition: var(--transition); }
    .catalogue-item:hover { border-color: var(--primary); box-shadow: 0 10px 20px rgba(0,0,0,0.05); }
    .catalogue-item.hit { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(204,68,0,0.25); }
    .catalogue-item img { width: 100%; height: auto; display: block; border-radius: 6px; background: #fff; }
    .item-meta { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem; margin-top: 0.9rem; }
    .item-meta h3 { font-size: 1rem; font-weight: 800; color: var(--dark); }
    .item-codes { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.35rem; }
    .item-codes code { font-family: inherit; font-size: 0.78rem; font-weight: 700; background: var(--bg-body); border: 1px solid var(--border); border-radius: 4px; padding: 0.1rem 0.45rem; color: var(--text-main); }
    .item-codes code.match { background: var(--primary); border-color: var(--primary); color: #fff; }
    .item-page { font-size: 0.78rem; color: var(--text-light); margin-top: 0.25rem; }
    .btn-quote { display: inline-flex; align-items: center; gap: 0.4rem; background: var(--primary); color: #fff; text-decoration: none; font-weight: 700; font-size: 0.85rem; padding: 0.55rem 1rem; border-radius: 6px; white-space: nowrap; }
    .btn-quote:hover { background: var(--primary-hover); }
  </style>
"""

body_start = base.index("<body>")
header_end = base.index("</header>") + len("</header>")
top = base[body_start:header_end]

chapters = []
for p in products:
    if not chapters or chapters[-1][0] != p["chapter"]:
        chapters.append((p["chapter"], []))
    chapters[-1][1].append(p)

side = ['<aside class="sidebar">',
        '  <div class="sidebar-title">Find by Item No.</div>',
        '  <input id="itemSearch" class="item-search" type="search" placeholder="e.g. CP13047" autocomplete="off" aria-label="Search by item number or product name">',
        '  <div id="searchStatus" class="search-status"></div>',
        '  <div class="sidebar-title">Catalogue Chapters</div>',
        '  <ul class="cat-menu chapter-list">']
for name, items in chapters:
    n = sum(len(p["items"]) for p in items)
    side.append(f'    <li><a href="#{slug(name)}">{html.escape(name)} <span class="count">{n} items</span></a></li>')
side += ['  </ul>',
         '  <div class="sidebar-promo" style="margin-top:1.5rem;">',
         '    <a href="web_assets/docs/CPOWER_Catalogue_2026.pdf" target="_blank" class="btn-quote" style="width:100%;justify-content:center;">Download full catalogue (PDF)</a>',
         '  </div>',
         '</aside>']

content = ['<section class="content">']
for name, items in chapters:
    n = sum(len(p["items"]) for p in items)
    pages = [p["catalogue_page"] for p in items if p["catalogue_page"]]
    rng = f"Catalogue p.{min(pages)}–{max(pages)} · " if pages else ""
    content.append(f'  <div class="catalogue-chapter" id="{slug(name)}">')
    content.append(f'    <div class="chapter-head"><h2>{html.escape(name)}</h2><span>{rng}{n} item numbers</span></div>')
    for p in items:
        codes = " ".join(f"<code>{c}</code>" for c in p["items"])
        label = p["items"][0] if len(p["items"]) == 1 else f'{p["items"][0]}–{p["items"][-1]}'
        alt = f'{p["name"].title()} ({label}) — catalogue page'
        page = f'<div class="item-page">Catalogue page {p["catalogue_page"]}</div>' if p["catalogue_page"] else ""
        content.append(
            f'    <article class="catalogue-item" id="{p["items"][0]}" data-items="{" ".join(p["items"])}" data-name="{html.escape(p["name"].lower())}">\n'
            f'      <a href="{p["image"]}" target="_blank" title="Open full size"><img src="{p["image"]}" alt="{html.escape(alt)}" loading="lazy" decoding="async"></a>\n'
            f'      <div class="item-meta">\n'
            f'        <div><h3>{html.escape(p["name"])}</h3><div class="item-codes">{codes}</div>{page}</div>\n'
            f'        <a class="btn-quote" href="contact.html?item={p["items"][0]}">Request Quote</a>\n'
            f'      </div>\n'
            f'    </article>')
    content.append('  </div>')
content.append('</section>')

script = """
  <script>
    (function () {
      const input = document.getElementById('itemSearch');
      const status = document.getElementById('searchStatus');
      const cards = [...document.querySelectorAll('.catalogue-item')];
      const chapters = [...document.querySelectorAll('.catalogue-chapter')];
      function run(q) {
        q = q.trim().toUpperCase().replace(/\\s+/g, '');
        let shown = 0, first = null;
        cards.forEach(c => {
          const codes = [...c.querySelectorAll('.item-codes code')];
          const hitCodes = q ? codes.filter(x => x.textContent.includes(q)) : [];
          const hit = !q || hitCodes.length || c.dataset.name.toUpperCase().replace(/\\s+/g, '').includes(q);
          c.style.display = hit ? '' : 'none';
          c.classList.toggle('hit', !!q && hit);
          codes.forEach(x => x.classList.toggle('match', hitCodes.includes(x)));
          if (hit) { shown++; if (!first) first = c; }
        });
        chapters.forEach(ch => { ch.style.display = [...ch.querySelectorAll('.catalogue-item')].some(c => c.style.display !== 'none') ? '' : 'none'; });
        status.textContent = q ? (shown ? shown + ' product' + (shown > 1 ? 's' : '') + ' found' : 'No product with that item number') : '';
        return first;
      }
      input.addEventListener('input', () => run(input.value));
      input.addEventListener('keydown', e => { if (e.key === 'Enter') { const f = run(input.value); if (f) f.scrollIntoView({ behavior: 'smooth' }); } });
      // links like products.html?item=CP13047 open on that product
      const CATEGORY_TO_CHAPTER = { sockets: 'ratchet-socket-sets', bits: 'bits-bit-sets', cabinets: 'drawer-tool-cabinets',
        pliers: 'pliers', hammers: 'hammers-axes', wrenches: 'adjustable-wrenches-spanners', screwdrivers: 'screwdrivers',
        measuring: 'measuring-tools', flashlights: 'flashlights', shifting: 'shifting-tools' };
      const chapter = document.getElementById(CATEGORY_TO_CHAPTER[new URLSearchParams(location.search).get('category')] || '');
      if (chapter) {
        chapter.scrollIntoView();
        window.addEventListener('load', () => chapter.scrollIntoView());   // re-align once pictures above have loaded
      }
      const want = new URLSearchParams(location.search).get('item');
      if (want) { input.value = want; const f = run(want); if (f) f.scrollIntoView(); }
    })();
  </script>
"""

footer_start = base.index("<footer>")
footer_end = base.index("</footer>") + len("</footer>")
footer = base[footer_start:footer_end]

page = (head + extra_css + "</head>\n" + top + """

  <div class="page-header">
    <div class="page-header-inner">
      <h1 class="page-title">Products &middot; 2026 Catalogue</h1>
      <div class="breadcrumbs">
        <a href="index.html">Home</a> &nbsp;/&nbsp; <span>Products</span>
      </div>
    </div>
  </div>

  <main class="layout-grid">
""" + "\n".join("    " + l for l in side) + "\n" + "\n".join("    " + l for l in content) + """
  </main>

  """ + footer + """
  <script>lucide.createIcons();</script>
""" + script + "</body>\n</html>\n")

page = re.sub(r'<li><a href="products\.html"(?: class="active")?>Products</a></li>', '<li><a href="products.html" class="active">Products</a></li>', page, count=1)
page = page.replace('<meta name="robots" content="noindex">\n  ', '')
open(OUT, "w", encoding="utf-8").write(page)
print(f"wrote {OUT}: {len(chapters)} chapters, {len(products)} products, {sum(len(p['items']) for p in products)} item numbers")

# keep the "main site" line for search engines on rebuilt pages (see site_canonical.py)
import site_canonical; site_canonical.apply()
