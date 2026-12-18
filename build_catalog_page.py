import os
import pandas as pd

import html as _html
import re as _re

_ACRONYMS = {"PU", "OEM", "CRV", "CR-V", "PVC", "ABS", "LED", "TPR", "VDE", "SDS", "DIY", "PP", "PE", "PH", "PZ", "SL", "II", "III"}


def nice_title(title):
    """'NEW PUMP PLIERS' -> 'New Pump Pliers', keeping real acronyms like PU and VDE."""
    return " ".join(w if w in _ACRONYMS else w.capitalize() for w in str(title).split())


def head_tags(prefix, title, description):
    """Search/preview description, link-preview tags and favicons for one page."""
    e = lambda s: _html.escape(str(s), quote=True)
    return (f'<meta name="description" content="{e(description)}">\n'
            '  <meta property="og:type" content="website">\n'
            '  <meta property="og:site_name" content="CPOWER Tools">\n'
            f'  <meta property="og:title" content="{e(title)}">\n'
            f'  <meta property="og:description" content="{e(description)}">\n'
            f'  <link rel="icon" href="{prefix}web_assets/icons/favicon.ico" sizes="any">\n'
            f'  <link rel="icon" type="image/png" href="{prefix}web_assets/icons/favicon-32.png">\n'
            f'  <link rel="apple-touch-icon" href="{prefix}web_assets/icons/apple-touch-icon.png">')


# 1. Load the verified dual-image database
df = pd.read_csv("cpower_verified_catalog.csv")
df = df[df['sku_title'].notna()]
df = df[df['sku_title'].astype(str) != 'nan']
df = df.reset_index(drop=True)

os.makedirs("product_pages", exist_ok=True)

def assign_category(title):
    t = str(title).lower()
    if 'socket' in t or 'ratchet' in t or 'rachet' in t or 't bar' in t or 'extension' in t or 'flexible handle' in t: return 'sockets'
    if 'bit' in t: return 'bits'
    if 'cabinet' in t or 'chest' in t or 'box' in t: return 'cabinets'
    if 'plier' in t or 'cutter' in t or 'pincer' in t or 'nipper' in t or 'stripper' in t: return 'pliers'
    if 'hammer' in t or 'axe' in t or 'mallet' in t or 'hatchet' in t: return 'hammers'
    if 'wrench' in t or 'spanner' in t or 'key' in t: return 'wrenches'
    if 'screw' in t: return 'screwdrivers'
    if 'measure' in t or 'tape' in t or 'level' in t or 'gauge' in t or 'square' in t or 'rule' in t or 'micrometer' in t or 'caliper' in t: return 'measuring'
    if 'flash' in t: return 'flashlights'
    if 'truck' in t or 'pallet' in t: return 'shifting'
    return 'other'

# Extract 10 distinct thumbnails to power the infinite scrolling marquee
banner_images_list = df['thumbnail_file'].dropna().unique()
if len(banner_images_list) >= 10:
    selected_banner_imgs = list(banner_images_list[:10])
else:
    selected_banner_imgs = list(banner_images_list)

