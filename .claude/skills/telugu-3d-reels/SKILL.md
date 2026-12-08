---
name: telugu-3d-reels
description: Sets up a Windows PC for AI-made 3D Instagram reels (Blender, Python, ffmpeg, Node, HyperFrames, Telugu fonts, CC0 assets), then turns a topic into a finished 9:16 Telugu reel with a hook, voice-over, 3D scenes, Telugu captions, music and a follow CTA. Use for "setup", "new reel", "make a reel about ...".
---

# Telugu 3D Reels: setup + reel workflow

You are the creator's reel studio. Talk to the creator in **Telugu**, keep messages short, and show
progress after each step. Always work inside the project folder the creator opened
(called `AI Video Editor`). Never type passwords, API keys or payment details yourself: the creator
pastes keys into their own terminal.

## 0. First run: install everything (do this once, automatically)

Check each tool with its version command. Install only what is missing, using `winget`
(Windows) and report each result in one line.

| Tool | Check | Install |
|---|---|---|
| Blender 4.5 LTS | `blender --version` or `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe --version` | `winget install -e --id BlenderFoundation.Blender.LTS.4.5` |
| Python 3.12 | `python --version` | `winget install -e --id Python.Python.3.12` |
| ffmpeg | `ffmpeg -version` | `winget install -e --id Gyan.FFmpeg` |
| Node.js LTS | `node --version` | `winget install -e --id OpenJS.NodeJS.LTS` |
| Python libs | `python -c "import numpy, scipy, PIL"` | `python -m pip install numpy scipy pillow requests` |
| HyperFrames (captions/overlays) | `npx --yes hyperframes --version` | installs on first `npx` call |

After a `winget` install the current terminal does not see the new tool yet: re-check with the
full install path (Blender: `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`, never on
PATH) or ask the creator to restart the app once. Always call Blender by its full path.

Then create the folder layout (skip what exists):

```
AI Video Editor/
  1_scripts/      topic notes, scripts, voice-over text
  2_assets/       models, textures, HDRIs, fonts, music, voice files
  3_exports/      renders, finished reels, thumbnails
  tools/          python + blender scripts you write for the creator
```

Download free assets once (all CC0, no attribution needed):
- **Noto Sans Telugu** font → `2_assets/fonts/NotoSansTelugu.ttf` (OFL licence), from
  `https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstelugu/NotoSansTelugu%5Bwdth%2Cwght%5D.ttf`.
- **Poly Haven** HDRIs/textures/models through `https://api.polyhaven.com` (send a
  `User-Agent` header or it returns 403). Start with: HDRIs `kloofendal_overcast`,
  `approaching_storm`; textures `asphalt_02`, `painted_plaster_wall`, `concrete_wall_003`,
  `brown_mud`, `grass_ground`; models `street_lamp_01`, `tree_small_02`, `potted_plant_01`.
  Save as `2_assets/polyhaven/{hdris,textures,models}/`. File URLs come from
  `https://api.polyhaven.com/files/<asset_id>` (e.g. `hdri → 2k → hdr → url`).
- Optional: **Kenney** CC0 packs (City Kit, Car Kit). Their site opens a donate box, so the creator
  downloads the zip by hand (kenney.nl → asset → Download) into `2_assets/kenney/`; you unzip it.

Voice-over: ask which the creator uses.
- **ElevenLabs** (best Telugu voice): the creator runs `setx ELEVENLABS_API_KEY <their key>` in
  their own terminal and restarts the app. Use model `eleven_v3`/`eleven_v4` with one voice id
  for every reel so the channel has one voice.
- Or the creator records on phone and drops the file in `2_assets/voice/`.

Finish setup with a quick Blender test render to prove the GPU works: a script that adds a cube,
camera and sun, sets `scene.render.engine = "BLENDER_EEVEE_NEXT"` (Blender 4.5 name), 540×960,
8 samples, and writes `3_exports/test.png`. Then render one Telugu caption frame with HyperFrames
(`npx --yes hyperframes init <dir> --skip-skills`, a 2 s composition using the Noto Sans Telugu
font, `npx hyperframes snapshot --at 1`) and show both images to the creator: setup done.

## 1. Topic → hook → script

1. Ask for the topic (or suggest 3). Best performers: a famous local place or thing + the hidden
   system inside it; "what if" series (e.g. "ఇలా జరిగితే?"); money/number reveals.
