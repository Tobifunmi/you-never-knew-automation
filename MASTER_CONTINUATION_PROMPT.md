# MASTER CONTINUATION PROMPT — "You Never Knew" Automated YouTube Shorts Factory

Use this as full context in a new conversation. Reflects the verified state of
the project as of **30 Nov 2026** (repo read directly via `git clone` of
`main` at that date, HEAD `720d743`). This version supersedes the previous
`MASTER_CONTINUATION_PROMPT.md` (dated 29 Oct 2026) — that document is out of
date in the ways described below: new **§4q** (Jamendo search-index outage,
fact 273 failure, unfiltered-listing fallback and bundled local track,
29–30 Nov), corrected/updated §4p (`storage_state.json`, now explicitly
postponed by Tobi), and updated §1/§2/§3/§5/§6/§8/§9/§11/§12. Commit this
version over it.

**Hard project constraint (stated by Tobi, 29 Sep): the Gemini API stays on the
FREE tier — do not suggest enabling billing/paid tier.** Design around the
free-tier limits (see §4k).

**Repo-read-access gap, updated (25 Sep)**: the 20 Sep document reported that
direct repo read access did not work and every fix that session was based on
pasted files. That has now changed — `git clone` of the public repo via the
sandbox's `bash_tool` (over `https://github.com/...`, `github.com` is an
allowed domain) **worked cleanly this session**, giving direct read access to
every file without Tobi needing to paste them. This does not extend to
`web_fetch` of raw GitHub URLs, which is still constrained to URLs that
already appeared in a prior search/fetch result. **Push access is still
unavailable** — no credentials — so code changes this session were still
delivered as full replacement file contents for Tobi to add/commit/push
manually (a GitHub token exchange was offered to enable a direct push, but
Tobi opted to take the file and apply it himself instead). **Re-confirmed 29 Sep**: `git clone` and
`curl` of `raw.githubusercontent.com/.../main/<path>` both worked from
`bash_tool`. Default to attempting a clone before asking Tobi to paste files.
**Re-confirmed 30 Nov**: `git clone` worked; unauthenticated
`api.github.com` calls from the sandbox hit GitHub's rate limit (HTTP 403),
so use `git clone`, not the REST API. Tobi again pushed the delivered files
himself — still no push access for the assistant.

GitHub username: **Tobifunmi** (capitalized). Automation repo:
`github.com/Tobifunmi/you-never-knew-automation` (public). Dashboard repo:
`github.com/Tobifunmi/you-never-knew-dashboard` (public). Live dashboard:
`https://you-never-knew.netlify.app/`.

Local dev machine: Windows 10/11, PowerShell, two separate local repo folders
— `C:\Users\user\Documents\You Never Knew` (automation) and
`C:\Users\user\Documents\You Never Knew - Dashboard` (dashboard).

**How code changes reach the repo**: this assistant has no push credentials.
Changes are delivered as full replacement file contents (or, where useful,
`git format-patch`-style diffs) for Tobi to save, commit, and push locally —
see the gap note above for why "read the repo directly first" can't be relied
on this session. Still no write/push access.

---

## 1. What this project is

A fully automated production and publishing pipeline for the YouTube channel
**You Never Knew** — "5 Facts You Didn't Know About [Topic]" YouTube Shorts.
Topic selection, script writing, narration, footage, captions, rendering,
background music, metadata, YouTube upload, scheduling, playlist assignment,
database recording, 48h+ performance tracking, and failure notification all
run on GitHub Actions, triggered on a daily schedule via **cron-job.org**
(not GitHub's own `schedule:` cron — see §4d for why). Can still be run
locally on Windows for development/testing.

**As of 20 Sep 2026 (verified via YouTube Studio screenshots)**: the channel
is live and posting publicly on a real daily cadence, now well past fact 194.
Most recently confirmed state:
- Fact 200 ("Vending Machines") — public, published Sep 20, 58+ views
- Fact 199 ("Matches") — public, published Sep 19, 59+ views
- Fact 198 ("Mirrors") — public, published Sep 18, 158 views
- Fact 197 ("Tardigrades") — public, published Sep 17, 5 views
- Fact 196 ("Rogue Waves") — public, published Sep 16, 1,233 views
- Fact 195 ("Sinkholes") — public, published Sep 15, 1,106 views
- Fact 201 ("Traffic Lights") — **scheduled**, Sep 21 12:00am Lagos
  (`2026-09-20T23:00:00Z`) — see §4h, this is a manually-reuploaded
  replacement video after the original was copyright-flagged
- Fact 202 ("Barcodes") — **scheduled**, Sep 22, still processing to HD at
  time of screenshot — first video scheduled by the pipeline after §4h's fix

**Latest state (from `database/videos.json`, 4 Oct 2026):** the daily cadence
has been running unattended. Fact 213 ("Microwave Ovens") went live
`2026-10-02T23:00:21Z` (Oct 3 00:00 Lagos); fact 214 ("Thermal Imaging") went
live `2026-10-03T23:00:22Z` (Oct 4 00:00 Lagos); fact 215 ("Holograms") is
scheduled for `2026-10-04T23:00:00Z` (Oct 5 00:00 Lagos). The Oct 3 23:00 UTC
run for **fact 216 ("LEDs") failed** at the music stage (§4m), so the buffer
currently holds one scheduled video (215). `videos.json` has 43 records.

**Latest state (from `database/videos.json`, 29 Oct 2026):** the daily cadence
has kept running unattended for 25 more days. `videos.json` now has **69
records**. Fact 240 ("Superhydrophobic Coatings") is scheduled for
`2026-10-29T23:00:00Z`; fact 241 ("Antibiotics", youtube_id `qJvw7mRjhnQ`) was
uploaded by the 28 Oct 23:13 UTC run and is scheduled for
`2026-10-30T23:00:00Z` — its **Stage I playlist step failed non-fatally** (§4o)
so its record had `state: scheduled`, `playlist_id: None` until backfilled.
Fact 216 appears in `videos.json` as "Solar Panels" (the original "LEDs" topic
from the 3 Oct failure was evidently replaced, not recovered as-is).

**Latest state (from `database/videos.json`, 30 Nov 2026):** the daily cadence
has kept running unattended for another month. `videos.json` now has **101
records** (`topics.json`: 268 completed, none reserved). Facts 262–273 all
have `state: playlist_added`. Fact 272 ("Blood Falls") is scheduled for
`2026-11-30T23:00:00Z`; **fact 273 ("Rainbow Eucalyptus", music
`jamendo:2164`) is scheduled for `2026-12-01T23:00:00Z`** (Dec 2 00:00 Lagos).
Fact 273 was first attempted by the 29 Nov 23:06 UTC scheduled run with topic
"Lyrebirds", which **failed at the music stage** (§4q); the topic was
released (not in `completed`, `reserved` is empty), and the manual re-dispatch
on 30 Nov (state commit `720d743`, 07:35 UTC) drew a new topic and succeeded
via the new unfiltered-listing music fallback. No publish slot was
missed. Facts 189, 212 and 241 still have `playlist_id: None`
(§12 item M).

The full history of facts 189–194 (the transition documented in the 12 Sep
version of this file) is unchanged from that document. `database/videos.json`
and `usage_log.json` in the repo remain the source of truth for anything
beyond what's summarized here.

---

## 2. Current status

| Stage | Status |
|---|---|
| YouTube publisher (OAuth, upload, scheduling, playlists, DB recording) | ✅ Done, live in production |
| Scheduling (`engines/scheduling.py`, real `status.publishAt`) | ✅ Done, live — see §4g. Maintains a rolling one-video-ahead buffer: each run schedules the next video `cadence_hours` (24h) after the latest scheduled/live video's real anchor time on YouTube, cross-checked against local DB to catch drift |
| Scheduling error-handling split (`SchedulingDriftError` vs `SchedulingStatusCheckError`) | ✅ Done, **verified landed on `main` 29 Sep** — see §4h. Gap found 29 Sep: only `HttpError` was wrapped, so network-level errors (e.g. `SSLEOFError`) bypassed it — see §4j |
| Gemini free-tier hardening (fallback model, daily-quota fail-fast, 6-round patient retry) | ✅ Pushed; worked in production on 30 Sep (runs #43, #44) — see §4k |
| Midnight-slot scheduling (`slot_utc`), late runs snap back to 23:00 UTC | ✅ Pushed; verified by run #44 (fact 212 landed on Oct 2 00:00 Lagos) — see §4l |
| State-commit workflow step hardened (rebase + retry, loud failure) | ✅ Pushed 30 Sep — see §4l |
| Network-level retry hardening (`engines/youtube.py`: `get_video_status()` retry loop, `num_retries` on execute/upload chunks) | ✅ Pushed by Tobi and **verified identical to the delivered patch on `main` 29 Sep** — see §4j. Not yet exercised by a real run |
| Narration — Kokoro-82M (local/offline, no API key, no char cap) | ✅ Done |
| Narration voice rotation (11 Dec) | ✅ Patched — one random voice per video from `assets/kokoro_voices.json` (English voices + VOICES.md grades), filtered by `config.json` → `narration_voice` (default: American + British, any gender, `min_grade` C, plus `always_include: ["am_adam"]` = 16-voice pool, avoid last 2). Seeded by `fact_number` (stable on reruns). Fallback `am_adam` when pool empty or picked voice fails. Saved to `videos.json` as `narration_voice`. British voices use a second `KPipeline(lang_code='b')` sharing the same model. Audition with `test_voices.py`. **Not yet exercised by a live run** |
| Footage (Pixabay → Pexels waterfall) | ✅ Done |
| Captions (local Whisper, burned-in ASS) | ✅ Done |
| Render (FFmpeg, 1080×1920) | ✅ Done |
| Background music (Jamendo, loops short tracks, blocklist-aware) | ✅ Done — 7-tier selection. Tiers 1–5 are the filtered Jamendo searches (§4m, on `main` since Oct). **Tiers 6–7 added 30 Nov (§4q):** an unfiltered-listing fallback filtered in Python (**verified by a live run** — picked `jamendo:2164` after all five filtered tiers returned 0 results) and a bundled local track `assets/music/Chillout Lofi Live Streaming BGM.MP3` (**not yet exercised by a live run**). Jamendo's filtered search (`tags`/`order`/`search`/…) was returning 0 results for every query on 29–30 Nov — still the case at last check; see §4q |
| Topic engine + fact numbering | ✅ Done |
| Autonomous topic/script generation (Gemini) | ✅ Done |
| 48h YouTube Analytics feedback loop (Stage A0) | ✅ Done, gated on real live-publish time (§4a) |
| Category-guessing fix (WordNet, scans every word) | ✅ Done |
| API usage dashboard (Netlify) | ✅ Done |
| Kokoro dashboard card | ✅ Done |
| Full unattended automation trigger | ✅ **Live** — cron-job.org calls the GitHub Actions `workflow_dispatch` API on a schedule (§4d). GitHub's own `schedule:` block in `daily-video.yml` remains commented out/unused by design. |
| YouTube OAuth token stability | ✅ Fixed this session — app moved from "Testing" to "In production" in Google Auth Platform, eliminating the 7-day forced refresh-token expiry (§4e) |
| Secret leak in local git history | ✅ Resolved this session, `.gitignore` hardened (§4f) |
| Email failure notifications (Gmail SMTP) | ✅ Confirmed working this session — the original Stage H `SchedulingDriftError` failure email is what alerted Tobi to the fact 201 incident (§4h) in the first place. Prior `WinError 10060` concern appears resolved/moot. |
| Playlist step (Stage I): propagation-aware retry (`videoNotFound` / `playlistNotFound` / 5xx / network), non-fatal | ✅ Patched 29 Oct (§4o) — **verify pushed to `main`; not yet exercised by a live run** |
| Playlist backfill helper (`backfill_playlist.py`) | ✅ Delivered 29 Oct; dry run verified against the real `videos.json`, not run against YouTube |
| Kokoro/spaCy `OverflowError` (fact 237, 24 Oct) | ✅ Fixed by pinning `preshed<3.0.13` (commit `de1dda4`, 25 Oct); facts 237–241 produced afterwards (§4n) |
| **`storage_state.json` committed to the public repo** (Playwright session cookies) | ⚠️ **OPEN, security — postponed by Tobi on 30 Nov ("maybe later")**; see §4p / §12 item K |
| Shorts "Related video" End Screen | 🔜 Deliberately deferred |
| Playlist/record ordering bug | ✅ Fixed (historical) |

---

## 3. Pipeline stages, actual execution order (`main.py :: run_pipeline()`)

Verified directly from the live `main.py` this session.

0. **Config load** — `config.json`. Key fields: `starting_fact_number: 172`,
   `title_template: "Fact {fact_number}: 5 Facts You Didn't Know About {topic}"`,
   `youtube.privacy_status: "unlisted"` (fallback only — see step 10 below for
   what actually governs privacy), `youtube.category_id: "27"` (Education),
   `youtube.auto_create_playlists: true`, and **`scheduling: {"enabled": true,
   "cadence_hours": 24}`**.
1. **Stage A0 — 48h+ performance capture.** Runs first, before topic
   selection, using the same authenticated `YouTubePublisher` instance reused
   throughout the run. Never fatal. A video only becomes eligible once
   `analytics.py` confirms via the Data API it's really `public` — the 48h
   window is measured from YouTube's real `snippet.publishedAt`
   (`live_published_at`), not upload-completion time (see §4a).
2. **Stage A/B — Topic + script ingestion.** Manual (script file) or
   autonomous (`gemini.get_unique_topic(performance_context=...)` +
   `gemini.generate_script()`). Fact number assigned, topic reserved.
3. **Stage C — Narration.** `engines/kokoro.py`, local/offline. One voice per
   video, picked at random from the rules-filtered pool (`narration_voice` in
   `config.json`), fallback `am_adam`.
4. **Transcription + timeline** — local Whisper, `build_segment_timeline()`.
5. **Stage D — Footage.** Pixabay → Pexels → broad-topic fallback → generic
   last resort. Raises `FootageError` on failure (not `SystemExit` — that was
   a historical bug, see §6 item 3).
6. **Stage E — Captions file** (ASS).
7. **Stage F — Render.** Normalize → concatenate → background music →
   burn in captions. The music step (`engines/music.py ::
   fetch_and_download_background_track()`) tries up to 7 tiers (5 filtered
   Jamendo searches → unfiltered Jamendo listing filtered locally → bundled
   local track; §4q) and only raises `MusicError` — aborting the run here —
   if all seven fail.
8. **Stage G — Metadata.** Title/description/tags, WordNet-based playlist
   categorization.
9. **Stage H — Compute scheduling, then upload.**
   ```python
   scheduling_enabled = production and config.get("scheduling", {}).get("enabled", False)
   publish_at = None
   if scheduling_enabled:
       publish_at = scheduling.compute_next_publish_at(publisher, config)

   privacy_status = "private" if scheduling_enabled else ("public" if production else "unlisted")
   ```
   - **Local dev run, no `--production`**: always `unlisted`, immediate,
     never scheduled.
   - **Production run, scheduling enabled (current real config)**: always
     `private` + a real `status.publishAt` 24h after the latest
     scheduled/live video's true anchor time (see §4g for the exact
     algorithm). **This applies even to a completely empty backlog** —
     there is no code path today that publishes a production video
     instantly live; every production upload goes through the scheduler.
   - `publish_at`, when set, forces `effective_privacy = "private"`
     regardless of what was passed in, inside `youtube.py`'s
     `upload_video()` — YouTube itself requires this.
10. **Record + complete topic.** Runs immediately after upload, before
    playlist logic (load-bearing ordering, fixes the historical Fact 174
    near-data-loss bug — see §6 item 1). `numbering.record_video_state()`
    stores `state` as `"scheduled"` / `"published"` / `"uploaded"`
    depending on the branch above, plus `scheduled_publish_at` (read back
    by `scheduling.py` on the next run).
11. **Stage I — Playlist.** Isolated `try/except`, never re-raises — a
    playlist failure sends its own failure email but never touches the
    already-saved upload record. `add_to_playlist()` now retries (6 attempts,
    5/10/20/40/60s backoff) on propagation 404s (`playlistNotFound`,
    `videoNotFound`), 429/5xx and network errors, and
    `playlist_contains_video()` treats `videoNotFound` as "not present" (§4o).
12. **Failure path** — outer `except Exception`. Sends a failure email
    (Gmail SMTP — currently unreliable, see §6 item 21), releases the topic
    reservation only if it was actually reserved.

---

## 4. Detailed history, chronological

### 4a. Analytics 48h-gating fix (historical, ~28 Aug session)
`analytics.py`'s eligibility check now confirms via the YouTube Data API that
a video's real `status.privacyStatus` is `"public"` before starting its 48h
clock, and anchors that clock on YouTube's own `snippet.publishedAt`
(cached as `live_published_at`) rather than the pipeline's own
upload-completion timestamp. Matters precisely because scheduled videos
(§4g) can sit private for a long time after upload before going live.
Confirmed applied and pushed (commit `db1d1af`).

### 4b. Local-vs-GitHub-Actions provenance (historical, resolved 28 Aug; reconfirmed this session)
Earlier local runs (facts 187, 188) had been mis-described as "through
GitHub" but were actually local (`narration_path` showed Windows paths, not
Actions runner paths). This session went further: a **real GitHub Actions
run was triggered and completed via the cron-job.org dispatch call**
(§4d), which is the first fully confirmed end-to-end Actions execution
in this project's history — a genuine milestone, not just a corrected
misstatement anymore.

