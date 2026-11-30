from __future__ import annotations

import os
import random
import shutil
import subprocess
from pathlib import Path
import json
import requests

from . import usage_tracker


class MusicError(Exception):
    """Custom exception raised when background audio retrieval or mixing fails."""
    pass


# Map topic / content archetypes to high-quality background music tags on
# Jamendo. Space-separated (not "+"-joined) deliberately: Jamendo's API
# expects multi-value list params as raw space/"+" in the URL, which
# decodes server-side to a real space. `requests` percent-encodes a
# literal '+' character in a params dict value to '%2B' (to disambiguate
# it from an encoded space), which decodes back to a literal "+" on
# Jamendo's end — so a tag string written as "cinematic+ambient" here was
# being sent, and searched for, as the single literal tag
# "cinematic+ambient" (which no track has), not the two tags "cinematic"
# and "ambient". A plain space avoids the ambiguity: requests encodes it
# to a raw "+" on the wire, which is exactly the separator Jamendo's own
# API examples use. This means every "Tier 1" topic-specific search was
# silently returning zero results and every video was landing on the
# generic "cinematic"-only fallback regardless of topic.
VIBE_MAP = {
    "history": "ambient cinematic",
    "space": "space ambient",
    "science": "electronic ambient",
    "tech": "corporate technology",
    "nature": "acoustic documentary",
    "crime": "dark suspense",
    "default": "cinematic ambient",
}

# A track shorter than this sounds choppy/obviously looped even with a
# crossfade-free hard loop, so we never accept anything below this floor.
# A track AT OR ABOVE this floor but shorter than the narration is fine —
# mix_background_music() loops it to fill the remaining length.
MIN_LOOPABLE_DURATION = 15.0

# --- Unfiltered-listing fallback -------------------------------------------
# Added Nov 2026 after Jamendo's filtered search (tags=, order=, search=,
# vocalinstrumental=, durationbetween=) began returning 0 results for every
# query while the plain /tracks listing (limit / offset / include) kept
# working normally. When all filtered tiers come up empty we fall back to
# fetching random pages of the plain listing and filtering locally.
FALLBACK_PAGE_SIZE = 200
FALLBACK_PAGES = 3           # max pages to sample before giving up
FALLBACK_MAX_OFFSET = 20000  # random offsets are drawn from [0, this)
FALLBACK_ENOUGH_CANDIDATES = 25
# Generic "background-friendly" words, scored in addition to the topic tags.
FALLBACK_VIBE_WORDS = {
    "cinematic", "ambient", "atmospheric", "soundtrack", "film", "peaceful",
    "documentary", "downtempo", "electronic", "orchestral", "calm", "dark",
    "space", "chillout", "newage",
}

# --- Local fallback track ---------------------------------------------------
# Absolute last resort if Jamendo is completely unusable: a royalty-free
# track committed to the repo. Must be checked into git (and not ignored by
# .gitignore) so it exists on the GitHub Actions runner too.
# The folder is resolved from this file's location (engines/ -> project
# root), so it works no matter which directory the script is launched from.
# The extension is auto-detected: any file in the folder named
# "<LOCAL_FALLBACK_STEM>.<audio ext>" is used.
# mix_background_music() loops it if it's shorter than the narration.
LOCAL_FALLBACK_DIR = Path(__file__).resolve().parent.parent / "assets" / "music"
LOCAL_FALLBACK_STEM = "Chillout Lofi Live Streaming BGM"
LOCAL_FALLBACK_EXTS = (".mp3", ".wav", ".m4a", ".ogg", ".flac")

MUSIC_BLOCKLIST_PATH = Path("database/music_blocklist.json")


def _find_local_fallback() -> Path | None:
    """
    Returns the bundled fallback track's path, or None if it isn't there.
    Matching is case-insensitive on both name and extension: Linux (the
    GitHub runner) is case-sensitive, so "BGM.MP3" would not match "BGM.mp3"
    with a plain exists() check, even though it works on Windows.
    """
    if not LOCAL_FALLBACK_DIR.is_dir():
        return None
    for candidate in sorted(LOCAL_FALLBACK_DIR.iterdir()):
        if (
            candidate.is_file()
            and candidate.stem.lower() == LOCAL_FALLBACK_STEM.lower()
            and candidate.suffix.lower() in LOCAL_FALLBACK_EXTS
        ):
            return candidate
    return None


