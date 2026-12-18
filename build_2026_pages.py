import os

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


# --- 2026 PRODUCT DATABASE ---
catalog = [
    {
        "id": "new_pump_pliers",
        "title": "NEW PUMP PLIERS",
        "image": "new_pump_pliers.png",
        "video": "new_pump_pliers.mp4",
        "desc": "Engineered with a quick-adjust push-button mechanism for rapid sizing.|Features induction-hardened asymmetric teeth for a self-locking grip on pipes and nuts.|Reduces hand fatigue during heavy-duty plumbing and HVAC applications."
    },
    {
        "id": "nail_puller",
        "title": "HEAVY-DUTY NAIL PULLER",
        "image": "nail_puller.jpg",
        "video": None,
        "desc": "Drop-forged from high-carbon steel with a rust-resistant finish.|Precision-honed, low-profile claws easily penetrate tight spaces.|High-leverage heel maximizes extraction force for demolition and framing."
    },
    {
        "id": "2in1_bit_adaptor",
        "title": "2-IN-1 BIT ADAPTOR",
        "image": "2in1_bit_adaptor.jpg",
        "video": "2in1_adaptor.mp4",
        "desc": "Impact-rated, dual-function driver accessory machined from premium S2 steel.|Quick-release locking mechanism seamlessly transitions between driving profiles.|Built specifically to withstand high-torque power tools."
    },
    {
        "id": "new_foam_gun",
        "title": "PROFESSIONAL PU FOAM GUN",
        "image": "new_foam_gun.jpg",
        "video": "new_foam_gun.mp4",
        "desc": "Designed for precision insulation and sealing.|Teflon-coated barrel and needle prevent adhesive buildup.|Ergonomic grip and micro-adjustable flow valve for ultimate expansion control and zero-waste application."
    },
    {
        "id": "knife_and_scraper",
        "title": "2-IN-1 UTILITY KNIFE & SCRAPER",
        "image": "knife_and_scraper.jpg",
        "video": "2_in_1_utility_knife_and_scrper.mp4",
        "desc": "Heavy-duty zinc-alloy frame featuring a patented dual-action mechanism.|Instantly snaps from a standard cutting blade into a rigid flat scraper.|Includes a quick-change blade release and a secure safety lock for job site versatility."
    }
]

# Add the generic numbered products
for num, ext in [('6', 'png'), ('7', 'jpg'), ('8', 'png'), ('9', 'jpeg'), ('10', 'png')]:
    catalog.append({
        "id": f"tool_{num}",
        "title": f"INDUSTRIAL TOOL MODEL {num}",
        "image": f"{num}.{ext}",
        "video": None,
        "desc": "High-performance industrial tool precision-forged for heavy-duty applications.|Engineered to withstand extreme torque and repeated job site wear.|ISO 9001 and CE compliant for global distribution."
    })

os.makedirs("new_products", exist_ok=True)

