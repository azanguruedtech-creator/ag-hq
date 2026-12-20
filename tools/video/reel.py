#!/usr/bin/env python3
"""AzanGuru reel editor for the Video Studio desk. Works in the cloud office and on the Mac.

  python3 tools/video/reel.py listen <video-or-audio> [--json out.json]
      Splits the sound into spoken pieces and writes down what is said in each one. Pieces marked NOISE
      (breaths, hum, AI babble) or said twice are what the founder hears as "idhar-udhar ki awaaz".
  python3 tools/video/reel.py render <edit.json>
      Builds the reel from an edit file (see EDIT FILE below). Writes the mp4 named in "out", next to edit.json.
  python3 tools/video/reel.py check <edit.json>
      render + listen on the result. Use it after every change, and before telling the founder a version is ready.

EDIT FILE (out/video/<slug>/edit.json; paths are relative to that folder):
  video, audio      the talking video and its voice (source)
  pieces            [{"from": s, "to": s, "caption": "Text with *gold* words"}] parts of the SOURCE to keep, in order.
                    Remove a noise piece by leaving it out; trim a tail by lowering "to".
  gap               seconds of quiet between pieces (0.06 - 0.25)
  zoom              "alternate" (punch-in on every second piece) or "none"
  hook              {"text": "...", "seconds": 2.5} big text at the top at the start, or null
  label             small text at the bottom (keep "AI-assisted video" for AI face/voice)
  logo              logo image
  end               {"title": "...", "cta": "Join Course", "site": "azanguru.com", "seconds": 3}
  sfx               true = soft whoosh on zoom changes and a pop on the end card (made here, no licence needed)
  voice             {"denoise": true, "bass": 3, "loudness": -14}
  out               file name, e.g. "v3.mp4" (always a new name; never overwrite a version the founder has seen)
Needs ffmpeg and Pillow. In the cloud both are installed by this script with pip when missing.
"""
import json, os, re, shutil, subprocess, sys, tempfile, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 25
GREEN, GOLD, CREAM, WHITE = (10, 61, 46, 255), (226, 182, 60, 255), (250, 245, 230, 255), (255, 255, 255, 255)
NOISE = re.compile(r"^\s*$|झाल|\[.*\]|\(.*\)|music|संगीत|^[\W_]+$", re.I)


def pip(*pkgs):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *pkgs], check=True)


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        pip("imageio-ffmpeg"); import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-2500:])
    return r


def duration(path):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


# ---------------------------------------------------------------- listen
def islands(path, floor=-38, quiet=0.12):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", path, "-af", f"silencedetect=n={floor}dB:d={quiet}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    total = duration(path)
    en += [total] * (len(st) - len(en))
    out, p = [], 0.0
    for a, b in zip(st, en):
        if a > p + 0.06:
            out.append((round(p, 2), round(a, 2)))
        p = b
    if total > p + 0.06:
        out.append((round(p, 2), round(total, 2)))
    return out


def transcriber():
    """whisper.cpp on the Mac, faster-whisper anywhere else."""
    cli, model = shutil.which("whisper-cli"), os.path.expanduser("~/models/ggml-large-v3-turbo-q5_0.bin")
    if cli and os.path.exists(model):
        def mac(wav):
            o = subprocess.run([cli, "-m", model, "-l", "hi", "-nt", "-f", wav], capture_output=True, text=True).stdout
            return " ".join(o.split())
        return mac
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        pip("faster-whisper"); from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("AG_WHISPER", "small"), device="cpu", compute_type="int8")

    def cloud(wav):
        segs, _ = m.transcribe(wav, language="hi", vad_filter=False, beam_size=5)
        segs = list(segs)
        if not segs or all(s.no_speech_prob > 0.6 for s in segs):
            return "[noise]"
        return " ".join(s.text.strip() for s in segs)
    return cloud


