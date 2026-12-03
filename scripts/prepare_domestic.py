#!/usr/bin/env python3
"""Generate local review drafts and SAU command plans; never invokes uploads."""
import argparse
import hashlib
import json
import shlex
from pathlib import Path

POSTS = {
    "bilibili": ("landscape", "一个人用树莓派做了一个虚拟海洋馆｜开发日志01",
        "我是独立开发者，正在用树莓派和 iPhone 开发 NeonOcean。这是开发中原型的真实录像，希望打造一个拥有自主行为和生命历程的虚拟海洋世界。欢迎提出建议。项目：https://github.com/crazypoo/NeonOcean_Raspberry"),
    "xiaohongshu": ("portrait", "我用树莓派做了个海洋馆",
        "不用换水的虚拟海洋馆，正在一点点开发中。一个独立开发者的桌面海洋实验，今天先分享真实运行画面。你希望海洋馆里出现什么生物？"),
    "douyin": ("portrait", "一台树莓派，创造一片海洋",
        "一个人的虚拟海洋世界 NeonOcean，仍在开发中。关注后续生态模拟与手机互动的开发记录。"),
}
TAGS = "NeonOcean,树莓派,独立开发,电子海洋馆"

def sha256(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def build_plan(landscape, portrait, sau, account, tid=None):
    result = []
    for platform, (shape, title, desc) in POSTS.items():
        video = {"landscape": landscape, "portrait": portrait}[shape]
        args = [str(sau), platform, "upload-video", "--account", account,
                "--file", str(video), "--title", title, "--desc", desc,
                "--tags", TAGS]
        if platform == "bilibili" and tid is not None:
            args += ["--tid", str(tid)]
        result.append({"platform": platform, "state": "draft",
                       "blocked": platform == "bilibili" and tid is None,
                       "title": title, "description": desc, "tags": TAGS,
                       "file": str(video), "sha256": sha256(video),
                       "argv_preview": args, "shell_preview": shlex.join(args),
                       "published_url": None})
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--landscape", type=Path, required=True)
    p.add_argument("--portrait", type=Path, required=True)
    p.add_argument("--sau", type=Path, default=Path("../social-auto-upload/.venv/bin/sau"))
    p.add_argument("--account", default="neonocean")
    p.add_argument("--bilibili-tid", type=int, help="Confirm actual Bilibili category ID before publishing")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    paths = [a.landscape.resolve(), a.portrait.resolve()]
    for v in paths:
        if not v.is_file() or v.suffix.lower() != ".mp4":
            p.error(f"missing MP4: {v}")
    if not a.sau.is_file():
        p.error("SAU executable not found")
    if a.bilibili_tid is not None and a.bilibili_tid <= 0:
        p.error("invalid category ID")
    plan = build_plan(*paths, a.sau.resolve(), a.account, a.bilibili_tid)
    a.out.mkdir(parents=True, exist_ok=False)
    (a.out / "review.json").write_text(json.dumps({"mode":"review_only","posts":plan}, ensure_ascii=False, indent=2), encoding="utf-8")
    for post in plan:
        (a.out / (post["platform"] + ".txt")).write_text(post["title"] + "\n\n" + post["description"] + "\n\n" + TAGS + "\n", encoding="utf-8")
    print("Three local drafts prepared. No upload or publication performed.")

if __name__ == "__main__":
    main()
