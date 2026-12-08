#!/usr/bin/env python3
"""
ElevenLabs neural VO sample generator — R1 / Officium Supremum.

Runs ONLY when an API key is present:
    ELEVENLABS_API_KEY=xxx python3 production/r1/audio/gen_elevenlab_samples.py

Requires: python3, `requests` (or urllib), ffmpeg.
Downloads: ElevenLabs SDK (pip install elevenlabs) or plain HTTP.

What it does:
  1. Reads ELEVENLABS_API_KEY from the environment.
  2. Fetches the voice library.
  3. Scores voices for "Indian English / male / mature / deep" fit
     (name + labels). Presents the top-3 candidates.
  4. Renders the 3 A/B lines (from VO_SCRIPT_v3.md) with each candidate,
     using the cinematic TTS params, and saves a WAV per voice.

No key present -> exits with a clear message (never fakes output).
"""
import os
import sys
import json
import subprocess
import urllib.request
import urllib.error

API_BASE = "https://api.elevenlabs.io/v1"
VOICE_PATH = f"{API_BASE}/voices"
TTS_PATH = f"{API_BASE}/text-to-speech/{{voice_id}}"

SAMPLES = [
    "Every mind begins with scattered goals.",
    "Direction turns that noise into a single line.",
    "Discipline creates excellence.",
]

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "samples"))
ENV_KEY = "ELEVENLABS_API_KEY"

# Scores: (Indian English, male, mature/deep, quality name match)
def score_voice(v):
    name = (v.get("name") or "").lower()
    labels = {k.lower(): str(v).lower() for k, v in (v.get("labels") or {}).items()}
    combined = name + " " + " ".join(labels.values())
    score = 0
    if "indian" in combined or "hindi" in combined or "telugu" in combined or "tamil" in combined or "marathi" in combined:
        score += 3
    if "male" in combined or "man" in combined:
        score += 2
    for w in ("mature", "deep", "professional", "deep", "warm", "authoritative", "cinematic", "narrator", "advertisement", "commercial"):
        if w in combined:
            score += 1
    # Penalise clearly-feminine or childlike
    for w in ("female", "woman", "girl", "child", "boy", "young"):
        if w in combined:
            score -= 3
    return score


def http_json(url, method="GET", token=None, payload=None):
    req = urllib.request.Request(url, method=method)
    req.add_header("Accept", "application/json")
    if token:
        req.add_header("xi-api-key", token)
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req.add_header("Content-Type", "application/json")
        req.data = data
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    key = os.environ.get(ENV_KEY, "").strip()
    if not key:
        print("NO_API_KEY")
        print(f"ElevenLabs API key not found (env `{ENV_KEY}`).")
        print("Set it, e.g.  ELEVENLABS_API_KEY=xxx python3 ...")
        print("No samples were generated (nothing was faked).")
        return 2

    try:
        lib = http_json(VOICE_PATH, token=key)
    except Exception as e:
        print("VOICE_FETCH_FAILED")
        print(f"Could not fetch voice library: {e}")
        return 1

    voices = lib.get("voices", [])
    scored = sorted((score_voice(v), v) for v in voices)
    scored.reverse()
    top = [v for s, v in scored if s >= 3][:3]
    if not top:
        top = [v for s, v in scored][:3]

    print("TOP_CANDIDATES")
    for v in top:
        print(" -", v.get("name"), "|", v.get("labels") or {})

    params = {
        "stability": 0.40,
        "similarity_boost": 0.78,
        "style": 0.50,
        "use_speaker_boost": True,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    written = []
    for v in top:
        slug = "".join(ch for ch in (v.get("name") or "voice").lower() if ch.isalnum())
        wav = os.path.join(OUT_DIR, f"eleven_{slug}_sample.wav")
        mp3tmp = wav + ".mp3"
        parts = []
        for i, text in enumerate(SAMPLES, 1):
            payload = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": params,
            }
            try:
                resp = http_json(
                    TTS_PATH.format(voice_id=v["voice_id"]), "POST", key, payload
                )
            except Exception as e:
                print(f"TTS_FAILED {v.get('name')}: {e}")
                continue
            name = f"{wav}.part{i}.mp3"
            with open(name, "wb") as f:
                f.write(resp if isinstance(resp, bytes) else b"")
            parts.append(name)

        if not parts:
            continue
        concat = os.path.join(OUT_DIR, f"eleven_{slug}_concat.txt")
        with open(concat, "w") as f:
            for p in parts:
                f.write(f"file '{p}'\n")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", concat, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", wav],
            check=False,
        )
        for p in parts:
            try:
                os.remove(p)
            except OSError:
                pass
        written.append(wav)

    print("WRITTEN")
    for w in written:
        print(" -", w, os.path.getsize(w), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
