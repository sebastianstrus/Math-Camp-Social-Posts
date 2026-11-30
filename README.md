# Math Camp Social Posts

Generator of daily math puzzles for Math Camp social media.

- **Posts**: `output/posts/<type>/NNNN.jpg`, 1080×1350 (4:5), for Instagram / Facebook feed.
- **Reels**: `output/reels/<type>/NNNN.mp4`, 1080×1920 (9:16), 4–8 s, with voiceover.
- **`output/manifest.json`**: every file with a ready caption, in posting order (types alternate).
- **`answers/`**: answer, caption and voiceover clips for each file.

Puzzle types: magic square, fruit equations, number pyramid, what comes next, balance scales, fractions quiz, which one is false.

## Requirements (macOS)

- Google Chrome (headless rendering), Python 3 with Pillow, ffmpeg.
- The rounded font is loaded from `/System/Library/Fonts/SFNSRounded.ttf` (macOS only).
- Voiceover clips in `audio/hooks`, `audio/instructions`, `audio/endings` (texts in `audio/lines.csv`, recorded with ElevenLabs).

## Generate more

```bash
python3 generate.py --per-type 300 --jobs 6
```

`--per-type` is the target count per folder: existing files are kept and only the missing ones are added.
Puzzles never repeat within a type (posts and reels included). `answers/` and `output/manifest.json` are updated.

## Files

| File | What it does |
|---|---|
| `puzzles.py` | puzzle generators, each checks its puzzle has a single answer |
| `template/template.html` | post / reel layout |
| `render.py` | fills the template and renders it with headless Chrome |
| `reel.py` | builds the voiceover and the MP4 |
| `captions.py` | caption texts and hashtags |
| `generate.py` | runs everything, writes `output/` and `answers/` |
