"""A teaser cut together from captured runs, scored and encoded (§PW429).

`capture.movie` keeps every frame between two marks a script prints. A store teaser is
several such stretches from different runs, cut together at stated lengths with the
game's music under them, encoded as H.264 in an MP4 at a size the store takes, and
opening on play within seconds. The edit is declared in a `*.cut.toml`:

```toml
[video]
out = "store/teaser.mp4"     # where it is written; the call's `out` wins
size = [1920, 1080]          # each clip fitted inside it, centred on black
fps = 30
music = "audio/theme.ogg"    # the sound beneath, optional
music_from = 0.0             # seconds into it the teaser starts
music_gain = 0.0             # dB
clip_audio = false           # each clip's own audio.wav mixed in under the music
fade_out = 1.0               # seconds the end fades to black and silence
library = "footage/media.library.toml"  # file clips only from accepted ranges (§PW714)

[[clip]]
from = ".polyweave/teaser/fight"   # a folder capture.movie wrote
start = 1.0                        # seconds into that run
length = 4.0                       # seconds held
fade_in = 0.0                      # seconds it crossfades from the clip before; 0 cuts

[[clip]]
still = "art/card.png"             # a picture held for its length (§PW671)
length = 3.0
motion = { zoom = [1.0, 1.15], pan = "left" }   # optional: zooms in, moving left

[[clip]]
video = "footage/broll.mp4"        # a stretch of a video file, from start
start = 2.0
length = 3.0
```

`video.cut` builds it with ffmpeg, records it with each sequence as an input, and
measures the file it wrote: its length, size and rate, and `first_motion`, the seconds
before one frame first differs from the one before it. An acceptance spec bounds those
names as it bounds a picture's, and the teaser is laid in a sitting as a sheet of
stills.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tomllib
from pathlib import Path
from typing import Annotated, Any

import numpy as np

from polyweave.kernel.describe import Param, operation
from polyweave.kernel.errors import PolyweaveError

#: What a predicate may bound on a video, and what it says.
VIDEOS: dict[str, str] = {
    "video_seconds": "the teaser's length in seconds",
    "video_width": "its width in pixels",
    "video_height": "its height in pixels",
    "video_fps": "its frames a second",
    "first_motion": "seconds before one frame first differs from the one before it",
    # An encoded video held to a platform's bars (§PW697): a Short's were checked by
    # typed ffmpeg commands, and its frozen end card passed unseen.
    "video_loudness": "integrated loudness of its sound, in LUFS",
    "video_true_peak": "the true peak of its sound, in dBTP",
    "video_audio_gap": "seconds between the picture's length and the sound's",
    "video_longest_frozen": "the longest stretch, in seconds, where no frame moves",
    "video_frozen_end": "seconds the picture holds still at its end",
    "video_longest_shot": "the longest stretch, in seconds, without a cut",
}

#: The measures read off the sound, which a video with none cannot answer.
HEARD = ("video_loudness", "video_true_peak", "video_audio_gap")

#: A frame is a cut where more than CUT of its pixels changed by more than _STEP: a
#: camera move or a fade changes some of the frame at a time, a cut most of it at once.
CUT = 0.35

#: A frame differs from the one before it where more than MOTION of its pixels, read in
#: grey at _SIDE across, changed by more than _STEP of full scale: the encoder's own
#: noise on a still title or a held black stays under both, and one small thing moving
#: across the screen does not.
MOTION = 0.002
_STEP = 0.06
_SIDE = 160

_VIDEO_KEYS = {
    "out",
    "size",
    "fps",
    "music",
    "music_from",
    "music_gain",
    "clip_audio",
    "fade_out",
    "music_loop",
    "library",
}
_TRACK_KEYS = {"language", "title"}
_VOICE_KEYS = {"file", "at", "track", "gain"}
_SUBTITLE_KEYS = {"file", "language"}
_TABLES = {"video", "clip", "track", "voice", "subtitles", "repetition", "overlay"}

#: What an `[[overlay]]` burned over the picture takes (§PW733): an `.ass` file timed
#: by its own lines, held to `preset` or `safe` with its fonts in `fonts`; or a
#: `picture` shown from `at` to `until` seconds with its top left at `x`, `y` px.
_OVERLAY_KEYS = {"ass", "fonts", "preset", "safe", "picture", "at", "until", "x", "y"}

#: What `[repetition]` bounds (§PW712), each off where unset: seconds two uses of one
#: source's footage may share, seconds one source may hold the screen, the least
#: seconds between its uses, whether two of its clips may run back to back, and the
#: sources excused, each with why.
_REPETITION_KEYS = {"max_overlap", "max_screen", "min_gap", "adjacent", "exceptions"}
_CLIP_KEYS = {"from", "still", "video", "stock", "motion", "start", "length",
              "fade_in"}
_STOCK_KEYS = {"service", "id", "kind", "rendition", "height"}

#: Which way a still's frame moves while it zooms (§PW671); none holds it centred.
PANS = ("none", "left", "right", "up", "down")


def _ffmpeg(tool: str = "ffmpeg") -> str:
    found = shutil.which(tool)
    if not found:
        raise PolyweaveError(
            "video.no-ffmpeg",
            f"{tool} is not on PATH, and a video is cut and measured with it",
            "install ffmpeg (it carries ffprobe) and put it on PATH",
        )
    return found


def _bad(message: str, remedy: str, **extra: Any) -> PolyweaveError:
    return PolyweaveError("video.bad-cut", message, remedy, **extra)


def _number(
    table: dict, key: str, default: float, at: str, *, least: float = 0.0
) -> float:
    value = table.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int | float) or value < least:
        raise _bad(
            f"{at}.{key} is {value!r}, and it is a number of at least {least:g}",
            f"give {key} as a number of at least {least:g}",
            given=key,
            at=at,
        )
    return float(value)


def read(source: Path, here: Path) -> dict:
    """The edit a `*.cut.toml` declares, each clip's sequence found and its stretch
    checked against what the run holds."""
    if not source.is_file():
        raise PolyweaveError(
            "video.no-source",
            f"there is no cut at {source}",
            "name a *.cut.toml under the project",
            given=str(source),
        )
    try:
        declared = tomllib.loads(source.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise PolyweaveError(
            "video.no-source",
            f"{source.name} is not TOML: {exc}",
            "fix the line the detail names",
            given=str(source),
        ) from exc
    video = declared.get("video", {})
    unknown = sorted(set(declared) - _TABLES) + sorted(
        set(video) - _VIDEO_KEYS
    )
    if unknown:
        raise _bad(
            f"{source.name} has no {', '.join(unknown)}",
            f"a cut has {', '.join(sorted(_TABLES))}; [video] takes "
            f"{', '.join(sorted(_VIDEO_KEYS))}; each [[clip]] takes "
            f"{', '.join(sorted(_CLIP_KEYS))}",
            given=unknown[0],
        )
    size = video.get("size", [1920, 1080])
    if (
        not isinstance(size, list)
        or len(size) != 2
        or not all(isinstance(v, int) and v > 0 and v % 2 == 0 for v in size)
    ):
        raise _bad(
            f"video.size is {size!r}",
            "give [width, height], two even numbers",
            given="size",
        )
    fps = _number(video, "fps", 30, "video", least=1)
    fade_out = _number(video, "fade_out", 0.0, "video")
    music = video.get("music")
    if music is not None and not (here / music).is_file():
        raise _bad(
            f"there is no music at {music}",
            "name a sound file under the project",
            given="music",
        )
    clips = []
    for index, clip in enumerate(declared.get("clip", [])):
        clips.append(_clip(clip, index, here, fps, clips))
    if not clips:
        raise _bad(
            f"{source.name} declares no [[clip]]",
            "add one [[clip]] per stretch of a captured run",
        )
    total = sum(c["length"] for c in clips) - sum(c["fade_in"] for c in clips)
    if fade_out >= total:
        raise _bad(
            f"video.fade_out of {fade_out:g}s is the whole teaser",
            "fade over less than its length",
            given="fade_out",
        )
    tracks, voices, subtitles = _spoken(declared, here, total)
    overlays = _overlays(declared, here, size, total)
    shown = []
    if video.get("library"):
        # Each file clip held to a range a person accepted (§PW714).
        from polyweave.layers.store.library import approved

        shown = approved(here / str(video["library"]), here, clips)
    return {
        "library": video.get("library"),
        "approved": shown,
        "out": video.get("out"),
        "size": size,
        "fps": fps,
        "music": music,
        "music_from": _number(video, "music_from", 0.0, "video"),
        "music_gain": float(video.get("music_gain", 0.0)),
        "music_loop": bool(video.get("music_loop", False)),
        "clip_audio": bool(video.get("clip_audio", False)),
        "fade_out": fade_out,
        "clips": clips,
        "seconds": total,
        "tracks": tracks,
        "voices": voices,
        "subtitles": subtitles,
        "overlays": overlays,
    }


def _overlays(declared: dict, here: Path, size: list, total: float) -> list[dict]:
    """Each `[[overlay]]`, its file there and its place held to the frame before
    anything is encoded (§PW733): a price over a trailer was burned by a second ffmpeg
    pass outside the cut's record, and nothing held it clear of the edges."""
    from PIL import Image

    from .safe import PRESETS, safe_area

    found = []
    for index, row in enumerate(_rows(declared, "overlay", _OVERLAY_KEYS, ())):
        at = f"overlay[{index + 1}]"
        kind = [k for k in ("ass", "picture") if k in row]
        if len(kind) != 1:
            named = " and ".join(kind) or "neither"
            raise _bad(f"{at} names {named} of ass and picture",
                       "give one: ass for timed text, picture for a graphic", at=at)
        file = _filed_at({"file": row[kind[0]]}, here, at)
        if kind == ["ass"]:
            preset = str(row.get("preset", "none"))
            if preset not in PRESETS or set(row) & {"at", "until", "x", "y"}:
                raise _bad(f"{at} is an .ass overlay with {preset!r} as its preset or "
                           "a picture's keys",
                           f"time it in its Dialogue lines and name a preset of "
                           f"{', '.join(PRESETS)}", at=at, given="preset")
            held = safe_area(_under(file, here), size=size, preset=preset,
                             safe=row.get("safe"), fonts=row.get("fonts"),
                             root=str(here))
            if not held["passed"]:
                first = held["crossed"][0]
                raise PolyweaveError(
                    "video.overlay-unsafe",
                    f"{at}: {len(held['crossed'])} line(s) of {Path(file).name} reach "
                    f"outside the safe box, first {first['text']!r} at "
                    f"{first['start']:g}s",
                    "move or shrink those lines; video.safe_area names each and how "
                    "far it reaches; nothing was encoded",
                    at=at, given=str(row["ass"]))
            found.append({"kind": "ass", "file": file,
                          "fonts": here / row["fonts"] if row.get("fonts") else None})
            continue
        start, end = _number(row, "at", 0.0, at), _number(row, "until", total, at)
        x, y = int(_number(row, "x", 0, at)), int(_number(row, "y", 0, at))
        with Image.open(file) as opened:
            width, height = opened.size
        if end <= start or end > total + 1e-6 or x + width > size[0] or (
                y + height > size[1]):
            raise PolyweaveError(
                "video.overlay-unsafe",
                f"{at}: {Path(file).name} ({width}x{height} at {x},{y}, {start:g}s to "
                f"{end:g}s) is not inside the {size[0]}x{size[1]} frame and the cut's "
                f"{total:g}s",
                "place it inside the frame, from a second before until to one no "
                "later than the cut's end; nothing was encoded",
                at=at, given=str(row["picture"]))
        found.append({"kind": "picture", "file": file, "at": start, "until": end,
                      "x": x, "y": y})
    return found