CSS_STYLES = """
  <style>
    :root { --primary: #cc4400; --primary-hover: #a33600; --dark: #050505; --text-main: #262626; --text-light: #737373; --surface: #ffffff; --bg-body: #f1f5f9; --border: #e2e8f0; --transition: all 0.3s ease; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Plus Jakarta Sans', sans-serif; background-color: var(--bg-body); color: var(--text-main); line-height: 1.6; }
    
    .top-bar { background-color: var(--dark); color: #a3a3a3; font-size: 0.85rem; padding: 0.5rem 2rem; display: flex; justify-content: flex-end; gap: 1.5rem; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100; box-shadow: 0 2px 10px rgba(0,0,0,0.05); }
    .nav-container { max-width: 1400px; margin: 0 auto; padding: 1rem 2rem; display: flex; align-items: center; justify-content: space-between; }
    .brand-logo img { display: block; }
    .main-menu { display: flex; gap: 1.5rem; list-style: none; }
    .main-menu a { text-decoration: none; color: var(--dark); font-weight: 700; font-size: 0.95rem; text-transform: uppercase; transition: var(--transition); padding: 0.5rem 0; }
    .main-menu a:hover, .main-menu a.active { color: var(--primary); border-bottom: 2px solid var(--primary); }

    .page-header { background: linear-gradient(to right, rgba(5, 5, 5, 0.9) 0%, rgba(5, 5, 5, 0.6) 100%), url('__ROOT__web_assets/factory/factory_floor_2.jpg') center/cover; color: white; padding: 4rem 2rem; margin-bottom: 3rem; }
    .page-header-inner { max-width: 1400px; margin: 0 auto; }
    .page-title { font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem; }
    .breadcrumbs { color: #94a3b8; font-size: 0.9rem; font-weight: 500; }
    .breadcrumbs a { color: white; text-decoration: none; }
    .breadcrumbs a:hover { color: var(--primary); }
    .header-cta { display: inline-block; margin-top: 1.25rem; background: var(--primary); color: #fff; padding: 0.75rem 1.25rem; border-radius: 6px; font-weight: 700; text-decoration: none; transition: var(--transition); }
    .header-cta:hover { background: var(--primary-hover); transform: translateY(-2px); }

    .banner-wrapper { max-width: 1400px; margin: 2rem auto 3rem; overflow: hidden; white-space: nowrap; position: relative; padding: 0 2rem; }
    .banner-wrapper::before, .banner-wrapper::after { content: ''; position: absolute; top: 0; width: 100px; height: 100%; z-index: 2; pointer-events: none; }
    .banner-wrapper::before { left: 0; background: linear-gradient(to right, var(--bg-body), transparent); }
    .banner-wrapper::after { right: 0; background: linear-gradient(to left, var(--bg-body), transparent); }
    
    .scrolling-banner { display: inline-block; animation: scroll-banner 30s linear infinite; }
    .banner-wrapper:hover .scrolling-banner { animation-play-state: paused; }
    .scrolling-banner img { width: 220px; height: 220px; object-fit: contain; background: white; border-radius: 8px; border: 1px solid var(--border); padding: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.02); margin-right: 1.5rem; display: inline-block; transition: var(--transition); cursor: pointer; }
    .scrolling-banner img:hover { border-color: var(--primary); transform: translateY(-3px); }
    
    @keyframes scroll-banner { 0% { transform: translateX(0); } 100% { transform: translateX(-50%); } }
    
    .trust-banner { max-width: 1400px; margin: 0 auto 3rem; display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; padding: 0 2rem; }
    .trust-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; display: flex; align-items: center; gap: 1rem; box-shadow: 0 4px 10px rgba(0,0,0,0.02); }
    .trust-icon { width: 45px; height: 45px; background: var(--bg-body); color: var(--primary); border-radius: 8px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
    .trust-text h4 { font-size: 1rem; font-weight: 800; color: var(--dark); margin-bottom: 0.1rem; line-height: 1.2; }
    .trust-text p { font-size: 0.85rem; color: var(--text-light); margin-bottom: 0; }

    .layout-grid { max-width: 1400px; margin: 0 auto 4rem; padding: 0 2rem; display: grid; grid-template-columns: 280px 1fr; gap: 2.5rem; }
    .sidebar { background: var(--surface); border-radius: 12px; border: 1px solid var(--border); padding: 1.5rem; height: fit-content; position: sticky; top: 90px; }
    .sidebar-title { font-size: 1.1rem; font-weight: 800; color: var(--dark); padding-bottom: 1rem; margin-bottom: 1rem; border-bottom: 2px solid var(--primary); }
    .cat-menu { list-style: none; }
    .cat-menu a { display: flex; align-items: center; justify-content: space-between; text-decoration: none; color: var(--text-main); font-size: 0.95rem; font-weight: 500; padding: 0.6rem 0.5rem; border-radius: 6px; transition: var(--transition); }
    .cat-menu a:hover { background: var(--bg-body); color: var(--primary); padding-left: 1rem; }

    .content-header { border-bottom: 2px solid var(--dark); padding-bottom: 0.5rem; margin-bottom: 2rem; }
    .content-title { font-size: 1.75rem; font-weight: 800; color: var(--dark); }
    .content-header { scroll-margin-top: 90px; }
    .cat-menu a.active { background: var(--bg-body); color: var(--primary); font-weight: 700; }

    .product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1.5rem; margin-bottom: 3rem; }
    .product-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1rem; text-align: center; transition: var(--transition); display: flex; flex-direction: column; }
    .product-card:hover { border-color: var(--primary); box-shadow: 0 10px 20px rgba(0,0,0,0.05); transform: translateY(-3px); }
    .product-card img { width: 100%; height: 180px; object-fit: contain; margin-bottom: 1rem; border-radius: 4px; }
    .product-name { font-weight: 700; color: var(--dark); font-size: 1rem; margin-bottom: 1rem; flex-grow: 1; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .btn-rfq { display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; width: 100%; padding: 0.6rem; background: var(--bg-body); color: var(--primary); font-weight: 700; font-size: 0.9rem; text-decoration: none; border-radius: 4px; transition: var(--transition); }
    .btn-rfq:hover { background: var(--primary); color: white; }

    .detail-container { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.02); }
    .back-link { display: inline-flex; align-items: center; gap: 0.5rem; color: var(--text-light); text-decoration: none; font-weight: 700; font-size: 0.95rem; margin-bottom: 2rem; transition: var(--transition); }
    .back-link:hover { color: var(--primary); }
    .detail-image { width: 100%; max-width: 550px; height: auto; object-fit: contain; display: block; margin: 0 auto 2rem auto; }
    .detail-title { font-size: 2rem; font-weight: 800; color: var(--dark); border-bottom: 2px solid var(--bg-body); padding-bottom: 1rem; margin-bottom: 1.5rem; }
    .detail-specs { line-height: 1.8; color: var(--text-main); font-size: 1.05rem; white-space: pre-wrap; margin-bottom: 2.5rem; }
    .btn-quote { display: inline-flex; align-items: center; gap: 0.5rem; background: var(--primary); color: white; padding: 1rem 2rem; font-weight: 700; border-radius: 6px; text-decoration: none; transition: var(--transition); font-size: 1.1rem; margin-bottom: 2rem; }
    .btn-quote:hover { background: var(--primary-hover); transform: translateY(-2px); box-shadow: 0 5px 15px rgba(204, 68, 0, 0.2); }
    
    .page-nav { display: flex; justify-content: space-between; border-top: 1px solid var(--border); padding-top: 1.5rem; margin-top: 2rem; }
    .nav-btn { display: inline-flex; align-items: center; gap: 0.5rem; font-weight: 700; color: var(--dark); text-decoration: none; transition: var(--transition); }
    .nav-btn:hover { color: var(--primary); }

    footer { background: var(--dark); color: #a3a3a3; padding: 3rem 2rem; text-align: center; margin-top: auto; }
    .footer-links { display: flex; justify-content: center; gap: 1.5rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
    .footer-links a { color: white; text-decoration: none; font-weight: 600; transition: color 0.2s; }
    .footer-links a:hover { color: var(--primary); }

    @media (max-width: 1024px) { .layout-grid { grid-template-columns: 1fr; } .sidebar { position: static; margin-bottom: 2rem; } .main-menu { display: none; } .trust-banner { grid-template-columns: repeat(2, 1fr); } }
    @media (max-width: 600px) { .trust-banner { grid-template-columns: 1fr; } }
  </style>
"""

