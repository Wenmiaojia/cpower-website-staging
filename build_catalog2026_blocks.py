#!/usr/bin/env python3
"""
build_catalog2026_blocks.py
Cuts each product block out of the 2026 catalogue PDF as an image and keeps
its item numbers (CPxxxxx), so the website can show catalogue products as-is.

Layout of CATALOGUE 2026.pdf: each PDF page is a spread of two catalogue pages.
- Chapter names sit in the top bar (24pt); printed page numbers at the bottom.
- Product titles are bold 18pt (sometimes two lines). Hand tools (first half)
  have one column of products per catalogue page; power-tool accessories
  (second half) have two columns per page, and a column without a title
  continues the product before it.
- Shifting Tools have no titles: a large "■ CP19001" label marks each product,
  and one product can fill a whole spread.
A block runs from its title down to the next title in the same column.

Usage: python build_catalog2026_blocks.py [--chapters "Drawer Tool Cabinet,Pliers"]
Writes web_assets/catalog2026/*.jpg and web_assets/catalog2026/products.json
"""
import argparse, json, os, re
import pymupdf

PDF = "web_assets/docs/CPOWER_Catalogue_2026.pdf"
OUT_DIR = "web_assets/catalog2026"
SKU = re.compile(r"\b(?:CP1\d{4}|CP3\d{5})\b")
TOP_BAR, BOTTOM = 60, 800          # header bar height / page-number band (points)
DPI, MAX_W = 150, 1100
# products whose name is only in a picture
NAMES = {"CP19001": "HAND PALLET TRUCK", "CP19002": "HAND PALLET TRUCK LIGHT-DUTY",
         "CP19003": "PALLET TRUCK WITH SCALE", "CP19004": "STAINLESS STEEL PALLET TRUCK",
         "CP19005": "GALVANIZED PALLET TRUCK"}

def expand(label):
    """'CP13016 CP13017' as written in 'CP13016-CP13017' -> every number in between"""
    found = SKU.findall(label)
    if len(found) == 2 and len(found[0]) == len(found[1]):
        a, b = int(found[0][2:]), int(found[1][2:])
        if 0 <= b - a <= 200:
            w = len(found[0]) - 2
            return [f"CP{n:0{w}d}" for n in range(a, b + 1)]
    return found

def spans(page):
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    yield s

