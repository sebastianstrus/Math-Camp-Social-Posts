#!/usr/bin/env python3
"""Generate Math Camp puzzles for feed posts (4:5 JPG) and reels (9:16 MP4 with voiceover).

  python3 generate.py --per-type 200 --jobs 6

Public output (goes to GitHub Pages):
  output/posts/<N_type>/0001.jpg …
  output/reels/<N_type>/0001.mp4 …
  output/manifest.json        file + ready caption for every item, in posting order
Private (keep out of the public repo):
  answers/posts/<N_type>.csv, answers/reels/<N_type>.csv

Puzzles never repeat inside a type, across posts and reels.
Running again with a bigger --per-type adds only the missing items.
"""
import argparse, csv, hashlib, json, pathlib, random, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from puzzles import GENERATORS
from render import fill, render
from reel import make_reel, pick_voice, clean_clip, voiceover, HOOKS, COMMENT_ENDINGS, APP_ENDINGS
from captions import caption

OUT, ANS = pathlib.Path("output"), pathlib.Path("answers")
FORMATS = {"posts": ("post45", ".jpg"), "reels": ("reel", ".mp4")}
FOLDERS = {t: f"{i}_{t}" for i, t in enumerate(GENERATORS, 1)}


def key_of(pz):
    return hashlib.sha1((pz.get("key") or pz["html"]).encode()).hexdigest()[:12]


def load_answers(fmt_name, t):
    path = ANS / fmt_name / f"{FOLDERS[t]}.csv"
    return list(csv.DictReader(open(path, encoding="utf-8"))) if path.exists() else []


def plan(per_type, seed, types, formats):
    """Decide every new item up front (fast, single-threaded)."""
    jobs = []
    for t in types:
        used = {r["key"] for f in FORMATS for r in load_answers(f, t)}
        for fmt_name in formats:
            have = len(load_answers(fmt_name, t))
            for idx in range(have + 1, per_type + 1):
                attempt = 0
                while True:
                    attempt += 1
                    rng = random.Random(f"{seed}-{fmt_name}-{t}-{idx}-{attempt}")
                    pz = GENERATORS[t](rng)
                    if key_of(pz) not in used:
                        used.add(key_of(pz))
                        break
                voice = pick_voice(rng, t) if fmt_name == "reels" else None
                jobs.append(dict(fmt=fmt_name, type=t, idx=idx, pz=pz, voice=voice, caption=caption(rng, t)))
    return jobs


def build(job):
    fmt, ext = FORMATS[job["fmt"]]
    pz = job["pz"]
    folder = OUT / job["fmt"] / FOLDERS[job["type"]]
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{job['idx']:04d}{ext}"
    html = fill(pz["title"], pz["subtitle"], puzzle_html=pz["html"], note=pz["note"], fmt=fmt)
    with tempfile.TemporaryDirectory() as tmp:
        frame = pathlib.Path(tmp) / "frame.png"
        render(html, frame, fmt)
        if job["fmt"] == "posts":
            Image.open(frame).convert("RGB").save(out, "JPEG", quality=86, subsampling=0, optimize=True)
        else:
            job["seconds"] = make_reel(frame, out, job["voice"])
    job["file"] = out.relative_to(OUT).as_posix()
    return job


def save_answers(done):
    for (fmt_name, t) in sorted({(j["fmt"], j["type"]) for j in done}):
        path = ANS / fmt_name / f"{FOLDERS[t]}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["file", "key", "answer", "caption", "voiceover"])
            for j in sorted((j for j in done if j["fmt"] == fmt_name and j["type"] == t), key=lambda j: j["idx"]):
                w.writerow([j["file"], key_of(j["pz"]), j["pz"]["answer"], j["caption"], " + ".join(j["voice"] or [])])


def write_manifest():
    """All items, ordered for posting: day 1 = item 1 of each type in turn, then item 2, …"""
    manifest = {}
    for fmt_name in FORMATS:
        per_type = {t: load_answers(fmt_name, t) for t in GENERATORS}
        items, i = [], 0
        while any(i < len(v) for v in per_type.values()):
            for t, rows in per_type.items():
                if i < len(rows):
                    items.append({"order": len(items) + 1, "type": t, "file": rows[i]["file"], "caption": rows[i]["caption"]})
            i += 1
        manifest[fmt_name] = items
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return {k: len(v) for k, v in manifest.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--per-type", type=int, default=1)
    p.add_argument("--types", nargs="*", default=list(GENERATORS))
    p.add_argument("--formats", nargs="*", default=list(FORMATS))
    p.add_argument("--seed", default="mathcamp")
    p.add_argument("--jobs", type=int, default=6)
    a = p.parse_args()

    jobs = plan(a.per_type, a.seed, a.types, a.formats)
    print(f"{len(jobs)} items to build", flush=True)
    if any(j["fmt"] == "reels" for j in jobs):  # warm the audio cache before going parallel
        for t in a.types:
            for h in HOOKS:
                for n in (1, 2):
                    for e in COMMENT_ENDINGS + APP_ENDINGS:
                        voiceover([c for c in (h, f"instructions/{t}_{n}", e) if c])
    done = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for k, j in enumerate(ex.map(build, jobs), 1):
            done.append(j)
            if k % 50 == 0 or k == len(jobs):
                print(f"{k}/{len(jobs)} done", flush=True)
                save_answers(done); done = []
    print("manifest:", write_manifest())