def _under(file: Any, here: Path) -> str:
    """A file under the project as the path an operation takes."""
    return Path(file).resolve().relative_to(here.resolve()).as_posix()


def _clip(clip: dict, index: int, here: Path, fps: float, clips: list,
          fetch: bool = True) -> dict:
    """One `[[clip]]`, checked against what it shows; `fetch` false never brings a
    stock clip in, and refuses one with no copy yet (§PW712)."""
    at = f"clip[{index + 1}]"
    extra = sorted(set(clip) - _CLIP_KEYS)
    if extra:
        raise _bad(
            f"{at} has no {', '.join(extra)}",
            f"a clip takes {', '.join(sorted(_CLIP_KEYS))}",
            given=extra[0],
            at=at,
        )
    named = [k for k in ("from", "still", "video", "stock") if k in clip]
    if len(named) != 1 or "length" not in clip:
        raise _bad(
            f"{at} names {' and '.join(named) or 'nothing'} to show, or no length",
            "give one of from (a folder capture.movie wrote), still (a picture), "
            "video (a file) or stock (a service's id), and length in seconds",
            at=at,
        )
    if named[0] == "stock":
        kind, file = _stocked(clip["stock"], at, here, fetch)
        filed = _filed({**clip, kind: file}, kind, at, here, fps, clips)
        return {**filed, "stock": True}
    if named[0] != "from":
        return _filed(clip, named[0], at, here, fps, clips)
    folder = here / clip["from"]
    folder = folder.parent if folder.name == "sequence.json" else folder
    manifest = folder / "sequence.json"
    if not manifest.is_file():
        raise PolyweaveError(
            "video.no-sequence",
            f"{at} names {clip['from']}, which holds no sequence.json",
            "capture the run with capture.movie and name the folder it wrote",
            given=str(clip["from"]),
            at=at,
        )
    sequence = json.loads(manifest.read_text(encoding="utf-8"))
    rate = float(sequence.get("fps") or 0)
    frames = [one["file"] for one in sequence.get("frames", [])]
    start = _number(clip, "start", 0.0, at)
    length = _number(clip, "length", 0.0, at, least=1 / fps)
    fade_in = _number(clip, "fade_in", 0.0, at)
    held = len(frames) / rate if rate else 0.0
    if rate <= 0 or start + length > held + 1e-6:
        raise PolyweaveError(
            "video.short-sequence",
            f"{at} asks {start:g}s to {start + length:g}s of {folder.name}, which "
            f"holds {held:.2f}s",
            "shorten the clip, start it earlier, or capture a longer run",
            at=at,
            given=str(clip["from"]),
        )
    if index == 0 and fade_in:
        raise _bad(
            f"{at} fades in from nothing",
            "give the first clip no fade_in",
            at=at,
            given="fade_in",
        )
    if fade_in >= length or (clips and fade_in >= clips[-1]["length"]):
        raise _bad(
            f"{at}'s fade_in of {fade_in:g}s is as long as a clip it joins",
            "fade over less than either clip's length",
            at=at,
            given="fade_in",
        )
    return {
        "kind": "run",
        "folder": folder,
        "manifest": manifest,
        "rate": rate,
        "frames": frames,
        "start": start,
        "length": length,
        "fade_in": fade_in,
        "audio": bool(sequence.get("audio")),
    }


def _rows(declared: dict, table: str, keys: set, needs: tuple) -> list[dict]:
    """A cut's `[[table]]` rows, each holding only `keys` and every one of `needs`."""
    rows = declared.get(table, [])
    for index, row in enumerate(rows):
        at = f"{table}[{index + 1}]"
        stray, short = sorted(set(row) - keys), [k for k in needs if k not in row]
        if stray or short:
            raise _bad(
                f"{at} " + (f"has no {', '.join(stray)}" if stray
                            else f"names no {', '.join(short)}"),
                f"a [[{table}]] takes {', '.join(sorted(keys))}, and needs "
                f"{', '.join(needs)}",
                at=at,
                given=(stray or short)[0],
            )
    return rows


def _filed_at(row: dict, here: Path, at: str) -> Path:
    file = here / str(row["file"])
    if not file.is_file():
        raise PolyweaveError(
            "video.no-source",
            f"{at} names {row['file']}, which is not there",
            "name a file under the project",
            given=str(row["file"]),
            at=at,
        )
    return file


def _spoken(declared: dict, here: Path, total: float) -> tuple[list, list, list]:
    """A cut's sound tracks by language, the voices placed on them, and its subtitles
    (§PW671): Dumont laid each language's narration over the music, and its subtitle
    files, with ffmpeg calls of its own."""
    tracks = _rows(declared, "track", _TRACK_KEYS, ("language",))
    languages = [str(one["language"]) for one in tracks]
    if len(set(languages)) != len(languages):
        raise _bad("two [[track]]s have one language",
                   "give each language one [[track]]", given="language")
    voices = []
    for index, row in enumerate(_rows(declared, "voice", _VOICE_KEYS,
                                      ("file", "at", "track"))):
        at = f"voice[{index + 1}]"
        if str(row["track"]) not in languages:
            raise _bad(f"{at} is on a track no [[track]] declares: {row['track']!r}",
                       f"declare [[track]] language = {row['track']!r}, or name one of "
                       f"{', '.join(languages) or 'none yet'}", at=at, given="track")
        start = _number(row, "at", 0.0, at)
        if start >= total:
            raise _bad(f"{at} starts at {start:g}s, past the cut's {total:g}s",
                       "place it inside the cut", at=at, given="at")
        voices.append({"file": _filed_at(row, here, at), "at": start,
                       "track": str(row["track"]),
                       "gain": float(row.get("gain", 0.0))})
    subtitles = [
        {"file": _filed_at(row, here, f"subtitles[{index + 1}]"),
         "language": str(row["language"])}
        for index, row in enumerate(_rows(declared, "subtitles", _SUBTITLE_KEYS,
                                          ("file", "language")))
    ]
    return ([{"language": str(one["language"]),
              "title": str(one.get("title") or one["language"])} for one in tracks],
            voices, subtitles)