def titles_in(inside):
    """bold 18pt headings (pieces on one line joined, two-line headings merged) or big 'CPxxxxx' labels"""
    cand = sorted((s for s in inside if TOP_BAR < s["bbox"][1] < BOTTOM and (
                    ("Bold" in s["font"] and 17 <= s["size"] <= 19)
                    or (s["size"] >= 20 and SKU.fullmatch(s["text"].strip())))),
                  key=lambda s: (s["bbox"][1], s["bbox"][0]))
    # some pages carry a second text layer repeating part of a heading on top of it
    # ("Tile Drill Hex Shank" over "Diamound Tile Drill Hex Shank"): drop a piece that lies inside a longer one
    cand = [s for s in cand if not any(o is not s and abs(o["bbox"][1] - s["bbox"][1]) < 3
                                       and o["bbox"][0] <= s["bbox"][0] + 2 and o["bbox"][2] >= s["bbox"][2] - 2
                                       and len(o["text"].strip()) > len(s["text"].strip()) for o in cand)]
    lines = []                                   # join pieces of one line (pieces touch; columns are further apart)
    for s in cand:
        l = lines[-1] if lines else None
        if l and abs(s["bbox"][1] - l["y"]) < 3 and -2 <= s["bbox"][0] - l["x1"] < 10:
            gap = s["bbox"][0] - l["x1"]          # a visible gap means a space; touching pieces are one word
            l["text"] += (" " if gap > 2 else "") + s["text"]
            l["x1"] = s["bbox"][2]; l["y1"] = max(l["y1"], s["bbox"][3])
        else:
            lines.append({"text": s["text"], "x0": s["bbox"][0], "x1": s["bbox"][2], "y": s["bbox"][1], "y1": s["bbox"][3]})
    for l in lines: l["text"] = " ".join(l["text"].split())
    lines = [l for l in lines if SKU.fullmatch(l["text"]) or (re.search(r"[A-Za-z]{3}", l["text"]) and not l["text"][0].islower())]
    # some pages carry a duplicate text layer with fragments of a heading ("Steel G Clam" inside
    # "Forged Steel G Clamp"): drop a line that sits inside a longer line with the same text
    squash = lambda s: s.replace(" ", "").lower()
    lines = [l for l in lines if not any(o is not l and abs(o["y"] - l["y"]) < 3 and o["x0"] - 2 <= l["x0"]
                                         and l["x1"] <= o["x1"] + 30 and len(o["text"]) > len(l["text"])
                                         and squash(l["text"]) in squash(o["text"]) for o in lines)]
    lines.sort(key=lambda l: (round(l["x0"] / 40), l["y"]))
    heads = []
    for l in lines:
        h = heads[-1] if heads else None
        if h and abs(l["x0"] - h[0]["x0"]) < 40 and 0 < l["y"] - h[-1]["y"] < 30:
            h.append(l)
        else:
            heads.append([l])
    return heads

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", default="")
    args = ap.parse_args()
    wanted = {c.strip().lower() for c in args.chapters.split(",") if c.strip()}
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = pymupdf.open(PDF)
    products, problems = [], []
    state = {"chapter": None}

    def add(page, pno, clip, name, label_skus, body_skus, pnum, continued=False):
        skus = sorted(set(body_skus))
        rng = expand(" ".join(label_skus)) if len(label_skus) == 2 else label_skus
        note = ""
        if rng:
            outside = [s for s in skus if s not in rng]
            missing = [s for s in rng if s not in skus]
            if not skus:
                skus = sorted(rng)                       # number only in the heading
            elif outside and len(outside) == len(missing):
                note = f"table says {', '.join(outside)}, heading says {', '.join(missing)}: used heading"
                skus = sorted((set(skus) - set(outside)) | set(missing))
            elif missing and not outside and len(rng) <= 10:
                skus = sorted(rng)                       # short range, not all printed in the table
            elif outside and len(rng) == 1:
                note = f"heading {rng[0]} vs table {', '.join(skus)}"
        if not skus:
            return
        if note:
            problems.append(f"p{pnum} {name}: {note}")
        name = NAMES.get(skus[0], name)
        used = {p["image"].rsplit("/", 1)[-1] for p in products}
        fname = f"{skus[0]}.jpg" if f"{skus[0]}.jpg" not in used else f"{skus[0]}_{len(products)}.jpg"
        pix = page.get_pixmap(dpi=DPI, clip=clip)
        if pix.width > MAX_W:
            pix = page.get_pixmap(dpi=int(DPI * MAX_W / pix.width), clip=clip)
        pix.save(os.path.join(OUT_DIR, fname), jpg_quality=82)
        products.append({"chapter": state["chapter"], "name": name, "items": skus, "continued": continued,
                         "image": f"{OUT_DIR}/{fname}", "pdf_page": pno,
                         "catalogue_page": int(pnum) if str(pnum).isdigit() else None})

    for pno, page in enumerate(doc, start=1):
        W = page.rect.width; mid = W / 2
        ss = list(spans(page))
        halves = []
        for x0, x1 in ((0, mid), (mid, W)):
            inside = [s for s in ss if x0 <= s["bbox"][0] < x1]
            heads = [s["text"].strip() for s in inside if s["size"] >= 23 and s["bbox"][1] < TOP_BAR]
            pn = [re.match(r"\d{1,3}", s["text"].strip()).group() for s in inside
                  if s["bbox"][1] > BOTTOM and s["text"].strip()[:1].isdigit()]
            halves.append((x0, x1, inside, heads, pn[0] if pn else "?"))
        all_heads = [titles_in(h[2]) for h in halves]
        flat = [t for hs in all_heads for t in hs]
        # a single big "CPxxxxx" label on the spread: that product fills the whole spread
        if len(flat) == 1 and SKU.fullmatch(flat[0][0]["text"]):
            if halves[0][3]: state["chapter"] = halves[0][3][0]
            if not wanted or state["chapter"].lower() in wanted:
                sku = flat[0][0]["text"]
                add(page, pno, pymupdf.Rect(4, TOP_BAR, W - 4, BOTTOM), sku, [sku], [sku], halves[0][4])
            continue
        for (x0, x1, inside, heads, pnum), hs in zip(halves, all_heads):
            if heads: state["chapter"] = heads[0]
            chapter = state["chapter"]
            if chapter is None or (wanted and chapter.lower() not in wanted): continue
            # columns start where headings start; a wide gap before the first one is a column without a heading
            cols = []
            for s in sorted({round(h[0]["x0"]) for h in hs}):
                if not cols or s - cols[-1] > 40: cols.append(s)
            edges = [max(x0 + 4, c - 12) for c in cols] or [x0 + 4]
            if edges[0] - x0 > 120:
                edges = [x0 + 4] + edges
            edges.append(x1 - 4)
            for ci in range(len(edges) - 1):
                cx0, cx1 = edges[ci], edges[ci + 1]
                ch = sorted((h for h in hs if cx0 - 2 <= h[0]["x0"] < cx1), key=lambda h: h[0]["y"])
                # the part of a column above its first heading (or a column with none) continues the previous product
                first_top = ch[0][0]["y"] - 8 if ch else BOTTOM
                if first_top - TOP_BAR > 40:
                    clip = pymupdf.Rect(cx0, TOP_BAR, cx1, first_top)
                    body = SKU.findall(page.get_text("text", clip=clip))
                    if body:
                        prev = products[-1]["name"] if products else chapter
                        add(page, pno, clip, prev, [], body, pnum, continued=True)
                for i, h in enumerate(ch):
                    top = h[0]["y"] - 8
                    bottom = ch[i + 1][0]["y"] - 8 if i + 1 < len(ch) else BOTTOM
                    clip = pymupdf.Rect(cx0, top, cx1, bottom)
                    name = " ".join(l["text"] for l in h)
                    head_bottom = h[-1]["y1"]
                    label = SKU.findall(page.get_text("text", clip=pymupdf.Rect(cx0, top, cx1, head_bottom + 8)))
                    body = SKU.findall(page.get_text("text", clip=pymupdf.Rect(cx0, head_bottom + 6, cx1, bottom)))
                    add(page, pno, clip, name, label, body, pnum)

    titled = {s for p in products if not p["continued"] for s in p["items"]}
    kept = []
    for p in products:
        if p["continued"]:
            p["items"] = [s for s in p["items"] if s not in titled]
            if not p["items"]:
                os.remove(p["image"]); continue
        kept.append(p)
    products[:] = kept
    with open(os.path.join(OUT_DIR, "products.json"), "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=1)
    print(f"{len(products)} products, {sum(len(p['items']) for p in products)} item numbers")
    for p in products:
        print(f"  p{p['catalogue_page'] or 0:>3} {p['chapter'][:20]:20} {p['name'][:40]:40} {p['items'][0]}..{p['items'][-1]} ({len(p['items'])}){' cont.' if p['continued'] else ''}")
    if problems:
        print("CHECK IN CATALOGUE:"); [print("  " + x) for x in problems]

if __name__ == "__main__":
    main()
