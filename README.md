# 🎬 Bala Cartoon Kit

**Turn any idea, concept or story into a 60-second animated cartoon short for Instagram Reels, YouTube Shorts and TikTok, made with Claude on your own PC.**

Flat 2D bean-head characters act inside a colourful, inked 3D world. One camera keeps moving through the story, with narration, captions, sound effects and music. Everything is generated from code, so there's no stock footage, no AI video credits and no subscription.

▶️ **See the demos on Instagram: [@ai.with.bala](https://www.instagram.com/ai.with.bala/)**

---

## Why this kit

| You get | Why it matters |
|---|---|
| **Studio look, zero animators** | Characters are drawn with code and sets are built in Blender. Every frame is consistent, and the style never drifts the way AI video does. |
| **Runs 100% locally** | Blender, Whisper and a local voice (Chatterbox) run on your PC. No API bill per video, and your scripts stay private. |
| **Explains anything** | Startups, finance, science, history, tech, product launches: one topic becomes a story with characters, a hook and a payoff. |
| **Built for retention** | Rules measured from viral shorts: a triple hook in the first 3 seconds, a new composition every ≤ 2.2 s, and something moving in every frame. |
| **Quality gates included** | Automatic checks catch boring or broken renders before you post: a motion QA gate, a framing checker (no cropped faces, no empty shots) and a still from every shot. |
| **Brand-ready** | Your watermark is on every frame, and you get word-by-word captions, glow, mixing and loudness to -14 LUFS for social platforms. |
| **Repeatable** | A new cast and a new story every video, all following the same locked style. Video #50 looks as good as video #1. |

## What you can make

- **Concept explainers**: *"How does a startup raise money?"*, *"What is inflation?"*, *"How does a neural network learn?"*
- **True-story shorts**: the founder story, the history moment, the weird science fact
- **Educational series** for a course, a coaching brand or a newsletter
- **Product and brand stories**: a launch explained by cartoon customers
- **Client work**: agencies and freelancers can deliver a branded animated short per brief

Example included: `projects/check-to-nobody/` is *"The $100,000 Check Made Out to a Company That Didn't Exist"*, which explains how startup funding works (seed, Series A, dilution) through the Google founding story.

## How a video is made

```
Idea → Script (triple hook) → Voice (local TTS) → Word timing (Whisper)
     → New cast sheet → 3D sets (Blender) → Story timeline + camera flight
     → Framing check + stills → Motion QA gate → Mix (SFX + music) → Render (EEVEE on your GPU)
     → Captions + watermark + glow → MP4 ready for Reels / Shorts / TikTok
```

1. **Script**: the formula and hook rules are in `docs/02` and `docs/03`. About 185 words fill 60 seconds.
2. **Voice**: a local Chatterbox voice clone (offline) or ElevenLabs via `tools/tts.py` with your own key. Then `tools/tighten_voice.py`.
3. **Timing**: `tools/timing.py` (faster-whisper) gives the time of every word, and every action is locked to the word that triggers it.
4. **Characters**: `characters/rick.js` draws them on a canvas: outfits, hats, props, 16 expressions and arm poses. `tools/cast_sheet.mjs` makes the design sheet.
5. **World**: Python builds every set in Blender from simple shapes, with toon light and ink outlines (`blender/parts/`).
6. **Story**: `web/story.js` holds the shots, acting and props. Cameras are *subject-framed*: you say who is in the shot and the camera solves a distance so faces always fit the 9:16 frame.
7. **Checks**: `framecheck.py` (no cropped faces or empty shots), mid-shot stills, and `tools/study/qa_motion.py` (the motion gate).
8. **Finish**: EEVEE render, ffmpeg glow, `tools/captions.py` (captions plus the watermark), and the music/SFX mix.

## Quick start

Requirements: Python 3.12, Node 18+, FFmpeg, Blender 5.x and a GPU (a 4 GB card is enough).

```bash
git clone https://github.com/balavenkatesh3322/cartoon-video-kit.git && cd cartoon-video-kit
python3 -m venv .venv && .venv/bin/pip install numpy opencv-python-headless scipy soundfile pyloudnorm faster-whisper pillow
(cd tools && npm install) && (cd blender && npm install) && npx playwright install chromium

python3 tools/new_project.py my-video                    # scaffold a project
# write projects/my-video/script.txt   (emotion tags + {$100|a hundred dollars} number syntax)
# make the voice -> projects/my-video/Raw/voice/narration.wav   (Chatterbox or tools/tts.py)
python3 tools/tighten_voice.py narration.wav voice_tight.wav --speed 1.0
python3 tools/timing.py voice_tight.wav projects/my-video/script.txt --out projects/my-video/work
python3 tools/captions.py projects/my-video/work/words.json projects/my-video/captions.ass --watermark "YOUR BRAND"
```

Then follow **[docs/04_PIPELINE.md](docs/04_PIPELINE.md)** for the cast, world, story, stills, mix and render.
Working with Claude Code? Open the folder and Claude follows **[CLAUDE.md](CLAUDE.md)** and **[RULEBOOK.md](RULEBOOK.md)** automatically.

**Audio:** music and SFX aren't included because of their licences. Download free ones (Mixkit, Pixabay) into `sounds/music` and `sounds/sfx`. See `sounds/LICENSES.md`.

## Layout

```
characters/   rick.js (locked character renderer), rick_ext.js (outfits, hats, props), sheets/
engine/web/   three.js planning world, motion helpers, toonbase
blender/      Blender set builder (parts/*.py), frame exporter, PC render script
tools/        tts, tighten_voice, timing (Whisper), captions (+watermark), cast_sheet, new_project, sheet, fonts/
tools/study/  measurement tools + qa_motion.py (the motion quality gate)
docs/         style bible, script and hook formulas, pipeline, lessons learned, motion study
projects/     one folder per video: script, cast, story.js, sets, render package
RULEBOOK.md   mandatory rules + pre-delivery checklist
```

## Want a video, or to sell with it?

- **Need an animated explainer** for your brand, course or channel? DM **[@ai.with.bala](https://www.instagram.com/ai.with.bala/)** on Instagram.
- **Creators and agencies**: the MIT licence lets you use this kit commercially. Make client videos, run a faceless channel, or package explainers as a service.

## Contribute

Help grow a library of cartoon explainers for every concept:

- **New sets** (`blender/parts/d_sets_*.py`): classroom, hospital, space station, stock exchange…
- **New outfits, props and expressions** in `characters/rick_ext.js`
- **Example projects**: a script, a cast and a story for a concept (finance, AI, science, history)
- **Tooling**: faster renders, more QA checks, better captions, more TTS engines
- **Lessons**: add what you learned to `docs/05_LESSONS_AND_FEEDBACK.md`

Open an issue with your idea or send a pull request. Tag your videos with **@ai.with.bala** so they can be featured.

## Credits and licence

MIT License, see [LICENSE](LICENSE).
Bala Cartoon Kit is built on the open-source cartoon style kit by **@caesarscales** (MIT) and
[claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT), with three.js (MIT). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
The style study in `docs/` describes measured techniques from public short-form videos. This project is not affiliated with or endorsed by any channel it studied.
Never commit API keys: put them in a local `.env` (git-ignored).
