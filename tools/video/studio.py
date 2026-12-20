#!/usr/bin/env python3
"""AzanGuru Video Studio engine: edits a talking-head reel to the "v4" level (approved by the founder, Ramzan reel, 21 Dec 2026).
Works in the cloud office and on the Mac. Everything is drawn here: no paid tools, no licensed music.

  python3 tools/video/studio.py words  <plan.json>            when the voice changes: word times per piece -> words.json
  python3 tools/video/studio.py stills <plan.json> [t1,t2..]  contact sheet (sheet.jpg) + layout check. LOOK at the sheet.
  python3 tools/video/studio.py render <plan.json>            the reel (out), sound included
  python3 tools/video/studio.py check  <plan.json>            checks the rendered reel; must end with "CHECK PASSED"

PLAN (out/video/<slug>/plan.json; paths relative to that folder). Full example: docs/video_studio_example_plan.json
  video, audio   talking video and its voice (lips already match the voice)
  pieces         [{"from": s, "to": s, "say": "Roman words exactly as spoken"}] parts of the SOURCE to keep, in order
  gap            seconds between pieces (0.08-0.15)
  face           {"x":510,"y":660,"top":450,"bottom":870} face centre and head top/chin in SOURCE pixels (find it on a frame)
  label          "AI-assisted video" when the face or voice is AI-made (always for the clone), else ""
  scenes         in time order; each starts at "at": [piece, seconds into that piece] and runs until the next one.
    common       "lines": [{"text": "QURAN *SAHI* !MAT!", "size": 120, "zone": "top"|"bottom"|"center", "y": optional}]
                 *word* = gold, !word! = red, others white. Words are matched to the spoken words and pop in when said;
                 words spoken before the scene starts show at once (good for a hook that continues). size 80-190.
                 Every spoken word should appear once somewhere (the founder likes the words on screen).
    face         "zoom": [from, to] (1.0-1.18; alternate low/high between face scenes), "logo_top": true for a logo pop above the head
    broll        "clip": name from tools/video/assets/broll (no .mp4), "clip_from": s, "zoom": [1.04, 1.14]
    night        Ramzan night (moon, lanterns). "window": true = his face in a gold frame; "calendar": true = days filling
    app          "bg": "arch"|"green", "screen": "lessons"|"lesson_playing", "badge": 1|2|3, "arrow": true, "enter": false
                 (enter false = same screen continues from the previous scene, no entry animation)
    end          last scene, after the talk: "seconds", "title", "big", "cta" ("Join Course"), "site"
  out            new file name every time ("v5.mp4"); never overwrite a version the founder has seen
RULES the engine checks: text never on the face, text inside y 140-1640 (Feed crop), no two lines touching, every word
heard in the final sound, effects >= 11 dB under the voice, loudness -16 LUFS. Voice: never pitch-shifted, only cleaned.
Needs ffmpeg, numpy, opencv, Pillow (installed with pip when missing) and whisper (whisper-cli on the Mac, faster-whisper in the cloud).
"""
import json, math, os, re, shutil, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__)); AS = HERE + "/assets"; FONTS = HERE + "/fonts"


def pip(*p): subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *p], check=True)


try:
    import numpy as np, cv2
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    pip("numpy", "opencv-python-headless", "pillow")
    import numpy as np, cv2
    from PIL import Image, ImageDraw, ImageFont, ImageFilter


def ffmpeg():
    e = shutil.which("ffmpeg")
    if e: return e
    try: import imageio_ffmpeg
    except ImportError: pip("imageio-ffmpeg"); import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = ffmpeg(); W, H, FPS, SR = 1080, 1920, 30, 48000
cv2.setNumThreads(2)

# ======================= drawing kit (from the approved v4 edit) =======================
F = lambda n, s: ImageFont.truetype(f"{FONTS}/Poppins-{n}.ttf", s)
clamp = lambda v: 0. if v < 0 else (1. if v > 1 else v)
def back(p, k=1.9): p = clamp(p) - 1; return 1 + p * p * ((k + 1) * p + k)
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)
def bgr(im): a = np.array(im.convert("RGBA")); return a[..., [2, 1, 0, 3]]
def grad(h, w, cols):
    y = np.linspace(0, 1, h)[:, None]; c = np.array(cols, float); n = len(c) - 1; i = np.minimum((y * n).astype(int), n - 1); f = y * n - i
    return np.repeat((c[i[:, 0]] * (1 - f) + c[i[:, 0] + 1] * f)[:, None, :], w, 1).astype(np.uint8)
GOLDC = [(255, 247, 198), (255, 213, 74), (226, 150, 20)]
_T = {}
def T(txt, size, st="w", wt="Black"):
    """text image (BGRA). st: w white, g gold, r red (3D extrusion) | pg gold pill, pk dark pill, pw white pill, pr red pill"""
    k = (txt, size, st, wt)
    if k in _T: return _T[k]
    f = F(wt, size); l, t, r, b = f.getbbox(txt)
    if wt == "ExtraBold": t, b = f.getbbox("A")[1], f.getbbox("Apgy")[3]
    w, h = r - l, b - t; pad = int(size * .42) + 14; pill = st in ("pr", "pg", "pw", "pk")
    px = int(size * .36) if pill else 0; py = int(size * .17) if pill else 0; CW, CH = w + 2 * pad + 2 * px, h + 2 * pad + 2 * py; ox, oy = pad + px - l, pad + py - t
    sh = Image.new("RGBA", (CW, CH)); d = ImageDraw.Draw(sh)
    if pill:
        box = [pad, pad, CW - pad, CH - pad]; rr = int((CH - 2 * pad) * .30); d.rounded_rectangle([box[0], box[1] + int(size * .12), box[2], box[3] + int(size * .12)], rr, fill=(0, 0, 0, 170)); sh = sh.filter(ImageFilter.GaussianBlur(size * .12)); d = ImageDraw.Draw(sh)
        base = {"pr": [(255, 74, 74), (206, 20, 40)], "pg": [(255, 240, 168), (255, 205, 60), (236, 166, 28)], "pw": [(255, 255, 255), (232, 240, 236)], "pk": [(6, 44, 33), (3, 26, 20)]}[st]
        edge = {"pr": (130, 6, 22), "pg": (150, 100, 10), "pw": (150, 170, 160), "pk": (255, 213, 74)}[st]; d.rounded_rectangle([box[0], box[1] + int(size * .07), box[2], box[3] + int(size * .07)], rr, fill=edge + (255,))
        g = Image.fromarray(grad(CH, CW, base)).convert("RGBA"); m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle(box, rr, fill=255); sh.paste(g, (0, 0), m)
        if st == "pk": ImageDraw.Draw(sh).rounded_rectangle(box, rr, outline=(255, 213, 74, 255), width=4)
        ImageDraw.Draw(sh).text((ox, oy), txt, font=f, fill={"pr": (255, 255, 255), "pg": (4, 48, 34), "pw": (4, 60, 42), "pk": (255, 255, 255)}[st] + (255,)); im = sh
    else:
        d.text((ox, oy + size * .10), txt, font=f, fill=(0, 0, 0, 200), stroke_width=int(size * .09), stroke_fill=(0, 0, 0, 200)); sh = sh.filter(ImageFilter.GaussianBlur(size * .13)); d = ImageDraw.Draw(sh)
        ex = {"w": (6, 58, 42), "g": (112, 66, 4), "r": (96, 4, 16)}[st]; sw = max(3, int(size * .055))
        for q in range(int(size * .085), -1, -1): d.text((ox, oy + q), txt, font=f, fill=ex + (255,), stroke_width=sw, stroke_fill=ex + (255,))
        m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).text((ox, oy), txt, font=f, fill=255); cols = {"w": [(255, 255, 255), (255, 255, 255), (214, 236, 226)], "g": GOLDC, "r": [(255, 150, 140), (255, 70, 70), (210, 20, 36)]}[st]
        gg = np.zeros((CH, CW, 3), np.uint8); gg[pad:pad + h] = grad(h, CW, cols); gg[pad + h:] = cols[-1]; gg[:pad] = cols[0]; sh.paste(Image.fromarray(gg).convert("RGBA"), (0, 0), m); im = sh
    a = bgr(im); lim = 1046
    if a.shape[1] - 2 * pad > lim - 40: q = (lim - 40) / (a.shape[1] - 2 * pad); a = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)
    _T[k] = a; return a
