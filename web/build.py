"""Assemble the Pages site from a verified release and the offline player."""
import hashlib
import json
from pathlib import Path
from shutil import copyfile
from subprocess import run, check_output

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
REPO = "https://github.com/mangooding/TIANGONG"
RELEASE = REPO + "/releases/download/v1.0.0"
MASTER = "TIANGONG_4K.mp4"
DIGEST = "9386106d73614b1d5f259cac255a5cf60655ad91b58972f8e548e4a134036605"


def assets():
    for folder in ("src", "art", "stills", "preview", "thumb", "output", "immortals"):
        (SITE / folder).mkdir(parents=True, exist_ok=True)
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    replacements = {
        '<html lang="zh-CN">': '<html lang="zh-CN" data-pages>',
        'poster="art/31.png"': 'poster="preview/31.webp"',
        'href="README.md"': f'href="{REPO}#readme"',
        'href="research/三十三天.md"': f'href="{REPO}/blob/main/research/三十三天.md"',
        'href="art/prompts.md"': f'href="{REPO}/blob/main/art/prompts.md"',
        'href="audio/score.wav"': f'href="{REPO}/raw/v1.0.0/audio/score.wav"',
        'download href="output/': f'download href="{RELEASE}/',
    }
    for key, value in replacements.items():
        if key not in page:
            raise ValueError(f"Missing player markup: {key}")
        page = page.replace(key, value)
    (SITE / "index.html").write_text(page, encoding="utf-8")
    for name in ("cut.js", "emperors.js", "residents.js"):
        copyfile(ROOT / "src" / name, SITE / "src" / name)
    for name in ("cards.js", "cards.css", *(f"atlas-{i}.webp" for i in range(1, 7))):
        copyfile(ROOT / "immortals" / name, SITE / "immortals" / name)
    for n in range(1, 37):
        for folder, ext in (("art", "png"), ("stills", "webp")):
            name = f"{n:02d}.{ext}"
            source = ROOT / ("web" if folder == "stills" else "") / folder / name
            copyfile(source, SITE / folder / name)
    for directory, width in (("thumb", 208), ("preview", 1280)):
        run(["ffmpeg", "-loglevel", "error", "-y", "-start_number", "1",
             "-i", "art/%02d.png", "-vf", f"scale={width}:-2:flags=lanczos",
             "-frames:v", "36", "-c:v", "libwebp", "-quality", "84",
             "-compression_level", "3", "-f", "image2", directory + "/%02d.webp"], cwd=SITE, check=True)
        if len(list((SITE / directory).glob("*.webp"))) != 36:
            raise ValueError("Missing preview images")


def streams():
    master = ROOT / "output" / MASTER
    if not master.exists():
        master.parent.mkdir(exist_ok=True)
        run(["curl", "-fsSL", "--retry", "3", "--output", str(master),
             f"{RELEASE}/{MASTER}"], check=True)
    with master.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected 4K release checksum")
    # Short GOPs allow frame-accurate jumps without buffering the preceding scene.
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(master)]
    targets = []
    for label, width, rate, crf in (("HD", 1920, 5200, 21), ("4K", 3840, 16000, 22)):
        target = SITE / f"output/TIANGONG_{label}.mp4"
        args += ["-map", "0:v:0", "-map", "0:a:0", "-c:a", "copy", "-c:v", "libx264",
                 "-vf", f"scale={width}:-2:flags=lanczos", "-pix_fmt", "yuv420p",
                 "-preset", "veryfast", "-crf", str(crf), "-maxrate", f"{rate}k",
                 "-bufsize", f"{rate*2}k", "-g", "48", "-movflags", "+faststart", str(target)]
        targets.append((target, width))
    run(args, check=True)
    for target, width in targets:
        streams = json.loads(check_output(["ffprobe", "-v", "error", "-show_streams",
                                           "-of", "json", str(target)]))["streams"]
        video, audio = streams
        assert video["width"] == width and video["height"] == width*9//16
        assert video["codec_name"] == "h264" and int(video["nb_frames"]) == 2304
        assert audio["codec_name"] == "aac" and audio["channels"] == 2
        assert all(abs(float(track["duration"]) - 96) < .024 for track in streams)
        print(target.name, target.stat().st_size, "bytes")


if __name__ == "__main__":
    assets()
    streams()