def _stocked(asked: Any, at: str, here: Path, fetch: bool = True) -> tuple[str, str]:
    """A clip named by its stock service and id, as the path of its copy under
    `[stock] dir`, fetched where the project holds none (§PW675).

    A cut that named paths an earlier fetch wrote could not be rebuilt from a fresh
    checkout, nor its shot changed without knowing which call made each file. One the
    service has since removed, with no copy on disk, is `stock.gone` and never skipped,
    since a cut one shot short still renders and looks finished.
    """
    from polyweave.kernel.config import load
    from polyweave.layers.picture import stock

    if not isinstance(asked, dict) or set(asked) - _STOCK_KEYS or not isinstance(
            asked.get("id"), int) or asked.get("kind", "video") not in stock.KINDS:
        raise _bad(
            f"{at}.stock is {asked!r}",
            'give stock = { service = "pixabay", id = 123456, rendition = "medium" }, '
            'with kind = "picture" for a still',
            at=at,
            given="stock",
        )
    service, kind = asked.get("service", "pixabay"), asked.get("kind", "video")
    held = asked.get("rendition") or (f"{asked['height']}p" if asked.get("height")
                                      else "large")
    name = (f"{service}-{asked['id']}-{held}.mp4" if kind == "video"
            else f"{service}-{asked['id']}.jpg")
    folder = str(load(here).get("stock.dir") or "stock")
    copy = f"{folder.rstrip('/')}/{name}"
    if not (here / copy).is_file() and not fetch:
        # A preflight reads and never fetches (§PW712).
        raise PolyweaveError(
            "video.unfetched",
            f"{at} names {service} {kind} {asked['id']}, with no copy at {copy} yet",
            "a build fetches it first; fetch it now with stock.fetch to check it",
            at=at, given=str(asked["id"]))
    if not (here / copy).is_file():
        try:
            stock.fetch(asked["id"], copy, kind=kind, service=service,
                        rendition=asked.get("rendition"), height=asked.get("height"),
                        root=str(here))
        except PolyweaveError as missing:
            if missing.code != "stock.no-hit":
                raise
            raise PolyweaveError(
                "stock.gone",
                f"{at} names {service} {kind} {asked['id']}, which the service no "
                f"longer has, and no copy is at {copy}",
                "choose another shot with stock.find, or put the file back at "
                f"{copy}",
                at=at,
                given=str(asked["id"]),
            ) from missing
    return ("still" if kind == "picture" else "video"), copy


def _filed(clip: dict, kind: str, at: str, here: Path, fps: float,
           before: list) -> dict:
    """A clip from a file (§PW671): a still held for its length, zooming and panning
    where `motion` says, or a stretch of a video file. Dumont's narrated video held
    its cards and cut its B-roll with 600 lines of its own ffmpeg arguments."""
    file = here / str(clip[kind])
    if not file.is_file():
        raise PolyweaveError(
            "video.no-source",
            f"{at} names {clip[kind]}, which is not there",
            "name a picture or a video file under the project",
            given=str(clip[kind]),
            at=at,
        )
    start = _number(clip, "start", 0.0, at)
    length = _number(clip, "length", 0.0, at, least=1 / fps)
    fade_in = _number(clip, "fade_in", 0.0, at)
    if (not before and fade_in) or fade_in >= length or (
            before and fade_in >= before[-1]["length"]):
        raise _bad(
            f"{at}'s fade_in of {fade_in:g}s fades from nothing or is as long as a "
            "clip it joins",
            "give the first clip no fade_in, and fade over less than either length",
            at=at,
            given="fade_in",
        )
    found = {"kind": kind, "file": file, "start": start, "length": length,
             "fade_in": fade_in, "audio": False}
    if kind == "video":
        held = _seconds(file)
        if start + length > held + 1e-6:
            raise PolyweaveError(
                "video.short-sequence",
                f"{at} asks {start:g}s to {start + length:g}s of {file.name}, which "
                f"holds {held:.2f}s",
                "shorten the clip or start it earlier",
                at=at,
                given=str(clip[kind]),
            )
        return found
    motion = clip.get("motion") or {}
    zoom = motion.get("zoom", [1.0, 1.0]) if isinstance(motion, dict) else None
    pan = motion.get("pan", "none") if isinstance(motion, dict) else None
    if not (isinstance(zoom, list) and len(zoom) == 2 and all(
            isinstance(z, int | float) and not isinstance(z, bool) and 1.0 <= z <= 4.0
            for z in zoom)) or pan not in PANS or set(motion) - {"zoom", "pan"}:
        raise _bad(
            f"{at}.motion is {motion!r}",
            'give motion = { zoom = [1.0, 1.15], pan = "left" }: zoom from and to, '
            f"1 to 4, and pan one of {', '.join(PANS)}",
            at=at,
            given="motion",
        )
    return {**found, "zoom": [float(z) for z in zoom], "pan": pan}