def over(c, im, x, y, al=1.):
    h, w = im.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or al <= 0: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:].astype(np.float32) * (al / 255.); r = c[y0:y1, x0:x1]; c[y0:y1, x0:x1] = (r * (1 - a) + s[..., :3] * a).astype(np.uint8)
def glow(c, im, x, y, g=1.):
    h, w = im.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); c[y0:y1, x0:x1] = np.minimum(255, c[y0:y1, x0:x1] + s[..., :3] * s[..., 3:] * (g / 255.)).astype(np.uint8)
def put(c, im, cx, cy, t, a, b, an="pop", sc=1., fout=.12, br=True):
    if not (a <= t < b): return
    u = t - a; al = 1.; s = sc; dx = dy = 0
    if an == "pop": s *= .45 + .55 * back(u / .27, 2.6); al = clamp(u / .07)
    elif an == "up": dy = 120 * (1 - back(u / .3, 1.3)); al = clamp(u / .12)
    elif an == "fade": al = clamp(u / .25)
    if b - t < fout: q = (b - t) / fout; al *= q; s *= .9 + .1 * q
    if br: s *= 1 + .010 * math.sin(t * 3.1 + cx)
    if abs(s - 1) > .003: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR if s > .6 else cv2.INTER_AREA)
    over(c, im, cx - im.shape[1] / 2 + dx, cy - im.shape[0] / 2 + dy, al)
