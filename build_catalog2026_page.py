#!/usr/bin/env python3
"""
build_catalog2026_page.py
Builds products.html (the Products page) from web_assets/catalog2026/products.json (made by
build_catalog2026_blocks.py): one section per catalogue chapter, each product
shown as its catalogue block with its item numbers, plus a search by product name or
item number and an in-page viewer (the site menu stays visible while a product is open).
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
    .search-bar { display: flex; align-items: center; gap: 0.75rem; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 0.6rem 1rem; margin-bottom: 2rem; }
    .search-bar:focus-within { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(204,68,0,0.15); }
    .search-bar svg { width: 20px; height: 20px; color: var(--text-light); flex: none; }
    .search-bar input { flex: 1; min-width: 0; border: 0; outline: 0; background: transparent; font: inherit; font-size: 1rem; padding: 0.35rem 0; color: var(--text-main); }
    .search-bar .search-status { margin: 0; min-height: 0; white-space: nowrap; }
    @media (max-width: 1024px) { .search-bar { display: none; } }   /* on phones the sidebar search sits at the top already */
    .catalogue-item > a { display: block; cursor: zoom-in; }
    .viewer { position: fixed; left: 0; right: 0; bottom: 0; top: 80px; z-index: 90; background: rgba(15,23,42,0.78); display: flex; justify-content: center; padding: 1rem; }
    .viewer[hidden] { display: none; }
    .viewer-panel { background: var(--surface); border-radius: 12px; width: 100%; max-width: 1300px; display: flex; flex-direction: column; overflow: hidden; box-shadow: 0 25px 60px rgba(0,0,0,0.35); }
    .viewer-bar { display: flex; align-items: center; flex-wrap: wrap; gap: 0.75rem 1rem; padding: 0.75rem 1rem; border-bottom: 1px solid var(--border); }
    .viewer-back { display: inline-flex; align-items: center; gap: 0.4rem; font: inherit; font-weight: 700; font-size: 0.9rem; color: var(--dark); background: var(--bg-body); border: 1px solid var(--border); border-radius: 6px; padding: 0.5rem 0.9rem; cursor: pointer; white-space: nowrap; }
    .viewer-back:hover { border-color: var(--primary); color: var(--primary); }
    .viewer-back svg { width: 16px; height: 16px; }
    .viewer-title { flex: 1; min-width: 180px; }
    .viewer-title strong { display: block; font-size: 1rem; font-weight: 800; color: var(--dark); }
    .viewer-title span { font-size: 0.8rem; color: var(--text-light); }
    .viewer-nav { display: flex; align-items: center; gap: 0.5rem; }
    .viewer-nav button { width: 38px; height: 38px; display: flex; align-items: center; justify-content: center; background: var(--surface); border: 1px solid var(--border); border-radius: 6px; cursor: pointer; color: var(--dark); }
    .viewer-nav button:hover:not(:disabled) { border-color: var(--primary); color: var(--primary); }
    .viewer-nav button:disabled { opacity: 0.35; cursor: default; }
    .viewer-nav svg { width: 18px; height: 18px; }
    .viewer-nav .btn-quote { margin: 0; }
    .viewer-body { flex: 1; overflow: auto; padding: 1rem; background: #fff; text-align: center; }
    .viewer-body img { max-width: 100%; height: auto; cursor: zoom-in; }
    .viewer-body.zoom img { max-width: none; cursor: zoom-out; }
    @media (max-width: 640px) { .viewer { padding: 0; } .viewer-panel { border-radius: 0; } .viewer-title { order: 3; flex-basis: 100%; } }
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
        '  <div class="sidebar-title">Search Products</div>',
        '  <input id="itemSearch" class="item-search" type="search" placeholder="Name or item no." autocomplete="off" aria-label="Search by product name or item number">',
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

content = ['<section class="content">',
           '  <div class="search-bar"><i data-lucide="search"></i>'
           '<input id="nameSearch" type="search" placeholder="Search by product name or item number, e.g. pliers, hole saw, CP13047" autocomplete="off" aria-label="Search by product name or item number">'
           '<span id="searchStatusTop" class="search-status"></span></div>']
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
            f'      <a href="{p["image"]}" title="View larger"><img src="{p["image"]}" alt="{html.escape(alt)}" loading="lazy" decoding="async"></a>\n'
            f'      <div class="item-meta">\n'
            f'        <div><h3>{html.escape(p["name"])}</h3><div class="item-codes">{codes}</div>{page}</div>\n'
            f'        <a class="btn-quote" href="contact.html?item={p["items"][0]}">Request Quote</a>\n'
            f'      </div>\n'
            f'    </article>')
    content.append('  </div>')
content.append('</section>')

viewer_html = """
  <div id="viewer" class="viewer" hidden role="dialog" aria-label="Product detail">
    <div class="viewer-panel">
      <div class="viewer-bar">
        <button type="button" class="viewer-back" id="viewerClose"><i data-lucide="arrow-left"></i> Back to products</button>
        <div class="viewer-title"><strong id="viewerName"></strong><span id="viewerCodes"></span></div>
        <div class="viewer-nav">
          <button type="button" id="viewerPrev" aria-label="Previous product" title="Previous product"><i data-lucide="chevron-left"></i></button>
          <button type="button" id="viewerNext" aria-label="Next product" title="Next product"><i data-lucide="chevron-right"></i></button>
          <a id="viewerQuote" class="btn-quote" href="contact.html">Request Quote</a>
        </div>
      </div>
      <div class="viewer-body" id="viewerBody"><img id="viewerImg" alt=""></div>
    </div>
  </div>