def listen(path, save=None):
    tx, rows, tmp = transcriber(), [], tempfile.mkdtemp()
    for i, (a, b) in enumerate(islands(path)):
        wav = os.path.join(tmp, f"{i}.wav")
        run([ffmpeg(), "-v", "error", "-y", "-ss", str(max(0, a - 0.05)), "-to", str(b + 0.05), "-i", path, "-vn", "-ar", "16000", "-ac", "1", wav])
        text = tx(wav)
        rows.append({"from": a, "to": b, "text": text, "noise": bool(NOISE.search(text)) or b - a < 0.15})
    seen = set()
    for r in rows:
        key = re.sub(r"\W", "", r["text"])
        r["repeat"] = bool(key) and key in seen and not r["noise"]
        seen.add(key)
    shutil.rmtree(tmp, ignore_errors=True)
    for r in rows:
        flag = "NOISE " if r["noise"] else "REPEAT" if r["repeat"] else "      "
        print(f"{flag} {r['from']:6.2f}-{r['to']:6.2f} ({r['to'] - r['from']:.2f}s)  {r['text']}")
    bad = [r for r in rows if r["noise"] or r["repeat"]]
    print(f"\n{len(rows)} pieces, {len(bad)} to remove" if bad else f"\n{len(rows)} pieces, clean")
    if save:
        json.dump(rows, open(save, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rows


# ---------------------------------------------------------------- render
def font(size, bold=True):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(HERE, "fonts", "Poppins-Bold.ttf" if bold else "Poppins-SemiBold.ttf"), size)


def words_of(text):
    """'Ramzan se *pehle*' -> [('Ramzan', False), ('se', False), ('pehle', True)]"""
    out, gold = [], False
    for w in text.split():
        start, end = w.startswith("*"), w.rstrip(".,?!:;").endswith("*")
        if start: gold = True
        out.append((w.replace("*", ""), gold or start))
        if end: gold = False
    return out


def caption_png(words, path, size=74, y=1400):
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = font(size)
    space, lines, cur, width = d.textlength(" ", font=f), [], [], 0
    for w, g in words:
        lw = d.textlength(w, font=f)
        if cur and width + space + lw > W - 200:
            lines.append(cur); cur, width = [], 0
        cur.append((w, g, lw)); width += (space if len(cur) > 1 else 0) + lw
    lines.append(cur)
    lh = int(size * 1.28); top = y - lh * len(lines) // 2
    wide = max(sum(x[2] for x in l) + space * (len(l) - 1) for l in lines)
    d.rounded_rectangle([(W - wide) / 2 - 38, top - 22, (W + wide) / 2 + 38, top + lh * len(lines) + 14], 30, fill=(10, 61, 46, 238))
    for n, l in enumerate(lines):
        x = (W - (sum(x[2] for x in l) + space * (len(l) - 1))) / 2
        for w, g, lw in l:
            d.text((x, top + n * lh), w, font=f, fill=GOLD if g else WHITE); x += lw + space
    img.save(path)


def box(d, text, cy, size, fg, bg, width, bold=True):
    f = font(size, bold); lines = textwrap.wrap(text, width) or [""]; lh = int(size * 1.3)
    y = cy - lh * len(lines) // 2; w = max(d.textlength(l, font=f) for l in lines)
    d.rounded_rectangle([(W - w) / 2 - 40, y - 22, (W + w) / 2 + 40, y + lh * len(lines) + 16], 30, fill=bg)
    for l in lines:
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=fg); y += lh


