# Working in this repo (instructions for Claude)

**RULEBOOK.md is mandatory: follow it 100% of the time unless the user explicitly says otherwise, and tick its PRE-DELIVERY CHECKLIST before anything ships.**

Read RULEBOOK.md, then docs/01, docs/05 and docs/07 (the measured 19-video Ricks study) before doing anything.
**Before any full render, run `python3 tools/study/qa_motion.py <preview.mp4>` and fix it until it passes.** Then:

1. **Style is locked.** Every character uses characters/rick.js in the approved Ricks-style look. Compare against
   reference/ricks-study/ before showing anything. Never fall back to the kit's default characters.
2. **New cast for every video.** Never reuse old characters. Show a design sheet before building the video.
3. **Something moves every frame.** Plan a word-by-word action timeline: every clause gets a story action and a camera move. Stack ≥ 4 of the
   7 motion layers per shot (docs/07 §3). Transitions are camera moves, and the composition changes every ≤ 2.2 s.
   No empty shots, no parked or slow straight-line camera, no hat-only or cropped-face frames, no over-zoom, no camera through walls.
4. **Check a still from the middle of every shot** before handing over a render package.
5. **Voice = local Chatterbox, never ElevenLabs** (user decision, 2026-12-02; overrides RULEBOOK C12's ElevenLabs line).
   Reuse the installed setup, don't reinstall: `cd "/home/use/Documents/Bala/video making/ai-with-bala-style-guide/voice-chatterbox"`
   then `.venv/bin/python narrate.py <project>/script.txt <project>/Raw/voice` (Adam clone, sample 2). Script lines carry an
   emotion tag ([energetic] [excited] [curious] [expressive] [warm] [calm] [serious] [dramatic] [whisper]), numbers are written
   `{$100,000|a hundred thousand dollars}`. One take; the script is approved before generating. Then tighten with
   tools/tighten_voice.py (--speed 1.0: stretching smears the voice, docs/05) and take word times from Whisper (tools/timing.py).
   Chatterbox speaks ~3.0 words/s (not Ricks' 3.7): **a 60 s video = ~185 words**. Lines of 1–3 words ("Seed money.",
   "Series A.") often come out garbled: check the take with a medium.en Whisper transcript and regenerate only the bad lines
   (narrate.py seeds by line position, so a re-run of the same line gives the same take: change the emotion tag instead).
   Run narrate.py with `HF_HUB_OFFLINE=1` and WITHOUT this repo's `HF_HOME` (env.sh sets it to apps/hf for Whisper only).
   Tools for this kit live inside this folder: `source env.sh` (Blender 5.3, .venv, Playwright browsers, Whisper models in apps/).
6. **Render on the user's PC** (RENDER.bat). Cloud rendering is for stills and previews only.
7. **Real music/SFX** from the user's local sound folder, kept quiet under the voice, new music every video. Never clip words when trimming.
8. Visible-but-slight face glow (screen blend 0.4). Captions via tools/captions.py.
8b. **Watermark "STARTUP WITH BALA" on every frame of every video** (user decision, 2026-12-02). tools/captions.py adds it to
   captions.ass by default, copied from the Startup with Bala template
   (`Bala/business videos/startup-with-bala-style-guide/templates/watermark/watermark.html`): JetBrains Mono Medium 17 px,
   0.22em spacing, 88% white with a soft dark shadow, centred at the very bottom (top y=1868 of 1920). Font: tools/fonts.
   Never pass `--watermark ""` unless the user asks. Check it in the stills.
9. Keep working files per project in `<Projects>\<Project>\{Raw,Claude,Rendered}`; never overwrite a previous render.
10. Scripts are original. Use the triple hook (docs/03) and the Ricks formula (docs/02). Check the topic isn't already saturated with copycat videos.
11. Never commit API keys.
12. After each upload, add any new corrections to docs/05.
