#!/usr/bin/env python3
"""Build a local, reviewable DEVLOG 001 using actual footage and existing logo.
macOS: Python 3.10+, FFmpeg/ffprobe and an installed Mandarin system voice.
Does not upload, overwrite source assets, or impersonate a voice actor.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

LINES = [
    (0, 4, "嘿！瞧瞧这是什么？"),
    (4, 10, "一台树莓派，创造一片虚拟海洋！"),
    (10, 16, "NeonOcean，一个独立开发者的海洋世界。"),
    (16, 21, "还在开发中，关注我，一起探索！"),
]

def run(args):
    subprocess.run(args, check=True)

def duration(path):
    result = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "json", str(path)], text=True)
    return float(json.loads(result)["format"]["duration"])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("logo", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/DEVLOG-001"))
    p.add_argument("--voice", default="Tingting")
    p.add_argument("--font", type=Path, default=Path("/System/Library/Fonts/PingFang.ttc"))
    a = p.parse_args()
    for name in ("ffmpeg", "ffprobe", "say"):
        if not shutil.which(name):
            p.error(f"missing {name}")
    for path in (a.video, a.logo, a.font):
        if not path.is_file():
            p.error(f"missing {path}")
    source, logo, font = (x.resolve() for x in (a.video, a.logo, a.font))
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    length = min(21.0, duration(source))
    if length < 1:
        p.error("recording is too short")
    shutil.copyfile(logo, out / "logo.png")
    narration = out / "narration.aiff"
    run(["say", "-v", a.voice, "-r", "215", "-o", str(narration),
         " ".join(line for _, _, line in LINES)])
    # Fit spoken narration inside the clip; preserve an original cartoon-like delivery
    # without attempting to clone a performer.
    rate = max(1.0, duration(narration) / length)
    if rate > 2:
        p.error("narration too long; choose a shorter script or longer recording")
    subtitle = out / "captions.ass"
    rows = []
    def ts(s):
        return f"0:{int(s//60):02d}:{s%60:05.2f}"
    for start, end, line in LINES:
        if start < length:
            rows.append(f"Dialogue: 0,{ts(start)},{ts(min(end,length))},Default,,0,0,0,,{line}")
    subtitle.write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,PingFang SC,42,&H00FFFFFF,&H000000FF,&H00202020,&H80000000,0,0,0,0,100,100,0,0,1,3,0,2,64,64,240,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(rows) + "\n", encoding="utf-8")
    # Execute in the output directory to avoid FFmpeg subtitle-path escaping.
    for shape, w, h in (("portrait",1080,1920),("landscape",1920,1080)):
        filtergraph = (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=decrease:"
            f"force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x062B40,setsar=1[base];"
            "[1:v]scale=144:-1[mark];[base][mark]overlay=48:48,"
            "subtitles=captions.ass[v]"
        )
        subprocess.run(["ffmpeg","-nostdin","-n","-i",str(source),"-i",str(logo),
            "-i",str(narration),"-filter_complex",filtergraph,"-map","[v]","-map","2:a:0",
            "-af",f"atempo={rate:.6f},apad","-t",str(length),"-r","30",
            "-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","160k","-movflags","+faststart",f"devlog-001-zh-{shape}.mp4"],
            cwd=out,check=True)
    print(f"Review draft exports in {out}. Nothing uploaded.")
if __name__ == "__main__":
    main()
