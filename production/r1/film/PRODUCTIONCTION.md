# R1 — Brand Anthem · Production Manifest

Final film: **`R1_brand_anthem_FINAL.mp4`** — 1080×1920, 30 fps, H.264 + AAC, 20.00 s.
Instagram delivery: **`R1_brand_anthem_instagram.mp4`** (44 MB, CRF 22).

## Narrative / scene cut list (frames = 30 fps)

| Scene | Time | Frames | Content |
|---|---|---|---|
| S1 | 0.0–4.6 | 0–137 | Study opening — cinematic desk, lamp light, seated student, slow push-in. VO-a |
| S2 | 4.6–9.5 | 138–284 | Hard cut. Scattered shards glide into a single line (order emerges). VO-b. whoosh |
| S3 | 9.5–13.5 | 285–404 | DISCIPLINE reveal — kinetic serif, carve shadow, glint sweep, sub-line. VO-c. riser→impact |
| S4 | 13.5–16.5 | 405–494 | Hard cut. Brand lockup — real logo on near-black panel, name, tagline. VO-d |
| S5 | 16.5–20.0 | 495–599 | Hard cut. Closing: philosophy lines, website, burgundy CTA pill. VO-e |

Designed cuts confirmed at t = 4.6 / 9.5 / 13.5 / 16.5; no other jumps in the 600-frame continuity check.

## Audio

- VO: macOS `say` voice **Daniel** (deep male, en_GB), rate 158 wpm.
  Lines: `audio/vo/vo_a..e.wav`; durations in `audio/vo/vo_durations.json`.
- VO timeline (s): a@0.50, b@5.00, c@10.20, d@13.90, e@17.70.
- Music/SFX synthesized in `audio/make_master.py`: warm detuned-string pad, drone,
  sub pulse (72 bpm), riser→impact (10.4), whoosh (4.6), brand swell (13.0),
  final pulse (16.6). Mixed to `audio/master.wav` (stereo 44.1 kHz).
- Final mix: loudnorm I=−14 LUFS, TP=−1.5, LRA=11 (applied at mux).

## Editable source / render path

- `R1_film_engine.py` — the entire film engine (scenes, easing, parallax, text,
  camera push, grain). Run `python3 R1_film_engine.py` → writes `frames/frame_*.png`.
- `frames/` — 600 full-res frames.
- `audio/make_vo.py` → `audio/make_master.py` → `audio/master.wav`.
- Re-encode video: `ffmpeg -framerate 30 -i frames/frame_%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p R1_brand_anthem_v2.mp4`
- Re-mux: `ffmpeg -i R1_brand_anthem_v2.mp4 -i audio/master.wav -filter_complex "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest R1_brand_anthem_FINAL.mp4`

## Assets used

- `../../logo/web-logo.png` — real brand mark (composited as-is, **not** recoloured).
- Fonts: Palatino Bold (serif hero), Helvetica Neue (sans sub-lines).

## Deliverables

- `R1_brand_anthem_FINAL.mp4` — master (252 MB)
- `R1_brand_anthem_instagram.mp4` — IG-ready (44 MB)
- `cover_reveal_916.jpg` / `cover_reveal_square.jpg` and same for `brand`, `closing`
- `R1_contact_sheet_v2.png` — 12-thumbnail review sheet

## QA results

- `../../tools/verify_film.py`: 13/13 checks pass (frame count, scene luma, reveal
  type present, brand logo present, closing pill present, all five VO lines audible).
- `../../tools/check_continuity.py`: only the 4 designed cuts jump; motion smooth.