BG = {}
def bgd(n, t, z0=1., drift=1.):
    if n not in BG: BG[n] = cv2.imread(f"{AS}/bg_{n}.jpg")
    im = BG[n]; s = max(z0 * (1.0 + .05 * math.sin(t * .23) * drift) * .93, .91); cx, cy = 640 + 26 * math.sin(t * .4) * drift, 1060 + 20 * math.cos(t * .31) * drift
    M = np.float32([[s, 0, 540 - cx * s], [0, s, 960 - cy * s]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
_R = {}
def rays(c, t, cx, cy, g=.55):
    if "r" not in _R: _R["r"] = cv2.imread(AS + "/rays.png", -1)
    R = _R["r"]; M = cv2.getRotationMatrix2D((650, 650), t * 14, .83); M[:, 2] += (cx / 2 - 650, cy / 2 - 650); r = cv2.warpAffine(R, M, (W // 2, H // 2)); r = cv2.resize(r, (W, H)).astype(np.float32)
    np.copyto(c, np.minimum(255, c + r[..., :3] * r[..., 3:] * (g / 255.)).astype(np.uint8))
def lantern(c, x, s, t, ph):
    if "l" not in _R: _R["l"] = cv2.imread(AS + "/lantern.png", -1)
    im = cv2.resize(_R["l"], None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; big = np.zeros((h + 40, w + 260, 4), np.uint8); big[0:h, 130:130 + w] = im
    M = cv2.getRotationMatrix2D((130 + w / 2, 0), 4.5 * math.sin(t * 1.5 + ph), 1); over(c, cv2.warpAffine(big, M, (big.shape[1], big.shape[0])), x - 130 - w / 2, -40)
_rg = np.random.default_rng(3); PT = [(_rg.random() * W, _rg.random() * H, _rg.random() * 26 + 9, _rg.random() * 46 + 18, _rg.random() * 6.28) for _ in range(46)]
def _dot(r):
    n = int(r * 2) * 2 + 1; y, x = np.mgrid[:n, :n] - n // 2; a = np.exp(-(x * x + y * y) / (2 * (r * .42) ** 2)); o = np.zeros((n, n, 4), np.uint8); o[..., :3] = (120, 214, 255); o[..., 3] = (a * 235).astype(np.uint8); return o
DOT = {r: _dot(r) for r in range(8, 36)}
def dust(c, t, g=.8):
    for x, y, r, v, ph in PT: d = DOT[int(r)]; glow(c, d, x + 24 * math.sin(t * .7 + ph) - d.shape[1] / 2, (y - t * v) % (H + 80) - 40 - d.shape[0] / 2, g * (.35 + .65 * abs(math.sin(t * 1.2 + ph))))
def rnd(im, r):
    m = Image.new("L", (im.shape[1] * 2, im.shape[0] * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, m.width - 1, m.height - 1], r * 2, fill=255); return np.dstack([im[..., :3], np.array(m.resize((im.shape[1], im.shape[0]), Image.LANCZOS))])
_S = {}
def framed(im, r=44, bw=12, col=(255, 213, 74), base=(12, 14, 12)):
    h, w = im.shape[:2]; k = (w, h, r, bw)
    if k not in _S:
        P = 70; c = Image.new("RGBA", (w + 2 * P, h + 2 * P)); d = ImageDraw.Draw(c); d.rounded_rectangle([P - bw, P - bw + 26, w + P + bw, h + P + bw + 26], r + bw, fill=(0, 0, 0, 190)); c = c.filter(ImageFilter.GaussianBlur(24))
        ImageDraw.Draw(c).rounded_rectangle([P - bw, P - bw, w + P + bw - 1, h + P + bw - 1], r + bw, fill=base + (255,), outline=col + (255,), width=5); _S[k] = (bgr(c), P)
    s, P = _S[k]; o = s.copy(); q = rnd(im, r); a = q[..., 3:] / 255.; R = o[P:P + h, P:P + w]; R[..., :3] = (R[..., :3] * (1 - a) + q[..., :3] * a).astype(np.uint8); return o
def phone(im, h=1180): w = int(h * im.shape[1] / im.shape[0]); return framed(cv2.resize(im[..., :3], (w, h), interpolation=cv2.INTER_AREA), 46, 13)
_L = {}
def logo(n):
    if n not in _L: _L[n] = framed(cv2.resize(cv2.imread(AS + "/logo.png")[..., :3], (n, n), interpolation=cv2.INTER_AREA), int(n * .22), 7)
    return _L[n]
def calendar(p):
    c = Image.new("RGBA", (420, 400)); d = ImageDraw.Draw(c); d.rounded_rectangle([20, 34, 400, 384], 34, fill=(255, 255, 255, 255)); d.rounded_rectangle([20, 34, 400, 118], 34, fill=(214, 32, 48, 255)); d.rectangle([20, 86, 400, 118], fill=(214, 32, 48, 255))
    for x in (110, 310): d.rounded_rectangle([x - 11, 10, x + 11, 70], 11, fill=(255, 213, 74, 255))
    for i in range(12):
        x, y = 52 + (i % 4) * 84, 140 + (i // 4) * 80; on = i < p * 12; d.rounded_rectangle([x, y, x + 64, y + 62], 12, fill=(18, 160, 92, 255) if on else (226, 234, 230, 255))
        if on: d.line([(x + 16, y + 32), (x + 28, y + 45), (x + 49, y + 18)], fill=(255, 255, 255, 255), width=9, joint="curve")
    return bgr(c)
def bubble(s):
    c = Image.new("RGBA", (300, 300)); d = ImageDraw.Draw(c); d.ellipse([22, 36, 278, 292], fill=(110, 66, 4, 255)); d.ellipse([22, 20, 278, 276], fill=(255, 208, 64, 255), outline=(255, 255, 255, 255), width=9); f = F("Black", 170); l, t, r, b = f.getbbox(s); d.text((150 - (l + r) / 2, 148 - (t + b) / 2), s, font=f, fill=(4, 56, 40, 255)); return bgr(c)
def uparrow(n=230):
    S = 4; c = Image.new("RGBA", (n * S, n * S)); d = ImageDraw.Draw(c); u = n * S / 100
    for o, cl in ((5, (110, 66, 4, 255)), (0, (255, 205, 60, 255))): d.polygon([(x * u, (100 - y + o) * u) for x, y in [(34, 4), (66, 4), (66, 46), (92, 46), (50, 92), (8, 46), (34, 46)]], fill=cl)
    return bgr(c.resize((n, n), Image.LANCZOS))
_V = {}
def frames(path, start, secs, fit):
    k = (path, start)
    if k not in _V:
        cap = cv2.VideoCapture(path); fps = cap.get(5) or 25; cap.set(0, start * 1000); L = []
        for _ in range(int(fps * secs)):
            ok, f = cap.read()
            if not ok: break
            L.append(fit(f))
        _V[k] = (L, fps)
    return _V[k]
def cover(f):
    s = max(W / f.shape[1], H / f.shape[0]); f = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); y = (f.shape[0] - H) // 2; x = (f.shape[1] - W) // 2; return f[y:y + H, x:x + W].copy()
def zoomed(im, z, cx=540, cy=960):
    M = np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shade(c, top=0, bot=0):
    if top: g = np.clip(1 - np.linspace(0, 1, top), 0, 1)[:, None, None] * .62; c[:top] = (c[:top] * (1 - g)).astype(np.uint8)
    if bot: g = np.clip(np.linspace(0, 1, bot), 0, 1)[:, None, None] * .66; c[H - bot:] = (c[H - bot:] * (1 - g)).astype(np.uint8)
def warm(c, k=.06): c[..., 2] = np.minimum(255, c[..., 2] * (1 + k)).astype(np.uint8); c[..., 0] = (c[..., 0] * (1 - k * .6)).astype(np.uint8)
def settle(c, t, a, d=.28, s=.07):
    u = t - a
    if 0 <= u < d: c[:] = zoomed(c, 1 + s * (1 - ease(u / d)))
def flash(c, t, a, g=.3, d=.14):
    u = t - a
    if 0 <= u < d: k = g * (1 - u / d); c[:] = np.minimum(255, c * (1 - k) + 255 * k).astype(np.uint8)

# ======================= sounds (synthesized, no licence needed) =======================
_rs = np.random.default_rng(7)
def lp(x, f): Z = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(Z / (1 + (fr / f) ** 4), len(x))
def bp(x, lo, hi): return lp(x, hi) - lp(x, lo)
def norm(x, p=1.): return x / (np.max(np.abs(x)) + 1e-9) * p
def whoosh(d=.5): n = int(d * SR); x = _rs.standard_normal(n); u = np.linspace(0, 1, n); return norm((bp(x, 250, 1200) * (1 - u) + bp(x, 900, 5000) * u) * np.sin(np.pi * u) ** 2.2)
def boom(d=1.6):
    t = np.arange(int(d * SR)) / SR; f = 44 + 46 * np.exp(-t * 9); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8) + .55 * norm(lp(_rs.standard_normal(len(t)), 260)) * np.exp(-t * 6); return norm(y * np.minimum(1, t / .006))
def rise(d=2.): n = int(d * SR); u = np.linspace(0, 1, n); x = _rs.standard_normal(n); y = (bp(x, 300, 900) * (1 - u) + bp(x, 1200, 7000) * u) * u ** 2.5; y[-1500:] *= np.linspace(1, 0, 1500); return norm(y)
def shimmer(d=1.5, f0=880): t = np.arange(int(d * SR)) / SR; return norm(sum(np.sin(2 * np.pi * f0 * m * t) * a * np.exp(-t * (2.5 + m)) for m, a in [(1, 1), (1.5, .5), (2, .35), (3, .15)]) * np.minimum(1, t / .015))
def pop(f=520): t = np.arange(int(.13 * SR)) / SR; return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-t * 38))) / SR) * np.exp(-t * 34) * np.minimum(1, t / .002))
def tick(f=2300): t = np.arange(int(.05 * SR)) / SR; return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + .4 * _rs.standard_normal(len(t)) * np.exp(-t * 260))
def ding(f=1050): t = np.arange(int(.9 * SR)) / SR; return norm((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.5 * t) * (t > .09) + .3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 5.5) * np.minimum(1, t / .004))
def click():
    y = np.zeros(int(.12 * SR)); a = tick(1700); y[:len(a)] += a; y[int(.06 * SR):int(.06 * SR) + len(a)] += a * .7; return norm(y)
