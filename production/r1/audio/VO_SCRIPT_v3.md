# Voiceover Script — v3 (final, ready for neural TTS)

Same core meaning as v2, with explicit pacing/breathing/emphasis marks for a
natural, cinematic delivery. These marks are guidance for the TTS settings,
not literal punctuation to read aloud.

---

## A/B sample (identical across the 3 candidate voices — for fair comparison)

> **A. Opening** — quiet, thoughtful, low energy. Slow, soft, a little intimate.
>
> `Every mind begins with scattered goals.`
>
> **B. Reveal** — calm but firm, building intent. Slightly faster, more resolve.
>
> `Direction turns that noise into a single line.`
>
> **C. Tagline** — resolved, confident, cinematic close. Steady, warm, final.
>
> `Discipline creates excellence.`

---

## Full reel script (final)

- **Scene 1 — Study:**  "Every mind begins with scattered goals."
- **Scene 2 — Order:**  "But direction turns that noise into a single line."
- **Scene 3 — Reveal:** "Discipline."  *(single word, weight)*
- **Scene 4 — Brand:**  "Officium Supremum — where guidance gives direction."
- **Scene 5 — Closing:** "Discipline creates excellence."

---

## Voice direction (applies to whichever voice you approve)

- **Rate:** ~145–155 wpm — slower than default, unhurried gravitas.
- **Tone:** conversational authority — confident, warm, never shouting.
- **Breathing:** natural micro-pauses at commas and periods; a soft in-breath
  before "Discipline." in Scene 3.
- **Emotional arc:** quiet + intimate in A → firm + purposeful in B →
  resolved + confident in C.
- **Emphasis:** "single line" and "excellence" get a gentle lift; nothing loud.
- **No:** robotic rhythm, exaggerated motivation, unnatural emphasis.

## TTS parameter targets (ElevenLabs)
- Model: `eleven_multilingual_v2` (best Indian English + emotional range).
- Stability: `0.40` (natural variance, not wobbly).
- Similarity boost: `0.78`.
- Style: `0.50` (cinematic, controlled intensity).
- Speaker boost: `true`.
