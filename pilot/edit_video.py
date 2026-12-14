#!/usr/bin/env python3
"""Final 1080x1920 edit: talking video + captions + hook + logo + end card. Needs ffmpeg and Pillow.
usage: edit_video.py talking.mp4 speech.wav segments.json edit.json logo.png out.mp4"""
import json, os, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont

video, audio, segs_f, edit_f, logo_f, out = sys.argv[1:7]
segs = json.load(open(segs_f)); edit = json.load(open(edit_f, encoding="utf-8"))
W, H = 1080, 1920
GREEN, GOLD, CREAM, WHITE = (10, 61, 46, 255), (212, 175, 55, 255), (250, 245, 230, 255), (255, 255, 255, 255)
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
FONT = next(f for f in FONTS if os.path.exists(f))
tmp = tempfile.mkdtemp()
SPEED = float(os.environ.get("AG_SPEED", "1.12"))  # voice and lips sped up together
ZOOM = 1.22                                        # punch-in on every second sentence
segs = [{"start": s["start"] / SPEED, "end": s["end"] / SPEED} for s in segs]
end = segs[-1]["end"]; END_CARD = 3.0; total = end + END_CARD


def box(draw, text, cy, size, fg, bg, width=20):
    font = ImageFont.truetype(FONT, size)
    lines = textwrap.wrap(text, width) or [""]
    lh = int(size * 1.3)
    y = cy - lh * len(lines) // 2
    w = max(draw.textlength(l, font=font) for l in lines)
    draw.rounded_rectangle([(W - w) / 2 - 36, y - 20, (W + w) / 2 + 36, y + lh * len(lines) + 16], 28, fill=bg)
    for l in lines:
        draw.text(((W - draw.textlength(l, font=font)) / 2, y), l, font=font, fill=fg)
        y += lh


def layer(name):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), os.path.join(tmp, name)


overlays = []  # (png, start, end)
img, d, p = layer("base.png")
logo = Image.open(logo_f).convert("RGBA"); logo.thumbnail((190, 190))
img.alpha_composite(logo, (50, 110))
box(d, "AI-assisted video", 1800, 30, WHITE, (0, 0, 0, 120), 40)
img.save(p); overlays.append((p, 0, end))
img, d, p = layer("hook.png")
box(d, edit["hook"], 420, 76, GREEN, CREAM, 16)
img.save(p); overlays.append((p, 0, min(3.0, end)))
for i, (s, c) in enumerate(zip(segs, edit["captions"])):
    words = c.split()
    n = max(1, -(-len(words) // 3))  # about 3 words on screen at a time
    size = -(-len(words) // n)
    chunks = [" ".join(words[k:k + size]) for k in range(0, len(words), size)]
    t, span = s["start"], s["end"] - s["start"]
    for j, chunk in enumerate(chunks):
        dur = span * len(chunk) / sum(map(len, chunks))
        img, d, p = layer(f"cap{i}_{j}.png")
        box(d, chunk, 1430, 72, WHITE if j % 2 == 0 else GOLD, (10, 61, 46, 235), 20)
        img.save(p); overlays.append((p, t, t + dur)); t += dur
img = Image.new("RGBA", (W, H), GREEN); d = ImageDraw.Draw(img); p = os.path.join(tmp, "end.png")
big = Image.open(logo_f).convert("RGBA"); big.thumbnail((520, 520))
img.alpha_composite(big, ((W - big.width) // 2, 380))
box(d, edit["end_title"], 1080, 70, CREAM, GREEN, 18)
box(d, edit["cta"], 1330, 72, GREEN, GOLD, 20)
box(d, "azanguru.com", 1520, 44, CREAM, GREEN, 30)
img.save(p); overlays.append((p, end, total))

cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", video, "-i", audio]
for o in overlays:
    cmd += ["-i", o[0]]
zoomed = "+".join(f"between(t,{s['start']:.3f},{s['end']:.3f})" for s in segs[1::2]) or "0"
zw, zh = int(W * ZOOM) // 2 * 2, int(H * ZOOM) // 2 * 2
chain = (f"[0:v]setpts=PTS/{SPEED},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=25,split[wide][b];"
         f"[b]scale={zw}:{zh},crop={W}:{H}:{(zw - W) // 2}:{int((zh - H) * 0.32)}[tight];"
         f"[wide][tight]overlay=0:0:enable='{zoomed}'[v0]")
for i, (_, a, b) in enumerate(overlays):
    chain += f";[v{i}][{i + 2}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{i + 1}]"
chain += f";[1:a]atempo={SPEED},apad,loudnorm=I=-16:TP=-1.5[a]"
cmd += ["-filter_complex", chain, "-map", f"[v{len(overlays)}]", "-map", "[a]", "-t", f"{total:.2f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", out]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stderr[-3000:])
print("done", out, round(total, 1), "s")
