"""Turn a reel frame (1080×1920 PNG) into a short MP4 with a voiceover.

Voiceover = [hook] + instruction for the puzzle type + ending, built from the
ElevenLabs clips in audio/ (see audio/lines.csv). Clips are trimmed and
loudness-normalised once into audio/_cache/. The video lasts as long as the
voiceover plus 1 s of silence at the end.
"""
import hashlib, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
AUDIO = ROOT / "audio"
CACHE = AUDIO / "_cache"
GAP, LEAD, TAIL = 0.2, 0.15, 1.0

HOOKS = [None, "hooks/hook_1", "hooks/hook_2", "hooks/hook_3"]
COMMENT_ENDINGS = ["endings/comment_1", "endings/comment_2", "endings/comment_3"]
APP_ENDINGS = ["endings/app_1", "endings/app_2"]


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return float(out.strip())


def clean_clip(name):
    """Trimmed, normalised WAV for e.g. 'hooks/hook_1'."""
    out = CACHE / (name.replace("/", "__") + ".wav")
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
        run(["ffmpeg", "-y", "-i", str(AUDIO / f"{name}.mp3"), "-af",
             f"{trim},areverse,{trim},areverse,loudnorm=I=-16:TP=-1.5:LRA=11",
             "-ar", "44100", "-ac", "2", str(out)])
    return out


def pick_voice(rng, ptype):
    """Choose the clips for one reel. About 1 in 3 reels ends with the app line."""
    hook = rng.choices(HOOKS, weights=[1, 1, 1, 1])[0]
    instruction = f"instructions/{ptype}_{rng.choice([1, 2])}"
    ending = rng.choice(APP_ENDINGS) if rng.random() < 1 / 3 else rng.choice(COMMENT_ENDINGS)
    return [c for c in (hook, instruction, ending) if c]


def voiceover(parts):
    """Mix the chosen clips into one WAV (cached by combination). Returns (path, seconds)."""
    out = CACHE / "mix" / (hashlib.sha1("|".join(parts).encode()).hexdigest()[:12] + ".wav")
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        clips = [clean_clip(p) for p in parts]
        cmd = ["ffmpeg", "-y"]
        for c in clips:
            cmd += ["-i", str(c)]
        pads = "".join(f"[{i}:a]apad=pad_dur={GAP if i < len(clips) - 1 else 0}[a{i}];" for i in range(len(clips)))
        cat = "".join(f"[a{i}]" for i in range(len(clips)))
        lead = int(LEAD * 1000)
        cmd += ["-filter_complex", f"{pads}{cat}concat=n={len(clips)}:v=0:a=1,adelay={lead}|{lead},apad=pad_dur={TAIL}[out]",
                "-map", "[out]", "-ar", "44100", "-ac", "2", str(out)]
        run(cmd)
    return out, duration(out)


def make_reel(frame_png, out_mp4, parts):
    audio, secs = voiceover(parts)
    run(["ffmpeg", "-y", "-framerate", "30", "-loop", "1", "-t", f"{secs:.3f}", "-i", str(frame_png), "-i", str(audio),
         "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-tune", "stillimage",
         "-g", "300", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-t", f"{secs:.3f}",
         "-movflags", "+faststart", str(out_mp4)])
    return secs