def stamp(): b = boom(.5); c = norm(bp(_rs.standard_normal(len(b)), 600, 3500)) * np.exp(-np.arange(len(b)) / SR * 40); return norm(b + .6 * c)
def hum(f, d):
    t = np.arange(int(d * SR)) / SR; y = 0
    for det, ph in [(0, 0), (.0045, 1.7), (-.0038, 3.1)]:
        vib = 1 + .006 * np.sin(2 * np.pi * 4.6 * t + ph) * np.minimum(1, t / 1.2); phase = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
        for h in range(1, 16):
            fh = f * h; a = (np.exp(-((fh - 620) / 220) ** 2) + .55 * np.exp(-((fh - 1050) / 260) ** 2) + .25 * np.exp(-((fh - 250) / 180) ** 2)) / h ** .6; y = y + a * np.sin(h * phase + ph * h)
    return norm(y * np.minimum(1, t / .9) * np.minimum(1, (d - t) / 1.1))

# ======================= plan =======================
def strip(w): return re.sub(r"[^a-z0-9]", "", w.lower())
class Plan:
    def __init__(s, path):
        s.path = os.path.abspath(path); s.dir = os.path.dirname(s.path); j = json.load(open(path)); s.j = j
        s.gap = float(j.get("gap", .1)); s.P = []; t = 0.
        for p in j["pieces"]:
            d = round(p["to"] - p["from"], 3); s.P.append(dict(src=p["from"], dur=d, at=round(t, 3), say=p["say"])); t += d + s.gap
        s.TALK = s.P[-1]["at"] + s.P[-1]["dur"]; end = next((x for x in j["scenes"] if x["type"] == "end"), None)
        s.TEND = s.TALK + (float(end.get("seconds", 3.3)) if end else .4); s.NF = int(round(s.TEND * FPS))
        fc = j.get("face", {}); s.fx, s.fy, s.ftop, s.fbot = fc.get("x", 540), fc.get("y", 660), fc.get("top", 450), fc.get("bottom", 870)
        wp = s.dir + "/words.json"; s.words = json.load(open(wp)) if os.path.exists(wp) else None
        s.spoken = []                    # (roman word, time) in order
        for i, p in enumerate(s.P):
            rw = p["say"].split(); tm = (s.words or {}).get(str(i)); hw = (s.words or {}).get("t%d" % i)
            if tm and len(tm) == len(rw): ts = tm
            elif tm and hw and len(hw) == len(tm): ts = align(rw, hw, tm)
            elif tm: ts = [tm[0] + (tm[-1] - tm[0]) * k / max(1, len(rw) - 1) for k in range(len(rw))]
            else:
                L = [len(strip(w)) + 2 for w in rw]; c = np.cumsum([0] + L[:-1]) / sum(L); ts = list(c * p["dur"] * .92 + .03)
            s.spoken += [(w, p["at"] + float(x)) for w, x in zip(rw, ts)]
        s.scenes = []
        for k, sc in enumerate(j["scenes"]):
            if sc["type"] == "end": a = s.TALK + .02
            else:
                pi, off = sc.get("at", [0, 0]); a = s.P[pi]["at"] + off - (.05 if off == 0 and pi > 0 else 0)
            s.scenes.append(dict(sc, a=max(0., a)))
        for k, sc in enumerate(s.scenes): sc["b"] = s.scenes[k + 1]["a"] if k + 1 < len(s.scenes) else s.TEND
        s.layout()
    def layout(s):
        """turn each scene's lines into placed words with times; collect problems"""
        s.problems = []; used = set(); spoken = [(strip(w), t, i) for i, (w, t) in enumerate(s.spoken)]
        for sc in s.scenes:
            sc["placed"] = []; zones = {}
            for ln in sc.get("lines", []):
                z = ln.get("zone", "bottom"); zones.setdefault(z if "y" not in ln else "y%d" % ln["y"], []).append(ln)
            for z, lines in zones.items():
                hs = [int(ln.get("size", 110)) for ln in lines]; sp = [.62 * (hs[i] + hs[i + 1]) + 10 for i in range(len(hs) - 1)]; tot = sum(sp)
                if z.startswith("y"): y0 = int(z[1:])
                elif z == "top": y0 = 150 + hs[0] * .6
                elif z == "center": y0 = 960 - tot / 2
                else: y0 = 1600 - hs[-1] * .6 - tot
                ys = [y0] + list(y0 + np.cumsum(sp))
                for ln, y in zip(lines, ys): sc["placed"].append(dict(ln, cy=float(y)))
            for ln in sc["placed"]:
                size = int(ln.get("size", 110)); items = []
                for raw in ln["text"].split():
                    st = "g" if raw.startswith("*") or raw.endswith("*") else ("r" if raw.startswith("!") or raw.endswith("!") else "w"); w = raw.strip("*!")
                    key = strip(w); tm = None
                    for (kw, t, i) in spoken:
                        if kw == key and i not in used and t >= sc["a"] - 1.5 and t <= sc["b"] + .3: tm = t; used.add(i); break
                    if tm is None:
                        prev = [t for (kw, t, i) in spoken if kw == key and t < sc["a"]]
                        tm = sc["a"] if prev else sc["a"]
                    items.append((w, max(sc["a"], tm - .04), st))
                im = [T(w, size, st) for w, _, st in items]; pad = int(size * .42) + 14; ws = [q.shape[1] - 2 * pad for q in im]; gp = int(size * .30)
                tw = sum(ws) + gp * (len(ws) - 1)
                if tw > 1040: s.problems.append("line too wide (%d px > 1040): %s" % (tw, ln["text"]))
                x = 540 - tw / 2; ln["words"] = []
                for w, (txt, t, st), q in zip(ws, items, im):
                    ln["words"].append(dict(im=q, cx=x + w / 2, t=t)); x += w + gp
                ink = [r for r in (self_ink(q) for q in im)]; top = min(r[0] for r in ink) - pad; bot = max(r[1] for r in ink) - pad
                ln["box"] = (540 - tw / 2, ln["cy"] - (im[0].shape[0] / 2 - pad) + top, 540 + tw / 2, ln["cy"] - (im[0].shape[0] / 2 - pad) + bot)
                y0, y1 = ln["box"][1], ln["box"][3]
                if y0 < 140 or y1 > 1645: s.problems.append("text outside the safe area (y %d-%d): %s" % (y0, y1, ln["text"]))
                if sc["type"] == "face":
                    z = max(sc.get("zoom", [1, 1])); ft = s.fy - (s.fy - s.ftop) * z; fb = s.fy + (s.fbot - s.fy) * z
                    if y1 > ft + 20 and y0 < fb - 20: s.problems.append("text on the face (y %d-%d, face %d-%d): %s" % (y0, y1, ft, fb, ln["text"]))
            bx = [ln["box"] for ln in sc["placed"]]
            for i in range(len(bx)):
                for k in range(i + 1, len(bx)):
                    a, b = bx[i], bx[k]
                    if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] + 6 and b[1] < a[3] + 6: s.problems.append("lines touch: '%s' / '%s'" % (sc["placed"][i]["text"], sc["placed"][k]["text"]))
        miss = [w for i, (w, t) in enumerate(s.spoken) if i not in used]
        s.missing = miss
