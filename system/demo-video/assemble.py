#!/usr/bin/env python3
"""Join the recorded scenes into one MP4 with burned-in Vietnamese captions, plus an .srt and chapters.

    FFMPEG=/path/to/ffmpeg python3 assemble.py [--work .work] [--out degron-footprint-demo]

The frame is 1920x1080: the application on top (1920x960), a caption band of 120 px below, so no caption
covers the interface. Slow steps marked by the recorder are shortened, never re-ordered.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLES = {
    "00-intro": "Mở đầu", "10-guest": "Khách: trang demo", "11-register": "Đăng ký và đăng nhập",
    "12-sequence": "Dự đoán một đoạn peptide", "13-protein": "Chọn protein, lớp dữ liệu, cấu trúc 3D",
    "14-project": "Lưu vào dự án", "15-scan": "Quét toàn protein", "16-import": "Nhập và so sánh dữ liệu",
    "16b-member": "Phía người được mời",
    "17-reference": "Mô hình, nguồn dữ liệu, giao diện", "20-admin-card": "Phần quản trị",
    "21-admin": "Bảng điều khiển quản trị", "99-outro": "Kết thúc",
}


def stamp(t: float, sep: str, digits: int) -> str:
    unit = 10 ** digits
    n = int(round(t * unit))
    h, n = divmod(n, 3600 * unit)
    m, n = divmod(n, 60 * unit)
    s, f = divmod(n, unit)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{f:0{digits}d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=str(HERE / ".work"))
    ap.add_argument("--out", default=str(HERE / "degron-footprint-demo"))
    args = ap.parse_args()
    work = Path(args.work)
    ffmpeg = os.environ.get("FFMPEG", "ffmpeg")

    concat: list[str] = []
    caps: list[tuple[float, float, str]] = []
    chapters: list[tuple[float, str]] = []
    offset = 0.0
    last = None
    for scene_dir in sorted((work / "scenes").iterdir()):
        data = json.loads((scene_dir / "scene.json").read_text(encoding="utf-8"))
        t0, t1, cuts = data["t0"], data["t1"], data["cuts"]

        def mapped(t: float, t0: float = t0, t1: float = t1, cuts: list = cuts) -> float:
            t = min(max(t, t0), t1)
            removed = 0.0
            for c in cuts:
                span = c["b"] - c["a"]
                done = min(max(t - c["a"], 0.0), span)
                removed += done * (1 - c["keep"] / span)
            return t - t0 - removed

        length = mapped(t1)
        frames = data["frames"]
        points = [0.0] + [mapped(f["t"]) for f in frames[1:]] + [length]
        for i, frame in enumerate(frames):
            dur = points[i + 1] - points[i]
            if dur <= 0.001:
                continue
            last = frame["file"]
            concat.append(f"file '{last}'\nduration {dur:.4f}")
        starts = [mapped(c["t"]) for c in data["caps"]]
        for i, c in enumerate(data["caps"]):
            end = starts[i + 1] if i + 1 < len(starts) else length
            if c["text"]:
                caps.append((offset + starts[i], offset + end - 0.08, c["text"]))
        chapters.append((offset, TITLES.get(scene_dir.name, scene_dir.name)))
        offset += length
    concat.append(f"file '{last}'")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    (work / "concat.txt").write_text("\n".join(concat) + "\n", encoding="utf-8")
    srt = "".join(f"{n}\n{stamp(a, ',', 3)} --> {stamp(b, ',', 3)}\n{text}\n\n" for n, (a, b, text) in enumerate(caps, 1))
    out.with_suffix(".srt").write_text(srt, encoding="utf-8")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,38,&H00FFFFFF,&H00271811,&H00000000,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [
        f"Dialogue: 0,{stamp(a, '.', 2)[1:]},{stamp(b, '.', 2)[1:]},Cap,,0,0,0,,{{\\pos(960,1020)}}{text}"
        for a, b, text in caps
    ]
    (work / "captions.ass").write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    meta = [";FFMETADATA1"]
    for i, (start, title) in enumerate(chapters):
        end = chapters[i + 1][0] if i + 1 < len(chapters) else offset
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(end * 1000)}", f"title={title}"]
    (work / "chapters.txt").write_text("\n".join(meta) + "\n", encoding="utf-8")

    vf = ("fps=30,scale=1920:960:force_original_aspect_ratio=decrease:in_range=full:out_range=limited,"
          "pad=1920:1080:(ow-iw)/2:0:color=0x111827,"
          "ass=captions.ass:fontsdir=/usr/share/fonts/truetype/dejavu,format=yuv420p")
    subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "warning", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
         "-i", "chapters.txt", "-map_metadata", "1", "-map_chapters", "1", "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-movflags", "+faststart",
         "-t", f"{offset:.3f}",      # the frame-rate filter would otherwise hold the last still for its interval again
         str(out.with_suffix(".mp4").resolve())],
        cwd=work, check=True)
    print(f"{out.with_suffix('.mp4')}  {stamp(offset, '.', 1)}  {len(caps)} captions, {len(chapters)} chapters")


if __name__ == "__main__":
    main()
