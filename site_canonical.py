#!/usr/bin/env python3
"""
site_canonical.py
Adds <link rel="canonical" href="https://cpower-global.com/..."> to every page.

The same pages are also served on the old address (cpowerco.com). The canonical
line tells search engines that cpower-global.com is the main copy, so the two
addresses do not compete. Safe to run again: it updates the line in place.
The build_*.py scripts call apply() after writing their pages.
"""
import glob, os, re

MAIN = "https://cpower-global.com/"
SKIP = {"mapping_dashboard.html", "catalogue2026.html", "products_old.html"}   # internal tool / pages that point elsewhere already
LINE = re.compile(r'[ \t]*<link rel="canonical" href="[^"]*">\r?\n')

def apply(root="."):
    changed = 0
    pages = glob.glob(os.path.join(root, "*.html")) + glob.glob(os.path.join(root, "new_products", "*.html")) + \
            glob.glob(os.path.join(root, "product_pages", "*.html"))
    for path in pages:
        rel = os.path.relpath(path, root).replace("\\", "/")
        if os.path.basename(rel) in SKIP: continue
        text = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in text else "\n"
        url = MAIN + ("" if rel == "index.html" else rel)
        new = LINE.sub("", text)
        m = re.search(r"</title>\r?\n", new)
        if not m: continue
        new = new[:m.end()] + f'  <link rel="canonical" href="{url}">{nl}' + new[m.end():]
        if new != text:
            open(path, "w", encoding="utf-8", newline="").write(new); changed += 1
    return changed

if __name__ == "__main__":
    print("canonical line added or updated on", apply(), "pages")