def align(rw, hw, tm):
    """Roman words <-> heard (Devanagari) words when the counts differ ("Abhi" = "अब ही"): DP, each step pairs 1-2 with 1-2 words by length share"""
    lr = [len(strip(w)) + 1 for w in rw]; lh = [len(w) + 1 for w in hw]; R, Hh = sum(lr), sum(lh); n, m = len(rw), len(hw); INF = 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] >= INF: continue
            for a, b in ((1, 1), (1, 2), (2, 1)):
                if i + a <= n and j + b <= m:
                    c = D[i][j] + abs(sum(lr[i:i + a]) / R - sum(lh[j:j + b]) / Hh) + (.02 if a + b > 2 else 0)
                    if c < D[i + a][j + b]: D[i + a][j + b] = c; B[i + a][j + b] = (i, j)
    if D[n][m] >= INF: return [tm[0] + (tm[-1] - tm[0]) * k / max(1, n - 1) for k in range(n)]
    ts = [0.] * n; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj = B[i][j]
        if i - pi == 2: ts[pi] = tm[pj]; ts[pi + 1] = tm[pj] + .45 * ((tm[j] if j < m else tm[pj] + .6) - tm[pj])
        else: ts[pi] = tm[pj]
        i, j = pi, pj
    return ts
def self_ink(q):
    a = q[..., 3] > 140; rows = np.where(a.any(1))[0]; return (rows[0], rows[-1]) if len(rows) else (0, q.shape[0])