def _use_local_fallback(output_path: str) -> dict | None:
    """
    Copies the bundled local fallback track to output_path and returns the
    same result dict shape as a Jamendo download. Returns None (instead of
    raising) if the file is missing so the caller can raise one clear error
    covering every tier.
    """
    source = _find_local_fallback()
    if source is None:
        print(
            f"music: local fallback track '{LOCAL_FALLBACK_STEM}' not found in "
            f"{LOCAL_FALLBACK_DIR} (looked for {', '.join(LOCAL_FALLBACK_EXTS)})."
        )
        return None
    try:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, output_file)
    except Exception as e:
        print(f"music: failed to copy local fallback track: {e}")
        return None

    print(f"music: using local fallback track {source.name}.")
    return {
        "path": str(output_file),
        "track_id": f"local:{source.stem}",
        "track_name": source.stem,
        "track_url": None,
    }


def _load_blocklist() -> set:
    """
    Returns the set of namespaced track IDs (e.g. "jamendo:123456") that
    have caused real problems before (e.g. a YouTube Content ID claim) and
    must never be selected again. Missing/unreadable file just means an
    empty blocklist — this should never crash a pipeline run.
    """
    if not MUSIC_BLOCKLIST_PATH.exists():
        return set()
    try:
        data = json.loads(MUSIC_BLOCKLIST_PATH.read_text(encoding="utf-8"))
        return set(data.get("blocked_track_ids", []))
    except Exception as e:
        print(f"music: failed to read blocklist ({e}), proceeding with an empty one.")
        return set()


def add_to_blocklist(track_id: str, reason: str = "") -> None:
    """
    Adds a track ID (namespaced, e.g. "jamendo:123456") to the persistent
    blocklist so it's never selected again. Safe to call multiple times
    with the same ID. Used by blocklist_track.py for manual additions
    (e.g. after discovering a YouTube Content ID claim) and available for
    the pipeline itself to call if a claim is ever detected automatically
    in the future.
    """
    MUSIC_BLOCKLIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    if MUSIC_BLOCKLIST_PATH.exists():
        try:
            data = json.loads(MUSIC_BLOCKLIST_PATH.read_text(encoding="utf-8"))
        except Exception:
            data = {"blocked_track_ids": [], "reasons": {}}
    else:
        data = {"blocked_track_ids": [], "reasons": {}}

    if track_id not in data["blocked_track_ids"]:
        data["blocked_track_ids"].append(track_id)
    if reason:
        data.setdefault("reasons", {})[track_id] = reason

    MUSIC_BLOCKLIST_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get_vibe_tags(topic: str) -> str:
    """Select appropriate music tags based on topic keywords."""
    topic_lower = topic.lower()
    for key, tags in VIBE_MAP.items():
        if key in topic_lower:
            return tags
    return VIBE_MAP["default"]