def chunks(words, n=3):
    """At most n words on screen; break at , : ? ! . first, so a phrase stays together."""
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if w[0].endswith((",", ":", "?", "!", ".", "…")): phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    out = []
    for ph in phrases:
        k = max(1, -(-len(ph) // n)); size = -(-len(ph) // k)
        out += [ph[i:i + size] for i in range(0, len(ph), size)]
    return out


def render(edit_path):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        pip("pillow"); from PIL import Image, ImageDraw
    base = os.path.dirname(os.path.abspath(edit_path)); e = json.load(open(edit_path, encoding="utf-8"))
    src = lambda k: os.path.join(base, e[k])
    out = os.path.join(base, e["out"])
    if os.path.exists(out) and not os.environ.get("AG_OVERWRITE"):
        sys.exit(f"{e['out']} already exists. Use a new name in \"out\" (never overwrite a version the founder has seen).")
    pieces, gap = e["pieces"], float(e.get("gap", 0.1))
    tmp = tempfile.mkdtemp(); ff = ffmpeg()

    # 1. the talk: keep only the pieces, with a short quiet gap between them
    times, t = [], 0.0
    for p in pieces:
        a, b = float(p["from"]), float(p["to"]); times.append((t, t + b - a)); t += b - a + gap
    talk = t - gap
    fc = ""
    for i, p in enumerate(pieces):
        a, b = float(p["from"]), float(p["to"]); g = gap if i < len(pieces) - 1 else 0
        fc += (f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
               + (f",tpad=stop_mode=clone:stop_duration={g:.3f}" if g else "") + f"[v{i}];")
        fc += (f"[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=mono,"
               f"afade=t=in:d=0.015,areverse,afade=t=in:d=0.04,areverse" + (f",apad=pad_dur={g:.3f}" if g else "") + f"[a{i}];")
    fc += "".join(f"[v{i}][a{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=1:a=1[cv][ca]"
    cut_v, cut_a = os.path.join(tmp, "talk.mp4"), os.path.join(tmp, "talk.wav")
    run([ff, "-v", "error", "-y", "-i", src("video"), "-i", src("audio"), "-filter_complex", fc, "-map", "[cv]", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "16", "-an", cut_v, "-map", "[ca]", cut_a])

    # 2. graphics as transparent pictures: logo + label, hook, captions, end card
    layers = []  # (png, start, end, slide_in)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if e.get("logo"):
        logo = Image.open(src("logo")).convert("RGBA"); logo.thumbnail((170, 170)); img.alpha_composite(logo, (52, 110))
    if e.get("label"):
        box(d, e["label"], 1815, 28, WHITE, (0, 0, 0, 120), 40, bold=False)
    p = os.path.join(tmp, "base.png"); img.save(p); layers.append((p, 0, talk, False))
    hook = e.get("hook") or {}
    if hook.get("text"):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); box(ImageDraw.Draw(img), hook["text"], 430, 78, GREEN, CREAM, 16)
        p = os.path.join(tmp, "hook.png"); img.save(p); layers.append((p, 0, min(float(hook.get("seconds", 2.5)), talk), True))
    for i, (piece, (a, b)) in enumerate(zip(pieces, times)):
        parts = chunks(words_of(piece.get("caption", "")))
        total_chars = sum(len(w) for part in parts for w, _ in part) or 1
        s = a
        for j, part in enumerate(parts):
            dur = (b - a) * sum(len(w) for w, _ in part) / total_chars
            p = os.path.join(tmp, f"c{i}_{j}.png"); caption_png(part, p)
            layers.append((p, s, s + dur + (gap if j == len(parts) - 1 and i < len(pieces) - 1 else 0), True)); s += dur
    end = e.get("end") or {}
    end_s = float(end.get("seconds", 3)) if end else 0
    if end:
        img = Image.new("RGBA", (W, H), GREEN); d = ImageDraw.Draw(img)
        if e.get("logo"):
            big = Image.open(src("logo")).convert("RGBA"); big.thumbnail((500, 500)); img.alpha_composite(big, ((W - big.width) // 2, 380))
        box(d, end.get("title", ""), 1060, 70, CREAM, GREEN, 18); box(d, end.get("cta", "Join Course"), 1320, 76, GREEN, GOLD, 20)
        box(d, end.get("site", "azanguru.com"), 1515, 44, CREAM, GREEN, 30, bold=False)
        p = os.path.join(tmp, "end.png"); img.save(p)

    # 3. picture: punch-in on every second piece, graphics on top, end card fades in
    total = talk + end_s
    zoomed = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in times[1::2]) if e.get("zoom", "alternate") == "alternate" else "0"
    Z = 1.14; zw, zh = int(W * Z) // 2 * 2, int(H * Z) // 2 * 2
    cmd = [ff, "-v", "error", "-y", "-i", cut_v, "-i", cut_a]
    chain = (f"[0:v]tpad=stop_mode=clone:stop_duration={end_s + 0.5:.2f},split[wide][b];[b]scale={zw}:{zh},crop={W}:{H}:{(zw - W) // 2}:{int((zh - H) * 0.3)}[tight];"
             f"[wide][tight]overlay=0:0:enable='{zoomed or 0}'[x0]")
    for i, (png, a, b, slide) in enumerate(layers):
        cmd += ["-i", png]
        y = f"if(lt(t-{a:.3f},0.14),46*(1-(t-{a:.3f})/0.14),0)" if slide else "0"
        chain += f";[x{i}][{i + 2}:v]overlay=x=0:y='{y}':enable='between(t,{a:.3f},{b:.3f})'[x{i + 1}]"
    n = len(layers)
    if end:
        cmd += ["-loop", "1", "-t", f"{end_s:.2f}", "-i", os.path.join(tmp, "end.png")]
        chain += f";[{n + 2}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,setpts=PTS+{talk:.3f}/TB[endc];[x{n}][endc]overlay=0:0:enable='gte(t,{talk:.3f})'[x{n + 1}]"
        n += 1
    v = e.get("voice", {})
    af = ["highpass=f=70"] + (["afftdn=nf=-28"] if v.get("denoise", True) else []) + \
         ([f"equalizer=f=120:t=q:w=1:g={float(v.get('bass', 3))}"] if v.get("bass", 3) else []) + \
         ["acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120", f"loudnorm=I={float(v.get('loudness', -14))}:TP=-1.5:LRA=9"]
    chain += f";[1:a]{','.join(af)},apad=whole_dur={total:.2f}[voice]"
    mix = "[voice]"
    if e.get("sfx"):
        hits = [a for a, _ in times[1:]] if e.get("zoom", "alternate") == "alternate" else []
        hits = hits[::2] if hits else []
        sfx = []
        for k, at in enumerate(hits):
            chain += (f";anoisesrc=d=0.32:c=pink:a=0.5:r=48000,highpass=f=700,lowpass=f=5200,afade=t=in:d=0.16,afade=t=out:st=0.16:d=0.16,"
                      f"volume=0.07,adelay={int(max(0, at - 0.18) * 1000)}:all=1[w{k}]"); sfx.append(f"[w{k}]")
        if end:
            chain += (f";sine=f=880:d=0.12:r=48000,afade=t=out:st=0.02:d=0.1,volume=0.12,adelay={int(talk * 1000)}:all=1[pop]"); sfx.append("[pop]")
        if sfx:
            chain += f";[voice]{''.join(sfx)}amix=inputs={len(sfx) + 1}:normalize=0:duration=first[mixed]"; mix = "[mixed]"
    cmd += ["-filter_complex", chain, "-map", f"[x{n}]", "-map", mix, "-t", f"{total:.2f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
            "-movflags", "+faststart", out]
    run(cmd)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"done {os.path.relpath(out)}  {total:.1f}s  {os.path.getsize(out) / 1e6:.1f} MB  talk {talk:.1f}s in {len(pieces)} pieces")
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("listen", "render", "check"):
        sys.exit(__doc__)
    cmd, target = sys.argv[1], sys.argv[2]
    if cmd == "listen":
        save = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
        listen(target, save)
    elif cmd == "render":
        render(target)
    else:
        out = render(target)
        e = json.load(open(target, encoding="utf-8"))
        cut = os.path.join(tempfile.mkdtemp(), "talk.wav")   # listen to the talk only, not the end card
        run([ffmpeg(), "-v", "error", "-y", "-i", out, "-t", f"{duration(out) - float((e.get('end') or {}).get('seconds', 0)):.2f}", "-vn", cut])
        print("\nListening to the result:")
        listen(cut)


if __name__ == "__main__":
    main()