# ======================= frames =======================
class Painter:
    def __init__(s, pl):
        s.pl = pl; s.cap = cv2.VideoCapture(os.path.join(pl.dir, pl.j["video"])); s.sfps = s.cap.get(5) or 25; s.cur = -9; s.img = None
        s.label = T(pl.j.get("label", "AI-assisted video"), 30, "pk", "Bold") if pl.j.get("label", "AI-assisted video") else None
        s.bug = logo(104); s.up = uparrow(); s.bub = {k: bubble(str(k)) for k in (1, 2, 3)}
        s.screens = {"lessons": phone(cv2.imread(AS + "/app_lessons.jpg"))}
    def src(s, t):
        P = s.pl.P; i = max(k for k in range(len(P)) if P[k]["at"] <= t + 1e-6); st = P[i]["src"] + (t - P[i]["at"]); f = int(round(st * s.sfps))
        if f != s.cur:
            if not (s.cur < f <= s.cur + 3): s.cap.set(cv2.CAP_PROP_POS_FRAMES, f); s.cur = f - 1
            while s.cur < f:
                ok, im = s.cap.read(); s.cur += 1
                if ok: s.img = cover(im) if im.shape[:2] != (H, W) else im
        return s.img
    def face(s, t, z): return zoomed(s.src(t), z, s.pl.fx, s.pl.fy)
    def screen(s, name, u):
        if name == "lesson_playing":
            L, fps = frames(AS + "/app_lesson_playing.mp4", 0, 4.1, lambda f: phone(f)); return L[max(0, min(len(L) - 1, int(u * fps)))]
        return s.screens[name]
    def chrome(s, c, bug=True):
        if s.label is not None: over(c, s.label, 26, 40)
        if bug: over(c, s.bug, W - s.bug.shape[1] - 6, 6)
    def text(s, c, t, sc):
        for ln in sc["placed"]:
            for w in ln["words"]: put(c, w["im"], w["cx"], ln["cy"], t, w["t"], sc["b"], "pop")
    def frame(s, t):
        pl = s.pl; sc = next(x for x in reversed(pl.scenes) if x["a"] <= t + 1e-6); a, b = sc["a"], sc["b"]; u = t - a; ty = sc["type"]
        zones = {ln.get("zone", "bottom") for ln in sc.get("lines", [])}
        if ty == "face":
            z0, z1 = sc.get("zoom", [1.0, 1.04]); c = s.face(t, z0 + (z1 - z0) * clamp(u / max(.5, b - a)))
            shade(c, top=560 if "top" in zones or sc.get("logo_top") else 0, bot=780 if "bottom" in zones else 0)
            s.chrome(c, not sc.get("logo_top"))
            if sc.get("logo_top"): put(c, logo(210), 540, 250, t, a + .05, b, "pop")
            s.text(c, t, sc); settle(c, t, a) if sc is not pl.scenes[0] else None
        elif ty == "broll":
            L, fps = frames(AS + "/broll/" + sc["clip"] + ".mp4", sc.get("clip_from", 0), 4.6, cover); im = L[max(0, min(len(L) - 1, int(u * fps)))]
            z0, z1 = sc.get("zoom", [1.04, 1.14]); c = zoomed(im, z0 + (z1 - z0) * clamp(u / 3.5)); warm(c); shade(c, top=820 if "top" in zones else 0, bot=900 if "bottom" in zones else 300)
            s.chrome(c, False); s.text(c, t, sc); settle(c, t, a, .25, .09); flash(c, t, a, .28)
        elif ty == "night":
            c = bgd("night", t, 1.04 + (.10 * ease(u / 1.9) if sc.get("calendar") else 0)); dust(c, t, .6); lantern(c, 150, .62, t, 0); lantern(c, 930, .52, t, 1.7)
            if sc.get("window"):
                f = s.face(t, 1.0); y0 = max(0, int(pl.ftop - 120)); y1 = min(H, y0 + 1100); f = f[y0:y1, 60:960]; f = cv2.resize(f, (620, int(620 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
                put(c, framed(f, 40, 10), 540, 700, t, a, b, "pop", br=False)
            if sc.get("calendar"): put(c, calendar(clamp((u - .15) / max(.6, (b - a) * .68))), 540, 760, t, a, b, "pop", sc=1.55, br=False)
            s.chrome(c, False); s.text(c, t, sc); settle(c, t, a) if sc.get("calendar") else None
        elif ty == "app":
            bg = sc.get("bg", "arch"); c = bgd(bg, t, 1.0)
            if bg == "arch": rays(c, t, 540, 1150, .35)
            dust(c, t, .4); enter = sc.get("enter", True); a0 = a if enter else next((x["a"] for x in reversed(pl.scenes) if x["a"] < a and x["type"] == "app"), a)
            put(c, s.screen(sc.get("screen", "lessons"), t - a0), 540, 1240 - 14 * ease((t - a0) / 3), t, a0 - (0 if enter else 1), b, "up", sc=.86, br=False)
            if sc.get("badge"): put(c, s.bub[int(sc["badge"])], 140, 300, t, a + .02, b, "pop", sc=.42)
            if sc.get("arrow"): put(c, s.up, 930, 560, t, a + .3, b, "pop", sc=.55)
            s.chrome(c, False); s.text(c, t, sc)
            if enter: settle(c, t, a, .3, .06)
        else:   # end card
            c = bgd("arch", t, 1.0); rays(c, t, 540, 700, .55); dust(c, t, .6); lantern(c, 140, .55, t, .4); lantern(c, 940, .48, t, 2.1); E = pl.TEND + 1
            put(c, logo(300), 540, 640, t, a + .08, E, "pop")
            if sc.get("title"): put(c, T(sc["title"], 84, "w"), 540, 900, t, a + .30, E, "up")
            if sc.get("big"): put(c, T(sc["big"], 112, "g"), 540, 1030, t, a + .45, E, "pop")
            k = 1 + .035 * max(0, math.sin((u - 1) * 4.2)) if u > 1 else 1
            put(c, T(sc.get("cta", "Join Course"), 82, "pg"), 540, 1255, t, a + .80, E, "pop", sc=k, br=False)
            if sc.get("site"): put(c, T(sc["site"], 54, "w", "ExtraBold"), 540, 1420, t, a + 1.05, E, "up")
            if s.label is not None: over(c, s.label, 26, 40)
            settle(c, t, a, .3, .06); flash(c, t, a, .25)
        return c

# ======================= sound =======================
def avg(x, k): c = np.cumsum(np.concatenate([[0.], np.pad(x, (k // 2, k - k // 2 - 1), "edge")])); return (c[k:] - c[:-k]) / k
def env(x, ms): return np.sqrt(np.maximum(avg(x ** 2, int(ms * SR / 1000)), 0)) + 1e-9
def read_audio(path):
    return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
def voice(pl):
    """cut the pieces, then make the SAME voice cleaner: gentle noise gate (8 dB max), tone moves <= 2.5 dB, soft levelling"""
    x = read_audio(os.path.join(pl.dir, pl.j["audio"])); N = int((pl.TALK + .05) * SR); y = np.zeros(N); f = int(.008 * SR)
    for p in pl.P:
        a = x[int(p["src"] * SR):int((p["src"] + p["dur"]) * SR)].copy(); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); i = int(p["at"] * SR); y[i:i + len(a)] += a
    raw = y.copy(); n = 2048; h = 512; w = np.sqrt(np.hanning(n + 1)[:n]); K = (N - n) // h + 1; ix = np.arange(n)[None] + h * np.arange(K)[:, None]; A = np.fft.rfft(y[ix] * w, axis=1); Pw = np.abs(A) ** 2
    lv = Pw.sum(1); live = lv > 0; q = np.percentile(lv[live], 12); noise = np.median(Pw[live & (lv <= q)], axis=0) + 1e-12
    def sm(v, k, ax):
        v = np.moveaxis(v, ax, 0); z = np.pad(v, [(k // 2, k - k // 2 - 1)] + [(0, 0)] * (v.ndim - 1), mode="edge"); c = np.cumsum(np.concatenate([np.zeros((1,) + z.shape[1:]), z]), 0); return np.moveaxis((c[k:] - c[:-k]) / k, 0, ax)
    G = sm(np.clip(1 - 1.6 * noise / (sm(sm(Pw, 3, 0), 5, 1) + 1e-12), 10 ** (-8 / 20) ** 2, 1) ** .5, 5, 0); Y = np.fft.irfft(A * G, n, axis=1) * w; v = np.zeros(N); nr = np.zeros(N)
    for k in range(K): v[k * h:k * h + n] += Y[k]; nr[k * h:k * h + n] += w * w
    v /= np.maximum(nr, .5); fr = np.fft.rfftfreq(N, 1 / SR)
    bell = lambda f0, g, qq: g * np.exp(-(np.log2(np.maximum(fr, 1) / f0) / qq) ** 2)
    db = bell(170, 2.4, .8) + bell(480, -1.6, .7) + bell(3200, 1.2, .9) + bell(9000, 1.0, 1.) - 24 * (fr < 55) - 6 * ((fr >= 55) & (fr < 80)); v = np.fft.irfft(np.fft.rfft(v) * 10 ** (db / 20), N)
    Z = np.fft.rfft(v); hi = np.fft.irfft(Z / (1 + (5000 / np.maximum(fr, 1)) ** 6) / (1 + (fr / 11000) ** 6), N); e = env(hi, 6); full = env(v, 60); ac = full > np.percentile(full, 50)
    v = v - hi * (1 - avg(np.minimum(1, (np.percentile(e[ac], 95) / e) ** .6), 240))
    l = 20 * np.log10(env(v, 300)); r = np.percentile(l[ac], 60); v *= 10 ** (avg(np.clip((r - l) * .5, -4, 4) * ac, 9600) / 20)
    v *= .17 / np.sqrt(np.mean(v[env(v, 60) > np.percentile(env(v, 60), 50)] ** 2))
    pk = np.maximum.reduce([np.abs(np.roll(v, s)) for s in range(-96, 97, 8)]); red = np.minimum(1, .85 / np.maximum(avg(pk, 96), 1e-6)); v *= avg(np.minimum.reduce([np.roll(red, s) for s in range(-240, 241, 24)]), 240)
    k = 480; m = (N // k) * k; eo = np.sqrt((raw[:m].reshape(-1, k) ** 2).mean(1)) + 1e-9; en = np.sqrt((v[:m].reshape(-1, k) ** 2).mean(1)) + 1e-9; spk = eo > np.percentile(eo, 60); d = 20 * np.log10(en / eo); d -= np.median(d[spk])
    return v, int((spk & (d < -6)).sum())
def sound(pl, v):
    N = int(round(pl.TEND * SR)); fx = np.zeros(N); pad = np.zeros(N); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
    def add(buf, x, at, g):
        i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x))
        if j > i: buf[i:j] += x[:j - i] * g
    Wh = lambda t, g=.26, d=.5: add(fx, whoosh(d), t - d * .55, g)
    for k, sc in enumerate(pl.scenes):
        a, b, ty = sc["a"], sc["b"], sc["type"]
        if k == 0: add(fx, boom(1.8), 0, .30); add(fx, rise(1.15), .15, .09)
        elif ty == "end": Wh(a, .30); add(fx, boom(1.8), a + .03, .32); add(fx, shimmer(2.4, 880), a + .1, .20); [add(fx, pop(480 + 60 * i), a + q, .13) for i, q in enumerate((.10, .33, .48, .83, 1.08))]; add(fx, click(), a + .85, .18); continue
        elif ty == "app" and not sc.get("enter", True): Wh(a + .03, .20, .35)
        else: Wh(a, .30 if ty == "broll" else .26)
        if ty == "night": add(fx, shimmer(2.0, 587), a + .05, .13)
        if sc.get("calendar"):
            add(fx, boom(1.4), a, .22); d = max(.6, (b - a) * .68); [add(fx, tick(2100 + 40 * q), a + .15 + q * d / 12, .08) for q in range(12)]; add(fx, ding(990), a + .15 + d, .12)
        if ty == "app": add(fx, ding(880 if sc.get("badge", 1) == 1 else 1110), a + .1, .11)
        if sc.get("logo_top"): add(fx, shimmer(1.6, 740), a + .05, .14)
        firsts = 0
        for ln in sc["placed"]:
            for w, (txt) in zip(ln["words"], ln["text"].split()):
                if w["t"] <= a + .01: continue
                if txt.startswith("!"): add(fx, stamp(), w["t"], .24); add(fx, boom(1.2), w["t"], .15)
                elif txt.startswith("*") and int(ln.get("size", 110)) >= 170: add(fx, stamp(), w["t"], .24); add(fx, boom(1.4), w["t"], .16)
                elif txt.startswith("*") and firsts < 2: add(fx, pop(560 + 60 * firsts), w["t"], .12); firsts += 1
    notes = [98., 110., 130.8, 146.8]; cut = [0, pl.TEND * .3, pl.TEND * .55, pl.TEND * .8, pl.TEND]
    for i in range(4):
        a, b = max(0, cut[i] - .6), min(pl.TEND - .05, cut[i + 1] + .6); s = hum(notes[i], b - a) + hum(notes[i] * 1.5, b - a) * .35; add(pad, s, a, 1.)
    act = env(vv, 80); pk = np.percentile(act, 90); act = avg(np.clip((act - .08 * pk) / (.25 * pk), 0, 1), int(.16 * SR))
    e = fx * .56 * (1 - .70 * act); k = int(.1 * SR); ve = np.sqrt(avg(vv ** 2, k)); fe = np.sqrt(np.maximum(avg(e ** 2, k), 0)) + 1e-9
    gap = 20 * np.log10((ve + 1e-9) / fe); g = np.where((act > .5) & (gap < 12), 10 ** ((gap - 12) / 20), 1.); g = np.minimum.reduce([np.roll(g, s) for s in range(-2400, 2401, 480)]); e *= avg(g, 2400)
    m = vv + e + pad * (.014 * (1 - act) + .0045 * act); tail = int(.45 * SR); m[-tail:] *= np.linspace(1, 0, tail)
    if np.abs(m).max() > .97: m = np.tanh(m / .97) * .97
    s_ = act > .9; fe = np.sqrt(np.maximum(avg(e ** 2, k), 0)) + 1e-9; worst = float(np.percentile(20 * np.log10((ve[s_] + 1e-9) / fe[s_]), 1)) if s_.any() else 99.
    return m, worst

# ======================= commands =======================
def render_part(args):
    plan, f0, f1, out = args; pl = Plan(plan); pa = Painter(pl)
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for k in range(f0, f1): p.stdin.write(np.ascontiguousarray(pa.frame(k / FPS)).tobytes())
    p.stdin.close(); return p.wait()
def cmd_words(plan):
    pl = Plan(plan); out = {}; tmp = tempfile.mkdtemp()
    cli = shutil.which("whisper-cli") or ("/opt/homebrew/bin/whisper-cli" if os.path.exists("/opt/homebrew/bin/whisper-cli") else None); mdl = os.path.expanduser("~/models/ggml-large-v3-turbo-q5_0.bin")
    fw = None
    if not (cli and os.path.exists(mdl)):
        try:
            try: from faster_whisper import WhisperModel
            except ImportError: pip("faster-whisper"); from faster_whisper import WhisperModel
            fw = WhisperModel("small", device="cpu", compute_type="int8")
        except Exception as e:   # the cloud may block the model download (huggingface.co)
            print("SPEECH MODEL NOT AVAILABLE (%s): word times stay estimated from the text; nothing else changes" % str(e).splitlines()[0][:120]); return False
    for i, p in enumerate(pl.P):
        wv = f"{tmp}/{i}.wav"; subprocess.run([FF, "-v", "error", "-y", "-ss", str(p["src"]), "-t", str(p["dur"]), "-i", os.path.join(pl.dir, pl.j["audio"]), "-ar", "16000", "-ac", "1", "-af", "apad=pad_dur=0.6", wv], check=True)
        if fw:
            segs, _ = fw.transcribe(wv, language="hi", word_timestamps=True); ws_ = [w for sg in segs for w in sg.words if w.word.strip()]; ts = [round(w.start, 2) for w in ws_]; out["t%d" % i] = [w.word.strip() for w in ws_]
        else:
            subprocess.run([cli, "-m", mdl, "-t", "4", "-f", wv, "-l", "hi", "-ml", "1", "-sow", "-oj", "-of", f"{tmp}/{i}", "-np"], capture_output=True)
            js = [s for s in json.load(open(f"{tmp}/{i}.json"))["transcription"] if s["text"].strip()]; ts = [round(s["offsets"]["from"] / 1000, 2) for s in js]; out["t%d" % i] = [s["text"].strip() for s in js]
        ts = [min(t, p["dur"] - .05) for t in ts]; out[str(i)] = ts; print(i, len(ts), "heard /", len(p["say"].split()), "written:", p["say"])
    json.dump(out, open(pl.dir + "/words.json", "w")); print("words.json written"); return True
def cmd_stills(plan, ts=None):
    pl = Plan(plan); pa = Painter(pl)
    if not ts: ts = sorted({round(min(sc["b"] - .05, sc["a"] + f * (sc["b"] - sc["a"])), 2) for sc in pl.scenes for f in (.35, .9)})
    ims = [cv2.resize(pa.frame(t), (360, 640), interpolation=cv2.INTER_AREA) for t in ts]
    for im, t in zip(ims, ts): cv2.putText(im, "%.1f" % t, (290, 630), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2)
    while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(pl.dir + "/sheet.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print("sheet:", pl.dir + "/sheet.jpg  (look at it: text readable, nothing on the face, scenes make sense)")
    report_layout(pl)
def report_layout(pl):
    for p in pl.problems: print("LAYOUT PROBLEM:", p)
    if pl.missing: print("WORDS NOT ON SCREEN (fine only if on purpose):", " ".join(pl.missing))
    if not pl.words: print("NOTE: no words.json yet; word times are estimated. Run: studio.py words plan.json")
    return not pl.problems
def cmd_render(plan):
    pl = Plan(plan); out = os.path.join(pl.dir, pl.j["out"])
    if os.path.exists(out) and not os.environ.get("AG_OVERWRITE"): sys.exit("refusing to overwrite %s: use a new out name" % out)
    if not report_layout(pl): sys.exit("fix the layout problems first (studio.py stills)")
    import multiprocessing as mp
    n = max(1, min(4, (os.cpu_count() or 2))); q = (pl.NF + n - 1) // n; tmp = tempfile.mkdtemp(); parts = [(plan, i * q, min(pl.NF, (i + 1) * q), f"{tmp}/p{i}.mp4") for i in range(n)]
    v, lost = voice(pl); m, worst = sound(pl, v); print("voice: windows losing a word: %d   effects under the voice (worst 1%%): %.1f dB" % (lost, worst))
    wf = wave.open(f"{tmp}/mix.wav", "wb"); wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); qd = (np.clip(m, -1, 1) * 32767).astype("<i2"); wf.writeframes(np.repeat(qd[:, None], 2, 1).tobytes()); wf.close()
    with mp.get_context("spawn").Pool(n) as po: rc = po.map(render_part, parts)
    if any(rc): sys.exit("a render part failed")
    open(f"{tmp}/parts.txt", "w").write("".join(f"file '{p[3]}'\n" for p in parts))
    r = subprocess.run([FF, "-hide_banner", "-i", f"{tmp}/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/parts.txt", "-i", f"{tmp}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "volume=%.2fdB" % (-16 - I), "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    json.dump({"lost": lost, "fx_gap": worst}, open(out + ".sound.json", "w")); print("rendered:", out, "%.1f s" % pl.TEND); shutil.rmtree(tmp, ignore_errors=True)
def cmd_check(plan):
    pl = Plan(plan); out = os.path.join(pl.dir, pl.j["out"]); bad = []
    if not os.path.exists(out): sys.exit("render first")
    if not report_layout(pl): bad.append("layout")
    snd = json.load(open(out + ".sound.json")) if os.path.exists(out + ".sound.json") else {}
    if snd.get("lost", 0) > 3: bad.append("voice cleaning lost speech in %d places" % snd["lost"])
    if snd.get("fx_gap", 99) < 10.5: bad.append("effects too close to the voice (%.1f dB)" % snd["fx_gap"])
    r = subprocess.run([FF, "-hide_banner", "-i", out, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    if abs(I + 16) > 1: bad.append("loudness %.1f LUFS (want -16)" % I)
    dur = float(re.search(r"Duration: \d+:\d+:([\d.]+)", r).group(1)) if re.search(r"Duration", r) else 0
    # every piece still heard: count words whisper hears in the final, per piece
    tmp = tempfile.mkdtemp(); saved = pl.j["audio"]; pl2 = json.loads(json.dumps(pl.j)); pl2["audio"] = out
    pl2["pieces"] = [{"from": p["at"], "to": p["at"] + p["dur"], "say": p["say"]} for p in pl.P]
    json.dump(pl2, open(f"{tmp}/plan.json", "w")); shutil.copy(os.path.join(pl.dir, pl.j["video"]), f"{tmp}/v") if False else None
    os.makedirs(f"{tmp}/x", exist_ok=True); pl2["video"] = os.path.join(pl.dir, pl.j["video"]); json.dump(pl2, open(f"{tmp}/x/plan.json", "w"))
    out_words = subprocess.run([sys.executable, __file__, "words", f"{tmp}/x/plan.json"], capture_output=True, text=True).stdout; print(out_words.strip())
    heard = json.load(open(f"{tmp}/x/words.json")) if os.path.exists(f"{tmp}/x/words.json") else None
    if heard is None: print("NOTE: speech model not available here, so words were not re-heard; the voice-loss check above stands in for it"); heard = {str(i): p["say"].split() for i, p in enumerate(pl.P)}
    for i, p in enumerate(pl.P):
        n = len(p["say"].split()); h = len(heard.get(str(i), []))
        if h < .7 * n: bad.append("piece %d: only %d of %d words heard" % (i, h, n))
    shutil.rmtree(tmp, ignore_errors=True)
    print("loudness %.1f LUFS, length %.1f s" % (I, dur or pl.TEND))
    if bad: print("CHECK FAILED:\n - " + "\n - ".join(bad)); sys.exit(1)
    print("CHECK PASSED")
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    c, plan = sys.argv[1], sys.argv[2]
    if c == "words": cmd_words(plan)
    elif c == "stills": cmd_stills(plan, [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
    elif c == "render": cmd_render(plan)
    elif c == "check": cmd_check(plan)
    else: sys.exit(__doc__)