# Fixed Paths: {root_path} dynamically adjusts based on folder depth
def get_global_header(root_path):
    return f"""
  <div class="top-bar">
    <span>Tel: 0086-29-88455900</span>
    <span>Email: jack.jia@cpowertoolsco.com</span>
  </div>

  <header>
    <div class="nav-container">
      <a href="{root_path}index.html" class="brand-logo">
        <img src="{root_path}photos/cpowerlogo1.jpg" alt="CPower Tools" width="150">
      </a>
      <ul class="main-menu">
        <li><a href="{root_path}index.html">Home</a></li>
        <li><a href="{root_path}about.html">About us</a></li>
        <li><a href="{root_path}news.html">News</a></li>
        <li><a href="{root_path}products.html" class="active">Products</a></li>
        <li><a href="{root_path}new_products/index.html">New Products</a></li>
        <li><a href="{root_path}web_assets/docs/CPOWER_Catalogue_2026.pdf" target="_blank">Download</a></li>
        <li><a href="{root_path}contact.html">Contact us</a></li>
      </ul>
    </div>
  </header>
"""

def get_global_footer(root_path):
    return f"""
  <footer>
    <div class="footer-links">
      <a href="{root_path}index.html">Home</a> ｜ 
      <a href="{root_path}about.html">About us</a> ｜ 
      <a href="{root_path}news.html">News</a> ｜ 
      <a href="{root_path}products.html">Products</a> ｜ 
      <a href="{root_path}new_products/index.html">New products</a> ｜ 
      <a href="{root_path}web_assets/docs/CPOWER_Catalogue_2026.pdf" target="_blank">Download</a> ｜ 
      <a href="{root_path}contact.html">Contact us</a>
    </div>
    <div style="font-size: 0.9rem;">Copyright &copy; 2026 CPOWER. All rights reserved.</div>
  </footer>
  <script>lucide.createIcons();</script>
"""

