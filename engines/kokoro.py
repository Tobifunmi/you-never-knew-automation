"""
engines/kokoro.py

Narration via Kokoro-82M (github.com/hexgrad/kokoro) — an 82M-parameter,
Apache-2.0-licensed, fully local/offline TTS model. Runs entirely on
CPU, no API key, no character limit, no usage tracking needed here
(nothing external is being called, so there's no quota to log).

Swapped in for engines/elevenlabs.py: ElevenLabs' free tier caps out
around 6 videos/month (10,000 chars/mo ÷ ~1,700 chars/video), which was
already tight at 2x/week and a hard blocker for daily posting. Kokoro
has no such cap, and its Apache-2.0 license is commercial-use-safe from
day one (ElevenLabs' free tier explicitly is not) — closes a licensing
gap that was already flagged as a future blocker, not just a cost one.

Interface (generate_narration signature + return shape, NarrationError)
is kept identical to the ElevenLabs module on purpose, so nothing
downstream needed to change beyond main.py's narration file extension
(.mp3 -> .wav — Kokoro outputs WAV natively via soundfile; there's no
reason to add an unnecessary transcode step just to keep the old
extension).

SETUP REQUIRED (one-time, not automatic):
  - The `espeak-ng` SYSTEM package (not pip-installable) must be
    present. Windows: download the .msi from
    https://github.com/espeak-ng/espeak-ng/releases and run it.
    Linux/CI: `apt-get install espeak-ng` (already added to
    .github/workflows/daily-video.yml alongside ffmpeg).
  - First run downloads ~327MB of model weights from Hugging Face
    (cached afterward at ~/.cache/huggingface — CI caches this
    directory across runs; see the workflow file). This means the
    FIRST local run needs a working internet connection and will be
    noticeably slower than every run after it.
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path

import numpy as np
import soundfile as sf
from dotenv import load_dotenv

from . import usage_tracker

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
VOICES_TABLE_PATH = ROOT / "assets" / "kokoro_voices.json"
CONFIG_PATH = ROOT / "config.json"
VIDEOS_DB_PATH = ROOT / "database" / "videos.json"

# --- Voice selection -------------------------------------------------
# Each video gets ONE narrator voice, picked at random from the voices
# in assets/kokoro_voices.json that pass the "narration_voice" rules in
# config.json (accents, genders, min_grade, avoid_repeat_last). The pick
# is seeded by fact_number, so a rerun of the same fact gets the same
# voice. The chosen voice is returned and saved into videos.json as
# "narration_voice" so analytics can later compare voices.
#
# FALLBACK_VOICE ("am_adam" — the original single voice) is used when:
#   - no voice passes the rules, or the table/config can't be read, or
#   - generation with the picked voice raises (retried once with it).
# am_adam is graded F+ in VOICES.md, so it would never pass min_grade on
# its own — it's kept in the random pool via "always_include" in config.json.
#
# KOKORO_VOICE_ID (env var) still works as a hard override: if set, the
# random picker is skipped entirely. Handy for auditioning one voice.
DEFAULT_FALLBACK_VOICE = "am_adam"
FORCED_VOICE_ID = os.getenv("KOKORO_VOICE_ID")  # None unless deliberately set

GRADE_ORDER = ["F", "F+", "D-", "D", "D+", "C-", "C", "C+", "B-", "B", "B+", "A-", "A", "A+"]

SPEED = float(os.getenv("KOKORO_SPEED", "1.0"))
SAMPLE_RATE = 24000  # Kokoro's native output rate, fixed by the model

# Short silence between hook/fact/ending chunks so the concatenated
# audio doesn't sound abruptly stitched together. ~250ms is a natural
# breath-pause length; tune via KOKORO_PAUSE_SECONDS if it sounds off.
PAUSE_SECONDS = float(os.getenv("KOKORO_PAUSE_SECONDS", "0.25"))

# One KPipeline per language code ("a" American, "b" British). They all
# share ONE loaded model (passed via model=), so allowing British voices
# doesn't load the ~327MB weights a second time — only the G2P differs.
_pipelines: dict = {}


class NarrationError(Exception):
    pass


def build_narration_text(script: dict) -> str:
    """
    Concatenate hook + fact narrations + ending into one narration
    script. Joined with double-newlines (not spaces, as the ElevenLabs
    version did) — Kokoro's pipeline splits on '\\n+' by default, so
    this chunks generation naturally at hook/fact/ending boundaries
    rather than sending one long unbroken block through the model.
    Newlines aren't spoken; this only affects internal chunking.
    """
    parts = [script["hook"]]
    for fact in script["facts"]:
        parts.append(fact["narration"])
    parts.append(script["ending"])
    return "\n\n".join(parts)


def load_voice_table(path: Path = VOICES_TABLE_PATH) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["voices"]


def load_voice_rules(path: Path = CONFIG_PATH) -> dict:
    if not Path(path).exists():
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8")).get("narration_voice", {}) or {}


def recent_voices(limit: int, path: Path = VIDEOS_DB_PATH) -> list[str]:
    """Voices used by the most recent videos (by fact_number), newest last."""
    if limit <= 0 or not Path(path).exists():
        return []
    try:
        videos = json.loads(Path(path).read_text(encoding="utf-8")).get("videos", [])
    except (OSError, ValueError):
        return []
    used = [v for v in videos if v.get("narration_voice") and v.get("fact_number") is not None]
    used.sort(key=lambda v: v["fact_number"])
    return [v["narration_voice"] for v in used[-limit:]]


def _grade_rank(grade: str) -> int:
    return GRADE_ORDER.index(grade) if grade in GRADE_ORDER else -1


def eligible_voices(rules: dict, voices: list[dict]) -> list[dict]:
    """Voices passing the accent/gender/grade rules, plus any "always_include" voices (ignores repeats)."""
    accents = {a.lower() for a in rules.get("accents", ["american"])}
    genders = {g.lower() for g in rules.get("genders", ["female", "male"])}
    min_rank = _grade_rank(rules.get("min_grade", "C"))
    pool = [
        v for v in voices
        if v["accent"] in accents
        and v["gender"] in genders
        and _grade_rank(v["grade"]) >= min_rank
    ]
    # "always_include" voices join the pool regardless of the accent/
    # gender/grade rules (e.g. am_adam, the channel's original voice).
    pool_ids = {v["id"] for v in pool}
    for voice_id in rules.get("always_include", []):
        match = next((v for v in voices if v["id"] == voice_id), None)
        if match and voice_id not in pool_ids:
            pool.append(match)
            pool_ids.add(voice_id)
    return pool


def pick_voice(fact_number, rules: dict | None = None, voices: list[dict] | None = None,
               recent: list[str] | None = None) -> tuple[str, str]:
    """
    Returns (voice_id, reason). Never raises: any problem with the rules,
    the table, or an empty pool falls back to the fallback voice.
    """
    if FORCED_VOICE_ID:
        return FORCED_VOICE_ID, "forced by KOKORO_VOICE_ID env var"

    try:
        rules = load_voice_rules() if rules is None else rules
    except (OSError, ValueError) as e:
        return DEFAULT_FALLBACK_VOICE, f"fallback (couldn't read config.json: {e})"
    fallback = rules.get("fallback_voice", DEFAULT_FALLBACK_VOICE)

    try:
        voices = load_voice_table() if voices is None else voices
    except (OSError, ValueError, KeyError) as e:
        return fallback, f"fallback (couldn't read {VOICES_TABLE_PATH.name}: {e})"

    pool = eligible_voices(rules, voices)
    if not pool:
        return fallback, "fallback (no voice matches the narration_voice rules)"

    avoid_n = int(rules.get("avoid_repeat_last", 0))
    recent = recent_voices(avoid_n) if recent is None else recent[-avoid_n:] if avoid_n else []
    fresh = [v for v in pool if v["id"] not in recent]
    # If the pool is so small that avoiding repeats empties it, allow repeats
    # rather than dropping to the fallback.
    candidates = fresh or pool

    rng = random.Random(fact_number)  # random across videos, stable on reruns
    choice = rng.choice(candidates)
    return choice["id"], f"random pick from {len(candidates)} eligible voice(s)"


def _lang_code_for(voice_id: str) -> str:
    # Kokoro voice IDs start with their language code: a=American, b=British.
    return voice_id[0]


def _get_pipeline(lang_code: str):
    if lang_code not in _pipelines:
        from kokoro import KPipeline  # deferred: importing/loading is slow
        shared_model = next(iter(_pipelines.values())).model if _pipelines else True
        _pipelines[lang_code] = KPipeline(lang_code=lang_code, model=shared_model)
    return _pipelines[lang_code]


def _synthesize(text: str, voice_id: str) -> np.ndarray:
    pipeline = _get_pipeline(_lang_code_for(voice_id))
    generator = pipeline(text, voice=voice_id, speed=SPEED)

    chunks = []
    pause = np.zeros(int(PAUSE_SECONDS * SAMPLE_RATE), dtype=np.float32)
    for result in generator:
        if result.audio is None:
            continue  # an empty/whitespace-only split segment; skip it
        audio_np = result.audio.numpy().astype(np.float32)
        if chunks:
            chunks.append(pause)
        chunks.append(audio_np)

    if not chunks:
        raise NarrationError(f"Kokoro produced no audio output with voice {voice_id}.")
    return np.concatenate(chunks)


def generate_narration(script: dict, output_path: str) -> dict:
    """
    Runs Kokoro locally for the full script narration, saves WAV to
    output_path. No character limit, no API key — nothing external is
    called once the model weights (and the chosen voice file) are cached.
    """
    text = build_narration_text(script)
    rules = {}
    try:
        rules = load_voice_rules()
    except (OSError, ValueError):
        pass
    fallback = rules.get("fallback_voice", DEFAULT_FALLBACK_VOICE)

    voice_id, reason = pick_voice(script.get("fact_number"))
    print(f"Narration voice: {voice_id} ({reason})")

    try:
        full_audio = _synthesize(text, voice_id)
    except Exception as first_error:
        if voice_id == fallback:
            raise NarrationError(f"Kokoro generation failed: {first_error}") from first_error
        print(f"WARNING: voice {voice_id} failed ({first_error}); retrying with fallback {fallback}")
        try:
            full_audio = _synthesize(text, fallback)
            voice_id = fallback
        except Exception as e:
            raise NarrationError(
                f"Kokoro generation failed with {voice_id} and fallback {fallback}: {e}"
            ) from e

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_path), full_audio, SAMPLE_RATE)

    duration = round(len(full_audio) / SAMPLE_RATE, 2)

    # Unlike the paid engines this replaced, there's no credit spent
    # here — this is purely a production counter for the dashboard
    # ("N videos narrated locally"), so it's only logged on success.
    usage_tracker.log_call("kokoro", fact_number=script.get("fact_number"))

    return {
        "path": str(output_path),
        "duration_seconds": duration,
        "character_count": len(text),
        "voice": voice_id,
    }