### 4c. Fact 189 ("Bicycles") Jamendo failure + fix (historical, 28 Aug session)
Failed once on a `MusicError` (no loopable Jamendo track found), retried
successfully. Root cause found and fixed: `engines/music.py`'s `VIBE_MAP`
joined multi-tag searches with a literal `+`, which `requests` percent-encodes
to `%2B`, causing Jamendo to search for one bogus literal tag instead of two
real tags — every "Tier 1" topic-specific search had silently been returning
zero results since the tag system was introduced. Fixed: switched to
space-joined tags (`requests` correctly encodes a raw space as `+` on the
wire, matching Jamendo's expected format). Confirmed applied and pushed.

### 4d. Switch to cron-job.org as the scheduling trigger (this session)
**Why**: GitHub Actions' own `schedule:` cron trigger has a known reliability
problem (delays, skipped runs on low-activity repos) and — separately — had
never been confirmed to actually fire successfully at all for this project
(§4b). Rather than fight GitHub's scheduler, the fix was to leave
`daily-video.yml`'s `schedule:` block commented out (as it already was) and
instead have an external service call the **`workflow_dispatch` REST API**
on a schedule — functionally identical to clicking "Run workflow" by hand,
every day, automatically.

**Setup**: cron-job.org job "You Never Knew daily trigger" —
- URL: `https://api.github.com/repos/Tobifunmi/you-never-knew-automation/actions/workflows/daily-video.yml/dispatches`
- Method: `POST`
- Headers: `Authorization: Bearer <fine-grained GitHub PAT>` (no colon after
  "Bearer" — this was an early mistake that caused a 401, see below),
  `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28`,
  `Content-Type: application/json`
- Body: `{"ref": "main"}`
- Schedule: daily, timezone Africa/Lagos
- The GitHub PAT is fine-grained, scoped to just this repo, with **Actions:
  Read and write** permission. It lives only in cron-job.org's job config —
  never committed anywhere. **No expiration date was recorded in this
  conversation — worth checking/rotating before it lapses.**

**Debugging history worth remembering**:
- First test run failed `401 Unauthorized` — the Authorization header value
  had been entered as `Bearer: github_pat_...` (colon after "Bearer"), which
  GitHub can't parse as a valid token. Fixed by removing the colon (the
  header **key** field already supplies `Authorization:` — the **value**
  field should be exactly `Bearer <token>`, space only, no colon).
- After that fix, the dispatch call succeeded and Actions genuinely started
  a run — confirming this mechanism works.

`daily-video.yml` itself was **not modified** for any of this — it still
only declares `workflow_dispatch:` as its trigger; cron-job.org calling that
endpoint is indistinguishable to GitHub from a human clicking the button.

### 4e. YouTube OAuth refresh token expiry incident (this session)
The first real end-to-end Actions run (triggered via cron-job.org) failed
with `google.auth.exceptions.RefreshError: invalid_grant: Token has been
expired or revoked`. A local re-run of `python main.py run` failed
**identically** — confirming the refresh token itself was dead, not
something specific to the Actions environment.

