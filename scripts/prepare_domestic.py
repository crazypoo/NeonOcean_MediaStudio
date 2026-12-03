#!/usr/bin/env python3
"""Generate local review drafts and SAU command plans; never invokes uploads."""
import argparse
import hashlib
import json
import shlex
from pathlib import Path

POSTS = {
    "bilibili": ("一台树莓派突然开始“上班”了？｜NeonOcean 开发日志 #001",
        "我本来只是想让树莓派跑个海洋模拟，结果它开始认真营业了……手机点一点，桌面上就出现了一片会自己运行的虚拟海洋。NeonOcean 还在开发中，欢迎围观这座小海洋继续闹腾。项目地址：https://github.com/crazypoo/NeonOcean_Raspberry",
        "NeonOcean,树莓派,独立开发,极客DIY,数码科技,虚拟海洋馆,开发日志"),
    "xiaohongshu": ("我只是测试树莓派，没想到它当上海洋馆馆长了😂",
        "本来只是想测试一下树莓派，结果它开始认真管理自己的虚拟海洋了。手机点一点，桌面上就多了一片会自己运行的小世界。你觉得下一位海洋住客应该是谁？🐟",
        "NeonOcean,树莓派,科技DIY,桌面科技,虚拟海洋馆,独立开发,海洋实验"),
    "douyin": ("救命，我的树莓派开始养鱼了？🐟",
        "树莓派：今天也要努力营业。一个人开发的 NeonOcean 虚拟海洋馆，手机点一点，海洋就开始上班了。后面还会继续增加更多生态玩法。",
        "NeonOcean,树莓派,科技,极客DIY,电子海洋馆,开发日常,人工生命"),
}

def sha256(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def build_plan(portrait, sau, account, tid, covers):
    result = []
    for platform, (title, desc, tags) in POSTS.items():
        video = portrait
        args = [str(sau), platform, "upload-video", "--account", account,
                "--file", str(video), "--title", title, "--desc", desc,
                "--tags", tags]
        if platform == "bilibili":
            args += ["--tid", str(tid)]
        args += ["--thumbnail-portrait" if platform == "douyin" else "--thumbnail",
                 str(covers[platform])]
        result.append({"platform": platform, "state": "draft",
                       "blocked": False,
                       "title": title, "description": desc, "tags": tags,
                       "file": str(video), "cover": str(covers[platform]),
                       "sha256": sha256(video),
                       "argv_preview": args, "shell_preview": shlex.join(args),
                       "published_url": None})
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--portrait", type=Path, required=True)
    p.add_argument("--sau", type=Path, default=Path("../social-auto-upload/.venv/bin/sau"))
    p.add_argument("--account", default="neonocean")
    p.add_argument("--bilibili-tid", type=int, default=95, help="Bilibili category ID; 95 is 科技/数码")
    p.add_argument("--bilibili-cover", type=Path,
                   default=Path("media/DEVLOG-001/covers/bilibili-devlog-001.jpg"))
    p.add_argument("--xiaohongshu-cover", type=Path,
                   default=Path("media/DEVLOG-001/covers/xiaohongshu-devlog-001.jpg"))
    p.add_argument("--douyin-cover", type=Path,
                   default=Path("media/DEVLOG-001/covers/douyin-devlog-001-3x4.jpg"))
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    portrait = a.portrait.resolve()
    covers = {
        "bilibili": a.bilibili_cover.resolve(),
        "xiaohongshu": a.xiaohongshu_cover.resolve(),
        "douyin": a.douyin_cover.resolve(),
    }
    if not portrait.is_file() or portrait.suffix.lower() != ".mp4":
        p.error(f"missing portrait MP4: {portrait}")
    for cover in covers.values():
        if not cover.is_file() or cover.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            p.error(f"missing cover image: {cover}")
    if not a.sau.is_file():
        p.error("SAU executable not found")
    if a.bilibili_tid is not None and a.bilibili_tid <= 0:
        p.error("invalid category ID")
    plan = build_plan(portrait, a.sau.resolve(), a.account, a.bilibili_tid, covers)
    a.out.mkdir(parents=True, exist_ok=False)
    (a.out / "review.json").write_text(json.dumps({"mode":"review_only","posts":plan}, ensure_ascii=False, indent=2), encoding="utf-8")
    for post in plan:
        (a.out / (post["platform"] + ".txt")).write_text(post["title"] + "\n\n" + post["description"] + "\n\n" + post["tags"] + "\n", encoding="utf-8")
    print("Three local drafts prepared. No upload or publication performed.")

if __name__ == "__main__":
    main()
