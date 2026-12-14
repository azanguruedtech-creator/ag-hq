#!/usr/bin/env python3
"""Builds brand-kit logo variants and regenerates out/image/ with the badge logo.
Run from ag-hq: python3 brain/brand-kit/make_assets.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "..", "azanguru", "assets", "images", "azanguru_mark_exact.png")
CREAM = (250, 243, 224); GOLD = (226, 184, 96); INK = (4, 30, 22)
F = os.path.expanduser("~/Library/Fonts/Poppins-%s.ttf")
def font(w, s): return ImageFont.truetype(F % w, s)

def make_logos():
    im = Image.open(SRC).convert("RGBA"); im = im.crop(im.getbbox())
    pad = 40
    plain = Image.new("RGBA", (im.width + 2*pad, im.height + 2*pad), (0, 0, 0, 0)); plain.paste(im, (pad, pad), im)
    plain.save(os.path.join(HERE, "logo-plain.png"))
    mono = Image.new("RGBA", plain.size, (255, 255, 255, 0)); mono.putalpha(plain.getchannel("A")); 
    w = Image.new("RGBA", plain.size, (255, 255, 255, 255)); w.putalpha(plain.getchannel("A")); w.save(os.path.join(HERE, "logo-mono-white.png"))
    badge = make_badge(520)
    badge.save(os.path.join(HERE, "logo-badge-light.png"))
    return im

def make_badge(w):
    """Cream rounded badge, logo inside with ~12% padding. Returns RGBA of width w."""
    logo = Image.open(SRC).convert("RGBA"); logo = logo.crop(logo.getbbox())
    h = int(w * 0.86); s = 4
    b = Image.new("RGBA", (w*s, h*s), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([0, 0, w*s-1, h*s-1], radius=int(h*s*0.28), fill=CREAM + (255,))
    inner_w = int(w * 0.74); r = inner_w / logo.width
    lg = logo.resize((inner_w*s, int(logo.height*r*s)), Image.LANCZOS)
    b.paste(lg, ((w*s-lg.width)//2, (h*s-lg.height)//2), lg)
    return b.resize((w, h), Image.LANCZOS)

def canvas(w, h):
    img = Image.new("RGB", (w, h)); d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h-1); d.line([(0, y), (w, y)], fill=tuple(int(a+(b-a)*t) for a, b in ((6, 3), (63, 34), (47, 26))))
    d.ellipse([780, -300, 1380, 300], outline=(60, 100, 70), width=2)
    d.ellipse([-300, h-250, 250, h+300], outline=(60, 100, 70), width=2)
    return img

def center_text(img, y, text, fnt, fill, sidecar, role="text"):
    d = ImageDraw.Draw(img); l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    x = (img.width - (r-l))//2 - l
    d.text((x, y - t), text, font=fnt, fill=fill)
    sidecar["texts"].append({"box": [x+l, y, r-l, b-t], "text": text, "fg": "#%02x%02x%02x" % fill, "bg_sample": "auto"})
    return y + (b - t)

def place_badge(img, cy, bw, sc):
    b = make_badge(bw); x = (img.width - b.width)//2; y = cy - b.height//2
    img.paste(b, (x, y), b); sc["logo"] = [x, y, b.width, b.height]; sc["logo_badge"] = True

def button(img, y, label, sc):
    d = ImageDraw.Draw(img); f = font("Bold", 52); l, t, r, b = d.textbbox((0, 0), label, font=f)
    w = r-l+112; h = 110; x = (img.width-w)//2
    d.rounded_rectangle([x, y, x+w, y+h], radius=55, fill=GOLD)
    d.text((x+56-l, y+(h-(b-t))//2-t), label, font=f, fill=INK)
    sc["texts"].append({"box": [x+56, y+30, r-l, 50], "text": label, "fg": "#%02x%02x%02x" % INK, "bg": "#%02x%02x%02x" % GOLD})
    sc["cta"] = label

def thumb(name, head, sub, cta):
    img = canvas(1080, 1920); sc = {"canvas": [1080, 1920], "texts": []}
    place_badge(img, 430, 330, sc)
    ImageDraw.Draw(img).rectangle([480, 640, 600, 645], fill=GOLD)
    y = 735
    for ln in head: y = center_text(img, y, ln, font("Bold", 100), CREAM, sc) + 28
    y += 10
    for ln in sub: y = center_text(img, y, ln, font("Light", 48), (232, 238, 224), sc) + 20
    button(img, 1500, cta, sc)
    center_text(img, 1635, "AzanGuru", font("SemiBold", 36), GOLD, sc)
    save(img, os.path.join(ROOT, "out", "image", name), sc)

def slide(n, num, head, sub, cta=None):
    img = canvas(1080, 1350); sc = {"canvas": [1080, 1350], "texts": []}
    if n in (1, 5):
        place_badge(img, 270, 260, sc); ImageDraw.Draw(img).rectangle([480, 432, 600, 436], fill=GOLD); y = 520
    else:
        y = 270; y = center_text(img, y, str(num), font("Black", 300), GOLD, sc) + 40
        ImageDraw.Draw(img).rectangle([480, 560, 600, 565], fill=GOLD); y = 630
    for ln in head: y = center_text(img, y, ln, font("Bold", 90 if n in (2, 3, 4) else 94), CREAM, sc) + 24
    y += 14
    for ln in sub: y = center_text(img, y, ln, font("Light", 46), (232, 238, 224) if n != 1 else GOLD, sc) + 18
    if cta: button(img, 700, cta, sc)
    center_text(img, 1240, "AzanGuru", font("SemiBold", 36), GOLD, sc)
    center_text(img, 1272, "%d/5" % n, font("Light", 32), (150, 185, 160), sc) if False else None
    d = ImageDraw.Draw(img); f = font("Light", 32); t = "%d/5" % n; l, tt, r, b = d.textbbox((0, 0), t, font=f)
    d.text((1010-(r-l), 1250), t, font=f, fill=(150, 185, 160))
    sc["texts"].append({"box": [1010-(r-l), 1250+tt, r-l, b-tt], "text": t, "fg": "#96b9a0"})
    save(img, os.path.join(ROOT, "out", "image", "2026-12-20-carousel", "slide-%02d.png" % n), sc)

def save(img, path, sc):
    os.makedirs(os.path.dirname(path), exist_ok=True); img.save(path)
    json.dump(sc, open(path + ".brand.json" if False else path[:-4] + ".brand.json", "w"), indent=1)

if __name__ == "__main__":
    make_logos()
    thumb("thumb-2026-12-15.png", ["Ramadan se", "pehle: Quran ki", "taiyari"], ["Ramadan ki taiyari aaj se"], "Join Course")
    thumb("thumb-2026-12-17.png", ["Read Quran: Para", "Index aur offline"], ["Para Index, bookmarks aur offline", "reading"], "Download the App")
    thumb("thumb-2026-12-21.png", ["Live Class kaise", "kaam karti hai"], ["Teacher ke saath, 2, 3 ya 5 din hafte", "mein"], "Join Course")
    slide(1, 0, ["Quran seekhne", "mein 3 aam", "rukawatein"], ["Swipe karein  >"])
    slide(2, 1, ["Waqt nahi milta"], ["Chhota, roz ka lesson, apne waqt", "par."])
    slide(3, 2, ["Sharm aati hai"], ["Ghar par, apni privacy mein", "seekhein."])
    slide(4, 3, ["Kahan se shuru", "karein"], ["Shuru se, step by step course."])
    slide(5, 0, ["Aaj shuru kijiye"], [], "Join Course")