def _seconds(file: Path) -> float:
    """How long a video file runs, as ffprobe reads it."""
    probe = subprocess.run(
        [_ffmpeg("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of",
         "default=noprint_wrappers=1:nokey=1", str(file)],
        capture_output=True, text=True, check=False,
    )
    try:
        return float(probe.stdout.strip())
    except ValueError as exc:
        raise PolyweaveError(
            "video.unreadable",
            f"{file.name} is not a video ffprobe reads",
            "name a video file ffmpeg can decode",
            detail=probe.stderr.strip()[:400],
        ) from exc


def _shown(i: int, clip: dict, width: int, height: int, fps: float) -> tuple:
    """One clip's input arguments and its filter, ending in `[v<i>]`."""
    fitted = (f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
              f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1")
    if clip["kind"] == "run":
        first = int(clip["start"] * clip["rate"])
        return (["-framerate", f"{clip['rate']:g}", "-start_number", str(first + 1),
                 "-i", str(clip["folder"] / "%04d.png")],
                f"[{i}:v]trim=duration={clip['length']:.6f},setpts=PTS-STARTPTS,"
                f"fps={fps:g},{fitted},format=yuv420p,fps={fps:g},settb=AVTB[v{i}]")
    if clip["kind"] == "video":
        return (["-ss", f"{clip['start']:.6f}", "-t", f"{clip['length']:.6f}", "-i",
                 str(clip["file"])],
                f"[{i}:v]trim=duration={clip['length']:.6f},setpts=PTS-STARTPTS,"
                f"fps={fps:g},{fitted},format=yuv420p,fps={fps:g},settb=AVTB[v{i}]")
    held = ["-loop", "1", "-framerate", f"{fps:g}", "-t", f"{clip['length']:.6f}",
            "-i", str(clip["file"])]
    (z0, z1), pan = clip["zoom"], clip["pan"]
    if z0 == z1 == 1.0 and pan == "none":
        return held, (f"[{i}:v]{fitted},trim=duration={clip['length']:.6f},"
                      f"setpts=PTS-STARTPTS,format=yuv420p,fps={fps:g},settb=AVTB[v{i}]")
    # Fitted first, at twice the size so the zoom is not stepped, then moved frame by
    # frame: `on` counts the frames out, and the pan rides across the room the zoom
    # leaves.
    last = max(1, round(clip["length"] * fps) - 1)
    t = f"(on/{last})"
    x = {"left": f"(iw-iw/zoom)*(1-{t})", "right": f"(iw-iw/zoom)*{t}"}.get(
        pan, "(iw-iw/zoom)/2")
    y = {"up": f"(ih-ih/zoom)*(1-{t})", "down": f"(ih-ih/zoom)*{t}"}.get(
        pan, "(ih-ih/zoom)/2")
    return held, (
        f"[{i}:v]{fitted},scale={width * 2}:{height * 2},"
        f"zoompan=z='{z0:g}+({z1:g}-{z0:g})*{t}':x='{x}':y='{y}':d=1:"
        f"s={width}x{height}:fps={fps:g},trim=duration={clip['length']:.6f},"
        f"setpts=PTS-STARTPTS,format=yuv420p,fps={fps:g},settb=AVTB[v{i}]")


def _slice(cut: dict, window: tuple[float, float]) -> tuple[dict, float]:
    """The part of a cut a review window needs, and the second of the cut it starts
    at (§PW725): from the first clip still on screen at the window's start, whole, to
    the last one it reaches. A clip is never cut into, so a still's zoom, a crossfade's
    offsets and a run's sound are the cut's own; the music, the voices, the subtitles
    and the end's fade are moved by the slice's start. A window reaching the end's fade
    starts no later than it, so the fade is never entered part way."""
    a, b = window
    total = cut["seconds"]
    fade_from = total - cut["fade_out"] if cut["fade_out"] else total
    first = min(a, fade_from) if cut["fade_out"] and b > fade_from else a
    starts, at = [], 0.0
    for clip in cut["clips"]:
        at -= clip["fade_in"]
        starts.append(at)
        at += clip["length"]
    ends = [s + c["length"] for s, c in zip(starts, cut["clips"], strict=True)]
    k = next(i for i, end in enumerate(ends) if end > first + 1e-9)
    last = max(i for i, s in enumerate(starts) if s < b - 1e-9)
    shift = max(0.0, starts[k])
    clips = [dict(c) for c in cut["clips"][k:last + 1]]
    clips[0]["fade_in"] = 0.0
    seconds = min(b, total) - shift
    voices = []
    for voice in cut["voices"]:
        at = voice["at"] - shift
        if at >= seconds or (at < 0 and at + _seconds(Path(voice["file"])) <= 0):
            continue
        voices.append({**voice, "at": at, **({"seek": -at} if at < 0 else {})})
    return {**cut, "clips": clips, "seconds": seconds,
            "music_from": cut["music_from"] + shift, "fade_at": fade_from - shift,
            "voices": voices,
            "subtitles": [{**one, "shift": shift} for one in cut["subtitles"]],
            "overlay_shift": shift}, shift


def _mixed(sounds: list[str]) -> str:
    """The sounds named, mixed without normalising, or the one passed through."""
    if len(sounds) == 1:
        return f"{sounds[0]}anull"
    return f"{''.join(sounds)}amix=inputs={len(sounds)}:normalize=0:duration=longest"


def _filter_path(path: Any) -> str:
    """A file as a filter option reads it inside single quotes: forward slashes, and
    the drive's colon escaped, which ffmpeg would otherwise take for an option's end."""
    return str(path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def _overlaid(cut: dict, joined: str, count: int, inputs: list, graph: list
              ) -> tuple[str, int]:
    """Each `[[overlay]]` burned over the joined picture, in order (§PW733), before
    the end's fade so it fades with the picture. A review slice starts `overlay_shift`
    seconds into the cut, so an `.ass` overlay reads the cut's own time and a
    picture's interval is moved by it."""
    shift = float(cut.get("overlay_shift") or 0.0)
    total = cut["seconds"]
    for k, over in enumerate(cut.get("overlays") or ()):
        into = f"over{k}"
        if over["kind"] == "ass":
            fonts = (f":fontsdir='{_filter_path(over['fonts'])}'" if over.get("fonts")
                     else "")
            ahead, back = ((f"setpts=PTS+{shift:.6f}/TB,", ",setpts=PTS-STARTPTS")
                           if shift else ("", ""))
            graph.append(f"[{joined}]{ahead}ass=filename='{_filter_path(over['file'])}'"
                         f"{fonts}{back}[{into}]")
        else:
            inputs.extend(["-loop", "1", "-t", f"{total:.6f}", "-i", str(over["file"])])
            start, end = over["at"] - shift, over["until"] - shift
            graph.append(f"[{count}:v]format=rgba[pic{k}]")
            graph.append(f"[{joined}][pic{k}]overlay=x={over['x']}:y={over['y']}:"
                         f"enable='between(t,{start:.6f},{end:.6f})'[{into}]")
            count += 1
        joined = into
    return joined, count


def _command(cut: dict, target: Path, here: Path) -> list[str]:
    """The one ffmpeg call that cuts, joins, scores and encodes the edit."""
    width, height = cut["size"]
    fps = cut["fps"]
    inputs: list[str] = []
    graph: list[str] = []
    for i, clip in enumerate(cut["clips"]):
        given, shown = _shown(i, clip, width, height, fps)
        inputs += given
        graph.append(shown)
    joined, at = "v0", cut["clips"][0]["length"]
    for i, clip in enumerate(cut["clips"][1:], start=1):
        if clip["fade_in"]:
            graph.append(
                f"[{joined}][v{i}]xfade=transition=fade:duration="
                f"{clip['fade_in']:.6f}:offset={at - clip['fade_in']:.6f}[j{i}]"
            )
        else:
            graph.append(f"[{joined}][v{i}]concat=n=2:v=1:a=0[j{i}]")
        joined, at = f"j{i}", at + clip["length"] - clip["fade_in"]
    total = cut["seconds"]
    # Where the end fades, in this graph's own seconds: a slice for a review starts
    # later than the cut, so its fade begins earlier in it (§PW725).
    fade_at = cut.get("fade_at", total - cut["fade_out"])
    fades = bool(cut["fade_out"]) and fade_at < total
    ending = (
        f",fade=t=out:st={fade_at:.6f}:d={cut['fade_out']:.6f}" if fades else ""
    )
    count = len(cut["clips"])
    joined, count = _overlaid(cut, joined, count, inputs, graph)
    graph.append(f"[{joined}]trim=duration={total:.6f}{ending}[vout]")
    sounds: list[str] = []
    if cut["music"]:
        # Looped where the bed is shorter than the cut it lies under (§PW671).
        looped = ["-stream_loop", "-1"] if cut.get("music_loop") else []
        inputs += [*looped, "-ss", f"{cut['music_from']:g}", "-i",
                   str(here / cut["music"])]
        graph.append(
            f"[{count}:a]atrim=duration={total:.6f},asetpts=PTS-STARTPTS,"
            f"volume={cut['music_gain']:g}dB[m]"
        )
        sounds.append("[m]")
        count += 1
    if cut["clip_audio"]:
        offset = 0.0
        for i, clip in enumerate(cut["clips"]):
            offset -= clip["fade_in"]
            if clip["audio"]:
                inputs += ["-i", str(clip["folder"] / "audio.wav")]
                delay = int(round(offset * 1000))
                graph.append(
                    f"[{count}:a]atrim=start={clip['start']:.6f}:duration="
                    f"{clip['length']:.6f},asetpts=PTS-STARTPTS,"
                    f"adelay={delay}|{delay}[c{i}]"
                )
                sounds.append(f"[c{i}]")
                count += 1
            offset += clip["length"]
    mapped = ["-map", "[vout]"]
    fading = (
        f",afade=t=out:st={fade_at:.6f}:d={cut['fade_out']:.6f}" if fades else ""
    )
    finish = (f"atrim=duration={total:.6f}{fading},"
              "aformat=sample_rates=48000:channel_layouts=stereo")
    tracks = cut.get("tracks") or []
    if sounds and not tracks:
        graph.append(f"{_mixed(sounds)},{finish}[aout]")
        mapped += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    if tracks:
        # One audio stream per language: the bed (music and the runs' own sound) under
        # that language's voices, each placed at its time (§PW671).
        beds = [f"[bed{t}]" for t in range(len(tracks))] if sounds else []
        if sounds:
            graph.append(f"{_mixed(sounds)},asplit={len(tracks)}{''.join(beds)}")
        for t, track in enumerate(tracks):
            laid = [beds[t]] if beds else []
            for n, voice in enumerate(v for v in cut["voices"]
                                      if v["track"] == track["language"]):
                # A voice already speaking where a review's slice starts enters part
                # way through, sought to where it had got to (§PW725).
                seek = ["-ss", f"{voice['seek']:.6f}"] if voice.get("seek") else []
                inputs += [*seek, "-i", str(voice["file"])]
                delay = int(round(max(0.0, voice["at"]) * 1000))
                graph.append(f"[{count}:a]asetpts=PTS-STARTPTS,volume={voice['gain']:g}dB,"
                             f"adelay={delay}|{delay}[t{t}v{n}]")
                laid.append(f"[t{t}v{n}]")
                count += 1
            if not laid:
                graph.append(f"anullsrc=r=48000:cl=stereo,{finish}[a{t}]")
            else:
                graph.append(f"{_mixed(laid)},{finish}[a{t}]")
            mapped += ["-map", f"[a{t}]", f"-metadata:s:a:{t}",
                       f"language={track['language']}", f"-metadata:s:a:{t}",
                       f"title={track['title']}"]
        mapped += ["-c:a", "aac", "-b:a", "192k"]
    for s, subtitle in enumerate(cut.get("subtitles") or []):
        shifted = (["-itsoffset", f"{-subtitle['shift']:.6f}"]
                   if subtitle.get("shift") else [])
        inputs += [*shifted, "-i", str(subtitle["file"])]
        mapped += ["-map", f"{count}:s", f"-metadata:s:s:{s}",
                   f"language={subtitle['language']}"]
        count += 1
    if cut.get("subtitles"):
        mapped += ["-c:s", "mov_text"]
    return [
        _ffmpeg(),
        "-v",
        "error",
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(graph),
        *mapped,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-r",
        f"{fps:g}",
        "-movflags",
        "+faststart",
        str(target),
    ]


def measured(path: Path) -> dict:
    """What a video is: its length, size and rate, whether it carries sound, and the
    seconds before its picture first moves."""
    if not path.is_file():
        raise PolyweaveError(
            "video.unreadable",
            f"there is no video at {path}",
            "name the MP4 video.cut wrote",
            given=str(path),
        )
    probe = subprocess.run(
        [
            _ffmpeg("ffprobe"),
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height,avg_frame_rate,duration"
            ":stream_tags=language",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        read_back = json.loads(probe.stdout)
        streams = read_back["streams"]
        picture = next(s for s in streams if s["codec_type"] == "video")
    except (ValueError, KeyError, StopIteration) as exc:
        raise PolyweaveError(
            "video.unreadable",
            f"{path.name} is not a video ffprobe reads",
            "cut it again with video.cut",
            detail=probe.stderr.strip()[:400],
        ) from exc
    top, _, bottom = picture["avg_frame_rate"].partition("/")
    fps = float(top) / float(bottom or 1) if float(bottom or 1) else 0.0
    width, height = int(picture["width"]), int(picture["height"])
    small = (_SIDE, max(2, round(_SIDE * height / width / 2) * 2))
    raw = subprocess.run(
        [
            _ffmpeg(),
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            f"scale={small[0]}:{small[1]},format=gray",
            "-f",
            "rawvideo",
            "-",
        ],
        capture_output=True,
        check=False,
    ).stdout
    frames = np.frombuffer(raw, dtype=np.uint8)
    frames = frames[: frames.size - frames.size % (small[0] * small[1])]
    frames = frames.reshape(-1, small[1], small[0]).astype(np.float32) / 255.0
    change = (np.abs(np.diff(frames, axis=0)) > _STEP).mean(axis=(1, 2))
    moved = np.flatnonzero(change > MOTION)
    seconds = float(
        read_back.get("format", {}).get("duration") or len(frames) / (fps or 1)
    )
    heard = [_heard(path, picture, at, sound) for at, sound in
             enumerate(s for s in streams if s["codec_type"] == "audio")]
    return {
        **_held_still(change, fps),
        # Every stretch held still for half a second or more, in seconds (§PW707).
        "frozen": _frozen(change, fps, FROZEN),
        **{key: heard[0][key] if heard else None for key in HEARD},
        # Every sound stream on its own, one per language where a cut declares them,
        # which a spec's sound measure is held to stream by stream (§PW697).
        "audio_streams": heard,
        **_rest(seconds, width, height, fps, moved, streams),
    }


#: The shortest stillness `frozen` lists, in seconds: a held title or a paused page,
#: not two identical frames of a slow pan (§PW707).
FROZEN = 0.5


def _frozen(change: np.ndarray, fps: float, least: float) -> list[list[float]]:
    """Each run of frames that do not move, as [start, end] seconds, at least `least`
    long. Frame i+1 is still where `change[i]` is under MOTION; the run starts at the
    frame it holds."""
    if not fps or not change.size:
        return []
    found, start = [], None
    for i, one in enumerate([*(change <= MOTION), False]):
        if one and start is None:
            start = i
        elif not one and start is not None:
            if (i - start) / fps >= least:
                found.append([round(start / fps, 3), round((i + 1) / fps, 3)])
            start = None
    return found


def _held_still(change: np.ndarray, fps: float) -> dict:
    """The longest frozen stretch, the frozen end and the longest shot, in seconds.

    A frame holds still where it changed from the one before by no more than MOTION;
    a stretch is its frames over the rate. A cut is a frame where more than CUT of the
    picture changed at once, and a shot runs from one cut, or the start, to the next.
    """
    if not fps or not change.size:
        return {"video_longest_frozen": 0.0, "video_frozen_end": 0.0,
                "video_longest_shot": 0.0}
    still = change <= MOTION
    longest = run = 0
    for one in still:
        run = run + 1 if one else 0
        longest = max(longest, run)
    cuts = [0, *(int(i) + 1 for i in np.flatnonzero(change > CUT)), len(change) + 1]
    return {
        "video_longest_frozen": round(longest / fps, 3),
        "video_frozen_end": round(run / fps, 3),
        "video_longest_shot": round(max(b - a for a, b in zip(cuts, cuts[1:],
                                                               strict=False)) / fps, 3),
    }


def _heard(path: Path, picture: dict, at: int, sound: dict) -> dict:
    """One sound stream's integrated loudness and true peak, as ffmpeg's EBU R128 meter
    reads them, and how far its length is from the picture's, with its language."""
    said = subprocess.run(
        [_ffmpeg(), "-hide_banner", "-nostats", "-i", str(path), "-map", f"0:a:{at}",
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    ).stderr
    summary = said.rsplit("Summary:", 1)[-1]
    loud = re.search(r"I:\s+(-?[\d.]+|-inf)\s+LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS", summary)

    def number(found):
        return None if found is None or found.group(1) == "-inf" else float(
            found.group(1))

    gap = None
    if picture.get("duration") and sound.get("duration"):
        gap = round(abs(float(picture["duration"]) - float(sound["duration"])), 3)
    return {"stream": at, "language": (sound.get("tags") or {}).get("language", ""),
            "video_loudness": number(loud), "video_true_peak": number(peak),
            "video_audio_gap": gap}


def _rest(seconds: float, width: int, height: int, fps: float, moved, streams) -> dict:
    return {
        "video_seconds": round(seconds, 3),
        "video_width": width,
        "video_height": height,
        "video_fps": round(fps, 3),
        "first_motion": round((moved[0] + 1) / fps, 3)
        if moved.size and fps
        else seconds,
        "audio": any(s["codec_type"] == "audio" for s in streams),
        # One audio stream per declared language, and the subtitle streams (§PW671).
        "audio_tracks": sum(s["codec_type"] == "audio" for s in streams),
        "subtitle_tracks": sum(s["codec_type"] == "subtitle" for s in streams),
    }


def _sheet(path: Path, target: Path, seconds: float, stills: int = 8) -> Path:
    """`stills` frames evenly over the teaser, side by side four to a row."""
    from PIL import Image, ImageDraw

    shots = []
    for k in range(stills):
        at = seconds * (k + 0.5) / stills
        png = subprocess.run(
            [
                _ffmpeg(),
                "-v",
                "error",
                "-ss",
                f"{at:.3f}",
                "-i",
                str(path),
                "-frames:v",
                "1",
                "-vf",
                "scale=480:-2",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "-",
            ],
            capture_output=True,
            check=False,
        ).stdout
        if png:
            import io

            shots.append((at, Image.open(io.BytesIO(png)).convert("RGB")))
    if not shots:
        raise PolyweaveError(
            "video.unreadable",
            f"no still could be read from {path.name}",
            "cut it again with video.cut",
        )
    width, height = shots[0][1].size
    columns = min(4, len(shots))
    rows = -(-len(shots) // columns)
    sheet = Image.new("RGB", (columns * width, rows * (height + 24)), (18, 18, 20))
    draw = ImageDraw.Draw(sheet)
    for k, (at, shot) in enumerate(shots):
        x, y = (k % columns) * width, (k // columns) * (height + 24)
        sheet.paste(shot, (x, y))
        draw.text((x + 6, y + height + 4), f"{at:.1f}s", fill=(220, 220, 224))
    sheet.save(target)
    return target


@operation("video.cut", kind="capture", injects=("report",))
def cut(
    report: Any,
    source: Annotated[str, Param("the *.cut.toml, as a path under the project")],
    *,
    out: Annotated[
        str, Param("where the MP4 is written; the cut's own out otherwise")
    ] = "",
    interval: Annotated[
        list, Param("only [start, end] seconds of the cut, for a review")
    ] = None,
    context: Annotated[
        float, Param("seconds kept before and after the interval", lo=0.0)
    ] = 0.0,
    around: Annotated[
        str, Param("the interval as a clip or a voice line, as clip[3] or voice[2]")
    ] = "",
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """Cut captured runs together, score and encode them as one MP4, and measure it.

    Each clip is a stretch of a folder capture.movie wrote, fitted inside the size on
    black at the cut's rate, joined by a cut or a crossfade; the music lies beneath and
    the end fades. The answer gives the file, what it measures and a sheet of stills,
    and the record names every sequence and the music as inputs.

    With `interval`, only those seconds of the cut, `context` wider each side, are
    written, from the same clips, fit, fades, voices, music and mix as the whole cut,
    to `<name>.preview-<start>-<end>.mp4` unless `out` says otherwise (§PW713). The
    answer's `interval` gives the seconds asked, those rendered, and the `offset` a
    time in the preview adds to be the cut's. `around` names the interval by what is
    in it: `clip[n]` is the n-th clip's seconds in the cut, `voice[n]` the n-th voice
    line's, from its `at` for as long as its file runs.

    It reports `building` while it reads the cut and fetches its stock, then
    `rendering` with the fraction of the seconds encoded, as ffmpeg says it, and a
    note when it measures (§PW715): `--progress` prints each, `--job` keeps them.
    """
    from polyweave.kernel import provenance
    from polyweave.kernel.config import load

    here = load(root).root
    path = Path(source) if Path(source).is_absolute() else here / source
    report.stage("building", note=f"reading {path.name}")
    declared = read(path, here)
    if around:
        interval = _around(around, declared)
    window = _window(interval, float(context), declared["seconds"])
    where = (
        out
        or (declared["out"] if window is None else "")
        or path.with_name(path.name.removesuffix(".cut.toml") + (
            ".mp4" if window is None
            else f".preview-{window[0]:g}-{window[1]:g}.mp4")).as_posix()
    )
    target = Path(where) if Path(where).is_absolute() else here / where
    if target.suffix.lower() != ".mp4":
        raise _bad(
            f"the teaser is written as {target.name}",
            "write it as an .mp4",
            given="out",
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    if window is None:
        argv = _command(declared, target, here)
    else:
        # The cut's own graph over the clips the window needs, from a clip's start, and
        # its output held to the window: the mix, the fades and every timed voice are
        # the cut's (§PW713), and a late window no longer decodes every clip before it
        # (§PW725).
        sliced, shift = _slice(declared, window)
        argv = _command(sliced, target, here)
        argv[-1:-1] = ["-ss", f"{window[0] - shift:.3f}",
                       "-to", f"{window[1] - shift:.3f}"]
    seconds = (window[1] - window[0]) if window is not None else declared["seconds"]
    report.stage("rendering", progress=0.0, note=f"encoding {seconds:g}s from "
                 f"{len(declared['clips'])} clip(s)")
    code, said = _encoded(argv, seconds, report)
    if code != 0 or not target.is_file():
        raise PolyweaveError(
            "video.encode-failed",
            f"ffmpeg did not write {target.name}",
            "read the detail, which is what ffmpeg said",
            detail=said.strip()[-800:],
        )
    report.progress(1.0, note=f"measuring {target.name}")
    found = measured(target)
    sheet = _sheet(target, target.with_suffix(".sheet.png"), found["video_seconds"])
    inputs = [
        provenance.source("capture", c["manifest"], root=here) if c["kind"] == "run"
        # A stock clip's role says so, for provenance.dependents and credits (§PW675).
        else provenance.source("stock" if c.get("stock") else c["kind"], c["file"],
                               root=here)
        for c in declared["clips"]
    ]
    if declared["music"]:
        inputs.append(provenance.source("music", here / declared["music"], root=here))
    inputs += [provenance.source("voice", one["file"], root=here)
               for one in declared["voices"]]
    inputs += [provenance.source("subtitles", one["file"], root=here)
               for one in declared["subtitles"]]
    # What is burned over the picture is a visual input like the footage (§PW733).
    inputs += [provenance.source("overlay", one["file"], root=here)
               for one in declared.get("overlays") or ()]
    record = provenance.write(
        provenance.build(
            "capture",
            target,
            engine={"name": "video.cut", "encoder": "ffmpeg libx264"},
            inputs=inputs,
            params={
                "cut": provenance.relative(path, here),
                "size": declared["size"],
                "fps": declared["fps"],
                "clips": len(declared["clips"]),
                **({"interval": list(window)} if window is not None else {}),
                **({"library": declared["library"], "approved": declared["approved"]}
                   if declared["library"] else {}),
            },
            measurements={k: v for k, v in found.items() if k in VIDEOS},
            root=here,
        ),
        root=here,
    )
    return {
        "file": provenance.relative(target, here),
        "sheet": provenance.relative(sheet, here),
        "record": provenance.relative(Path(record), here),
        "clips": len(declared["clips"]),
        **({"tracks": [one["language"] for one in declared["tracks"]]}
           if declared["tracks"] else {}),
        **({"interval": {"asked": [float(v) for v in interval],
                         "rendered": list(window), "offset": window[0]}}
           if window is not None else {}),
        **found,
        "says": f"{found['video_seconds']:g}s at {found['video_width']}x"
        f"{found['video_height']}, moving from {found['first_motion']:g}s; watch "
        f"{provenance.relative(target, here)}, or lay the sheet in a sitting",
    }


def _encoded(argv: list[str], seconds: float, report: Any) -> tuple[int, str]:
    """Run the encode, reporting the fraction of `seconds` written as ffmpeg's
    `-progress` says it (§PW715); its exit code and what it said on stderr."""
    import tempfile

    argv = [argv[0], "-progress", "pipe:1", "-nostats", *argv[1:]]
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as said:
        # stderr to a file, so a long log never fills a pipe nobody is reading.
        run = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=said, text=True,
                               encoding="utf-8", errors="replace")
        for line in run.stdout:
            key, _, value = line.strip().partition("=")
            if key == "out_time_us" and value.isdigit() and seconds > 0:
                done = min(int(value) / 1e6, seconds)
                report.progress(round(done / seconds, 3),
                                note=f"encoded {done:.1f}s of {seconds:g}s")
        code = run.wait()
        said.seek(0)
        return code, said.read()


def _around(named: str, declared: dict) -> list[float]:
    """The seconds of the cut a clip or a voice line covers, by its place (§PW713)."""
    found = re.fullmatch(r"(clip|voice)\[(\d+)\]", named.strip())
    rows = declared["clips"] if found and found[1] == "clip" else declared["voices"]
    if not found or not 1 <= int(found[2]) <= len(rows):
        raise _bad(f"around is {named!r}",
                   f"name clip[1] to clip[{len(declared['clips'])}] or voice[1] to "
                   f"voice[{len(declared['voices'])}]", given="around")
    n = int(found[2])
    if found[1] == "voice":
        voice = rows[n - 1]
        return [voice["at"], min(declared["seconds"],
                                 voice["at"] + _seconds(Path(voice["file"])))]
    at = 0.0
    for index, clip in enumerate(declared["clips"], 1):
        at -= clip["fade_in"]
        if index == n:
            return [max(0.0, at), at + clip["length"]]
        at += clip["length"]
    return [0.0, declared["seconds"]]


def _window(interval: Any, context: float, seconds: float) -> tuple | None:
    """The seconds of the cut a review renders: the interval widened by `context`,
    held inside the cut; None where no interval is asked (§PW713)."""
    if interval is None:
        return None
    if not (isinstance(interval, list | tuple) and len(interval) == 2 and all(
            isinstance(v, int | float) and not isinstance(v, bool) for v in interval)
            and 0 <= interval[0] < interval[1] <= seconds + 1e-6):
        raise _bad(f"interval is {interval!r}",
                   f"give [start, end] seconds inside the cut's {seconds:g}s",
                   given="interval")
    return (round(max(0.0, interval[0] - context), 3),
            round(min(seconds, interval[1] + context), 3))


def _past(value: float | None, p: Any) -> float:
    """How far a value lies past the predicate's bounds; inside them, how close."""
    if value is None:
        return float("inf")
    low = -float("inf") if p.minimum is None else p.minimum - value
    high = -float("inf") if p.maximum is None else value - p.maximum
    return max(low, high)


def predicate(p: Any, subject: Any, root: str | Path, seen: dict) -> dict:
    """A video predicate for accept.check, read off the teaser it names or the subject
    (§PW429, §PW503)."""
    where = Path(p.of) if p.of else Path(subject)
    where = where if where.is_absolute() else Path(root) / where
    key = f"video:{where}"
    if key not in seen:
        seen[key] = measured(where)
    found = seen[key]
    if p.measure in HEARD and len(found.get("audio_streams") or ()) > 1:
        # Each language's stream on its own (§PW697): the one furthest past a bound is
        # what the predicate reads, and `of` names it.
        one = max(found["audio_streams"], key=lambda s: _past(s[p.measure], p))
        named = f"audio stream {one['stream']}" + (
            f" ({one['language']})" if one["language"] else "")
        if one[p.measure] is None:
            raise PolyweaveError(
                "video.no-audio",
                f"{where.name}'s {named} reads no {p.measure}",
                "mix its sound in and encode it again, or drop the predicate",
                given=p.measure,
            )
        return {"value": float(one[p.measure]), "of": f"{where} {named}"}
    value = found[p.measure]
    if value is None:
        raise PolyweaveError(
            "video.no-audio",
            f"{where.name} carries no sound, so {p.measure} has nothing to read",
            "bound it on a video with its sound mixed in, or drop the predicate",
            given=p.measure,
        )
    return {"value": float(value), "of": str(where)}


@operation("video.measure")
def measure(
    video: Annotated[str, Param("an exported video, under the project")],
    *,
    opening: Annotated[
        float, Param("seconds from the start whose frame times are listed", lo=0.0)
    ] = 3.0,
    out: Annotated[
        str, Param("where its first frame is written; the work area's if unset")
    ] = None,
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """One report on an exported video, bound to its exact bytes (§PW707).

    Its SHA-256 and size, every stream (kind, codec, length, language), what
    `video.measured` reads off it (length, size, rate, loudness and true peak per sound
    stream, the gap between picture and sound, frozen stretches, the longest shot), its
    first decoded frame as a PNG named by the hash, and the presentation time of each
    frame in the first `opening` seconds. Nothing is re-encoded. The file is hashed
    again at the end, and a file that changed while it was measured is refused: the
    report cannot describe two revisions. Cadence and stillness are measured, never
    judged.
    """
    from polyweave.kernel import provenance
    from polyweave.kernel.config import load

    config = load(root)
    here = config.root
    path = here / video
    if not path.is_file():
        raise PolyweaveError("video.unreadable", f"there is no video at {video}",
                             "name the exported video under the project", given=video)
    before, size = provenance.sha256_of(path)
    probe = subprocess.run(
        [_ffmpeg("ffprobe"), "-v", "error", "-show_entries",
         "stream=index,codec_type,codec_name,duration:stream_tags=language",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=False)
    streams = [{"index": one.get("index"), "kind": one.get("codec_type"),
                "codec": one.get("codec_name"),
                "seconds": round(float(one["duration"]), 3)
                if one.get("duration") not in (None, "N/A") else None,
                "language": (one.get("tags") or {}).get("language", "")}
               for one in (json.loads(probe.stdout or "{}").get("streams") or ())]
    found = measured(path)
    times = subprocess.run(
        [_ffmpeg("ffprobe"), "-v", "error", "-select_streams", "v:0",
         "-read_intervals", f"%+{opening:g}", "-show_entries", "frame=pts_time",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=False).stdout
    # One frame a line, its time first: ffprobe may trail a comma for side data.
    cells = [line.split(",")[0].strip() for line in times.splitlines()]
    shown = [round(float(one), 3) for one in cells if one and one != "N/A"]
    folder = (here / out) if out else config.path("paths.work") / "measured"
    folder.mkdir(parents=True, exist_ok=True)
    first = folder / f"{path.stem}.{before[:12]}.first.png"
    subprocess.run([_ffmpeg(), "-v", "error", "-y", "-i", str(path), "-frames:v", "1",
                    str(first)], capture_output=True, check=False)
    after, _ = provenance.sha256_of(path)
    if after != before:
        raise PolyweaveError(
            "video.changed", f"{video} changed while it was measured",
            "measure it again once whatever writes it has finished", given=video)
    return {
        "video": video, "sha256": before, "bytes": size, "streams": streams,
        **found,
        "first_frame": provenance.relative(first, here) if first.is_file() else None,
        "opening": {"seconds": opening, "frame_times": shown},
    }


#: How cursor-only motion is counted in a pause (§PW707): `moves` counts it as motion,
#: `still` counts a frame whose change fits in a cursor-sized box as still.
CURSORS = ("moves", "still")


def _grey(path: Path, side: int) -> tuple[np.ndarray, float]:
    """Every frame of a video in grey at `side` px across, and its frame rate."""
    probe = subprocess.run(
        [_ffmpeg("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,avg_frame_rate", "-of", "json", str(path)],
        capture_output=True, text=True, check=False)
    try:
        picture = json.loads(probe.stdout)["streams"][0]
    except (ValueError, KeyError, IndexError) as exc:
        raise PolyweaveError("video.unreadable", f"{path.name} is not a video ffprobe "
                             "reads", "name an exported video",
                             detail=probe.stderr.strip()[:400]) from exc
    top, _, bottom = picture["avg_frame_rate"].partition("/")
    fps = float(top) / float(bottom or 1) if float(bottom or 1) else 0.0
    small = (side, max(2, round(side * int(picture["height"]) / int(picture["width"])
                                / 2) * 2))
    raw = subprocess.run(
        [_ffmpeg(), "-v", "error", "-i", str(path), "-vf",
         f"scale={small[0]}:{small[1]},format=gray", "-f", "rawvideo", "-"],
        capture_output=True, check=False).stdout
    frames = np.frombuffer(raw, dtype=np.uint8)
    frames = frames[: frames.size - frames.size % (small[0] * small[1])]
    return frames.reshape(-1, small[1], small[0]).astype(np.float32) / 255.0, fps


@operation("video.pauses")
def pauses(
    video: Annotated[str, Param("an exported video, under the project")],
    clips: Annotated[
        list, Param("the recordings in it: {name, start, end, source_start, holds}")
    ],
    *,
    max_seconds: Annotated[
        float, Param("the longest a recording may hold still", lo=0.0)
    ] = 2.0,
    threshold: Annotated[
        float, Param("the share of pixels a frame must change to move", lo=0.0, hi=1.0)
    ] = MOTION,
    side: Annotated[int, Param("px across the frames are sampled at", lo=32)] = _SIDE,
    cursor: Annotated[
        str, Param("how cursor-only motion counts", choices=CURSORS)
    ] = "moves",
    cursor_px: Annotated[
        int, Param("the cursor's size in the video's px, for cursor = still", lo=1)
    ] = 48,
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """The longest motionless stretch inside each screen recording of a cut (§PW707).

    Each clip is a stretch of the video, `start` to `end` seconds, from a recording
    that began `source_start` seconds into its source. A frame is still where no more
    than `threshold` of its pixels, sampled `side` px across, changed past the step
    `first_motion` uses; with `cursor = "still"`, one whose change fits a `cursor_px`
    box counts still too, so a pointer alone does not hide a frozen page, and a drag
    across the page still moves. A stretch wholly inside one of the clip's reviewed
    `holds` (cut seconds) is exempt. Each clip answers its longest stretch in cut and
    source seconds and whether it is within `max_seconds`. Nothing is trimmed.
    """
    from polyweave.kernel import provenance
    from polyweave.kernel.config import load

    here = load(root).root
    path = here / video
    if not path.is_file():
        raise PolyweaveError("video.unreadable", f"there is no video at {video}",
                             "name the exported video under the project", given=video)
    digest, _ = provenance.sha256_of(path)
    frames, fps = _grey(path, side)
    height, width = frames.shape[1:] if frames.size else (0, 0)
    moved = np.abs(np.diff(frames, axis=0)) > _STEP if len(frames) > 1 else (
        np.zeros((0, height, width), dtype=bool))
    scale = side / max(1, _probe_width(path))
    reach = max(1, round(cursor_px * scale))
    still = []
    for one in moved:
        share = float(one.mean())
        if share <= threshold:
            still.append(True)
            continue
        if cursor == "still":
            rows, columns = one.nonzero()
            still.append(bool(rows.size) and rows.max() - rows.min() < reach
                         and columns.max() - columns.min() < reach)
            continue
        still.append(False)
    answered = []
    for n, clip in enumerate(clips):
        if not isinstance(clip, dict) or not all(
                isinstance(clip.get(k), int | float) for k in ("start", "end")) or (
                clip["end"] <= clip["start"]):
            raise PolyweaveError(
                "video.bad-cut", f"clip {n} is {clip!r}",
                "give each clip start and end seconds into the video, end after start",
                at=f"clips[{n}]")
        first = int(clip["start"] * fps)
        last = min(int(clip["end"] * fps), len(still))
        holds = [tuple(h) for h in clip.get("holds") or ()]
        best = (0, None)
        # Runs of still steps: steps a..b-1 still means frames a..b do not move, held
        # from a's time to b's.
        runs, at = [], None
        for i in range(first, last + 1):
            if i < last and still[i]:
                at = i if at is None else at
            elif at is not None:
                runs.append((at, i))
                at = None
        for a, b in runs:
            begin_s, end_s = a / fps, b / fps
            exempt = any(h[0] <= begin_s and end_s <= h[1] for h in holds)
            if not exempt and b - a > best[0]:
                best = (b - a, (begin_s, end_s))
        offset = float(clip.get("source_start", 0.0)) - float(clip["start"])
        longest = round(best[0] / fps, 3) if fps else 0.0
        answered.append({
            "name": clip.get("name", f"clip {n}"), "longest": longest,
            **({"cut": [round(best[1][0], 3), round(best[1][1], 3)],
                "source": [round(best[1][0] + offset, 3),
                           round(best[1][1] + offset, 3)]} if best[1] else {}),
            "within": longest <= max_seconds,
        })
    return {"video": video, "sha256": digest, "threshold": threshold, "side": side,
            "cursor": cursor, "max_seconds": max_seconds, "clips": answered,
            "passed": all(one["within"] for one in answered)}


def _probe_width(path: Path) -> int:
    probe = subprocess.run(
        [_ffmpeg("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=False)
    try:
        return int(probe.stdout.strip().split(",")[0])
    except ValueError:
        return _SIDE


@operation("video.check")
def check(
    source: Annotated[str, Param("the *.cut.toml, as a path under the project")],
    *,
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """Every finding a cut would refuse with, at once, before anything renders (§PW712).

    The declaration is read as `video.cut` reads it, each part on its own: the
    `[video]` table, every `[[clip]]` (its source, its stretch against what the file
    or run holds, as ffprobe reads it), the length the fade covers, and the voices and
    subtitles. A part that fails is a finding with its code, message, remedy and where
    (`at`), and the next part is still read, so one call names them all. Nothing is
    rendered, fetched or bought: a stock clip with no copy yet is `video.unfetched`.
    """
    from polyweave.kernel.config import load

    here = load(root).root
    path = Path(source) if Path(source).is_absolute() else here / source
    findings: list[dict] = []

    def failed(error: PolyweaveError, at: str = "") -> None:
        said = error.as_dict()
        findings.append({"code": said.get("code"), "message": said.get("message"),
                         "remedy": said.get("remedy"),
                         "at": said.get("at") or at})

    try:
        declared = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        failed(PolyweaveError("video.no-source", f"{source} is not a cut it can read",
                              "name a *.cut.toml under the project",
                              detail=str(exc)[:400]))
        return {"source": source, "findings": findings, "passed": False}
    video = declared.get("video", {})
    unknown = sorted(set(declared) - _TABLES) + sorted(set(video) - _VIDEO_KEYS)
    if unknown:
        failed(_bad(f"{path.name} has no {', '.join(unknown)}",
                    f"[video] takes {', '.join(sorted(_VIDEO_KEYS))}",
                    given=unknown[0]), "video")
    size = video.get("size", [1920, 1080])
    if not (isinstance(size, list) and len(size) == 2 and all(
            isinstance(v, int) and v > 0 and v % 2 == 0 for v in size)):
        failed(_bad(f"video.size is {size!r}", "give [width, height], two even "
                    "numbers", given="size"), "video")
    fps, fade_out = 30.0, 0.0
    for key, least in (("fps", 1), ("fade_out", 0)):
        try:
            value = _number(video, key, 30 if key == "fps" else 0.0, "video",
                            least=least)
            fps, fade_out = (value, fade_out) if key == "fps" else (fps, value)
        except PolyweaveError as error:
            failed(error, "video")
    music = video.get("music")
    if music is not None and not (here / music).is_file():
        failed(_bad(f"there is no music at {music}", "name a sound file under the "
                    "project", given="music"), "video")
    clips: list[dict] = []
    for index, clip in enumerate(declared.get("clip", [])):
        try:
            clips.append({**_clip(clip, index, here, fps, clips, fetch=False),
                          "at": index + 1})
        except PolyweaveError as error:
            failed(error, f"clip[{index + 1}]")
    if not declared.get("clip"):
        failed(_bad(f"{path.name} declares no [[clip]]",
                    "add one [[clip]] per stretch of a captured run"), "clip")
    total = sum(c["length"] for c in clips) - sum(c["fade_in"] for c in clips)
    if clips and fade_out >= total:
        failed(_bad(f"video.fade_out of {fade_out:g}s is the whole teaser",
                    "fade over less than its length", given="fade_out"), "video")
    try:
        _spoken(declared, here, total or 1e9)
    except PolyweaveError as error:
        failed(error, "voice")
    for error in _repeated(declared.get("repetition") or {}, clips, here):
        failed(error, "repetition")
    if video.get("library"):
        _held(here / str(video["library"]), clips, here, failed)
    return {"source": source, "clips": len(declared.get("clip", [])),
            "seconds": round(total, 3), "findings": findings,
            "passed": not findings}


def _held(library: Path, clips: list[dict], here: Path, failed: Any) -> None:
    """Each file clip held to the library's accepted ranges, one finding a clip
    (§PW714). `clips` holds only those that read, each with its place as `at`."""
    from polyweave.layers.store.library import approved_clip, held

    try:
        sources = held(library, here)
    except PolyweaveError as error:
        failed(error, "video")
        return
    for clip in clips:
        try:
            approved_clip(sources, clip["at"], clip, here)
        except PolyweaveError as error:
            failed(error, f"clip[{clip['at']}]")


def _repeated(limits: dict, clips: list[dict], here: Path) -> list[PolyweaveError]:
    """Each declared repetition limit a source's reuse passes (§PW712).

    Clips are one source where their files hash alike, so a copy under another name is
    the same footage. Each clip's place in the cut follows the ones before it, less
    their fades. Nothing is replaced; a source in `exceptions` is excused, with why.
    """
    from polyweave.kernel import provenance

    if not limits:
        return []
    stray = sorted(set(limits) - _REPETITION_KEYS)
    if stray:
        return [_bad(f"[repetition] has {stray[0]!r}",
                     f"use only {', '.join(sorted(_REPETITION_KEYS))}", given=stray[0])]
    excused = {str(one.get("source")): str(one.get("why") or "")
               for one in limits.get("exceptions") or () if isinstance(one, dict)}
    unexplained = [name for name, why in excused.items() if not why.strip()]
    if unexplained:
        return [_bad(f"[repetition] excuses {unexplained[0]} with no why",
                     "give every exception a why", given=unexplained[0])]
    excused_bytes = {provenance.sha256_of(here / name)[0] for name in excused
                     if (here / name).is_file()}
    uses: dict[str, list[dict]] = {}
    at = 0.0
    for n, clip in enumerate(clips, 1):
        at -= clip.get("fade_in", 0.0)
        source = clip.get("file") or clip.get("manifest")
        if source is not None:
            digest = provenance.sha256_of(Path(source))[0]
            uses.setdefault(digest, []).append({
                "clip": f"clip[{n}]", "n": n, "file": Path(source).name,
                "from": clip.get("start", 0.0),
                "to": clip.get("start", 0.0) + clip["length"],
                "cut": (at, at + clip["length"])})
        at += clip["length"]
    found = []
    for digest, used in uses.items():
        if len(used) < 2 or digest in excused_bytes:
            continue
        names = ", ".join(one["clip"] for one in used)
        screen = sum(one["to"] - one["from"] for one in used)
        cap = limits.get("max_screen")
        if cap is not None and screen > float(cap):
            found.append(PolyweaveError(
                "video.repeated", f"{used[0]['file']} holds the screen {screen:g}s "
                f"over {names}, past max_screen {float(limits['max_screen']):g}",
                "use another source for one of them, or excuse it with why",
                given=used[0]["file"]))
        for a, b in zip(used, used[1:], strict=False):
            shared = min(a["to"], b["to"]) - max(a["from"], b["from"])
            gap = b["cut"][0] - a["cut"][1]
            if limits.get("max_overlap") is not None and shared > float(
                    limits["max_overlap"]):
                found.append(PolyweaveError(
                    "video.repeated", f"{a['clip']} and {b['clip']} show the same "
                    f"{shared:g}s of {a['file']}, past max_overlap "
                    f"{float(limits['max_overlap']):g}",
                    "take a different stretch, or excuse it with why",
                    given=a["file"]))
            if limits.get("adjacent") is False and b["n"] == a["n"] + 1:
                found.append(PolyweaveError(
                    "video.repeated", f"{a['clip']} and {b['clip']} run {a['file']} "
                    "back to back", "put another shot between them, or excuse it",
                    given=a["file"]))
            if limits.get("min_gap") is not None and 0 <= gap < float(
                    limits["min_gap"]):
                found.append(PolyweaveError(
                    "video.repeated", f"{b['clip']} shows {a['file']} {gap:g}s after "
                    f"{a['clip']}, under min_gap {float(limits['min_gap']):g}",
                    "move the reuse later, or excuse it with why", given=a["file"]))
    return found
