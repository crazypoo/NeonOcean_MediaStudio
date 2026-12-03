# Phase 1: Bilibili / Xiaohongshu / Douyin

YouTube, Reddit, Facebook and Instagram are paused. Account alias: neonocean. The three domestic account checks were reported valid on 2026-12-03; repeat before real publication. The following is a local review workflow, not an automatic posting job.

## Mac

From the MediaStudio repository, after obtaining the actual video and approved logo locally:

```sh
python3 scripts/build_devlog_001.py "/path/to/original.mp4" "/path/to/logo.png" --out output/DEVLOG-001
python3 scripts/prepare_domestic.py --landscape output/DEVLOG-001/devlog-001-zh-landscape.mp4 --portrait output/DEVLOG-001/devlog-001-zh-portrait.mp4 --out output/DEVLOG-001-review
```

The renderer uses macOS say and FFmpeg; it has not yet been validated against the original recording. Review visual framing, captions, narration timing, audio, and personal information before publishing. Use a native Mandarin system voice, not a cloned performer. If no narration is desired, use the existing studio.py exporter instead and supply the two MP4 paths.

The preparation script creates separate copy for each platform and a JSON review manifest containing file hashes and illustrative CLI argument arrays. It never calls the uploader. Bilibili remains blocked until you select a valid category ID and rerun with --bilibili-tid. Check local SAU upload-video --help and platform rules before any real upload. Without a schedule, upload-video may publish immediately. Do not execute unreviewed command previews. Do not retry a potentially successful upload without checking the actual creator dashboard.

Keep all session files and source footage local. Upload only reviewed media. The project's support link is https://github.com/crazypoo/NeonOcean_Raspberry/blob/main/SUPPORT.md ; avoid putting payment QR codes into posts. All source footage should be genuine and work-in-progress clearly labeled.