"""

script = r"""
  <script>
    (function () {
      const inputs = [document.getElementById('itemSearch'), document.getElementById('nameSearch')];
      const statuses = [document.getElementById('searchStatus'), document.getElementById('searchStatusTop')];
      const cards = [...document.querySelectorAll('.catalogue-item')];
      const chapters = [...document.querySelectorAll('.catalogue-chapter')];
      const norm = s => s.toUpperCase().replace(/[^A-Z0-9]+/g, ' ').trim();
      // each product can be found by its name or any of its item numbers; when no product name
      // matches, the chapter name counts too (so a chapter word still finds that chapter's products)
      cards.forEach(c => {
        c._codes = [...c.querySelectorAll('.item-codes code')];
        c._name = ' ' + norm(c.dataset.name) + ' ';
        c._all = c._name + norm(c.closest('.catalogue-chapter').querySelector('h2').textContent) + ' ';
      });
      const wordHit = (text, w) => text.includes(w) || (w.length > 3 && w.endsWith('ES') && text.includes(w.slice(0, -2)))
                                                   || (w.length > 3 && w.endsWith('S') && text.includes(w.slice(0, -1)));
      function run(raw) {
        const words = norm(raw).split(' ').filter(Boolean), q = words.join('');
        const byName = c => words.every(w => wordHit(c._name, w));
        const field = q && cards.some(byName) ? '_name' : '_all';
        let shown = 0, first = null;
        cards.forEach(c => {
          const hitCodes = q && /[0-9]/.test(q) ? c._codes.filter(x => x.textContent.includes(q)) : [];
          const hit = !q || hitCodes.length || words.every(w => wordHit(c[field], w));
          c.style.display = hit ? '' : 'none';
          c.classList.toggle('hit', !!q && hit);
          c._codes.forEach(x => x.classList.toggle('match', hitCodes.includes(x)));
          if (hit) { shown++; if (!first) first = c; }
        });
        chapters.forEach(ch => { ch.style.display = [...ch.querySelectorAll('.catalogue-item')].some(c => c.style.display !== 'none') ? '' : 'none'; });
        const msg = q ? (shown ? shown + ' product' + (shown > 1 ? 's' : '') + ' found' : 'No matching product') : '';
        statuses.forEach(s => { s.textContent = msg; });
        return first;
      }
      inputs.forEach(input => {
        input.addEventListener('input', () => { inputs.forEach(o => { if (o !== input) o.value = input.value; }); run(input.value); });
        input.addEventListener('keydown', e => { if (e.key === 'Enter') { const f = run(input.value); if (f) f.scrollIntoView({ behavior: 'smooth' }); } });
      });

      // a product opens inside this page, below the site menu, so the menu stays in reach
      const viewer = document.getElementById('viewer'), vBody = document.getElementById('viewerBody');
      const vImg = document.getElementById('viewerImg'), vName = document.getElementById('viewerName');
      const vCodes = document.getElementById('viewerCodes'), vQuote = document.getElementById('viewerQuote');
      const vPrev = document.getElementById('viewerPrev'), vNext = document.getElementById('viewerNext');
      const siteHeader = document.querySelector('header');
      let current = null, pushed = false;
      const visible = () => cards.filter(c => c.style.display !== 'none');
      function show(card) {
        current = card;
        const img = card.querySelector('img'), codes = card.dataset.items.split(' ');
        vImg.src = img.getAttribute('src'); vImg.alt = img.alt;
        vName.textContent = card.querySelector('h3').textContent;
        const page = card.querySelector('.item-page');
        vCodes.textContent = (codes.length > 5 ? codes.slice(0, 5).join(', ') + ' and ' + (codes.length - 5) + ' more' : codes.join(', '))
                             + (page ? ' \u00b7 ' + page.textContent : '');
        vQuote.href = 'contact.html?item=' + codes[0];
        vBody.classList.remove('zoom'); vBody.scrollTop = 0; vBody.scrollLeft = 0;
        const list = visible(), i = list.indexOf(card);
        vPrev.disabled = i <= 0; vNext.disabled = i < 0 || i >= list.length - 1;
      }
      function step(d) { const list = visible(), n = list[list.indexOf(current) + d]; if (n) show(n); }
      function place() { viewer.style.top = Math.max(0, Math.round(siteHeader.getBoundingClientRect().bottom)) + 'px'; }
      function open(card) {
        const bar = window.innerWidth - document.documentElement.clientWidth;   // keep the page from shifting when the scrollbar goes
        place(); show(card); viewer.hidden = false;
        document.documentElement.style.overflow = 'hidden'; document.body.style.paddingRight = bar ? bar + 'px' : '';
        if (!pushed) { history.pushState({ viewer: true }, ''); pushed = true; }   // the phone's Back button closes the viewer
      }
      function close(fromBackButton) {
        if (viewer.hidden) return;
        viewer.hidden = true;
        document.documentElement.style.overflow = ''; document.body.style.paddingRight = '';
        if (current) current.scrollIntoView({ block: 'center' });
        const wasPushed = pushed; pushed = false;
        if (wasPushed && !fromBackButton) history.back();
      }
      document.querySelector('.content').addEventListener('click', e => {
        const link = e.target.closest('.catalogue-item > a');
        if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
        e.preventDefault(); open(link.parentElement);
      });
      document.getElementById('viewerClose').addEventListener('click', () => close(false));
      viewer.addEventListener('click', e => { if (e.target === viewer) close(false); });
      vPrev.addEventListener('click', () => step(-1));
      vNext.addEventListener('click', () => step(1));
      vImg.addEventListener('click', () => vBody.classList.toggle('zoom'));
      window.addEventListener('popstate', () => close(true));
      window.addEventListener('resize', () => { if (!viewer.hidden) place(); });
      document.addEventListener('keydown', e => {
        if (viewer.hidden) return;
        if (e.key === 'Escape') close(false);
        else if (e.key === 'ArrowLeft') step(-1);
        else if (e.key === 'ArrowRight') step(1);
      });

      // links like products.html?item=CP13047 open on that product
      const CATEGORY_TO_CHAPTER = { sockets: 'ratchet-socket-sets', bits: 'bits-bit-sets', cabinets: 'drawer-tool-cabinets',
        pliers: 'pliers', hammers: 'hammers-axes', wrenches: 'adjustable-wrenches-spanners', screwdrivers: 'screwdrivers',
        measuring: 'measuring-tools', flashlights: 'flashlights', shifting: 'shifting-tools' };
      const params = new URLSearchParams(location.search);
      const chapter = document.getElementById(CATEGORY_TO_CHAPTER[params.get('category')] || '');
      if (chapter) {
        chapter.scrollIntoView();
        window.addEventListener('load', () => chapter.scrollIntoView());   // re-align once pictures above have loaded
      }
      const want = params.get('item') || params.get('q');
      if (want) { inputs.forEach(i => { i.value = want; }); const f = run(want); if (f) f.scrollIntoView(); }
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

  """ + footer + viewer_html + """
  <script>lucide.createIcons();</script>
""" + script + "</body>\n</html>\n")

page = re.sub(r'<li><a href="products\.html"(?: class="active")?>Products</a></li>', '<li><a href="products.html" class="active">Products</a></li>', page, count=1)
page = page.replace('<meta name="robots" content="noindex">\n  ', '')
open(OUT, "w", encoding="utf-8").write(page)
print(f"wrote {OUT}: {len(chapters)} chapters, {len(products)} products, {sum(len(p['items']) for p in products)} item numbers")

# keep the "main site" line for search engines on rebuilt pages (see site_canonical.py)
import site_canonical; site_canonical.apply()