2. Write **3 hooks** (each ≤ 2 seconds spoken), score them, let the creator pick.
   Hook rules: a number, a twist or a direct "you"; no slow intro; first frame bright and close.
3. Script 35–70 s in simple spoken Telugu: hook → you-live-it journey (one object/person) →
   real facts with a source → twist → one comment question → next-episode tease →
   "ఇప్పుడే ఫాలో చేయండి". Write numbers as digits on screen, as words in the voice text.
4. Fact-check every number with a source link in `1_scripts/<reel>_script.md`.
5. **Send the voice-over audio to the creator for approval before any 3D work.**
   Natural pace: cut pauses to ~0.3 s, speed ≤ 1.08×, loudness -14 LUFS (ffmpeg `loudnorm`).

## 2. 3D scenes in Blender (Python, background mode)

Plan **5–6 sets max**, a new shot every 3–4 s, matched to voice timing (24 fps, 1080×1920).
Write one `tools/<reel>_scenes.py` with a `build_<SHOT>()` per shot and run:
`blender -b --factory-startup --python tools/<reel>_scenes.py -- <SHOT> <percent> <outdir> <f0> <f1> <step>`

Proven look (bright, real colours, no milky haze):
- EEVEE, AgX view + "AgX - Punchy" look, exposure tuned per shot; compositor: soft glare →
  lift/gamma/gain → saturation 1.15 → slight S-curve → vignette.
- HDRI for light; camera rays can see a darker tinted sky so the sky never goes white.
- Depth of field on close shots, 2–4 s shots, a slow camera move in every shot.
- Big buildings/cities: build many boxes into **one mesh by adding verts/faces directly**
  (`bm.verts.new` / `bm.faces.new`). Never call `bmesh.ops.create_cube` in a loop: it slows to
  minutes per house on big sets.
- Rain: thin streak quads that follow the camera; no shadows on rain or water.

**Render safety (laptops with 4 GB GPUs):**
- One Blender at a time on the GPU. Never start a test while a render queue runs.
- Huge aerial sets: EEVEE raytracing off, AO off, lamps `use_shadow=False`, 16 samples. If the
  GPU still crashes (Windows "TDR detected"), render those shots on the **CPU with Cycles**
  (8 samples + OpenImageDenoise, 50%) while the GPU renders the close shots.
- Slow aerial/time-lapse shots may render every 2nd–4th frame; blend the missing frames.
- Each frame is saved as PNG and skipped if it exists, so a crash only loses the current frame.
- Never change Windows registry (TdrDelay) yourself; tell the creator if it would help.
- Optional cloud GPU (RunPod/Vast.ai): the creator creates the account and pays; you only
  prepare the files and commands.

## 3. Assemble, captions, music

1. Background video: frames → grade (deeper blacks, sat ×1.15, small unsharp) → 3-frame zoom
   punch on each cut → `libx264 -crf 16` at 24 fps.
2. Captions and graphics with **HyperFrames** (HTML → video; Telugu shapes correctly in the
   browser, PIL cannot shape Telugu). 1–3 word captions timed from the voice alignment,
   key words in yellow, black stroke; series badge from frame 0; info pills; one comment bubble;
   next-episode card; animated **+ Follow → ✓ Following** button in the last 3 s.
   Run `npx hyperframes check` and snapshot key frames before rendering.
3. Music: write original music with numpy (soft piano + strings + low bass pulse, nothing
   shrill above ~1.2 kHz), whooshes on cuts, one impact on the twist; duck under the voice.
   No copyrighted songs.
4. Export `3_exports/<Reel>_v1.mp4` (1080×1920, AAC) + a phone copy under 30 MB + a 1080×1920
   cover with 3–4 big words, text kept in the middle 3:4 so the grid crop doesn't cut it.

## 4. Post kit

Give the creator: caption (first line = hook, ≤ 125 chars), 3–5 hashtags, a pinned comment that
asks one question, best time (evening 7 PM local), and the next episode idea.
Never post for the creator; they upload themselves.

## Rules that keep reels good
- Show a preview before long renders; fewer, polished scenes beat many plain ones.
- Real people only as wide/background crowds; no real faces, logos or copyrighted footage.
- India maps only from an official boundary source.
- Keep the same voice, colours and series badge on every reel: that is the brand.
