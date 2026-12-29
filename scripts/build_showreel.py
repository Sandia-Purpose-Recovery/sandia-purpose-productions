"""Create the silent homepage reel exclusively from Randy's existing finished edits."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

root = Path(sys.argv[1])
out = root / "selected-work-reel.mp4"
poster = root / "selected-work-reel.jpg"
W, H = 1280, 720
FPS = 30

def run(args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

def ffmpeg(*args):
    return run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)])

def fit(w, h):
    return (f"colorspace=all=bt709:range=tv:format=yuv420p,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos:out_range=tv:out_color_matrix=bt709,"
            f"crop={w}:{h},setsar=1,fps={FPS},format=yuv420p")

def encode(dest):
    return ["-an", "-c:v", "libx264", "-preset", "fast", "-crf", "19",
            "-profile:v", "main", "-level", "3.1", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", dest]

with tempfile.TemporaryDirectory() as work:
    work = Path(work)
    pieces = []
    def shot(name, start, seconds):
        dest = work / f"{len(pieces):02d}.mp4"
        ffmpeg("-ss", start, "-i", root / f"{name}.mp4", "-t", seconds,
               "-map", "0:v:0", "-vf", fit(W,H), *encode(dest))
        pieces.append(dest)
    def triptych(sources, seconds):
        """Present three portrait excerpts without letterboxing or extreme cropping."""
        dest = work / f"{len(pieces):02d}.mp4"
        inp = []
        for name, start in sources:
            inp += ["-ss", start, "-i", root / f"{name}.mp4"]
        # 426+428+426=1280; keep the original portrait framing nearly intact.
        filt = ";".join(
            f"[{i}:v]{fit(w,H)},setpts=PTS-STARTPTS[v{i}]"
            for i,w in enumerate((426,428,426))
        ) + ";[v0][v1][v2]hstack=inputs=3:shortest=1[v]"
        ffmpeg(*inp, "-t", seconds, "-filter_complex", filt, "-map", "[v]", *encode(dest))
        pieces.append(dest)

    # Open on an Albuquerque street from the completed documentary, then move
    # across edited rain studies, vertical work and the documentary's blue flame.
    # Timestamps are in the finished exports, not camera originals.
    shot("culture-and-identity", 129.03, 1.60)
    shot("rain-study", 0.70, 2.60)
    shot("rain-study", 32.00, 2.60)
    shot("rain-study", 37.00, 2.40)
    triptych([("along-the-tracks", 8.2), ("urban-textures", 21.5),
              ("urban-textures", 30.8)], 3.0)
    shot("rain-study", 43.80, 2.70)
    shot("rain-study", 60.00, 3.00)
    triptych([("light-and-devotion", 16.0), ("light-and-devotion", 28.0),
              ("light-and-devotion", 48.6)], 3.0)
    shot("culture-and-identity", 175.5, 2.6)
    listing = work / "concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces))
    ffmpeg("-f", "concat", "-safe", "0", "-i", listing, "-map", "0:v:0",
           "-c:v", "copy", "-an", "-movflags", "+faststart", out)

# Use a real frame from the reel as its poster; avoid the old reel's unrelated still.
ffmpeg("-ss", "0.7", "-i", out, "-frames:v", "1", "-q:v", "2", poster)
probe = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                        "-of", "json", str(out)]).stdout)
video = probe["streams"]
assert len(video) == 1 and video[0]["codec_type"] == "video"
assert video[0]["codec_name"] == "h264" and video[0]["pix_fmt"] == "yuv420p"
assert [video[0]["width"], video[0]["height"]] == [W,H]
assert abs(float(probe["format"]["duration"]) - 23.5) < 0.3, probe["format"]
ffmpeg("-i", out, "-f", "null", "-")
print(f"Verified {out.name}: {probe['format']['duration']} seconds; 720p H.264; no audio.")