# EXACT CSS WITH PREMIUM SHOWROOM ADDITIONS
CSS_STYLES = """
  <style>
    :root { --primary: #cc4400; --primary-hover: #a33600; --dark: #050505; --text-main: #262626; --text-light: #737373; --surface: #ffffff; --bg-body: #f1f5f9; --border: #e2e8f0; --transition: all 0.3s ease; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Plus Jakarta Sans', sans-serif; background-color: var(--bg-body); color: var(--text-main); line-height: 1.6; }
    
    .top-bar { background-color: var(--dark); color: #a3a3a3; font-size: 0.85rem; padding: 0.5rem 2rem; display: flex; justify-content: flex-end; gap: 1.5rem; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100; box-shadow: 0 2px 10px rgba(0,0,0,0.05); }
    .nav-container { max-width: 1400px; margin: 0 auto; padding: 1rem 2rem; display: flex; align-items: center; justify-content: space-between; }
    .brand-logo img { display: block; }
    .main-menu { display: flex; gap: 1.5rem; list-style: none; align-items: center;}
    .main-menu a { text-decoration: none; color: var(--dark); font-weight: 700; font-size: 0.95rem; text-transform: uppercase; transition: var(--transition); padding: 0.5rem 0; }
    .main-menu a:hover, .main-menu a.active { color: var(--primary); border-bottom: 2px solid var(--primary); }
    .iso-badge { background: var(--primary); color: white !important; padding: 0.4rem 0.8rem !important; border-radius: 4px; font-size: 0.85rem !important; border: none !important; }

    .page-header { background: linear-gradient(to right, rgba(204, 68, 0, 0.9) 0%, rgba(5, 5, 5, 0.9) 100%), url('../web_assets/factory/factory_floor_2.jpg') center/cover; color: white; padding: 4rem 2rem; margin-bottom: 3rem; }
    .page-header-inner { max-width: 1400px; margin: 0 auto; }
    .page-title { font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem; }
    .breadcrumbs { color: #f1f5f9; font-size: 0.9rem; font-weight: 500; }
    .breadcrumbs a { color: white; text-decoration: none; }
    .breadcrumbs a:hover { color: #ccc; }

    .layout-grid { max-width: 1400px; margin: 0 auto 4rem; padding: 0 2rem; display: grid; grid-template-columns: 280px 1fr; gap: 2.5rem; }
    .sidebar { background: var(--surface); border-radius: 12px; border: 1px solid var(--border); padding: 1.5rem; height: fit-content; position: sticky; top: 90px; }
    .sidebar-title { font-size: 1.1rem; font-weight: 800; color: var(--dark); padding-bottom: 1rem; margin-bottom: 1rem; border-bottom: 2px solid var(--primary); }
    .cat-menu { list-style: none; }
    .cat-menu a { display: flex; align-items: center; justify-content: space-between; text-decoration: none; color: var(--text-main); font-size: 0.95rem; font-weight: 500; padding: 0.6rem 0.5rem; border-radius: 6px; transition: var(--transition); }
    .cat-menu a:hover { background: var(--bg-body); color: var(--primary); padding-left: 1rem; }

    .product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 2rem; margin-bottom: 3rem; }
    
    /* --- PREMIUM PRODUCT CARD UPGRADES --- */
    .product-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1rem; text-align: center; transition: var(--transition); display: flex; flex-direction: column; position: relative; overflow: hidden; }
    .product-card:hover { border-color: var(--primary); box-shadow: 0 10px 25px rgba(204, 68, 0, 0.15); transform: translateY(-5px); }
    
    /* The NEW 2026 Ribbon */
    .ribbon { position: absolute; top: 20px; right: -35px; background: var(--primary); color: white; padding: 5px 40px; font-size: 0.75rem; font-weight: 800; transform: rotate(45deg); box-shadow: 0 2px 4px rgba(0,0,0,0.2); z-index: 10; letter-spacing: 1px; }
    
    /* The Video Indicator */
    .video-badge { position: absolute; top: 12px; left: 12px; background: rgba(5, 5, 5, 0.8); color: white; padding: 4px 10px; border-radius: 4px; font-size: 0.75rem; font-weight: 700; display: flex; align-items: center; gap: 4px; z-index: 10; }
    
    .product-card img { width: 100%; height: 200px; object-fit: contain; margin-bottom: 1rem; border-radius: 4px; padding: 1rem; background: var(--bg-body); }
    .product-name { font-weight: 800; color: var(--dark); font-size: 1.05rem; margin-bottom: 1rem; flex-grow: 1; display: flex; align-items: center; justify-content: center;}
    .btn-rfq { display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; width: 100%; padding: 0.8rem; background: var(--bg-body); color: var(--primary); font-weight: 800; font-size: 0.95rem; text-decoration: none; border-radius: 4px; transition: var(--transition); }
    .btn-rfq:hover { background: var(--primary); color: white; }

    .detail-container { background: var(--surface); border: 1px solid var(--border); border-top: 5px solid var(--primary); border-radius: 12px; padding: 2.5rem; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }
    .back-link { display: inline-flex; align-items: center; gap: 0.5rem; color: var(--text-light); text-decoration: none; font-weight: 700; font-size: 0.95rem; margin-bottom: 2rem; transition: var(--transition); }
    .back-link:hover { color: var(--primary); }
    .detail-image { width: 100%; max-width: 550px; height: auto; object-fit: contain; display: block; margin: 0 auto 2rem auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
    .detail-title { font-size: 2rem; font-weight: 800; color: var(--dark); border-bottom: 2px solid var(--bg-body); padding-bottom: 1rem; margin-bottom: 1.5rem; }
    .detail-specs { line-height: 1.8; color: var(--text-main); font-size: 1.05rem; margin-bottom: 2.5rem; padding-left: 1.5rem; }
    .detail-specs li { margin-bottom: 0.5rem; font-weight: 500; }
    
    .btn-quote { display: inline-flex; align-items: center; gap: 0.5rem; background: var(--primary); color: white; padding: 1rem 2rem; font-weight: 800; border-radius: 6px; text-decoration: none; transition: var(--transition); font-size: 1.1rem; margin-bottom: 2rem; text-transform: uppercase; letter-spacing: 0.5px;}
    .btn-quote:hover { background: var(--primary-hover); transform: translateY(-2px); box-shadow: 0 5px 15px rgba(204, 68, 0, 0.2); }
    
    .page-nav { display: flex; justify-content: space-between; border-top: 1px solid var(--border); padding-top: 1.5rem; margin-top: 2rem; }
    .nav-btn { display: inline-flex; align-items: center; gap: 0.5rem; font-weight: 700; color: var(--dark); text-decoration: none; transition: var(--transition); }
    .nav-btn:hover { color: var(--primary); }

    footer { background: var(--dark); color: #a3a3a3; padding: 3rem 2rem; text-align: center; margin-top: auto; }
    .footer-links { display: flex; justify-content: center; gap: 1.5rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
    .footer-links a { color: white; text-decoration: none; font-weight: 600; transition: color 0.2s; }
    .footer-links a:hover { color: var(--primary); }
  </style>
"""

