#!/usr/bin/env python3
"""Founder voice clone with a self-check: every sentence is transcribed and retried if the
model added or dropped words. usage: tts_checked.py <input_dir> <output_dir>"""
import difflib, json, os, re, shutil, subprocess, sys
import torch, torchaudio as ta
if not torch.cuda.is_available():
    _load = torch.load
    torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": "cpu"})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

IN, OUT = sys.argv[1], sys.argv[2]
DEV = "cuda" if torch.cuda.is_available() else "cpu"
CLI, MODEL = "/opt/homebrew/bin/whisper-cli", os.path.expanduser("~/models/ggml-large-v3-turbo-q5_0.bin")
asr = None
if not os.path.exists(CLI):
    from transformers import pipeline
    asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=DEV)


def heard(path):
    if asr:
        wav, sr = ta.load(path)
        a = ta.functional.resample(wav, sr, 16000)[0].numpy()
        return asr(a, generate_kwargs={"language": "hindi", "task": "transcribe"})["text"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", path + ".16.wav"], check=True)
    return subprocess.run([CLI, "-m", MODEL, "-l", "hi", "-nt", "-f", path + ".16.wav"], capture_output=True, text=True).stdout


def norm(s):
    s = re.sub(r"[^ऀ-ॿ]", "", s)
    for a, b in (("़", ""), ("ं", ""), ("ँ", ""), ("ी", "ि"), ("ू", "ु"), ("।", "")):
        s = s.replace(a, b)
    return s


def trim(w, sr):
    """Cut silence at both ends."""
    loud = (w[0].abs() > 0.012).nonzero()
    if len(loud) == 0:
        return w
    return w[:, max(0, int(loud[0]) - int(sr * 0.04)):min(w.shape[1], int(loud[-1]) + int(sr * 0.12))]


script = open(IN + "/script.txt", encoding="utf-8").read().strip()
parts = [p.strip() for p in re.split(r"(?<=[।.!?])\s+", script) if p.strip()]
tts = ChatterboxMultilingualTTS.from_pretrained(device=torch.device(DEV))
wavs, segs, report, pos = [], [], [], 0.0
for i, p in enumerate(parts):
    best = None
    for attempt in range(6):
        torch.manual_seed(1000 * i + attempt)
        w = trim(tts.generate(p, language_id="hi", audio_prompt_path=IN + "/voice_ref.wav",
                              cfg_weight=0.5 if attempt % 2 else 0.3, exaggeration=0.45, temperature=0.65).cpu(), tts.sr)
        f = f"{OUT}/part{i:02d}.wav"
        ta.save(f, w, tts.sr)
        got, want = norm(heard(f)), norm(p)
        score = difflib.SequenceMatcher(None, want, got).ratio() - max(0.0, len(got) / max(1, len(want)) - 1.1)
        if best is None or score > best[0]:
            best = (score, w, got)
        if score >= 0.88:
            break
    score, w, got = best
    report.append({"sentence": i + 1, "score": round(score, 2), "tries": attempt + 1})
    print(report[-1], flush=True)
    gap = torch.zeros(1, int(tts.sr * 0.22))
    wavs += [w, gap]
    d = (w.shape[1] + gap.shape[1]) / tts.sr
    segs.append({"start": pos, "end": pos + d}); pos += d
ta.save(OUT + "/speech.wav", torch.cat(wavs, dim=1), tts.sr)
json.dump(segs, open(OUT + "/segments.json", "w"))
json.dump(report, open(OUT + "/voice_check.json", "w"))
print("total seconds", round(pos, 1))
