#!/usr/bin/env python3
"""AzanGuru brand check. Usage: brand_check.py <image|video> [...]   |   --selftest
Exit code 1 if any FAIL. Optional sidecar <file-without-ext>.brand.json:
 {"canvas":[w,h],"logo":[x,y,w,h],"texts":[{"box":[x,y,w,h],"text":"..","fg":"#hex","bg":"#hex(optional)"}],"cta":"Join Course"}
Logo is found automatically by its gold half (works without a sidecar)."""
import sys, os, json, re, glob, shutil, subprocess, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "brain", "brand-kit", "logo-plain.png")
GREEN = (2, 65, 54)  # dark half of the logo
SAFE = {(1080, 1920): (60, 200, 60, 250), (1080, 1350): (60, 60, 60, 60), (1080, 1080): (60, 60, 60, 60)}  # l,t,r,b

def lum(c):
    f = lambda v: (v/255/12.92) if v/255 <= 0.03928 else ((v/255+0.055)/1.055)**2.4
    r, g, b = c[:3]; return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la+0.05)/(lb+0.05)
def hexc(s): s = s.lstrip("#"); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def gold_mask(a): return (a[..., 0] > 235) & (a[..., 1] > 140) & (a[..., 1] < 205) & (a[..., 2] < 60)
def bbox(m):
    ys, xs = np.where(m)
    return None if len(xs) < 50 else (xs.min(), ys.min(), xs.max(), ys.max())

_tpl = {}
def template():
    if not _tpl:
        t = np.array(Image.open(LOGO).convert("RGBA")); opaque = t[..., 3] > 200
        _tpl["full"] = bbox(opaque); _tpl["gold"] = bbox(gold_mask(t[..., :3]) & opaque)
    return _tpl

def find_logo(arr):
    """Returns full logo bbox (x0,y0,x1,y1) estimated from the gold half, or None."""
    g = bbox(gold_mask(arr))
    if not g: return None
    t = template(); s = (g[2]-g[0]) / max(1, t["gold"][2]-t["gold"][0])
    if s < 0.05 or s > 3: return None
    x0 = g[0] - (t["gold"][0]-t["full"][0])*s; y0 = g[1] - (t["gold"][1]-t["full"][1])*s
    return (int(x0), int(y0), int(x0+(t["full"][2]-t["full"][0])*s), int(y0+(t["full"][3]-t["full"][1])*s))