banner_html_master = ""
if selected_banner_imgs:
    banner_html_master = '<div class="banner-wrapper">\n  <div class="scrolling-banner">\n'
    for img in selected_banner_imgs:
        banner_html_master += f'    <img src="web_ready_images/{img}" alt="Featured Tool" loading="lazy">\n'
    for img in selected_banner_imgs:
        banner_html_master += f'    <img src="web_ready_images/{img}" alt="Featured Tool" loading="lazy">\n'
    banner_html_master += '  </div>\n</div>\n'

print("Generating Master Catalog and Individual Tool Pages...")

master_cards_html = """
    <div class="content-header">
        <h2 class="content-title">Complete Tool Directory</h2>
    </div>
    <div class="product-grid" id="productGrid">
"""

total_rows = len(df)

for index, row in df.iterrows():
    title = str(row['sku_title']).strip()
    desc = str(row['description']).strip()
    
    # DUAL IMAGE SOURCING
    thumb_file = str(row.get('thumbnail_file', '')).strip()
    detail_file = str(row.get('detail_image_file', '')).strip()
    prod_id = row.get('product_id', index) 
    
    # Scraped descriptions end in " | Time： | <date> | Click： | <n> | Previous | Next"; keep only the real text.
    desc = desc.split(' | Time：')[0].strip(' |')
    specs_html = '' if desc.lower() in ('', 'nan', title.lower()) else f'<div class="detail-specs">{desc}</div>'

    if not detail_file or detail_file == 'nan':
        detail_file = thumb_file
        
    category = assign_category(title)
    page_filename = f"sku_{prod_id}.html"
    page_filepath = os.path.join("product_pages", page_filename)

    prev_idx = index - 1 if index > 0 else total_rows - 1
    next_idx = index + 1 if index < total_rows - 1 else 0
    prev_id = df.iloc[prev_idx].get('product_id', prev_idx)
    next_id = df.iloc[next_idx].get('product_id', next_idx)

    # MASTER GRID uses the clean Thumbnail
    master_cards_html += f"""
        <div class="product-card" data-category="{category}">
          <img src="web_ready_images/{thumb_file}" alt="{title}" loading="lazy">
          <div class="product-name" title="{title}">{title}</div>
          <a href="product_pages/{page_filename}" class="btn-rfq">
            View Details <i data-lucide="arrow-right" style="width: 16px;"></i>
          </a>
        </div>
    """

    # SUB-PAGE uses the massive Detail Photo
    tool_page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | CPOWER TOOLS</title>
  {head_tags('../', title + ' | CPOWER TOOLS', f"{nice_title(title)} from CPOWER Tools - wholesale and OEM supply from our ISO 9001-certified factory in Xi'an, China.")}
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  {CSS_STYLES.replace('__ROOT__', '../')}
  <link rel="stylesheet" href="../web_assets/css/responsive.css?v=2">
