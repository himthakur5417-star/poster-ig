#!/usr/bin/env python3
"""Generate VO lines with macOS 'say' (Daniel, deep male), convert to wav,
and report durations so the mixing stage can place them on the timeline."""
import os, subprocess, json

ROOT = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(ROOT, 'vo')
os.makedirs(VO, exist_ok=True)

VOICE = 'Daniel'
RATE = '158'   # words-per-minute; slightly slower for gravitas

LINES = {
    'a': "A student's mind is full of scattered goals.",
    'b': "But direction turns noise into a single line.",
    'c': "Discipline.",
    'd': "Officium Supremum. Where guidance gives direction.",
    'e': "Discipline creates independence.",
}

def duration(path):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
         '-of', 'default=nw=1:nk=1', path],
        capture_output=True, text=True)
    return float(out.stdout.strip())

durs = {}
for key, text in LINES.items():
    aiff = os.path.join(VO, f'vo_{key}.aiff')
    wav = os.path.join(VO, f'vo_{key}.wav')
    subprocess.run(['say', '-v', VOICE, '-r', RATE, '-o', aiff, text],
                   check=True)
    subprocess.run(['ffmpeg', '-y', '-i', aiff, '-ac', '1', '-ar', '44100',
                    wav], capture_output=True, check=True)
    durs[key] = round(duration(wav), 3)
    os.remove(aiff)
    print(key, durs[key], text)

with open(os.path.join(VO, 'vo_durations.json'), 'w') as fh:
    json.dump(durs, fh, indent=2)
print('durations:', durs)