def ring(arr, b, m=14):
    h, w = arr.shape[:2]; x0, y0, x1, y1 = b
    X0, Y0, X1, Y1 = max(0, x0-m), max(0, y0-m), min(w, x1+m), min(h, y1+m)
    mask = np.ones((h, w), bool); mask[:] = False; mask[Y0:Y1, X0:X1] = True; mask[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = False
    return tuple(int(v) for v in np.median(arr[mask], axis=0))

def check_image(path, sidecar=None):
    out = []; arr = np.array(Image.open(path).convert("RGB")); h, w = arr.shape[:2]
    sc = sidecar if sidecar is not None else load_sidecar(path)
    lb = find_logo(arr)
    if lb is None and sc and sc.get("logo"):
        out.append(("FAIL", "Logo is declared but I cannot find it in the picture.")); lb = None
    elif lb is None:
        out.append(("WARN", "No logo found in this picture."))
    if lb:
        bg = ring(arr, lb); c = ratio(GREEN, bg)
        if c < 3: out.append(("FAIL", "Logo is hard to see: its green half and the background around it have contrast %.1f:1 (need 3:1). Put the logo on a cream badge." % c))
        else: out.append(("PASS", "Logo is clearly visible (green half vs surround %.1f:1)." % c))
    zone = SAFE.get((w, h), (int(w*.05), int(h*.05), int(w*.05), int(h*.05)))
    def inside(b):
        x, y, bw, bh = b; return x >= zone[0] and y >= zone[1] and x+bw <= w-zone[2] and y+bh <= h-zone[3]
    if sc:
        boxes = [("logo", sc["logo"])] if sc.get("logo") else []
        boxes += [(t.get("text", "text")[:24], t["box"]) for t in sc.get("texts", [])]
        bad = [n for n, b in boxes if not inside(b)]
        out.append(("FAIL", "Outside the safe zone: " + ", ".join(bad)) if bad else ("PASS", "Everything is inside the safe zone."))
        worst = None
        for t in sc.get("texts", []):
            x, y, bw, bh = [int(v) for v in t["box"]]; fg = hexc(t["fg"])
            bgc = hexc(t["bg"]) if t.get("bg") else ring(arr, (x, y, x+bw, y+bh), 8)
            r = ratio(fg, bgc)
            if r < 4.5 and (worst is None or r < worst[0]): worst = (r, t.get("text", ""))
        if sc.get("texts"):
            out.append(("FAIL", "Text '%s' has contrast %.1f:1 (need 4.5:1)." % (worst[1], worst[0])) if worst else ("PASS", "All text has contrast of 4.5:1 or more."))
        alltext = " ".join(t.get("text", "") for t in sc.get("texts", [])) + " " + sc.get("cta", "")
        if re.search(r"life\s*-?\s*time", alltext, re.I): out.append(("FAIL", 'Wording: "lifetime" is not allowed. Say "Learn for as long as you need. No expiry."'))
        else: out.append(("PASS", 'Wording: no "lifetime".'))
        if sc.get("cta") and sc["cta"].strip() != "Join Course": out.append(("WARN", 'Button says "%s", expected "Join Course" (OK only if it is a deliberate other CTA).' % sc["cta"]))
    else:
        out.append(("WARN", "No .brand.json sidecar: text contrast, safe zone and wording were not checked."))
    return out

def load_sidecar(path):
    p = os.path.splitext(path)[0] + ".brand.json"
    return json.load(open(p)) if os.path.exists(p) else None

def check_video(path):
    if not shutil.which("ffmpeg"): return [("WARN", "ffmpeg not installed: video not checked.")]
    d = tempfile.mkdtemp(); subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", "fps=1", "-frames:v", "10", d+"/f%02d.png"])
    frames = sorted(glob.glob(d+"/*.png")); res = []; seen = 0
    side = load_sidecar(path)
    for f in frames:
        for lv, m in check_image(f, sidecar={} if not side else {k: v for k, v in side.items() if k in ("texts", "cta")}):
            if "No logo found" in m: continue
            if "Logo" in m or "logo" in m: seen += 1
            if lv == "FAIL": res.append((lv, "%s: %s" % (os.path.basename(f), m)))
    if not frames: return [("FAIL", "Could not read any frame from the video.")]
    if not res: res.append(("PASS", "Checked %d frames; logo frames fine (%d with logo)." % (len(frames), seen)))
    return res

def run(paths):
    fails = 0
    for p in paths:
        print("== " + p)
        res = check_video(p) if p.lower().endswith((".mp4", ".mov", ".webm")) else check_image(p)
        for lv, m in res:
            print("  %s: %s" % (lv, m)); fails += lv == "FAIL"
    print("RESULT: %s" % ("FAIL" if fails else "PASS")); return 1 if fails else 0

def selftest():
    from PIL import ImageDraw
    sys.path.insert(0, os.path.join(HERE, "..", "brain", "brand-kit"))
    import make_assets as ma
    d = tempfile.mkdtemp(); logo = Image.open(LOGO).convert("RGBA")
    bad = ma.canvas(1080, 1350); lg = logo.resize((260, int(260*logo.height/logo.width))); bad.paste(lg, (410, 200), lg)
    bp = d+"/bad.png"; bad.save(bp)
    json.dump({"texts": [{"box": [100, 700, 500, 80], "text": "Lifetime access", "fg": "#2a6b50"}]}, open(d+"/bad.brand.json", "w"))
    good = ma.canvas(1080, 1350); b = ma.make_badge(260); good.paste(b, (410, 200), b); gp = d+"/good.png"; good.save(gp)
    json.dump({"texts": [{"box": [100, 700, 500, 80], "text": "Learn", "fg": "#faf3e0"}], "cta": "Join Course"}, open(d+"/good.brand.json", "w"))
    rb = check_image(bp); rg = check_image(gp)
    assert any(l == "FAIL" and "Logo is hard" in m for l, m in rb), rb
    assert any(l == "FAIL" and "contrast" in m and "Text" in m for l, m in rb), rb
    assert any(l == "FAIL" and "lifetime" in m for l, m in rb), rb
    assert not any(l == "FAIL" for l, m in rg), rg
    print("selftest OK (bad image FAILs, good image PASSes)"); return 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    sys.exit(selftest() if a[0] == "--selftest" else run(a))