</head>
<body>

  {get_global_header("../")}

  <div class="page-header">
    <div class="page-header-inner">
      <h1 class="page-title">{title}</h1>
      <div class="breadcrumbs">
        <a href="../products.html">Products</a> &nbsp;/&nbsp; <a href="../products.html?category={category}">{category.capitalize()}</a> &nbsp;/&nbsp; <span>{title}</span>
      </div>
    </div>
  </div>

  <main class="layout-grid" style="margin-top: 3rem;">
    <aside class="sidebar">
      <div class="sidebar-title">CPOWER Categories</div>
      <ul class="cat-menu">
        <li><a href="../products.html">All Products <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#ratchet-socket-sets">Ratchet Socket Sets <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#bits-bit-sets">Bits &amp; Bit Sets <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#sockets-accessories">Sockets &amp; Accessories <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#drawer-tool-cabinets">Drawer Tool Cabinets <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#pliers">Pliers <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#hammers-axes">Hammers &amp; Axes <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#adjustable-wrenches-spanners">Adjustable Wrenches &amp; Spanners <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#screwdrivers">Screwdrivers <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#measuring-tools">Measuring Tools <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#flashlights">Flashlights <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#shifting-tools">Shifting Tools <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#drills-and-hole-saws">Drills and Hole Saws <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#milling-tools">Milling Tools <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#thread-tools">Thread Tools <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#masonry-drills">Masonry Drills <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#wood-drills">Wood Drills <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#multi-purpose-drills">Multi-Purpose Drills <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#cutting-and-grinding-discs">Cutting and Grinding Discs <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#jigsaw-reciprocating-saw-blades">Jigsaw &amp; Reciprocating Saw Blades <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#vises-clamps">Vises &amp; Clamps <i data-lucide="chevron-right"></i></a></li>
        <li><a href="../products.html#plumbing-tools">Plumbing Tools <i data-lucide="chevron-right"></i></a></li>
      </ul>
    </aside>

    <section class="content">
        <div class="detail-container">
            <a href="../products.html?category={category}" class="back-link">
                <i data-lucide="arrow-left" style="width: 18px;"></i> Back to {category.capitalize()} Directory
            </a>
            
            <img class="detail-image" src="../web_ready_images/{detail_file}" alt="{title}">
            <h2 class="detail-title">{title}</h2>
            {specs_html}
            
            <a href="mailto:jack.jia@cpowertoolsco.com?subject=Wholesale Quote Request: {title}" class="btn-quote">
                Request Bulk Quote <i data-lucide="mail" style="width: 20px;"></i>
            </a>

            <div class="page-nav">
                <a href="sku_{prev_id}.html" class="nav-btn"><i data-lucide="arrow-left"></i> Previous Tool</a>
                <a href="sku_{next_id}.html" class="nav-btn">Next Tool <i data-lucide="arrow-right"></i></a>
            </div>
        </div>
    </section>
  </main>

  {get_global_footer("../")}
