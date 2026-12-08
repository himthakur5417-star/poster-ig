#!/bin/bash
# Generate three distinct male voice samples, same 3 lines each, for A/B comparison.
set -euo pipefail

OUT="production/r1/audio/samples"
mkdir -p "$OUT"

LINES="Every mind begins with scattered goals. Direction turns that noise into a single line. Discipline creates excellence."

render() {
  local voice="$1" slug="$2" rate="$3"
  # render each line separately so spacing is controlled, then concatenate
  local tmpdir="$(mktemp -d)"
  local parts=()
  local i=0
  local line
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    i=$((i+1))
    local f="$tmpdir/line_${i}.m4a"
    say -v "$voice" -r "$rate" --data-format=LEI16@44100 "$line" -o "$tmpdir/raw_${i}.wav" 2>/dev/null || \
      say -v "$voice" -r "$rate" "$line" -o "$tmpdir/raw_${i}.wav"
    ffmpeg -y -loglevel error -i "$tmpdir/raw_${i}.wav" -af "apad=pad_dur=0.45" "$f"
    parts+=("$f")
  done <<< "$LINES"
  # concat
  printf '%s\n' "${parts[@]/#/file '}" | sed "s/$/'/" > "$tmpdir/list.txt"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$tmpdir/list.txt" \
    -ar 48000 -ac 2 "$OUT/${slug}_sample.wav"
  rm -rf "$tmpdir"
}

# Three distinct natural male candidates
render "Ralph" "ralph" 148
render "Reed" "reed"   146
render "Rocko" "rocko" 144

echo "Samples written to $OUT:"
ls -la "$OUT"