def get_header(active_nav):
    return f"""
  <div class="top-bar">
    <span>Tel: 0086-29-88455900</span>
    <span>Email: jack.jia@cpowertoolsco.com</span>
  </div>
  <header>
    <div class="nav-container">
      <a href="../index.html" class="brand-logo"><img src="../photos/cpowerlogo1.jpg" alt="CPower Tools" width="150"></a>
      <ul class="main-menu">
        <li><a href="../index.html">Home</a></li>
        <li><a href="../about.html">About us</a></li>
        <li><a href="../news.html">News</a></li>
        <li><a href="../products.html">Products</a></li>
        <li><a href="index.html" class="{'active' if active_nav == 'new' else ''}">New Products</a></li>
        <li><a href="../web_assets/docs/CPOWER_Catalogue_2026.pdf" target="_blank">Download</a></li>
        <li><a href="../contact.html">Contact us</a></li>
      </ul>
    </div>
  </header>
"""

footer_html = """
  <footer>
    <div class="footer-links">
      <a href="../index.html">Home</a> ｜ <a href="../about.html">About us</a> ｜ <a href="../news.html">News</a> ｜ <a href="../products.html">Products</a> ｜ <a href="index.html">New products</a> ｜ <a href="../web_assets/docs/cpower_iso_9001_certificate.pdf" target="_blank">ISO 9001 Certificate</a> ｜ <a href="../contact.html">Contact us</a>
    </div>
    <div style="font-size: 0.9rem;">Copyright &copy; 2026 CPOWER. All rights reserved.</div>
  </footer>
  <script>lucide.createIcons();</script>
"""

sidebar_html = """
    <aside class="sidebar">
      <div class="sidebar-title">CPOWER Categories</div>
      <ul class="cat-menu">
        <li><a href="../products.html">All Products <i data-lucide="chevron-right"></i></a></li>
        <li><a href="index.html" style="color:var(--primary); font-weight: 800;">2026 New Arrivals <i data-lucide="chevron-right"></i></a></li>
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
"""

gallery_cards = ""
for item in catalog:
    video_badge = '<div class="video-badge"><i data-lucide="play-circle" style="width:14px;"></i> VIDEO</div>' if item['video'] else ''
    gallery_cards += f"""
        <div class="product-card">
          <div class="ribbon">NEW 2026</div>
          {video_badge}
          <img src="../web_assets/products/{item['image']}" alt="{item['title']}" loading="lazy">
          <div class="product-name">{item['title']}</div>
          <a href="{item['id']}.html" class="btn-rfq">View Specs <i data-lucide="arrow-right" style="width: 16px;"></i></a>
        </div>
    """