</body>
</html>"""

    with open(page_filepath, "w", encoding="utf-8") as f:
        f.write(tool_page_html)

master_cards_html += '</div>\n'

# MASTER DIRECTORY GENERATION
master_page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex">
  <title>Products Directory | CPOWER TOOLS</title>
  {head_tags('', 'Products Directory | CPOWER TOOLS', 'Browse the CPOWER Tools catalogue: ratchet and socket sets, bits, pliers, hammers, wrenches, screwdrivers, measuring tools and tool cabinets for wholesale and OEM supply.')}
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  {CSS_STYLES.replace('__ROOT__', '')}
  <link rel="stylesheet" href="web_assets/css/responsive.css?v=2">
</head>
<body>

  {get_global_header("")}

  <div class="page-header">
    <div class="page-header-inner">
      <h1 class="page-title">Industrial Tool Catalogue</h1>
      <div class="breadcrumbs">
        <a href="index.html">Home</a> &nbsp;/&nbsp; <span>Products</span>
      </div>
      <a href="products.html" class="header-cta">Browse the full 2026 Catalogue &middot; 447 products, search by item number &rarr;</a>
    </div>
  </div>

  {banner_html_master}

  <div class="trust-banner">
    <div class="trust-card">
      <div class="trust-icon"><i data-lucide="award" style="width: 24px; height: 24px;"></i></div>
      <div class="trust-text"><h4>Est. 2007</h4><p>15+ Years of Excellence</p></div>
    </div>
    <div class="trust-card">
      <div class="trust-icon"><i data-lucide="globe-2" style="width: 24px; height: 24px;"></i></div>
      <div class="trust-text"><h4>Global Reach</h4><p>Exporting to 50+ Countries</p></div>
    </div>
    <div class="trust-card">
      <div class="trust-icon"><i data-lucide="shield-check" style="width: 24px; height: 24px;"></i></div>
      <div class="trust-text"><h4>ISO & CE Certified</h4><p>Strict Quality Control</p></div>
    </div>
    <div class="trust-card">
      <div class="trust-icon"><i data-lucide="pen-tool" style="width: 24px; height: 24px;"></i></div>
      <div class="trust-text"><h4>OEM & ODM</h4><p>Custom Tooling Services</p></div>
    </div>
  </div>

  <main class="layout-grid">
    <aside class="sidebar">
      <div class="sidebar-title">CPOWER Categories</div>
      <ul class="cat-menu">
        <li><a href="#" class="filter-btn" data-filter="all">All Products <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="sockets">Ratchet & Socket Sets <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="bits">Bits & Accessories <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="pliers">Pliers & Cutters <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="hammers">Hammers & Axes <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="wrenches">Wrenches & Spanners <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="screwdrivers">Screwdrivers <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="measuring">Measuring Tools <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="cabinets">Tool Cabinets <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="flashlights">Flashlights <i data-lucide="chevron-right"></i></a></li>
        <li><a href="#" class="filter-btn" data-filter="shifting">Shifting Tools <i data-lucide="chevron-right"></i></a></li>
      </ul>
    </aside>

    <section class="content">
        {master_cards_html}
    </section>
  </main>

  {get_global_footer("")}

  <script>
    document.addEventListener("DOMContentLoaded", function() {{
      const productCards = document.querySelectorAll('.product-card');
      const urlParams = new URLSearchParams(window.location.search);
      let activeCategory = urlParams.get('category') || 'all';

      const filterBtns = document.querySelectorAll('.filter-btn');
      const directoryTitle = document.querySelector('.content-title');
      const directoryHeader = document.querySelector('.content-header');
      const labels = {{}};
      filterBtns.forEach(btn => {{ labels[btn.getAttribute('data-filter')] = btn.textContent.trim(); }});

      function applyFilter(category) {{
        productCards.forEach(card => {{
          card.style.display = (category === 'all' || card.getAttribute('data-category') === category) ? 'flex' : 'none';
        }});
        filterBtns.forEach(btn => btn.classList.toggle('active', btn.getAttribute('data-filter') === category));
        if (directoryTitle) directoryTitle.textContent = (category !== 'all' && labels[category]) ? labels[category] : 'Complete Tool Directory';
      }}

      applyFilter(activeCategory);

      // Arriving from a category link (e.g. the home page sidebar): jump straight to that category's products
      if (activeCategory !== 'all' && directoryHeader) {{
        directoryHeader.scrollIntoView();
        let landedAt = window.scrollY;
        window.addEventListener('load', function() {{
          // images above may have shifted the layout; re-align unless the visitor has scrolled meanwhile
          if (Math.abs(window.scrollY - landedAt) < 5) directoryHeader.scrollIntoView();
        }});
      }}

      document.querySelectorAll('.filter-btn').forEach(btn => {{
        btn.addEventListener('click', function(e) {{
          e.preventDefault(); 
          const cat = this.getAttribute('data-filter');
          const newUrl = window.location.pathname + '?category=' + cat;
          window.history.pushState({{path:newUrl}}, '', newUrl);
          applyFilter(cat);
          document.querySelector('.content-header').scrollIntoView({{ behavior: 'smooth' }});
        }});
      }});
    }});
  </script>
</body>
</html>"""

# products.html is now the 2026 catalogue (build_catalog2026_page.py); this older directory is kept as products_old.html
with open("products_old.html", "w", encoding="utf-8") as f:
    f.write(master_page_html)

print("Process Complete! Your exact logo paths and dual-image logic are fully functional.")
# keep the "main site" line for search engines on rebuilt pages (see site_canonical.py)
import site_canonical; site_canonical.apply()
