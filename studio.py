#!/usr/bin/env python3
"""Local NeonOcean prelaunch media exporter. No network or credentials."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

PLATFORMS = {
    "bilibili": ("zh", "landscape", "https://member.bilibili.com/"),
    "xiaohongshu": ("zh", "portrait", "https://creator.xiaohongshu.com/"),
    "douyin": ("zh", "portrait", "https://creator.douyin.com/"),
    "youtube": ("en", "portrait", "https://studio.youtube.com/"),
    "tiktok": ("en", "portrait", "https://www.tiktok.com/upload"),
    "instagram": ("en", "portrait", "https://www.instagram.com/"),
}
COPY = {
    "zh": {"title": "一个人，一台树莓派，创造一片海洋", "caption": "我正在独立开发 NeonOcean，希望用树莓派和 iPhone 创造一个可持续成长的虚拟海洋生态。项目仍在开发中，这是真实开发过程的记录。欢迎关注并提出建议。 #NeonOcean #树莓派 #独立开发 #人工生命"},
    "en": {"title": "One developer, one Raspberry Pi, one ocean", "caption": "I'm building NeonOcean, an experimental virtual marine ecosystem for Raspberry Pi and iPhone. This is work in progress, not a finished product. Follow the development and share your feedback. #NeonOcean #RaspberryPi #IndieDev #ArtificialLife"},
}
SIZES = {"portrait": (1080, 1920), "landscape": (1920, 1080)}

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def command(source, dest, shape, seconds, start):
    w, h = SIZES[shape]
    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
    return ["ffmpeg", "-nostdin", "-v", "error", "-n", "-ss", str(start), "-i", str(source), "-t", str(seconds), "-map", "0:v:0", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Real product recording owned by you")
    p.add_argument("--out", type=Path, required=True, help="New output directory")
    p.add_argument("--seconds", type=int, choices=[15, 30, 60], default=30)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if not a.source.is_file() or a.start < 0:
        p.error("source must exist and start must be nonnegative")
    if a.out.exists():
        p.error("choose a new output directory")
    jobs = [command(a.source.resolve(), a.out.resolve() / f"{shape}.mp4", shape, a.seconds, a.start) for shape in SIZES]
    if a.dry_run:
        print(json.dumps(jobs, ensure_ascii=False, indent=2))
        return
    if not shutil.which("ffmpeg"):
        p.error("Install FFmpeg first")
    a.out.mkdir(parents=True, exist_ok=False)
    for cmd in jobs:
        subprocess.run(cmd, check=True)
    posts = []
    for platform, (lang, shape, portal) in PLATFORMS.items():
        video = a.out / f"{shape}.mp4"
        posts.append({"platform": platform, "language": lang, **COPY[lang],
                      "video": video.name, "sha256": digest(video),
                      "portal": portal, "state": "draft", "published_url": None})
    manifest = {"source_sha256": digest(a.source), "stage": "prelaunch", "posts": posts}
    (a.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    for post in posts:
        (a.out / (post["platform"] + ".txt")).write_text(post["title"] + "\n\n" + post["caption"] + "\n", encoding="utf-8")
    print("Draft exports created. Review real footage and captions before uploading. Nothing published.")

if __name__ == "__main__":
    main()
