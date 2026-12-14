# AzanGuru free clone-video stack (checked 15 Dec 2026, Kaggle T4 16 GB)

Rule: code AND weights must allow commercial use. Search-level check only; read each repo's LICENSE yourself before real use.

## Voice (TTS + cloning)
| Model | Code / weights | Hindi | T4 | Notes |
|---|---|---|---|---|
| Chatterbox Multilingual (Resemble AI) | MIT / MIT (per vendor pages) | Yes, Devanagari, 23 langs | Yes (~0.5B) | Ref 5-10 s clean (sources differ 3-30 s). Use cfg_weight=0 for cross-language accent. Has built-in watermark. |
| IndicF5 (AI4Bharat) | MIT / HF card says MIT, gated | Yes, 11 Indic langs | Yes | F5-TTS base weights are CC-BY-NC, so the MIT label needs a manual check. Treated as REJECTED until proven. |
| Indic Parler-TTS | Apache-2.0 / Apache-2.0 (gated) | Yes | Yes | Describes voices by text, NOT zero-shot cloning; needs OpenVoice v2 on top (extra step, not tried). |
| XTTS-v2, F5-TTS | CPML / CC-BY-NC | - | - | Rejected (non-commercial). |

## Lip-sync (real video + new audio)
| Model | Code / weights | Face res | T4 | Notes |
|---|---|---|---|---|
| MuseTalk 1.5 (Tencent) | MIT / "any purpose, even commercial" | 256x256 face crop pasted back | Yes, fast (near real-time on bigger GPUs) | Disclaimer: helper models (whisper, sd-vae, dwpose, S3FD) have own licences. Mirrors show other licence tags (BSD / openrail) = unconfirmed. |
| LatentSync 1.5 / 1.6 (ByteDance) | Repo Apache-2.0 / HF card says openrail++ | 256 (1.5) / 512 (1.6) | 1.5 ~8 GB ok; 1.6 needs ~18 GB = does NOT fit T4 | Slow diffusion. InsightFace parts reported non-commercial = risk. Fallback only. |
| Wav2Lip original | non-commercial | 96 px | - | Rejected. |

## Pick
- Voice: Chatterbox Multilingual. Lip-sync: MuseTalk 1.5.
- Fallback: LatentSync 1.5 (if MuseTalk mouth looks poor) after a licence check of InsightFace parts. For voice fallback, none clean yet; IndicF5 only if its weights licence is confirmed.

## Honest unknowns
- Notebook is NOT run yet (no GPU here). Pinned versions and MuseTalk install (mmcv/mmpose build) may need fixes on first Kaggle run.
- Hindi quality of Chatterbox on Hinglish/Urdu-origin words (क़ुरान, अज़ान) is untested; may need spelling tweaks.
- MuseTalk 256 px face may look soft at 1080x1920; consider a face-restore step later (licence check needed).
- Licence claims come from web summaries, not legal review. Get written consent from the founder and label videos "AI-assisted".

## Links
- Chatterbox: https://resemble.ai/learn/models/chatterbox-multilingual , https://github.com/resemble-ai/chatterbox
- MuseTalk: https://huggingface.co/TMElyralab/MuseTalk , https://github.com/TMElyralab/MuseTalk
- LatentSync: https://github.com/bytedance/LatentSync , https://huggingface.co/ByteDance/LatentSync-1.6
- IndicF5: https://huggingface.co/ai4bharat/IndicF5 ; Indic Parler-TTS: https://huggingface.co/ai4bharat/indic-parler-tts