def fetch_and_download_background_track(
    topic: str,
    min_duration: float,
    output_path: str,
    client_id: str | None = None,
) -> dict:
    """
    Queries Jamendo API for a background track matching topic vibe tags and
    downloads it locally.

    Preference order:
      1. A track >= min_duration (full narration length) — no looping needed.
      2. If none exists, the LONGEST available track >= MIN_LOOPABLE_DURATION,
         which mix_background_music() will loop to fill the narration length.
      3. Same two tiers again on a broader "cinematic" tag fallback if the
         topic-specific tags returned nothing usable.
      4. If every filtered search returns nothing (Jamendo's search index
         has been seen failing while the plain listing still works), sample
         random pages of the plain unfiltered listing and filter locally
         (instrumental preferred, vibe keywords scored).
      5. If even that fails, use the bundled local track at
         assets/music/ (royalty-free, looped by the mixer if needed).

    Only raises MusicError if nothing at or above MIN_LOOPABLE_DURATION turns
    up in any of the above and the local file is missing — i.e. genuinely no
    usable track exists, not just "nothing long enough to avoid looping."
    """
    client_id = client_id or os.getenv("JAMENDO_CLIENT_ID")
    if not client_id:
        raise MusicError("JAMENDO_CLIENT_ID missing in environment variables.")

    tags = get_vibe_tags(topic)
    url = "https://api.jamendo.com/v3.0/tracks/"

    # NOTE: "audiodownload_allowed" used to be sent as a query filter here,
    # but Jamendo reports it as an unrecognized parameter for /tracks (it's
    # ignored). The same flag is returned on every track, so it's checked
    # client-side in _select() instead.
    params = {
        "client_id": client_id,
        "format": "json",
        "tags": tags,
        "speed": "medium",
        "audioformat": "mp32",  # Good quality VBR MP3
        "order": "popularity_total",
        "limit": 20,
    }

    def _query(query_params: dict) -> list:
        usage_tracker.log_call("jamendo")
        try:
            response = requests.get(url, params=query_params, timeout=15)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            raise MusicError(f"Jamendo API query failed: {e}")

        # Jamendo wraps every response in its own "headers" object reporting
        # whether the call actually succeeded — a 200 HTTP status doesn't
        # mean the query itself worked (quota exhausted, bad params, etc.
        # all come back as HTTP 200 with an empty "results" list otherwise
        # indistinguishable from "genuinely no matching tracks"). Surface
        # this explicitly instead of silently falling through to a generic
        # "no track found" error that hides the real cause.
        api_status = data.get("headers", {})
        if api_status.get("status") == "failed":
            raise MusicError(
                f"Jamendo API reported failure (code {api_status.get('code')}): "
                f"{api_status.get('error_message', 'no error message provided')}"
            )

        # A "success" response can still carry warnings (e.g. unrecognized
        # parameters that were silently ignored). Log them so they're
        # visible in the Actions log instead of invisible.
        if api_status.get("warnings"):
            print(f"music: Jamendo warning: {api_status['warnings']}")

        results = data.get("results", [])
        if not results:
            safe_url = response.url.replace(str(query_params.get("client_id", "")), "***")
            print(f"music: Jamendo returned 0 results for {safe_url}")
        return results

    def _select(results: list) -> dict | None:
        blocklist = _load_blocklist()
        before_count = len(results)
        results = [t for t in results if f"jamendo:{t.get('id')}" not in blocklist]
        removed = before_count - len(results)
        if removed:
            print(f"music: blocklist removed {removed} candidate track(s) from consideration.")

        # Only tracks Jamendo allows us to download. (Missing flag is treated
        # as allowed so older responses without the field still work; the
        # download step fails loudly if there's genuinely no URL.)
        results = [t for t in results if t.get("audiodownload_allowed", True)]

        # Tier 1: full-length, no loop needed.
        full_length = [t for t in results if float(t.get("duration", 0)) >= min_duration]
        if full_length:
            return random.choice(full_length)

        # Tier 2: shorter but loopable — take the longest for the fewest loop seams.
        loopable = [t for t in results if float(t.get("duration", 0)) >= MIN_LOOPABLE_DURATION]
        if loopable:
            return max(loopable, key=lambda t: float(t.get("duration", 0)))

        return None

    def _unfiltered_fallback() -> dict | None:
        """
        Samples random pages of the plain /tracks listing (no tags / order /
        search / vocalinstrumental params, which Jamendo's search index has
        been returning 0 results for) and filters locally.

        Scoring per track:
          +10 if musicinfo says it's instrumental
          +1  per genre/tag that matches the topic tags or generic
              background-friendly words
        Tracks explicitly marked "vocal" are excluded. The highest-scoring
        group that _select() can use wins, so instrumental + on-vibe tracks
        are preferred, but anything not explicitly vocal is still usable
        if nothing better exists.
        """
        wanted = {w.lower() for w in tags.split()} | FALLBACK_VIBE_WORDS
        scored: list[tuple[int, dict]] = []

        for _ in range(FALLBACK_PAGES):
            offset = random.randrange(0, FALLBACK_MAX_OFFSET, FALLBACK_PAGE_SIZE)
            page_params = {
                "client_id": client_id,
                "format": "json",
                "limit": FALLBACK_PAGE_SIZE,
                "offset": offset,
                "include": "musicinfo",
            }
            try:
                page = _query(page_params)
            except MusicError as e:
                print(f"music: unfiltered fallback page (offset={offset}) failed: {e}")
                continue

            for t in page:
                info = t.get("musicinfo") or {}
                vocal_flag = info.get("vocalinstrumental")
                if vocal_flag == "vocal":
                    continue
                tag_info = info.get("tags") or {}
                words = {
                    str(w).lower()
                    for w in (tag_info.get("genres") or []) + (tag_info.get("vartags") or [])
                }
                score = (10 if vocal_flag == "instrumental" else 0) + len(words & wanted)
                scored.append((score, t))

            usable_now = sum(1 for s, _ in scored if s >= 10)
            if usable_now >= FALLBACK_ENOUGH_CANDIDATES:
                break

        print(f"music: unfiltered fallback collected {len(scored)} non-vocal candidate(s).")

        for score in sorted({s for s, _ in scored}, reverse=True):
            group = [t for s, t in scored if s == score]
            choice = _select(group)
            if choice:
                print(f"music: unfiltered fallback picked track {choice.get('id')} (score {score}).")
                return choice
        return None

    # Progressively looser search tiers. Each tier is tried in order and the
    # first one that yields a usable track wins. Every tier logs how many
    # results Jamendo returned and what _select() did with them, so a future
    # failure shows WHICH stage came up empty (API returned nothing vs.
    # everything was blocklisted/too short) instead of one generic error.
    no_speed = {k: v for k, v in params.items() if k != "speed"}
    tiers = [
        (f"topic tags '{tags}' + speed=medium", params),
        ("'cinematic' + speed=medium", dict(params, tags="cinematic")),
        (f"topic tags '{tags}', any speed", no_speed),
        ("'cinematic', any speed", dict(no_speed, tags="cinematic")),
        (
            "last resort: 'ambient', instrumental, recent popularity",
            dict(
                no_speed,
                tags="ambient",
                vocalinstrumental="instrumental",
                order="popularity_month",
            ),
        ),
    ]

    selected_track = None
    tier_log = []
    for label, tier_params in tiers:
        try:
            tier_results = _query(tier_params)
        except MusicError as e:
            print(f"music: tier [{label}] query failed: {e}")
            tier_log.append(f"[{label}] query error: {e}")
            continue

        selected_track = _select(tier_results)
        print(
            f"music: tier [{label}] returned {len(tier_results)} result(s); "
            f"{'selected a track' if selected_track else 'nothing usable'}."
        )
        tier_log.append(f"[{label}] {len(tier_results)} result(s), none usable"
                        if not selected_track else f"[{label}] ok")
        if selected_track:
            break

    # Final tier: plain unfiltered listing, filtered locally.
    if not selected_track:
        fallback_label = "unfiltered listing, filtered locally"
        print(f"music: all filtered tiers failed, trying [{fallback_label}].")
        try:
            selected_track = _unfiltered_fallback()
        except MusicError as e:
            print(f"music: tier [{fallback_label}] failed: {e}")
            tier_log.append(f"[{fallback_label}] error: {e}")
        else:
            tier_log.append(
                f"[{fallback_label}] ok" if selected_track
                else f"[{fallback_label}] nothing usable"
            )

    # Absolute last resort: the bundled local track. Skips the Jamendo
    # download step entirely since the file is already on disk.
    if not selected_track:
        local_result = _use_local_fallback(output_path)
        if local_result:
            return local_result
        tier_log.append(f"[local fallback '{LOCAL_FALLBACK_STEM}'] unavailable")

    if not selected_track:
        raise MusicError(
            f"No usable background track found after {len(tiers) + 2} tiers "
            f"(Jamendo min {MIN_LOOPABLE_DURATION}s). Details: " + " | ".join(tier_log)
        )

    download_url = selected_track.get("audiodownload") or selected_track.get("audio")
    if not download_url:
        raise MusicError(f"Selected track {selected_track.get('id')} lacks a valid audio stream URL.")

    try:
        audio_res = requests.get(download_url, timeout=30)
        audio_res.raise_for_status()

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_bytes(audio_res.content)

        return {
            "path": str(output_file),
            "track_id": f"jamendo:{selected_track.get('id')}",
            "track_name": selected_track.get("name"),
            "track_url": selected_track.get("shareurl"),
        }
    except Exception as e:
        raise MusicError(f"Failed to download background music file: {e}")


def mix_background_music(
    video_path: str,
    music_path: str,
    output_path: str,
    narration_duration: float,
    music_volume: float = 0.12,
    fade_duration: float = 2.0,
) -> str:
    """
    Uses FFmpeg to mix background music into the video stream. The music
    input is looped indefinitely (-stream_loop -1) so a track shorter than
    the narration still fills the whole video; -shortest / duration=first
    in the mix then cuts everything cleanly to narration length, and the
    fade-out is timed off narration_duration so it always lands correctly
    regardless of how many loop iterations happened.
    """
    fade_start = max(0.0, narration_duration - fade_duration)

    filter_complex = (
        f"[1:a]volume={music_volume},afade=t=out:st={fade_start:.2f}:d={fade_duration}[bg];"
        f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[a]"
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-stream_loop", "-1",
        "-i", music_path,
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[a]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path,
    ]

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            raise MusicError(f"FFmpeg audio mixing failed: {res.stderr}")
        return output_path
    except Exception as e:
        raise MusicError(f"Error executing FFmpeg audio mix: {e}")

#python blocklist_track.py 1095114 "reason here" - Use this command to add a track to the blocklist if it causes issues (e.g., YouTube Content ID claim).
