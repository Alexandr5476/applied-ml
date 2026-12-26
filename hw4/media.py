"""Prepare one contact sheet and one timed transcript per video."""

import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 256, 448


def transcript(path: Path) -> str:
    lines = []
    for block in re.split(r"\n\s*\n", path.read_text("utf-8-sig").strip()):
        if not block:
            continue
        _, times, *words = block.splitlines()
        start, end = times.split(" --> ")
        words = " ".join(words)
        lines.append(f"[{start}-{end}] {words}")
    return "\n".join(lines)


def sheet(path: Path) -> Image.Image:
    # Sample at 2 fps before choosing frames for the grid.
    scale = f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease"
    pad = f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2"
    cmd = ["ffmpeg", "-loglevel", "error", "-threads", "2", "-i", str(path),
           "-vf", f"fps=2,{scale},{pad}", "-pix_fmt", "rgb24", "-threads",
           "1", "-an", "-f", "rawvideo", "-"]
    raw = subprocess.check_output(cmd)
    size = WIDTH * HEIGHT * 3
    count = len(raw) // size
    if not count:
        raise ValueError(path)
    if count >= 23:
        indices = [1, 5, 9]
        indices.extend(10 + int((i + 0.5) * (count - 10) / 13)
                       for i in range(13))
    else:
        indices = [int((i + 0.5) * count / 16) for i in range(16)]

    grid = Image.new("RGB", (4 * WIDTH, 4 * (HEIGHT + 22)))
    draw = ImageDraw.Draw(grid)
    font = ImageFont.load_default(size=17)
    for pos, idx in enumerate(indices):
        pixels = raw[size * idx:size * (idx + 1)]
        frame = Image.frombytes("RGB", (WIDTH, HEIGHT), pixels)
        x, y = pos % 4 * WIDTH, pos // 4 * (HEIGHT + 22)
        grid.paste(frame, (x, y + 22))
        draw.text((x + 6, y), f"{idx / 2:.1f} s", font=font, fill="white")
    return grid


def prepare(root: Path, video: str, folder: Path) -> None:
    stem = root / video / video
    folder.mkdir(parents=True, exist_ok=True)
    words = transcript(stem.with_suffix(".srt"))
    (folder / f"{video}.txt").write_text(words, encoding="utf-8")
    sheet(stem.with_suffix(".mp4")).save(folder / f"{video}.jpg", quality=91)