gallery_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>2026 Premium Arrivals | CPOWER TOOLS</title>
  {head_tags('../', '2026 Premium Arrivals | CPOWER TOOLS', '2026 new arrivals from CPOWER Tools - pump pliers, PU foam guns, bit adaptors, nail pullers and more, available for bulk order and OEM customization.')}
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  {CSS_STYLES}
  <link rel="stylesheet" href="../web_assets/css/responsive.css?v=2">
</head>
<body>
  {get_header('new')}
  <div class="page-header">
    <div class="page-header-inner">
      <h1 class="page-title">2026 FLAGSHIP INNOVATIONS</h1>
      <div class="breadcrumbs"><a href="../index.html">Home</a> &nbsp;/&nbsp; <span>New Products</span></div>
    </div>
  </div>
  <main class="layout-grid" style="margin-top: 3rem;">
    {sidebar_html}
    <section class="content">
        <div class="product-grid">{gallery_cards}</div>
    </section>
  </main>
  {footer_html}
</body>
</html>
"""

with open("new_products/index.html", "w", encoding="utf-8") as f:
    f.write(gallery_page)

for i, item in enumerate(catalog):
    prev_item = catalog[i-1] if i > 0 else catalog[-1]
    next_item = catalog[i+1] if i < len(catalog)-1 else catalog[0]
    
    bullets = "\n".join([f"<li>{bullet.strip()}</li>" for bullet in item['desc'].split('|')])
    
    if item['video']:
        media_element = f"""
            <video class="detail-image" controls autoplay muted loop>
                <source src="../web_assets/videos/{item['video']}" type="video/mp4">
            </video>
        """
    else:
        media_element = f'<img class="detail-image" src="../web_assets/products/{item["image"]}" alt="{item["title"]}">'

    detail_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{item['title']} | CPOWER TOOLS</title>
  {head_tags('../', item['title'] + ' | CPOWER TOOLS', f"{nice_title(item['title'])} from CPOWER Tools - wholesale and OEM supply from our ISO 9001-certified factory in Xi'an, China.")}
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/lucide@0.460.0/dist/umd/lucide.min.js"></script>
  {CSS_STYLES}
  <link rel="stylesheet" href="../web_assets/css/responsive.css?v=2">
</head>
<body>
  {get_header('new')}
  <div class="page-header">
    <div class="page-header-inner">
      <h1 class="page-title">{item['title']}</h1>
      <div class="breadcrumbs">
        <a href="index.html">New Products</a> &nbsp;/&nbsp; <span>{item['title']}</span>
      </div>
    </div>
  </div>
  <main class="layout-grid" style="margin-top: 3rem;">
    {sidebar_html}
    <section class="content">
        <div class="detail-container">
            <a href="index.html" class="back-link">
                <i data-lucide="arrow-left" style="width: 18px;"></i> Back to Flagship Innovations
            </a>
            
            {media_element}
            
            <h2 class="detail-title">{item['title']}</h2>
            
            <ul class="detail-specs">
                {bullets}
            </ul>
            
            <a href="mailto:jack.jia@cpowertoolsco.com?subject=Wholesale Quote Request: {item['title']}" class="btn-quote">
                Request Bulk Quote <i data-lucide="mail" style="width: 20px;"></i>
            </a>

            <div class="page-nav">
                <a href="{prev_item['id']}.html" class="nav-btn"><i data-lucide="arrow-left"></i> Previous Tool</a>
                <a href="{next_item['id']}.html" class="nav-btn">Next Tool <i data-lucide="arrow-right"></i></a>
            </div>
        </div>
    </section>
  </main>
  {footer_html}
</body>
</html>
"""
    with open(f"new_products/{item['id']}.html", "w", encoding="utf-8") as f:
        f.write(detail_page)

print("SUCCESS: The VIP Showroom layout is live! Open 'new_products/index.html' to see the ribbons, video badges, and premium glow effects.")
# keep the "main site" line for search engines on rebuilt pages (see site_canonical.py)
import site_canonical; site_canonical.apply()
