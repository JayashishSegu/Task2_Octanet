# AI Video Editor — Telugu 3D Reels

9:16 Telugu Instagram reels: Blender 3D scenes + HyperFrames Telugu captions + ffmpeg.
The whole workflow lives in the skill at `.claude/skills/telugu-3d-reels/SKILL.md` (repo root).

## Folders

| Folder | What goes in it |
|---|---|
| `1_scripts/` | topic notes, scripts, voice-over text, fact sources |
| `2_assets/` | fonts, Poly Haven HDRIs/textures/models, Kenney packs, voice, music |
| `3_exports/` | renders, finished reels, covers |
| `tools/` | the Python and Blender scripts |

## One-time setup (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1
```

Installs Blender 4.5 LTS, Python 3.12, ffmpeg and Node LTS with `winget` (only what is
missing), installs numpy/scipy/pillow/requests, creates the folders, downloads the CC0
assets, then renders `3_exports\test.png` and a Telugu caption frame as proof.

After a `winget` install the open terminal does not see the new tool — restart the app once.
**Blender is never on PATH on Windows; always call it by its full path:**
`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`

## The scripts

- `tools/fetch_assets.py` — downloads Noto Sans Telugu (OFL) + the Poly Haven CC0 starter set
  into `2_assets/`. Idempotent: anything already downloaded is skipped.
  `python tools/fetch_assets.py --res 4k --hdri sunset_fairway --texture cobblestone_floor_04`
- `tools/test_render.py` — the proof render (540×960, 8 samples, AgX Punchy).
  `blender -b --factory-startup --python tools/test_render.py`
  Add `-- --engine cycles` for the CPU fallback used on big aerial shots.
- `tools/caption_test/` — a HyperFrames project proving Telugu shapes correctly
  (browser shaping; PIL cannot shape Telugu). `npx hyperframes check`, `npx hyperframes snapshot --at 1`.
  It needs the font at `tools/caption_test/assets/fonts/NotoSansTelugu.ttf` — the setup
  script copies it from `2_assets/fonts/`.

## Voice-over

ElevenLabs (best Telugu voice): set the key **in your own terminal**, then restart the app:

```
setx ELEVENLABS_API_KEY <your key>
```

Or record on the phone and drop the file in `2_assets/voice/`.

## Licences

Poly Haven assets are CC0 and Kenney packs are CC0 — no attribution needed.
Noto Sans Telugu is OFL. No copyrighted music or footage: music is written with numpy.