**Root cause**: the Google Cloud OAuth consent screen (now called "Google
Auth Platform" in the Cloud Console UI) was in **Testing** publishing
status. Google forcibly expires refresh tokens after 7 days for apps in
that state, regardless of use.

**Fix applied**:
1. Deleted the local stale `token.json` (simply re-running without deleting
   it first doesn't help — `youtube.py`'s `authenticate()` calls
   `creds.refresh()` on the existing file before ever falling through to a
   fresh interactive login, so a dead token crashes instead of triggering
   re-auth).
2. Ran `python main.py run` locally with no token file present, which
   correctly forced a fresh interactive browser login and produced a new
   `token.json`.
3. Copied its contents into the `YOUTUBE_TOKEN_JSON` GitHub secret,
   replacing the old value.
4. Separately, in Google Cloud Console → **Google Auth Platform → Audience**,
   confirmed Publishing status now reads **"In production"** (with a
   "Back to testing" button present, meaning it had already been switched at
   some point — possibly during an earlier, undocumented attempt at Google's
   verification process, evidenced by a "Branding verification issues" panel
   that referenced an unresolved domain-ownership check for
   `https://you-never-knew.netlify.app/`).

**Decision made**: leave Publishing status as "In production" — this alone
fixes the 7-day forced expiry, since that only applies to apps in Testing.
**Do not pursue full Google verification (CASA security assessment)** for
the `youtube.upload` restricted scope — that process is built for real
third-party companies distributing an app publicly, not proportionate for a
solo automation project, and was correctly abandoned mid-flow (the
"Branding verification issues" panel was closed via Cancel rather than
continuing either resolution path).

**Ongoing note**: User type is "External," under the 100-user cap, so a
Google "unverified app" warning screen still appears at login time — expected
and harmless for a personal-use app; click "Advanced" → "Go to [app] (unsafe)"
to proceed on any future manual re-auth. Being "In production" itself should
prevent the 7-day expiry from recurring; the manual re-auth pattern for a
Testing-mode app is no longer expected to be a routine chore.

### 4f. Local git history secret leak (this session)
While cleaning up the dead token file, `token.json` had been renamed to
`token.json.bak` and **committed** (with real, if by-then-expired, OAuth
client ID/secret/refresh token inside) in a local-only commit that hadn't
yet reached GitHub. A later commit deleted the file, but `git push` was
correctly rejected by **GitHub push protection** (GH013), since the secret
was still readable in the earlier commit's history even though a later
commit removed it.

**Fix**: since none of the offending commits had reached GitHub yet,
history was safely rewritten locally:
1. `git log origin/main..HEAD --oneline` to identify the unpushed commits.
2. `git reset --soft origin/main` — rewound the branch to match GitHub
   while keeping all real file changes staged on disk, erasing the
   problem commits from history without losing any work.
3. Added `token.json`, `token.json.bak`, and the OAuth
   `credentials.json`/`client_secret*.json` filename to `.gitignore`.
4. Recommitted and pushed cleanly.

Since the push was rejected before ever reaching GitHub, the secret was
never actually exposed publicly — no credential rotation was necessary
purely because of this incident (separately, the refresh token itself was
already dead per §4e).

### 4g. Scheduling engine — `engines/scheduling.py` (discovered this session, not built in this conversation)
Full module read directly from the live repo. Not present in the 28 Aug
document, which explicitly listed "Scheduled/timed YouTube publishing" as
**not built yet**. Must have been added in an undocumented session between
28 Aug and this one.

**What it does** (`compute_next_publish_at(publisher, config)`):
1. Reads `cadence_hours` from `config.json` (currently `24`).
2. Looks up the latest local video record
   (`numbering.get_latest_video_record()`). If there's no record or no real
   `youtube_id` yet (fresh channel / only unlisted test uploads so far),
   returns `now + cadence_hours` — **note: still schedules, does NOT publish
   immediately**, even on a completely empty backlog.
3. Otherwise, calls `publisher.get_video_status(youtube_id)` — a real Data
   API lookup — rather than trusting the local database alone. If YouTube
   confirms it has no record of it at all, raises `SchedulingDriftError`
   rather than silently guessing. **As of §4h (this session)**: if the
   status-check call itself fails (auth/quota/network — an `HttpError`),
   `get_video_status()` now raises `VideoStatusCheckError` instead of
   silently returning `None`, and `compute_next_publish_at()` re-raises
   that as `SchedulingStatusCheckError` — kept distinct from
   `SchedulingDriftError` so a failure email says which situation
   happened without anyone having to dig through the traceback.
4. Determines an anchor time:
   - If the latest video is currently `private` with a real `publishAt` set
     → anchor = that `publishAt`.
   - If it's already `public` → anchor = its real `snippet.publishedAt`.
   - Otherwise (unlisted, or manually un-scheduled in Studio) → anchor =
     `now`.
5. Cross-checks the locally recorded `scheduled_publish_at` against what
   YouTube actually reports; if they disagree by more than 60 seconds
   (e.g. a manual Studio edit happened out-of-band), raises
   `SchedulingDriftError` rather than scheduling on top of a wrong
   assumption — deliberately named after the exact class of bug that once
   caused a historical fact-numbering collision (facts 175–184, referenced
   in the module's own docstring, not otherwise detailed in either master
   prompt).
6. Returns `max(anchor, now) + cadence_hours` as the next video's
   `publishAt`.

**Net effect / design intent** (from the module's own docstring): keeps a
rolling one-video-ahead buffer at all times, so a daily cron trigger is
safe even if the pipeline run itself is slow, and there's no scenario where
the channel goes a day without a queued video **once the buffer already has
something in it**. It explicitly does *not* implement "publish live
immediately if the queue is empty" — every production run schedules,
period, as long as `scheduling.enabled` is true in config. This was flagged
to the user as a real behavior gap versus one way they described their
expectations, but turned out not to matter for the actual state of the
channel (which already had Fact 193 live/anchored when this was checked) —
**worth remembering if the buffer ever genuinely empties out in the
future**, since the current code will still schedule 24h out rather than
publish instantly in that case.

**Verified working, 12 Sep**: YouTube Studio screenshot confirms exactly
two videos currently sitting in the scheduled buffer (Fact 193 → Sep 13,
Fact 194 → Sep 14), consistent with two consecutive daily cron-job.org
triggers having each correctly scheduled 24h past the prior anchor.

### 4h. Fact 201 copyright flag + scheduling error-handling fix (this session, 20 Sep 2026)

**Trigger**: Actions run #24 (`35474877075`, manually triggered 23:00 UTC)
failed at Stage H on fact 202 ("Barcodes") with:

```
SchedulingDriftError: Fact 201 (youtube_id=ZusD4oFWtXQ) is in the local
database but YouTube has no record of it (or the status check failed).
```

**Root cause, confirmed by Tobi**: fact 201's video ("Traffic Lights") had
been copyright-flagged and removed by YouTube. This is a recurring recovery
pattern for this channel: YouTube emails Tobi on a flag, he downloads the
flagged video, swaps the background music, and reuploads — which produces a
**new video ID**, breaking the local DB's `youtube_id` reference for that
fact and tripping `SchedulingDriftError` on the next scheduling run. This is
not a code bug; it's a real gap between "video replaced out-of-band" and
"the database that assumes only the pipeline itself uploads things."

**Immediate fix (manual DB correction)**: after Tobi reuploaded and
rescheduled fact 201 for Sep 21 12:00am Lagos (`2026-09-20T23:00:00Z`) and
re-added it to its playlist in Studio, fact 201's `database/videos.json`
record was hand-corrected:
- `youtube_id`: `ZusD4oFWtXQ` → `48AfQX9VBIU`
- `state`: `"playlist_added"` → `"scheduled"` (the reupload went through
  Studio, not the pipeline's own Stage I, so a pipeline-completion state
  was inaccurate)
- `published_at`: the stale Sep 18 timestamp (from the deleted video) →
  `null` (not live yet)
- `scheduled_publish_at`: left as `2026-09-20T23:00:00Z`, confirmed against
  the real Studio-scheduled time

Committed and pushed; the next run succeeded — fact 202 scheduled cleanly
for `2026-09-21T23:00:00Z` (Sep 22), matching the cadence math exactly and
confirming the anchor logic works correctly once the local record is
accurate.

**Structural fix (code change, applied this session)**: `get_video_status()`
in `engines/youtube.py` was catching every `HttpError` and returning `None`
either way, so `compute_next_publish_at()` couldn't tell "YouTube confirms
this video doesn't exist" apart from "the API call itself broke" (auth
expiry, quota exhaustion, a transient 5xx) — both produced the exact same
`SchedulingDriftError`, which is why this incident needed manual digging to
diagnose instead of being self-evident from the failure email. Fixed:
- `engines/youtube.py`: new `VideoStatusCheckError` exception.
  `get_video_status()` now returns `None` **only** on a genuine
  confirmed-absent response (a 200 with empty `items`); any `HttpError`
  during the call is re-raised as `VideoStatusCheckError` instead of
  silently swallowed and logged via `print()`.
- `engines/scheduling.py`: new `SchedulingStatusCheckError` exception,
  imported alongside `VideoStatusCheckError` from `.youtube`.
  `compute_next_publish_at()` catches `VideoStatusCheckError` and re-raises
  it as `SchedulingStatusCheckError`; `SchedulingDriftError` now means
  exclusively "YouTube positively confirmed something is wrong" (video
  missing, or a real `publishAt` mismatch).

Both updated files were produced as full replacement content (not a
`git am` patch — see the repo-read-access gap noted at the top of this
document) for Tobi to save, commit, and push locally. **Not yet
independently re-verified against the live repo** — confirm on next
session that both files actually landed on `main` as intended.

**Decision made**: no separate daily sanity-sweep workflow for
proactively catching flagged/removed videos. YouTube's own copyright-flag
email already provides that alert, and Gmail delivery of the pipeline's own
failure emails is now confirmed working (this incident is the proof — see
the status table above). The existing "run fails loudly with a distinct
error → check email → fix the DB record" loop is considered sufficient;
building a redundant sweep was explicitly declined as unnecessary.

**Verified 29 Sep**: both files did land on `main`. `engines/youtube.py`
defines `VideoStatusCheckError`; `engines/scheduling.py` imports it and
re-raises it as `SchedulingStatusCheckError`. But the wrapper only caught
`HttpError` — see §4j for the hole that left.

---

### 4i. Gemini 503 pattern and retry backoff hardening (25 Sep)

Three separate `GeminiError: Gemini call failed after 3 attempts: 503
UNAVAILABLE` failures at Stage A/B (topic ingestion) in five days —
14 Sep, 19 Sep, and 24 Sep. All three exhausted the old 3-retry/short-sleep
loop in `engines/gemini.py :: _call_gemini()` before giving up.

**Diagnosis**: not an account-specific or code-level problem. A web search
this session found active, ongoing reports on Google's own developer
forums of exactly this "high demand" 503 across Gemini 2.5/3.x models,
some spanning weeks, with occasional Google-staff acknowledgment of an
issue on their side — while the public status page shows all-green
through it. Treated as a known external reliability gap to harden against,
not something fixable by changing how the topic/script prompts are built.

**Fix applied**: `_call_gemini()`'s retry backoff changed from
`time.sleep(2 * attempt)` (2s, then 4s — exhausted in ~6 seconds total) to
a flat `time.sleep(300)` (5 minutes) between every attempt, with a `print()`
log line on each wait so it's visible in Actions logs. `max_retries` left
at 3, so worst case is now ~10 minutes before Stage A/B gives up entirely,
versus ~6 seconds before. This backoff is shared by both
`generate_candidate_topic()` (topic gen) and `generate_script()` (script
gen), since both route through `_call_gemini()`.

Delivered as a full replacement `engines/gemini.py` for Tobi to add and
commit himself (see the repo-read-access note at the top of this document —
push access still isn't available). **Not yet independently re-verified
against the live repo** — confirm on next session that the flat 5-minute
backoff actually landed on `main`.

**Deferred, not built this session**: a fallback model (e.g. dropping to a
lighter Gemini model on repeated 503s) and not letting a Stage A/B failure
silently cost a scheduled publish slot (currently: run fails, cron-job.org's
trigger for that slot is simply missed, and recovery is manual/noticed via
the failure email). Both flagged as open items — see §12.

**Verified 29 Sep**: the flat-backoff change landed on `main`
(`engines/gemini.py` line ~120 uses `time.sleep(300)`).

---

### 4j. Stage H `SSLEOFError` on fact 211 + network-level retry hardening (28–29 Sep 2026)

**Incident**: Actions run #36495605089 (28 Sep, 23:20 UTC, production) failed
at Stage H "Computing next scheduled publish time" on fact 211 (topic
"X-Rays") with a raw `ssl.SSLEOFError: EOF occurred in violation of protocol`,
raised from `get_video_status()` -> `.execute()` inside
`scheduling.compute_next_publish_at()`.

**Diagnosis**: transient TLS drop on the runner, not a logic bug. It exposed a
gap in the §4h fix: `get_video_status()` only caught `HttpError`. `SSLEOFError`
is an `OSError` subclass, so it escaped the `VideoStatusCheckError` wrapper
and surfaced as a raw traceback instead of a `SchedulingStatusCheckError`.
`execute()` defaults to `num_retries=0`, and (as far as we know) the client
library's built-in retry doesn't cover `SSLEOFError`, so `num_retries` alone
wouldn't have helped.

**State check (29 Sep, cloned `main`)**: fact 211 was **not** counted anywhere
that matters. `get_next_fact_number()` derives the number from the highest
`fact_number` among videos in state published/uploaded/playlist_added/scheduled
- last record was fact 210 (Sonic Booms), no 211 record - so the re-run reuses
211. "X-Rays" is in neither `topics.json` `completed` (205) nor `reserved` (0):
the failure handler released it correctly. The bot's 23:20:20 "update topics
and videos state" commit is that clean state. Only trace of 211:
`usage_log.json` lists 211 in the `pixabay`, `pexels`, `kokoro` `videos`
arrays (deduped; only raw `count` fields inflate on re-run - cosmetic).
`next_fact_number = 191` is an ignored fallback seed. Note the re-run may pick
a different topic than X-Rays (Gemini generates a fresh candidate).

**Fix delivered (full replacement `engines/youtube.py`; pushed by Tobi and
verified byte-identical on `main` 29 Sep)**:
- `get_video_status()`: 4-attempt loop, waits 15s/30s/45s, retries
  `ssl.SSLError`/`socket.error`/`ConnectionError`/`TimeoutError`/
  `httplib2.HttpLib2Error` and HTTP 429/500/502/503/504; other `HttpError`s
  (401/403/404...) fail immediately. All failure paths end in
  `VideoStatusCheckError`; `None` still means only "confirmed absent".
  `.execute(num_retries=3)` added.
- `upload_video()`: `request.next_chunk(num_retries=5)`.
- `scheduling.py` unchanged - its `except VideoStatusCheckError` already
  handles the new behaviour.
- Only compile-checked, not yet exercised by a live run.

**Not done**: the other `.execute()` calls in `youtube.py` (playlist
list/create/insert, ~lines 253-295) have no network-error retry and would
fail the same way on an SSL drop. A missed publish slot after a pipeline
failure still needs manual re-dispatch (same open item as §4i).

---

### 4k. Gemini free-tier quota, 503 storm, and the final retry design (29–30 Sep 2026)

**Timeline (29 Sep, several failed manual runs):**
1. 503 UNAVAILABLE on `gemini-3.6-flash` (run 36535666271) — the 5-min flat
   backoff from §4i did what it was built to do but a demand spike outlasted
   the ~10-minute window.
2. Added fallback-model support in `engines/gemini.py`. My first default
   fallback (`gemini-2.5-flash`) was wrong: Google returned `404 NOT_FOUND —
   no longer available to new users; use gemini-3.8-flash`. The failure email
   only showed that 404 because `last_error` was overwritten per attempt,
   masking the primary's 503 — fixed by reporting every model's own error.
3. With `gemini-3.8-flash` as fallback, **both models 503'd together**
   (shared capacity) — more fallbacks are not the answer.
4. A 9-round patient retry then hit **`429 RESOURCE_EXHAUSTED` with
   quotaId `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, limit 20**.
   Key finding: the project is on the **free tier: 20 requests/day per model
   (RPM 5)**, and failed attempts (including 503s) appear to consume that
   quota. Repeated manual re-dispatches plus long retry loops burned the
   day's quota. The "retry in 45s" hint in the 429 body is misleading for a
   daily cap.

**Final design (in `engines/gemini.py`, pushed):**
- Models tried in order each round: `GEMINI_MODEL` (default `gemini-3.6-flash`)
  then `GEMINI_FALLBACK_MODELS` (default `gemini-3.8-flash`; each model has its
  own daily pool). Log line "succeeded on fallback model X" when used.
- A **daily-quota 429** (message contains `PerDay`) removes that model from
  rotation immediately — waiting can't fix it and retries only burn quota. A
  **404** also drops the model. If every model is dropped the call fails
  immediately.
- **Transient errors** (503/UNAVAILABLE, per-minute 429, 5xx, "high demand")
  use a patient schedule between rounds: `GEMINI_WAIT_SCHEDULE` default
  `180,420,600,900,900` s = **6 rounds, ~50 min of waiting**. Non-transient
  errors fail after 3 rounds with 15 s waits.
- Final `GeminiError` lists each model's latest error.
- Normal cost is ~2–3 requests/video, so the free tier is ample when nothing
  is failing; the risk is only retry burn during outages.

**Production evidence (30 Sep):** run #43 (47 min) needed 8 503s across both
models before succeeding on the last round of the then-5-round schedule
(hence the 6th round); run #44 (31 min) also succeeded after retries. AI
Studio Rate Limit page after both: `gemini-3.6-flash` 11/20 RPD,
`gemini-3.8-flash` 8/20 RPD. Note the 23:00 UTC cron falls in the same Pacific
quota day as the morning's manual runs, so manual re-runs eat into the cron's
budget — check the AI Studio Rate Limit page before extra dispatches.

**Untested / notes:** Google's error message recommends the Interactions API
over `generate_content`; not investigated (see §12).

---

### 4l. Midnight-slot scheduling, fact 211/212, and the lost state commit (30 Sep 2026)

**Problem:** `compute_next_publish_at()` used `max(anchor, now) + 24h`. When
fact 211 finished late (after fact 210 had already gone public), it was
scheduled for `now + 24h` = Oct 1 11:15 Lagos instead of the usual 00:00 Lagos
slot, and would have permanently shifted the daily slot.

**Fix (`engines/scheduling.py`, `config.json`):** new optional
`scheduling.slot_utc` (currently `"23:00"` = midnight Lagos) and
`scheduling.min_lead_hours` (currently `2`). Next time = first daily slot at
or after `max(anchor + cadence_hours, now + min_lead_hours)`, with a
30-minute tolerance so a public video whose real `publishedAt` is a few
seconds after its slot doesn't bump the next one a whole day. Without
`slot_utc` the old behaviour is unchanged. Tested against six mocked
scenarios (steady state, just-published anchor, off-slot anchor, long-idle
channel, run inside the min-lead window, legacy config).

**Manual re-alignment done by Tobi:** fact 211 edited in Studio to Oct 1
00:00 Lagos and `videos.json` `scheduled_publish_at` set to
`2026-09-30T23:00:00Z` (must match or `SchedulingDriftError`). A follow-up
run created fact 212 ("Dry Ice", Oct 2 00:00 Lagos) — the intended
2-videos-queued buffer (211 goes live Oct 1 00:00; 212 queued Oct 2; tonight's
cron adds 213 for Oct 3).

**Second incident — lost state commit:** run #44 uploaded fact 212 but its
"Commit Updated State Files" step never landed on `main`: the old step ended
in `git push || true`, hiding a rejected push (likely because Tobi pushed to
`main` while the run was going). `videos.json` ended at 211 and `topics.json`
lacked "Dry Ice", which would have made the next cron reuse fact 212 and the
Oct 2 slot. Recovered with a one-off `reconcile_212.py` (fact 212, state
`scheduled`, youtube_id `Ra--YYiOTog`, `scheduled_publish_at
2026-10-01T23:00:00Z`; cosmetic: `playlist_id` is `None` and state is
`scheduled` even though the video is in a playlist — harmless, analytics uses
the Data API's live publish time, not `published_at`).
**Workflow fix (pushed):** the commit step now does `git pull --rebase
--autostash origin main && git push` with 3 retries and exits non-zero with
an `::error::` annotation if it still fails. **Rule of thumb: avoid pushing to
`main` while a workflow run is in progress**, and after any run confirm the
bot's "chore: update topics and videos state" commit appeared.

---

### 4m. Jamendo `MusicError` on fact 216 + tiered music search (3–4 Oct 2026)

**Incident**: Actions run #48 (`37160308207`, 3 Oct, 23:15 UTC, production,
15m21s) failed at "Fetching background music (Jamendo)" for fact 216 (topic
"LEDs") with `MusicError: No Jamendo track >= 15.0s found for tags 'cinematic
ambient' or fallback 'cinematic' — nothing usable even with looping.` The run
reached the music stage, so Gemini topic/script, narration, footage and
captions had already succeeded. Run logs need a GitHub sign-in, so the raw
Jamendo response could not be inspected.

**Diagnosis (inferred from code, not confirmed)**: the old logic made two
searches (topic tags, then `cinematic`), both with `speed=medium`, top 20 by
`popularity_total`, and raised the same message whether Jamendo returned zero
results or returned results that were all blocklisted/under 15 s. The blocklist
held only 7 tracks, so filtering alone is an unlikely cause; an empty or thin
Jamendo response (transient issue, or the `speed` filter narrowing the
`cinematic` fallback) is the likeliest. Note the topic ("LEDs") maps to the
default `cinematic ambient` vibe, so the first search was the generic one.

**Fix delivered 4 Oct (full replacement `engines/music.py`; only the search
section of `fetch_and_download_background_track()` changed)**:
- Five tiers, first usable track wins: (1) topic tags + `speed=medium`;
  (2) `cinematic` + `speed=medium`; (3) topic tags, any speed; (4) `cinematic`,
  any speed; (5) last resort `ambient`, `vocalinstrumental=instrumental`,
  `order=popularity_month`.
- Each tier prints `music: tier [...] returned N result(s); ...`.
- A tier whose API call raises `MusicError` is logged and skipped, not fatal.
- If all tiers fail, the `MusicError` lists every tier's outcome.
- Tested only against mocked Jamendo responses (fallback reaching tier 5; the
  all-empty case). Not run against the real API (sandbox cannot reach
  Jamendo). The `vocalinstrumental` parameter name is from memory of
  Jamendo's v3 docs; if wrong, only tier 5 is affected and the log will say so.

**Status**: delivered to Tobi as a file; push not confirmed. The failed run's
reserved topic should have been released by the failure handler (not
verified). Before re-dispatching, check the AI Studio Rate Limit page (§4k) and
do not push to `main` during a run (§4l).

**Fact 215 music note (resolved 4 Oct)**: `videos.json` recorded fact 215
("Holograms") with `music_track_id` `jamendo:1095109`, which is also on
`database/music_blocklist.json`. Tobi has since sorted fact 215 (details not
given). Whether the blocklist filter ever misbehaved was not established; the
likeliest explanation is that the track was blocklisted after 215 was made.

---

### 4n. Kokoro / spaCy `OverflowError` on fact 237 + `preshed` pin (24–25 Oct 2026)

**Incident**: Actions run `40140895676` (24 Oct, 23:06 UTC) failed at Stage C
(Kokoro narration) for fact 237 with `OverflowError: Python int too large to
convert to C ssize_t`, raised while spaCy's `en_core_web_sm` model loaded.
`requirements.txt` was unpinned (no lockfile), so CI resolved whatever versions
were newest that day.

**Fix (pushed 25 Oct, commit `de1dda4` "Added preshed to fix kokoro error")**:
`requirements.txt` now contains `preshed<3.0.13`. The inference that a newer
`preshed` release was the trigger comes from the fix that worked, not from a
reproduced failure in this session. Facts 237 onward were produced
successfully after the pin (237 "Electron Microscopes", 238 "MRI Machines",
239 "Bluetooth", 240, 241).

**Lesson**: a failure at import/model-load time, right after previously good
runs and with no repo change, usually means a fresh dependency release. A
lockfile or constraints file is still not built (§12).

### 4o. Stage I playlist `videoNotFound` on fact 241 + retry hardening (28–29 Oct 2026)

**Incident**: Actions run `40784155432` (28 Oct, 23:13 UTC, production) —
fact 241 ("Antibiotics", `qJvw7mRjhnQ`) uploaded and was recorded, then Stage I
failed (non-fatal) with `HttpError 404 ... "Video not found."` / reason
`videoNotFound`, raised from `playlist_contains_video()` →
`playlistItems().list(playlistId=..., videoId=...)`. Tobi confirmed the video
itself was fine in YouTube Studio. The playlist (`PLUA2Lnfg4FRI`, the same one
facts 236/239/240 had been added to) was valid.

**Diagnosis**: the `videoId` filter on `playlistItems.list` returns
`videoNotFound` while the API cannot yet see a just-uploaded video — the same
eventual-consistency family as the fact 174 `playlistNotFound` bug. The old
`add_to_playlist()` retry loop only matched the string `playlistNotFound`, and
the failing call was the *existence check*, not the insert, so nothing retried
and the first 404 propagated. (Cause was inferred from the error and the code;
a flagged/removed video was ruled out only because Tobi confirmed the video is
fine.)

**Fix (full replacement `engines/youtube.py`; only the playlist methods
changed)**:
- `_error_text()` / `_is_propagation_error()` — match `playlistNotFound` /
  `videoNotFound` against both `str(error)` and the raw response body.
- `playlist_contains_video()` — a 404 `videoNotFound` returns `False` rather
  than raising; other errors still raise.
- `add_to_playlist(max_retries=6)` — retries on propagation 404s, existing
  `TRANSIENT_HTTP_STATUSES` (429/5xx) and `TRANSIENT_NET_ERRORS`, backoff
  5/10/20/40/60s (~2m15s). The "already present?" check runs first on each
  attempt so a retry can't duplicate. 403/400 etc. raise immediately.
- Tested with mocked `googleapiclient` errors (recovers after 2 lagging
  list+insert 404s; list-404 then insert succeeds; 403 raises immediately;
  exhausted retries raise). Not run against the real API.

**Backfill**: new `backfill_playlist.py` (dry run lists videos with
`youtube_id` but no `playlist_id`: currently facts 189, 212, 241). Running
`python backfill_playlist.py 241` adds fact 241 to its category playlist
("Amazing Facts") and records `state: playlist_added` + `playlist_id`, keeping
`scheduled_publish_at`. Not yet run.

**Status**: delivered as files for Tobi to commit; push not confirmed. Do not
push to `main` while a run is in progress (§4l).

### 4p. `storage_state.json` is tracked in the public repo (found 29 Oct 2026; re-checked 30 Nov)

`storage_state.json` (1.4 KB) sits at the repo root, tracked since commit
`2108389` (20 Aug 2026 — the only commit that ever touched it). It is a
Playwright browser-session file used by `engines/related_video.py` and
generated by `playwright_login.py` for the shelved Related Video / End Screen
prototype; it runs locally only — `daily-video.yml` does not reference it.

**Re-check, 30 Nov (cookie names only, values not read out):** four cookies —
`__Secure-YNID` (`.youtube.com`), `__Host-GAPS` and `OTZ`
(`accounts.google.com`), `__Secure-ENID` (`.google.com`). The main Google
login cookies (`SID`, `HSID`, `SSID`, `__Secure-1PSID/3PSID`) are **not**
present, and the snapshot is over three months old, so account takeover from
this file alone looks unlikely — but it cannot be ruled out (`__Host-GAPS`
belongs to Google's sign-in flow, and whether the session is still valid was
not tested). The README and `playwright_login.py` both say never to commit
it. **Correction to the 29 Oct note:** the file *is* now listed in
`.gitignore`, but because it was already tracked the ignore rule has no
effect.

**Status: still open. Tobi explicitly postponed it on 30 Nov ("I don't want
to do that yet. Maybe later").** Do not push the fix on his behalf. When he
is ready: sign out of other Google sessions / change the password so the
cookies are dead (this matters more than deleting the file, since the old
version stays in git history), then `git rm --cached storage_state.json`,
commit and push (the local copy stays on disk, so `related_video.py` keeps
working; regenerate with `playwright_login.py` after revoking, ideally storing
it as a secret rather than committing it). History rewriting
(`git filter-repo`) is optional once the cookies are dead.

### 4q. Jamendo search-index outage, fact 273 failure, unfiltered fallback and local fallback track (29–30 Nov 2026)

**Incident**: Actions run `46320847352` (29 Nov, 23:06 UTC, production) failed
at "Fetching background music (Jamendo)" for fact 273 (topic "Lyrebirds"):
`MusicError: No Jamendo track >= 15.0s found after 5 search tiers` with
`0 result(s)` at every tier, including the last-resort `ambient` +
`vocalinstrumental=instrumental` search. The same signature as fact 216
(§4m, 3 Oct) — which was therefore probably the same kind of outage rather
than a tag/blocklist problem (inference, not confirmed).

**Diagnosis (verified by direct API calls Tobi ran from PowerShell, 30 Nov):**
- `JAMENDO_CLIENT_ID` is valid: `status: success`, `code: 0`. (A test with a
  literal placeholder ID returned `code 5 Invalid Client Id` — an artifact of
  the test, not the cause.) The local `.env` key works.
- The **plain `/tracks` listing works**: `limit` up to 200, `offset` paging,
  `include=musicinfo`. Pages at different offsets don't overlap; a page at
  `offset=5000` had 196/200 tracks usable (>=15 s, download allowed), though
  many are vocal and most have empty genre/tag fields.
- **Every request with `tags`, `search`, `namesearch`, `fuzzytags`,
  `vocalinstrumental`, `durationbetween` or `order`** (e.g.
  `order=popularity_month|popularity_week|releasedate_desc`) returned
  `status: success`, `results_count: 0`, no warnings. Jamendo's search/sort
  side appears broken or empty on their end. Not confirmed by Jamendo;
  whether it is temporary is unknown.
- `audiodlallowed` and `audiodownload_allowed` are **not recognized**
  parameters for `/tracks` (Jamendo's `warnings` field says so). The old code
  sent `audiodownload_allowed=true`; it was ignored, and the old code never
  read `warnings`, which is why nothing surfaced the problem.
- Lesson: `status: success` + 0 results is indistinguishable from "no
  matching tracks" unless you read `headers.warnings` and test the bare
  listing.

**Fix (`engines/music.py`; commits `4c7b5d9` and `3033b92` on `main`, 30 Nov):**
- `_query()` prints Jamendo `headers.warnings`, and prints the request URL
  (client ID masked as `***`) whenever a response has 0 results.
- `audiodownload_allowed` removed from the query; `_select()` now filters on
  each track's own `audiodownload_allowed` flag (missing flag = allowed).
- **Tier 6 `_unfiltered_fallback()`**: up to 3 random pages
  (`FALLBACK_PAGE_SIZE=200`, offsets random in `[0, FALLBACK_MAX_OFFSET=20000)`)
  of the plain listing with `include=musicinfo`; drops tracks marked `vocal`;
  score = +10 if `instrumental`, +1 per genre/vartag matching the topic's vibe
  tags or `FALLBACK_VIBE_WORDS`; stops early at 25 instrumental candidates;
  picks via `_select()` from the highest-scoring group (full-length first,
  else longest loopable, blocklist respected).
- **Tier 7 bundled local track**: `assets/music/Chillout Lofi Live Streaming
  BGM.MP3` (8.2 MB; royalty-free and not Content-ID-flaggable per Tobi's own
  check, not independently verified). `_use_local_fallback()` copies it to
  `output_path` and returns `track_id` `local:Chillout Lofi Live Streaming
  BGM`. `_find_local_fallback()` matches name and extension
  case-insensitively — **the file was uploaded with an uppercase `.MP3`
  extension and the Actions runner is case-sensitive Linux, so the first
  version (exact lowercase `.mp3`) would have missed it**; caught in review
  before any run needed it, fixed in `3033b92`. Folder resolved from
  `Path(__file__).parent.parent / "assets" / "music"`.
- `.gitignore` ignores `*.mp3`/`*.wav`, so `!assets/music/` and
  `!assets/music/*` exceptions were appended to it; the track is tracked on
  `main` (verified in the 30 Nov clone).
- The all-tiers-failed message now says 7 tiers.

**Verification**: manual re-dispatch on 30 Nov (state commit `720d743`):
all five filtered tiers returned 0 results; the unfiltered tier collected 134
non-vocal candidates and picked **`jamendo:2164`** ("La sixième porte de
Shanaaghar", score 14); the run completed, fact 273 (now "Rainbow
Eucalyptus") is `playlist_added`, scheduled `2026-12-01T23:00:00Z`. The local
track tier has **not** been exercised by a live run. A syntax check and a
local test of the case-insensitive lookup against a stand-in `.MP3` file
passed.

**Caveats / watch items**:
- Tier 6 music is a random catalog pick with weak vibe matching (most tracks
  are untagged). It may also carry Content ID risk like any Jamendo track —
  watch fact 273's upload (`jamendo:2164`); if flagged:
  `python blocklist_track.py 2164 "reason"`.
- While Jamendo's search is broken, tiers 1–5 still run first on every video
  and spend 5 usage-tracked Jamendo calls each time. Idea, not built: skip the
  remaining filtered tiers after two consecutive empty responses.
- The repo is public, so the bundled track is downloadable by anyone; no
  license/proof file is stored beside it (suggested `assets/music/LICENSE.txt`,
  not done). A single local track means identical music on every video that
  ever reaches tier 7.
- Jamendo's free-tier terms are non-commercial only (README, Known
  limitations) — applies to tiers 1–6, not to the local track.

---

## 5. Repo structure — `you-never-knew-automation`

Reflects the live repo as read directly during the 12 Sep session (`main.py`,
`engines/youtube.py`, `engines/scheduling.py`, `config.json` verified
firsthand then). Not independently re-verified this session — see the
repo-read-access gap noted at the top of this document. `engines/youtube.py`
and `engines/scheduling.py`'s entries below reflect the §4h changes as
written and handed to Tobi, not as re-confirmed live in the repo. The rest
carried over from the 28 Aug document and never independently verified at
all — flagged accordingly.

```text
you-never-knew-automation/
├── main.py                       — orchestrator. Stage A0 (analytics) runs
│                                    first. Stage H now computes scheduling
│                                    before upload — see §3 step 9, §4g.
│                                    VERIFIED LIVE this session.
├── config.json                   — VERIFIED LIVE this session. Now includes
│                                    a "scheduling": {"enabled": true,
│                                    "cadence_hours": 24} block not present
│                                    in the 28 Aug document.
├── config.example.json
├── requirements.txt               — google-api-python-client, google-auth-
│                                    httplib2, google-auth-oauthlib, python-
│                                    dotenv, google-genai, faster-whisper,
│                                    nltk, kokoro>=0.9.4, soundfile, numpy
│                                    (not re-verified this session)
├── MASTER_CONTINUATION_PROMPT.md  — the 28 Aug version is committed here;
│                                    THIS document supersedes it
├── .env                           — LOCAL ONLY, gitignored
├── credentials.json               — Google OAuth desktop app credential,
│                                    gitignored (confirm this filename is
│                                    actually in .gitignore — see §4f, this
│                                    was tightened this session)
├── token.json                     — gitignored, restored from GitHub Secret
│                                    YOUTUBE_TOKEN_JSON in CI. token.json.bak
│                                    also now explicitly gitignored (§4f).
├── database/
│   ├── topics.json
│   ├── videos.json                — not re-read this session; last verified
│                                    state (28 Aug) was 16 successful records
│                                    + 1 released attempt. Current true count
│                                    is at least 194 fact numbers deep with a
│                                    mix of published/scheduled states — see
│                                    §1. Re-read this file directly for the
│                                    real current picture rather than
│                                    trusting either master prompt's count.
│   ├── playlists.json             — legacy, unused
│   ├── usage_log.json             — self-tracked API call counts, committed
│   └── music_blocklist.json       — Jamendo track exclusion list (11
│                                    entries as of 30 Nov)
├── assets/
│   └── music/                     — NEW 30 Nov (§4q): bundled fallback
│                                    track "Chillout Lofi Live Streaming
│                                    BGM.MP3" (8.2 MB), tier 7 of the music
│                                    search; .gitignore has !assets/music/*
│                                    exceptions
├── engines/
│   ├── topic_engine.py
│   ├── numbering.py                — record_video_state(),
│   │                                  get_latest_video_record() (the latter
│   │                                  confirmed in use by scheduling.py,
│   │                                  §4g, not independently re-read)
│   ├── script_engine.py
│   ├── gemini.py                    — _call_gemini(): primary + fallback
│   │                                  model per round, daily-quota 429
│   │                                  fails fast, 6 patient rounds
│   │                                  (180/420/600/900/900 s) on 503s.
│   │                                  Supersedes the §4i flat backoff — §4k
│   ├── analytics.py                — 48h gating on live_published_at, §4a
│   ├── scheduling.py                — snaps to scheduling.slot_utc (23:00
│   │                                  UTC = midnight Lagos) as of 30 Sep,
│   │                                  §4l. Earlier: verified live 12 Sep,
│   │                                  updated §4h
│   │                                  this session (not independently
│   │                                  re-verified — see repo-read gap).
│   │                                  compute_next_publish_at(),
│   │                                  SchedulingDriftError (YouTube
│   │                                  confirmed something's wrong),
│   │                                  SchedulingStatusCheckError (the
│   │                                  status-check call itself failed —
│   │                                  new, §4h).
│   ├── kokoro.py                   — current narration engine
│   ├── elevenlabs.py                — previous engine, kept as rollback,
│                                     unused
│   ├── captions.py
│   ├── timeline.py
│   ├── footage.py
│   ├── renderer.py
│   ├── metadata.py                 — WordNet category-guessing fix, §6/§7
│   ├── music.py                     — Jamendo, VIBE_MAP fix §4c/§6 item 20.
│   │                                  4 Oct: 5-tier filtered search with
│   │                                  per-tier logging (§4m, on `main`).
│   │                                  30 Nov: + tier 6 unfiltered-listing
│   │                                  fallback, tier 7 bundled local track,
│   │                                  warnings/URL logging, client-side
│   │                                  download-allowed check (§4q) —
│   │                                  on `main`, tier 6 verified live
│   ├── notifications.py             — Gmail SMTP failure emails; confirmed
│                                     working this session (§4h) — prior
│                                     WinError 10060 concern appears
│                                     resolved/moot
│   ├── usage_tracker.py
│   └── youtube.py                   — verified live 12 Sep; §4h changes
│                                     verified on `main` 29 Sep; §4j
│                                     network-retry patch pushed and
│                                     verified on `main` 29 Sep.
│                                     SCOPES = [youtube, yt-analytics.readonly].
│                                     upload_video(..., publish_at=None) —
│                                     passing publish_at forces
│                                     privacyStatus="private" regardless of
│                                     the privacy_status arg (YouTube
│                                     requirement). get_video_status(video_id)
│                                     — real Data API status+snippet lookup,
│                                     used by scheduling.py; now returns
│                                     None ONLY on confirmed-absent, raises
│                                     new VideoStatusCheckError if the API
│                                     call itself fails (§4h); as of §4j it
│                                     retries transient network/5xx errors
│                                     (4 attempts) before raising.
├── check_usage.py                  — local dashboard script
├── blocklist_track.py
├── rerun_footage.py / rerun_footage_wombats.py
├── playwright_login.py / related_video.py — Related Video prototype, SHELVED
├── README.md
└── .github/workflows/
    └── daily-video.yml             — VERIFIED LIVE this session (see below).
                                       schedule: block still commented out —
                                       intentionally unused now that
                                       cron-job.org drives triggers (§4d),
                                       not because it's broken.
```

**`daily-video.yml`, current real content** (verified this session,
unchanged from the 28 Aug document except for context around its trigger):

```yaml
on:
  #schedule:
  #- cron: '0 10 * * *'  # Every day at 10:00 UTC

  # Manual trigger button in GitHub Actions UI
  workflow_dispatch:
```

Steps: checkout → setup Python 3.11 → install ffmpeg + espeak-ng → install
pip deps → cache Hugging Face model weights (keyed on
`hashFiles('requirements.txt')`) → download WordNet corpus → restore
`topics.json`/`videos.json`/`token.json` from Secrets → run
`python main.py run --production` (unconditional — every triggered run is a
real production attempt) → commit-back step (`if: always()`), commits
`database/topics.json`, `database/videos.json`, `database/usage_log.json`.

---

## 5b. Repo structure — `you-never-knew-dashboard` (separate repo, not touched this session)

```text
you-never-knew-dashboard/
├── index.html
├── netlify.toml
└── netlify/
    └── functions/
        └── usage.js               — checkKokoro(log) reads the self-tracked
                                       count; checkPexels()/checkPixabay()
                                       use cache-busting params (§6 item 18)
```

Netlify env vars: `PEXELS_API_KEY`, `PIXABAY_API_KEY`,
`GITHUB_REPO=Tobifunmi/you-never-knew-automation`. `ELEVENLABS_API_KEY` still
present but unused. `usage.js` fetches `database/usage_log.json` fresh from
`raw.githubusercontent.com` on every page load.

---

## 6. Bug history — chronological, all fixed/resolved unless noted

*(Items 1–21 preserved from the 28 Aug document, condensed. Items 22–24 new
this session.)*

1. Fact 174 near-data-loss bug — record-before-playlist ordering fix.
2. Narrow exception handling broadened to `except Exception`.
3. Footage failures used `raise SystemExit` — fixed to `raise FootageError`.
4. Stage A/B sat outside the pipeline's `try` block — fixed with a
   `topic_reserved` flag.
5–6. Wombats/Pangolins footage repetition — `exclude_ids` fix.
7. Jamendo hard duration requirement — prefers full-length, falls back to
   longest ≥15s + loops.
8. `daily-video.yml`'s cron claimed fixed but wasn't — verified false by
   reading the real file, repeatedly. **This pattern (claims about the
   workflow file's state not matching reality) recurred conceptually again
   this session** — always re-read the file directly rather than trusting a
   prior summary.
9. Commit-back step missing `usage_log.json` — fixed.
10. Dashboard repo folder structure wrong on first deploy — fixed.
11. Statue of Liberty (Fact 180) Content ID claim — resolved manually,
    structural fix: per-video track_id/name + persistent blocklist.
12. Jamendo transient failure with misleading error message — fixed.
13. Category-guessing defaulted 46% of videos to "Amazing Facts" — see §7
    in the 28 Aug document (WordNet scan-every-word fix, verified 0/13
    fall to default post-fix).
14. YouTube Analytics OAuth scope missing (`invalid_scope`) — fixed by
    enabling the YouTube Analytics API in Cloud Console + fresh re-auth.
15. CI secret name mismatch (`TOKEN_JSON` vs `YOUTUBE_TOKEN_JSON`) — fixed.
16. ElevenLabs dashboard 401 from invisible copy-paste whitespace — fixed
    (moot now, ElevenLabs check removed entirely).
17. YouTube Data API dashboard card text overflow — fixed.
18. Pexels dashboard quota frozen due to a cached identical query — fixed
    with cache-busting param + `Cache-Control: no-cache`. Same fix
    pre-emptively applied to Pixabay.
19. ElevenLabs → Kokoro-82M narration engine swap.
20. Jamendo `VIBE_MAP` `+`-encoding bug — see §4c. Fixed, confirmed pushed.
21. **DEFERRED, not investigating unless it recurs** — Gmail SMTP failure
    notifications timing out locally (`WinError 10060`), likely a local
    firewall/ISP/VPN issue. Status since 28 Aug unknown.
22. **NEW, this session** — cron-job.org Authorization header 401: value
    was entered as `Bearer: <token>` (extra colon) instead of `Bearer
    <token>`. Fixed.
23. **NEW, this session** — YouTube OAuth refresh token expiry due to
    Testing publishing status (7-day forced expiry). Fixed by moving to
    "In production" status + fresh re-auth. Full detail §4e.
24. **NEW, this session** — `token.json.bak` briefly entered local git
    history with real (if dead) credentials inside; caught by GitHub push
    protection before ever reaching GitHub. Resolved via `git reset --soft`
    + hardened `.gitignore`, no rotation needed. Full detail §4f.
25. **NEW, 25 Sep session** — Gemini 503 UNAVAILABLE hit Stage A/B three
    times in five days, exhausting the old fast retry loop (~6s total).
    Diagnosed as a known, ongoing Gemini-side reliability issue (not
    account/code-specific — confirmed via Google developer forum reports).
    Hardened, not "fixed" (the underlying 503s are outside this repo's
    control): `_call_gemini()`'s backoff changed to a flat 5-minute wait
    between attempts. Full detail §4i.
26. **NEW, 28-29 Sep** — Stage H `ssl.SSLEOFError` on fact 211: network-level
    errors bypassed the `HttpError`-only `VideoStatusCheckError` wrapper,
    and there was no retry. Patched `youtube.py` with a retry loop; fact 211
    state verified clean. Full detail §4j.
27. **NEW, 29 Sep** — Gemini free-tier limits: fallback model default was
    stale (404), both models 503'd together, and long retry loops burned the
    20-requests/day/model free quota (429 PerDay). Fixed: `gemini-3.8-flash`
    fallback, daily-quota fail-fast, 6-round patient schedule, per-model
    error reporting. Tobi's constraint: stay on free tier. Full detail §4k.
28. **NEW, 30 Sep** — Late run shifted fact 211 to Oct 1 11:15 Lagos
    (`max(anchor, now) + 24h`); fixed with `slot_utc` snapping. Same day,
    run #44's state commit silently failed (`git push || true`), leaving fact
    212 unrecorded; recovered via one-off reconcile script and hardened the
    commit step. Full detail §4l.

29. **NEW, 3–4 Oct** — Fact 216 ("LEDs") run failed with `MusicError` (no
    usable Jamendo track from two searches). Error message could not
    distinguish an empty API response from everything being filtered out.
    Mitigated with a 5-tier search and per-tier logging; root cause not
    confirmed. Full detail §4m.
30. **NEW, 24–25 Oct** — Fact 237 Kokoro narration failed in CI with
    `OverflowError` loading spaCy `en_core_web_sm`; fixed by pinning
    `preshed<3.0.13` (commit `de1dda4`). Full detail §4n.
31. **NEW, 28–29 Oct** — Fact 241 Stage I playlist step failed non-fatally
    with 404 `videoNotFound` from the `playlistItems.list(videoId=...)`
    existence check right after upload; the old retry only handled
    `playlistNotFound`. Fixed with propagation-aware retry + a
    `backfill_playlist.py` helper. Full detail §4o.
32. **NEW, 29 Oct** — `storage_state.json` (browser cookies) found tracked in
    the public repo. Open (postponed by Tobi, 30 Nov). Full detail §4p.
33. **NEW, 29–30 Nov** — Fact 273 ("Lyrebirds") run failed with `MusicError`,
    0 results at all five tiers: Jamendo's filtered search
    (`tags`/`order`/`search`/`vocalinstrumental`/`durationbetween`) returned
    `status: success` with 0 results for every query while the plain listing
    worked; the old code also ignored `warnings` and sent an unrecognized
    `audiodownload_allowed` param. Fixed with an unfiltered-listing fallback,
    a bundled local track (found/fixed a case-sensitivity bug in its lookup
    — uppercase `.MP3` vs Linux), and warning/URL logging. Verified live for
    tier 6. Full detail §4q.

---

## 7. Category-guessing fix (`engines/metadata.py`, historical, unchanged)

`_wordnet_category()` previously only checked a topic's first word, causing
46% (6/13) of videos to default to "Amazing Facts." Fixed to scan every
non-stopword word left to right against `HYPERNYM_CATEGORY_MAP`, with added
landmark/geological/chemistry keyword coverage and an explicit "bermuda
triangle" override. Verified 0/13 fall to default post-fix. Residual known
limitation: single ambiguous words can still misresolve (e.g. "Chess" via a
WordNet plant sense) — accepted, not worth a fix for one-off cases. This fix
was **not retroactive** — the 6 pre-existing "Amazing Facts" entries were
never reclassified.

---

## 8. Deliberately deferred work

- **Shorts "Related Video" End Screen.** No public API for Studio's End
  Screen setting. Decision: always link to the immediately-previous fact's
  video; mechanism undecided (a shelved Playwright prototype exists). Do
  not resume without explicit direction.
- **Zack D Films-style production skill** (via Higgsfield MCP) — separate
  effort, stalled at a billing barrier, unrelated to this pipeline.
- **Google AI Plus/Pro student offer** — researched and explicitly not
  adopted; neither tier would have changed anything about this pipeline's
  actual constraints (the narration cost problem was solved by the Kokoro
  swap instead, §4 in the 28 Aug document).
- **Cleaning up `storage_state.json`** (§4p / §12 item K) — Tobi postponed it
  on 30 Nov ("maybe later"). It stays listed as an open security item; do not
  act on it without his go-ahead.
- **Full Google OAuth verification (CASA)** for the `youtube.upload`
  restricted scope — considered and explicitly abandoned this session
  (§4e). "In production" publishing status was sufficient to fix the actual
  problem (7-day token expiry) without the disproportionate cost of full
  verification.

---

## 9. Credentials / environment variables / secrets — full current picture

**Automation repo — GitHub Secrets**: `GEMINI_API_KEY`, `PEXELS_API_KEY`,
`PIXABAY_API_KEY`, `JAMENDO_CLIENT_ID`, `GMAIL_ADDRESS`,
`GMAIL_APP_PASSWORD`, **`YOUTUBE_TOKEN_JSON`** (rotated this session — see
§4e; must carry both the upload scope and `yt-analytics.readonly`).
`ELEVENLABS_API_KEY`/`ELEVENLABS_VOICE_ID` present but unused.

**Local `.env` / files**: `credentials.json` (OAuth Desktop app client,
never committed), `token.json` (gitignored, mirrors `YOUTUBE_TOKEN_JSON`).
`JAMENDO_CLIENT_ID` verified valid on 30 Nov via a direct API call (§4q) —
if Jamendo returns 0 results again, rule out credentials by checking
`headers.status`/`code` first (`code 5` = bad client ID).

**cron-job.org job config (external to both repos)**: a fine-grained GitHub
PAT scoped to just `you-never-knew-automation` with Actions: Read and write,
stored only in the cron-job.org job's Authorization header. **No expiry
date recorded — worth checking/setting a reminder to rotate.**

**Google Cloud / Google Auth Platform**: project `you-never-knew-1`.
Publishing status: **In production** (moved from Testing this session, §4e).
User type: External, under the 100-user cap. An "unverified app" warning
screen still appears on manual re-auth — expected, click through via
"Advanced."

**Dashboard repo (Netlify)** — separate secret store: `PEXELS_API_KEY`,
`PIXABAY_API_KEY`, `GITHUB_REPO=Tobifunmi/you-never-knew-automation`.

**Gmail SMTP App Password** — confirmed working this session (§4h): the
Stage H failure email for fact 202's `SchedulingDriftError` is what surfaced
the fact 201 incident. The `WinError 10060` local timeout noted as of 28 Aug
appears resolved or was never a factor for the Actions-run path specifically.

---

## 10. Daily cadence feasibility (carried over from 28 Aug document, not re-verified)

Pexels ~4.5 calls/video → ~135/month at daily cadence against a 25,000/month
limit. Pixabay has no monthly cap (rolling 60s window only). YouTube Data
API ~1,750 units/video against 10,000/day → ~17.5%/day. Gemini's free tier
nowhere close to constrained at 2-3 calls/day. Jamendo has no published
official quota — the only evidence is empirical; worth watching the
dashboard if failures recur.

---

## 11. Working style / operating principles

Carried forward, reinforced again this session:

- **Verify against actual files/logs/commit history before treating
  something as done or broken.** This session: read `main.py`,
  `engines/youtube.py`, `engines/scheduling.py`, and `config.json` directly
  from the public repo rather than trusting either master prompt's
  description of what scheduling support did or didn't exist — and found
  the 28 Aug document was flatly wrong about it (listed as "not built yet"
  when it was, in fact, live).
- **Don't conflate similar-looking symptoms with the same root cause.**
  This session: the cron-job.org 401 (malformed header) and the later
  `invalid_grant` token expiry were two genuinely separate problems that
  happened to surface back-to-back — treated separately rather than
  assumed to be the same misconfiguration.
- **A push-protection rejection is a save, not an obstacle** — GitHub
  correctly blocked a leaked secret from ever reaching the remote; the
  right response was rewriting local history, not using GitHub's "allow
  this secret" override link.
- **Prefer the proportionate fix over the maximal one.** Moving to "In
  production" publishing status solved the real problem (7-day token
  expiry); pursuing full Google verification would have been substantial
  unnecessary effort for a solo project and was correctly abandoned
  mid-flow.
- **No manual overrides for anything unattended** — the scheduling buffer
  (§4g) exists specifically so a daily cron trigger never depends on a
  human noticing an empty queue in time.
- **Patches (or direct guidance) — never assume push access.** Still no
  write access as of 20 Sep. The 12 Sep session's direct-repo-read ability
  did NOT reproducibly work in the 20 Sep session (see the gap note at the
  top of this document) — don't assume it works without re-confirming;
  default to asking for pasted file contents.
- **Be honest about documentation gaps rather than papering over them** —
  this document explicitly flags the undocumented scheduling-engine build,
  the undocumented facts-189-to-192 history, and (new, 20 Sep) the
  repo-read-access regression, rather than pretending continuity that
  doesn't exist.

**Added 20 Sep session:**

- **Distinguish "confirmed wrong" from "couldn't check" in error types,
  not just in prose.** §4h's `SchedulingStatusCheckError` split exists
  because the original `SchedulingDriftError` conflated a positively
  confirmed problem (video removed) with an uncertain one (API call
  failed) — the fix was a new exception class, not a better log message,
  so the distinction survives into whatever reads the failure email.
- **A working failure-notification path is worth confirming, not just
  building once.** This session's Gmail SMTP email (§4h) is what turned an
  otherwise-silent copyright removal into something caught the same day —
  validates why §12's now-closed "confirm failure email arrives" item
  mattered.
- **When manual, out-of-band recovery is a known recurring pattern (Tobi's
  download → swap music → reupload flow), document the DB-record-repair
  steps as a runbook** (README's new "Recovering from a flagged/removed
  video" section) rather than re-deriving them from scratch next time it
  happens.

- **Windows PowerShell gotchas (Tobi's local shell).** `curl` is an alias for
  `Invoke-WebRequest` (security prompt, awkward output) — give `curl.exe` or
  `Invoke-RestMethod` instead. Multi-line blocks pasted into the terminal can
  collapse onto one line and fail with parser errors — give semicolon-joined
  one-liners or a short `.ps1` file. Variables from an earlier command don't
  survive a terminal restart, so each test block should define what it uses.
  Placeholder text in a command (e.g. `REAL_ID_HERE`) gets sent literally:
  read secrets from `.env` in the command itself instead of asking Tobi to
  paste them.
- **Respect postponements.** When Tobi says he'll do something later (e.g.
  the `storage_state.json` cleanup), keep the item listed but don't push it
  again unprompted.

---

## 12. Open items for the next session

**New (30 Nov) — do these first:**

R. **Listen to / watch fact 273** (`jamendo:2164`, tier-6 pick for the
   2026-12-01T23:00:00Z slot) for a Content ID claim. If flagged:
   `python blocklist_track.py 2164 "reason"`, then commit the blocklist.
S. **Read the music tier log in the next runs** (§4q): which tier wins? If
   Jamendo's filtered search has recovered, tiers 1–5 win again; if it is
   still broken, tier 6 wins. If tier 7 ever fires, the record's
   `music_track_id` will be `local:Chillout Lofi Live Streaming BGM` — that
   path has never been exercised live.
T. **Optional hardening (not built, none required)**: skip the remaining
   filtered tiers after two consecutive empty responses; add
   `assets/music/LICENSE.txt` documenting the local track's source/license;
   consider a few bundled tracks for variety.
U. **Postponed by Tobi, 30 Nov:** `storage_state.json` cleanup — item K below.
V. **Commit these updated docs** (MASTER prompt + README) — not while a run is
   in progress.

**New (29 Oct) — do these first:**

K. **Security: remove `storage_state.json` from the public repo** (§4p;
   *postponed by Tobi on 30 Nov, still open*):
   `git rm --cached storage_state.json`, add to `.gitignore`, then sign out of
   other Google sessions / change the Google password so the cookies in history
   are dead.
L. **Push the patched `engines/youtube.py` and `backfill_playlist.py`** (§4o),
   plus this MASTER prompt and the README — not while a run is in progress.
   *30 Nov check:* the `youtube.py` retry patch **is** on `main` (the
   `Playlist add not ready` log line is present), but **`backfill_playlist.py`
   is NOT in the repo** even though the README documents it.
M. **Backfill fact 241**: `python backfill_playlist.py 241`, then commit the
   updated `database/videos.json` (record currently `state: scheduled`,
   `playlist_id: None`). Optionally check facts 189/212 (cosmetic).
   *30 Nov check:* still unresolved — facts 189, 212 and 241 all still have
   `playlist_id: None`, and `backfill_playlist.py` is missing (see L).
N. **Confirm the next live run exercises the new playlist retry** — look for
   `Playlist add not ready (attempt ...)` lines in the Stage I log. If a
   playlist failure email still arrives after the ~2m15s window, check for a
   flagged/removed video before assuming lag (§4h).
O. **Dependency pinning**: only `preshed<3.0.13` is pinned (§4n). Consider a
   `pip freeze`-derived constraints file so a new upstream release can't break
   a run unannounced. Not built.
P. Item E below is now partly done: `playlistItems.list`/`insert` have
   network retry via `add_to_playlist()`; `list_playlists()` and
   `create_playlist()` `.execute()` calls still have none.

**Carried over, still open:**

1. **cron-job.org PAT expiry** — still no expiration date recorded; check it
   and set a rotation reminder before it silently lapses and breaks the
   daily trigger.
2. **`database/videos.json` / `usage_log.json`** — spot-checked this session
   only for facts 195–202 via §4h; a full re-read for the complete
   189→202 history and `kokoro`/other usage-log figures still hasn't
   happened.
3. **Who/what built the scheduling engine** — still unresolved, still not
   blocking. If a future session finds other undocumented changes, apply
   the same "verify real files before trusting a description" approach.
4. **Confirm `.gitignore` coverage** (§4f) — still not re-checked with a
   fresh `git status` on the local machine.

**Resolved this session (20 Sep):**

- ~~Gmail SMTP failure notifications~~ — confirmed working, §4h.

**Resolved this session (25 Sep):**

- ~~Re-attempt direct repo read access~~ — `git clone` via `bash_tool`
  worked cleanly this session; see the updated gap note at the top of this
  document. Confirmed `git clone` access is usable going forward (pending
  re-confirmation next session), though push access still isn't.
- ~~Confirm §4h's two file replacements actually landed on `main`~~ —
  since read access now works, this can be (and should be) directly
  re-checked at the start of next session by cloning the repo and reading
  `engines/youtube.py` / `engines/scheduling.py`, rather than staying an
  open item indefinitely.

**Resolved (29–30 Sep):**

- ~~Confirm §4h / §4i / §4j file replacements landed on `main`~~ — all verified.
- ~~README "Recovering from a flagged/removed video" section pushed~~ — present.
- ~~Gemini fallback model + free-tier quota handling~~ — §4k, worked in prod.
- ~~Shifted publish slot after a late run~~ — §4l, `slot_utc`.
- ~~State-commit step silently failing~~ — §4l, hardened.

**New (4 Oct) — do these first:**

H. **Recover from the failed fact 216 run.** Buffer holds only fact 215
   (scheduled `2026-10-04T23:00:00Z`). A successful run before the next slot
   would add a video for `2026-10-05T23:00:00Z`; a run that finishes late
   still snaps to a slot via `slot_utc` (§4l). Before re-dispatching: confirm
   the "LEDs" topic is not stuck in `topics.json` `reserved`, check the AI
   Studio Rate Limit page, and push the new `engines/music.py` only when no
   run is in progress.
I. **(Landed on `main` — verified in the 29 Oct clone: `engines/music.py` contains the tiered search.)** Still worth reading the tier log lines
   in the next run** (§4m). If tier logs show 0 results at every tier, the
   cause is Jamendo/credentials (e.g. `JAMENDO_CLIENT_ID`), not tag choice.
   **Answered 30 Nov (§4q):** it happened — all five tiers returned 0 results
   with a *valid* key; the cause was Jamendo's search/sort side (the plain
   listing still worked), not credentials or tags.

**Resolved (4 Oct):**

- ~~J. Check fact 215's music~~ — Tobi reported on 4 Oct that he has sorted
  fact 215 (details of what was done were not given; if it was a flag
  recovery, confirm `videos.json` carries the new `youtube_id` and a matching
  `scheduled_publish_at`, §4h).
- ~~A. Confirm the 30 Sep 23:00 UTC cron run (fact 213) succeeds~~ — fact
  213 is recorded with `scheduled_publish_at` `2026-10-02T23:00:00Z` and went
  live Oct 3 00:00 Lagos; facts 214 and 215 followed on schedule. (The state
  commit working for those runs is implied by the records existing on `main`.)

**New (30 Sep):**

B. **Missed-slot recovery is still manual** (Gemini outage longer than ~50 min
   → run fails). The 2-video buffer now absorbs one miss. Idea, not built: a
   skip-if-already-scheduled-ahead guard at the start of a run (skip when the
   latest scheduled video is >~2h beyond the normal slot) plus a second daily
   cron-job.org trigger a few hours later, so a failed run self-heals without
   ever creating an extra video.
C. **Topic batching** (not built): one Gemini call generating 10–20 topics
   into a backlog would remove the topic call from each run's failure path
   and save ~1 request/video against the free-tier cap.
D. **Interactions API**: Google's 404 message recommends it over
   `generate_content`. Not investigated; `generate_content` still works.
E. **Remaining `.execute()` calls in `youtube.py`** (playlist list/create/
   insert) still have no network-error retry (carried from §4j).
F. **Fact 212 record is cosmetically inconsistent** (`state: scheduled`,
   `playlist_id: None`, though it is in a playlist). Harmless; fix by hand
   if it ever matters.
G. **Commit these updated docs** (MASTER prompt + README). Avoid pushing to
   `main` while a workflow run is in progress.

**Carried from 25 Sep:**

6. ~~Watch whether the 5-minute backoff actually reduces Gemini 503
   failures~~ — superseded: the 503s outlasted it; see §4k for the current
   design (fallback model, 6 patient rounds, free-tier-aware).
- **Watch for a repeat copyright flag.** One flagged video (fact 201,
  "Traffic Lights") isn't necessarily a pattern, but if it happens again,
  worth checking whether it's tied to a specific Jamendo track, a specific
  Pixabay/Pexels clip, or something about the topic itself, rather than
  treating each one as an isolated fluke.
