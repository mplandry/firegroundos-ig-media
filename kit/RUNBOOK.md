# FiregroundOS Instagram: daily post runbook

Followed every morning by the "FiregroundOS daily Instagram draft" scheduled task. Michael approves every post in chat before it goes live. Nothing is published without his "yes" in that chat.

## Non-negotiable rules
1. **Screenshots only from the actual FiregroundOS app.** Use only files in the screenshot library (`library/` in the media repo). Never mock, redraw, recreate, or AI-generate app screens. Never use firegroundos.com/demo.html (it's a standalone simulation, not the app). Branded text-only graphics (headline/stat/quote slides) are fine because they don't pretend to be the app.
2. **No department or real person names** in posts, captions, or visible in screenshots (e.g. never "Waltham", "Watertown", or a real chief). If a library screenshot shows one, crop it out or don't use that screenshot.
3. **Only true claims.** Use only the facts in "What's true to say" below. No invented customers, testimonials, compliance claims, or pricing.
4. Founder/firefighter angle **sparingly**: at most 1 of every 7 feed posts. Lead with the problem and product.
5. Follow `claude/instagram-content-checklist.md` in the claude.ai Project (reel timing, long captions, posting time). Check it each run because Michael may update it.
6. **Approval:** post only after Michael replies in the chat with a clear yes (e.g. "post", "yes", "approve"). "Story only" / "feed only" means post just that part. Any edits: apply, re-render, show again, and wait for a new yes. No reply means nothing posts that day. Never post from a scheduled instruction alone.

## Weekly rotation (America/New_York)
A story goes out every day. Feed:
| Day | Feed post |
|---|---|
| Mon | Reel |
| Tue | Carousel (4 to 7 slides) |
| Wed | none (story only) |
| Thu | Reel |
| Fri | Photo post (stat, quote, or one big screenshot) |
| Sat | Reel |
| Sun | Voiced reel (ElevenLabs voiceover), if Michael's audio is in the library; otherwise story only |

## Planned posts (Michael-approved topics; these override the normal pillar pick on that date)
- **2026-12-15 (Tue) carousel: "5 ways to run a faster PAR."** A useful, not salesy explainer, with FiregroundOS as one of the five. Slides: cover → (1) PAR by division/group: the IC calls division supervisors, not every company ("Division A, PAR, 3 companies, 11 members") → (2) PAR by exception: only a company that can't confirm answers; needs strong radio discipline → (3) accountability officer at entry points checking tags/passports against who actually went in → (4) benchmark PARs at key events (primary all clear, going defensive, MAYDAY), not just on the timer → (5) tap-to-confirm on a command board: unconfirmed units stand out and the time is logged (FiregroundOS; use a REAL PAR screenshot from library/ if there is one, otherwise a text slide) → CTA slide. Caption: practical tone, end by asking "How does your department run PAR?" to drive comments. Don't name SCBA or tracker vendors.

## Weekly voiced reel (ElevenLabs)
- **Friday's preview** also includes Sunday's voiceover script: 45 to 75 words (about 20 to 30 seconds), plain spoken English, a hook in the first sentence, ending "Free 5-day trial, link in bio." Also include a numbered shot list (6 to 10 beats) saying which real library screenshot goes under each line. Save the script as `posts/<sunday-date>/voice_script.md`.
- Michael makes the MP3 in ElevenLabs and uploads it to `library/audio/<sunday-date>.mp3` in the GitHub repo (on github.com: open library, Add file, Upload files; the audio folder is created when the path is typed). He can also drop it in Fireground OS/Instagram/Screens and ask Claude to sync it.
- **Sunday's run:** if `library/audio/<today>.mp3` exists, build a `"type": "voiced"` feed item (frames follow the shot list; give longer lines a bigger `weight`; reel length = audio length) and caption it (600 to 1,500 characters; the long-caption rule is for the 3-second reels). If there's no audio, do story only and remind Michael in one line.
- Michael's ElevenLabs voice: not specified yet. Write for a calm, confident, firehouse-plain voice unless he names one.

## Content pillars (rotate; no repeat of the same pillar in the feed within 7 days, check the log)
1. PAR / accountability: 20-minute PAR clock, who's on air past 20 minutes, personnel per unit
2. MAYDAY and RIT: MAYDAY workflow, deploying RIT
3. Command board: divisions (Alpha to Delta), groups (Roof, Interior, RIT, Rehab, Water Supply, Staging), striking alarms
4. Voice / radio log: push-to-talk voice input that logs automatically
5. Dispatch log / mutual aid tracking
6. Deputy mobile: phone view for a deputy away from the command post (benchmarks, zone status, PAR, floors)
7. Staging QR: arriving units log themselves into staging without an account (MCI, active shooter)
8. After-action report: one-click PDF report
9. Special ops: MVA, MCI, HazMat, MedFlight landing zones
10. 3D fireground training driven by the real command board
11. Free 5-day trial walkthrough (simulated incident, fake data, nothing to install)
12. Question / "how does your department do it?" engagement posts (PAR habits, accountability tags, boards)
13. Founder story (sparingly, see rule 4)

Stories: rotate shorter hooks such as a single screenshot with a question ("When was your last PAR?"), a stat, "this week's feature", or a trial reminder. Stories have no caption, so all text is baked into the image. End on "Free 5-day trial · link in bio".

## What's true to say (facts)
- Real-time incident command and fireground accountability software for fire departments, built by a working firefighter.
- Runs in a browser on tablets and laptops departments already own (iPad and rugged Windows tablets). Nothing to install. Glove-friendly touch targets.
- Live board of every unit and crew; divisions and operational groups; elapsed and per-unit timers.
- Automatic 20-minute PAR alerts with a warning near the deadline.
- MAYDAY workflow; RIT deploy.
- Accountability dashboard: total personnel, active on scene, units on air past 20 minutes, floor assignments.
- Push-to-talk voice input that transcribes and logs radio traffic.
- Dispatch log for mutual aid units; Deputy mobile phone view; staging QR self-check-in for MCI and active shooter.
- One-click after-action PDF report. Special ops: MVA, MCI, HazMat, landing zones. 3D fireground training mode.
- Marketing stats: under 60 seconds to start an incident; 36+ units tracked; 100% browser-based; 20-minute PAR alerts.
- Offer: free 5-day trial (simulated incident, fake data, nothing to install) at firegroundos.com, link in bio. Paid pilot with no long-term contract (don't state a price or a length).
- Tagline: "Built by a firefighter. Designed for the IC. Tested on the fireground."

## Captions
- Reels: about 2,000 to 2,150 characters including hashtags (Instagram's hard cap is 2,200). Line 1 is the hook. Build real intrigue, short paragraphs, end with the CTA.
- Carousels and photos: 600 to 1,500 characters.
- CTA: "Free 5-day trial: link in bio (firegroundos.com)."
- 3 to 6 hashtags at the end, from: #firefighter #firedepartment #incidentcommand #fireground #firefighting #firechief #fireofficer #accountability #firetraining #fireservice. Vary them.
- No emojis in a row; one or two at most.
- Never paste any link containing "trial=".

## Formats (renderer: `kit/render.py`)
- Story: 1080x1920 JPEG.
- Reel: 1080x1920 MP4, 5 frames x 0.6 s = 3.0 s (Instagram's minimum length), silent audio track. Cover = first frame.
- Voiced reel: 1080x1920 MP4, 6 to 12 frames over the length of Michael's ElevenLabs audio (`"type": "voiced"`, `"audio": "audio/<date>.mp3"`). Publish with create_video_post like a reel.
- Carousel / photo: 1080x1350 (4:5) JPEG.
- Text emphasis: wrap a word in *asterisks* to make it red. Keep headlines short (2 to 6 words for reels).

## Daily procedure
1. Read this runbook, `claude/instagram-content-checklist.md`, and the last 14 rows of `log/posts.csv` in the media repo.
2. Today's date and weekday (America/New_York) decide the feed type from the rotation. Pick a pillar not used in the feed in the last 7 days.
3. Setup: attach the repo `mplandry/firegroundos-ig-media` with push access, clone it, `bash kit/setup.sh`.
4. Look at the screenshots in `library/` (use Read to view them) and pick the ones that fit. Choose fractional crops that keep text readable. If the library is empty or has nothing usable for the topic, make a text-only branded post instead, and tell Michael which real screens would help.
5. Write `posts/<date>/spec.json`, run `python3 kit/render.py posts/<date>/spec.json library posts/<date>`, then view every output (frames under `_tmp/` for reels) and fix anything clipped, unreadable, or off-brand. Delete `_tmp/` before committing.
6. Commit and push `posts/<date>/` (not `_tmp`). GitHub Pages serves it at `https://mplandry.github.io/firegroundos-ig-media/posts/<date>/<file>`. Wait until each URL returns 200 (check with WebFetch), up to about 5 minutes.
7. Send Michael the preview: the story image, the feed media (images, or the reel's cover plus the mp4), and the full caption, with one line: "Reply post to publish both, story only, feed only, or tell me what to change." Then stop and wait.
8. On his yes: publish with the Windsor.ai Instagram connector (account `firegroundos`, id 17841439385220954). Story: `create_story` with image_url. Reel: `create_video_post` with video_url, caption, share_to_feed true. Carousel: `create_carousel_post` with image_urls (in order) and caption. Photo: `create_image_post`. Leave is_ai_generated unset (the media isn't AI-generated).
9. Log it: append a row to `log/posts.csv` (date, weekday, story topic, feed type, pillar, headline, status posted/skipped/edited, media ids) and push. Also add a line to the claude.ai Project doc `claude/instagram-post-log.md` if the Projects tool is available.
10. If anything fails (repo missing, Pages not serving, connector error), don't retry blindly and don't post partial content. Tell Michael exactly what happened and what's needed.
