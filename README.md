# NeonOcean MediaStudio

Local, zero-subscription prelaunch media toolkit for NeonOcean. Python 3.10+ and FFmpeg; no cloud API, no account tokens, no automatic publishing in this MVP.

## macOS quick start

```sh
brew install ffmpeg
python3 studio.py /path/to/real-recording.mov --out output/episode-001 --seconds 30 --dry-run
python3 studio.py /path/to/real-recording.mov --out output/episode-001 --seconds 30
python3 -m unittest discover -s tests -v
```

Exports 1080p landscape and portrait MP4 (letterboxed, no audio), Chinese/English caption files for six platforms, and a JSON draft manifest with hashes. Use --start to choose a clip. A short recording may produce a shorter output. Inspect exported video and copy before uploading manually through platform portals. Nothing is posted by the CLI. No subtitle burn-in, cover generation, account integration, or analytics yet.

## Privacy and accuracy

Use only recordings you own and review for private information. Do not commit footage, credentials, OAuth tokens or session cookies. Describe development builds as work in progress; do not present simulations as observations of real marine animals. Do not bypass platform restrictions. No changes to the aquarium repositories are needed.

See [prelaunch plan](docs/prelaunch.md).

## Current launch scope

Phase one is Bilibili, Xiaohongshu and Douyin only. Other platforms are paused. See [domestic launch preparation](docs/domestic-launch.md) for the branded video workflow and review-only SAU command plan.
