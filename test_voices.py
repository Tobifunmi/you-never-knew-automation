"""
test_voices.py — audition the Kokoro narration voice pool.

Renders the same sample line in every voice that passes the
"narration_voice" rules in config.json, plus the fallback voice, into
work/voice_samples/<voice>.wav so you can listen side by side before
the pool goes live. Also prints which voice the picker WOULD choose for
the next few fact numbers.

Usage:
    python test_voices.py                 # pool + fallback
    python test_voices.py --all           # every English voice in the table
    python test_voices.py --text "..."    # custom sample line
"""

import argparse
from pathlib import Path

import soundfile as sf

from engines import kokoro, numbering

SAMPLE = (
    "Did you know that octopuses have three hearts? Two pump blood to the "
    "gills, while the third keeps it moving through the rest of the body."
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="render every voice in the table")
    parser.add_argument("--text", default=SAMPLE)
    args = parser.parse_args()

    rules = kokoro.load_voice_rules()
    table = kokoro.load_voice_table()
    fallback = rules.get("fallback_voice", kokoro.DEFAULT_FALLBACK_VOICE)

    pool = table if args.all else kokoro.eligible_voices(rules, table)
    ids = [v["id"] for v in pool]
    if fallback not in ids:
        ids.append(fallback)

    print(f"Rules: {rules}")
    print(f"Eligible pool ({len(kokoro.eligible_voices(rules, table))}): "
          f"{', '.join(v['id'] for v in kokoro.eligible_voices(rules, table)) or '(none - fallback only)'}")

    out_dir = Path("work/voice_samples")
    out_dir.mkdir(parents=True, exist_ok=True)
    grades = {v["id"]: v["grade"] for v in table}
    for voice_id in ids:
        audio = kokoro._synthesize(args.text, voice_id)
        path = out_dir / f"{voice_id}.wav"
        sf.write(str(path), audio, kokoro.SAMPLE_RATE)
        print(f"  {voice_id:<12} grade {grades.get(voice_id, '?'):<3} -> {path}")

    # Preview ignores repeat-avoidance between these hypothetical facts;
    # in real runs each pick also avoids the last few voices in videos.json.
    start = numbering.get_next_fact_number()
    print(f"\nPicker preview for the next facts (from {start}):")
    for n in range(start, start + 6):
        voice, reason = kokoro.pick_voice(n, rules=rules, voices=table, recent=[])
        print(f"  fact {n}: {voice}  ({reason})")


if __name__ == "__main__":
    main()
