"""Offline acceptance checks for the five ST01 deliverables."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import wave
from PIL import Image


def require(ok, field):
    if not ok:
        raise ValueError(field)


def subtitles(text, language):
    cuts = [0, 6, 14, 20, 25, 30]
    blocks = text.strip().split("\n\n")
    require(len(blocks) == 5, "cue count")
    for i, block in enumerate(blocks):
        number, timing, line = block.splitlines()
        require(number == str(i + 1), "cue order")
        require(timing == f"00:00:{cuts[i]:02},000 --> 00:00:{cuts[i+1]:02},000", "timing")
        script = "[А-Яа-яІіЇїЄєҐґ]" if language == "uk" else "[A-Za-z]"
        require(re.search(script, line), "caption alphabet")


def verify():
    movie = "Yesterday.mp4"
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", movie
    ]))["streams"]
    require(len(streams) == 2, "stream count")
    v, a = sorted(streams, key=lambda s: s["codec_type"], reverse=True)
    require((v["codec_name"], v["width"], v["height"], v["pix_fmt"]) ==
            ("h264", 1920, 1080, "yuv420p"), "video format")
    require(v["avg_frame_rate"] == "24/1" and int(v["nb_read_frames"]) == 720, "frames")
    require(a["codec_name"] == "aac" and a["sample_rate"] == "48000", "audio")
    for stream in streams:
        require(abs(float(stream["duration"]) - 30) < .025, "duration")
    for lang in ("uk", "en"):
        subtitles(Path(lang + ".srt").read_text(encoding="utf8"), lang)
    with Image.open("preview.jpg") as sheet:
        require(sheet.size == (960, 810), "sheet")
        sheet.load()
    with wave.open("score.wav") as score:
        require(score.getframerate() == 48000 and score.getnframes() == 1440000, "score")
        require(any(score.readframes(score.getnframes())), "silent score")
    files = [movie, "preview.jpg", "score.wav", "en.srt", "uk.srt"]
    with open("SHA256SUMS", "w") as output:
        for name in files:
            print(hashlib.sha256(Path(name).read_bytes()).hexdigest(), name, sep="  ", file=output)


if __name__ == "__main__":
    verify()
