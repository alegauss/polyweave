"""A bought photo checked for the faults generated photos have (§PW696).

Every one of Shio's 24 bought photographs answered ok, and the owner found by eye an arm
fused into a therapist's hands and a chef with no thumb; ten more bought after had
uncountable hands and pseudo-lettering. `picture.gate` compares a silhouette, which no
such fault changes. `picture.faults` asks a vision model on this machine, never a paid
service, for the known faults of generated photos, keeps what it found on each
picture's record, and marks a bought one not usable in the ledger, with the prompt
advice that avoids the fault. What it finds is a model's reading, for a person to
confirm: it rejects nothing and buys nothing.
"""

from __future__ import annotations

import base64
import json
from datetime import UTC, datetime
from typing import Annotated
from urllib.parse import urlparse

from polyweave.kernel import provenance
from polyweave.kernel.config import load
from polyweave.kernel.describe import Param, operation
from polyweave.kernel.errors import PolyweaveError
from polyweave.services import client, purchase

#: The faults asked about, each with the advice that avoids it in the next prompt.
FAULTS = {
    "fused-limbs": "keep people apart; avoid hands touching another body",
    "malformed-hand": "frame hands out of the picture, or hold them still and apart",
    "missing-digit": "frame hands out of the picture",
    "extra-limb": "show one person at a time, whole",
    "extra-head": "show one person at a time, whole",
    "pseudo-text": "ask for no lettering, signs or labels",
    "merged-objects": "fewer objects, clear of each other and of the people",
}

#: What the model is asked, in words it answers as JSON.
ASKED = (
    "You inspect an AI-generated photograph for generation faults. Report only faults "
    "you can see. Kinds: " + ", ".join(FAULTS) + ". Answer JSON only, as "
    '{"faults": [{"kind": "<one kind>", "where": "<where in the frame>", '
    '"note": "<what is wrong>"}]}, with an empty list where there is none.'
)

#: Hosts a vision server may be on: this machine, so nothing is spent or sent away.
LOCAL = ("localhost", "127.0.0.1", "::1")


def _server(config) -> tuple[str, str]:
    url = str(config.get("vision.url") or "").rstrip("/")
    model = str(config.get("vision.model") or "")
    if urlparse(url).hostname not in LOCAL:
        raise PolyweaveError(
            "picture.vision-not-local",
            f"[vision] url is {url!r}, which is not this machine",
            "point [vision] url at a model served here, as http://localhost:11434; a "
            "paid service checking a picture is spending on the agent's judgement",
            given=url)
    if not model:
        raise PolyweaveError(
            "picture.no-vision",
            "[vision] names no model to ask",
            "pull one (ollama pull qwen2.5vl:7b) and set [vision] model = "
            '"qwen2.5vl:7b"')
    return url, model


#: The longest side a picture is sent at, and the context the model is given: a full
#: 1536 px photo is past 4,096 tokens, the context a local server opens by default.
SIDE = 1024
CONTEXT = 8192


def _sized(picture: bytes) -> bytes:
    """The picture as a PNG no longer than SIDE on its longer side."""
    import io

    from PIL import Image

    with Image.open(io.BytesIO(picture)) as opened:
        image = opened.convert("RGB")
    image.thumbnail((SIDE, SIDE))
    held = io.BytesIO()
    image.save(held, format="PNG")
    return held.getvalue()


def _asked(url: str, model: str, picture: bytes) -> list[dict]:
    """The faults the model reads off one picture, each kind one it was asked about."""
    said = _ask(url, model, ASKED, picture)
    return [{"kind": one["kind"], "where": str(one.get("where") or ""),
             "note": str(one.get("note") or "")}
            for one in (said.get("faults") or []) if isinstance(one, dict)
            and one.get("kind") in FAULTS]


def _ask(url: str, model: str, prompt: str, picture: bytes) -> dict:
    """What the local model answers about one picture, as the JSON object it was
    asked for, or an empty one where it answered something else (§PW734)."""
    body = json.dumps({"model": model, "prompt": prompt, "stream": False,
                       "format": "json", "options": {"num_ctx": CONTEXT},
                       "images": [base64.b64encode(_sized(picture)).decode()]}).encode()
    try:
        answer = client.send(f"{url}/api/generate", method="POST", data=body,
                             headers={"Content-Type": "application/json"},
                             timeout=600)
    except client.Unreached as exc:
        raise PolyweaveError(
            "picture.no-vision", f"no vision server answered at {url}",
            "start it (ollama serve) and pull the model [vision] names",
            detail=exc.reason) from exc
    if answer.status >= 400:
        raise PolyweaveError(
            "picture.no-vision", f"the vision server answered {answer.status}",
            "pull the model [vision] names, or name one it serves",
            detail=answer.body[:400].decode("utf-8", "replace"))
    try:
        said = json.loads(json.loads(answer.body)["response"])
    except (ValueError, KeyError, TypeError):
        said = {}
    return said if isinstance(said, dict) else {}


@operation("picture.faults")
def faults(
    pictures: Annotated[list, Param("the pictures to check, under the project")],
    *,
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """The faults generated photos have, read off each picture by a local model.

    Each picture is sent to `[vision] model` at `[vision] url`, which must be this
    machine, and answers the faults it reads (fused or malformed limbs, a missing
    digit, an extra limb or head, pseudo-text, objects merging), each with where in
    the frame and the prompt advice that avoids it. What is found is kept on the
    picture's record; a bought picture with a fault is marked `usable = false` in the
    ledger with the faults, and stays there. A model's reading is for a person to
    confirm: nothing is rejected, deleted or bought again.
    """
    config = load(root)
    here = config.root
    url, model = _server(config)
    checked, unchecked = [], []
    for one in pictures:
        path = here / str(one)
        if not path.is_file():
            raise PolyweaveError("picture.no-vision", f"there is no picture at {one}",
                                 "name pictures under the project", given=str(one))
        named = provenance.relative(path, here)
        try:
            # Once again where the server failed mid-answer: a local runner can drop
            # one request and serve the next (§PW696).
            try:
                found = _asked(url, model, path.read_bytes())
            except PolyweaveError as first:
                if "answered 5" not in first.message:
                    raise
                found = _asked(url, model, path.read_bytes())
        except PolyweaveError as missed:
            if checked or unchecked:
                # One picture the server could not read is named, never passed, and
                # the rest of the set is still checked.
                unchecked.append({"picture": named, "why": missed.message})
                continue
            raise
        when = datetime.now(tz=UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
        try:
            record = provenance.read(named, root=here)
            record["faults"] = {"model": model, "at": when, "found": found}
            provenance.write(record, here)
        except PolyweaveError:
            pass
        marked = purchase.unusable(named, found, root=here) if found else False
        checked.append({"picture": named, "faults": found, "usable": not found,
                        "ledger": marked,
                        "advice": sorted({FAULTS[f["kind"]] for f in found})})
    return {"model": model, "pictures": checked,
            "faulty": [one["picture"] for one in checked if one["faults"]],
            "unchecked": unchecked}


#: What the model is asked of a frame, so a shot can be found by what it shows (§PW734).
SHOWN = (
    "Describe this video frame for someone searching footage. Answer JSON only, as "
    '{"shows": "<one plain sentence: the main subject and what happens>", '
    '"text": "<any words or numbers visible on screen, verbatim, or empty>"}.'
)

#: Changed whenever SHOWN is, so an answer cached for the old question is asked again.
SHOWN_VERSION = 1

#: What the model is asked of a frame with text, so a crop can be held against it
#: (§PW736). The size is the picture's as sent, which is what its pixels count in.
PLACED = (
    "This picture is {w} by {h} pixels. List every block of on-screen text: a title, "
    "a menu, a label, a HUD number. Answer JSON only, as "
    '{{"blocks": [{{"text": "<the words, verbatim>", "bbox_2d": [x0, y0, x1, y1]}}]}}, '
    "the box in pixels around the whole block, with an empty list where there is none."
)

#: Changed whenever PLACED is, apart from SHOWN_VERSION: the two are kept apart.
PLACED_VERSION = 1


def _placed(answer: dict, width: int, height: int) -> list[dict]:
    """The text blocks a model answered, each box as fractions of the frame.

    Pixels of the picture as sent are divided by its size; a box whose four numbers are
    all at most 1 was already answered as fractions. A box that is not four numbers, or
    that encloses nothing once held to the frame, is dropped rather than guessed at.
    """
    placed = []
    for one in answer.get("blocks") or []:
        if not isinstance(one, dict):
            continue
        box = one.get("bbox_2d", one.get("box"))
        try:
            x0, y0, x1, y1 = (float(v) for v in box)
        except (TypeError, ValueError):
            continue
        if max(x0, y0, x1, y1) > 1:
            x0, x1, y0, y1 = x0 / width, x1 / width, y0 / height, y1 / height
        x0, x1 = sorted(min(max(v, 0.0), 1.0) for v in (x0, x1))
        y0, y1 = sorted(min(max(v, 0.0), 1.0) for v in (y0, y1))
        if x1 <= x0 or y1 <= y0:
            continue
        placed.append({"text": str(one.get("text") or "").strip(),
                       "box": [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)]})
    return placed


def _blocks(url: str, model: str, body: bytes) -> list[dict]:
    """Where a frame's text is, asked of the local model at the size it is sent at."""
    import io

    from PIL import Image

    with Image.open(io.BytesIO(_sized(body))) as sent:
        width, height = sent.size
    answer = _ask(url, model, PLACED.format(w=width, h=height), body)
    return _placed(answer, width, height)


def _frame_of(video, at: float) -> bytes:
    """One frame of a video at a second, as PNG bytes, through ffmpeg's pipe."""
    import shutil
    import subprocess

    found = shutil.which("ffmpeg")
    if not found:
        raise PolyweaveError(
            "video.no-ffmpeg", "ffmpeg is not on PATH, and a video's frames are read "
            "with it", "install ffmpeg and put it on PATH")
    done = subprocess.run(
        [found, "-v", "error", "-ss", f"{at:.3f}", "-i", str(video), "-frames:v", "1",
         "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True, check=False)
    if done.returncode or not done.stdout:
        raise PolyweaveError(
            "picture.no-vision", f"no frame was read at {at:g}s of {video.name}",
            "name seconds inside the video", given=str(at),
            detail=done.stderr[:300].decode("utf-8", "replace"))
    return done.stdout


@operation("picture.shows")
def shows(
    pictures: Annotated[list, Param("pictures under the project")] = (),
    *,
    video: Annotated[str, Param("or a video under the project, read at seconds")] = "",
    seconds: Annotated[list, Param("with video: the seconds of each frame")] = (),
    boxes: Annotated[bool, Param("also each text block's box")] = False,
    root: Annotated[str, Param("the project the paths resolve against")] = ".",
) -> dict:
    """What each picture or video frame shows, in a sentence, read by a local model.

    Asked of `[vision] model` on this machine, never a paid service, with any on-screen
    text verbatim. Kept by the frame's sha256, model and question, so a frame is asked
    once (§PW734). With `boxes`, each frame also has `blocks`, its text blocks as
    `{text, box: [x0, y0, x1, y1]}` in fractions of the frame, so a crop can be held
    against them; a frame with no text answers [] without a second question. A model's
    reading, for finding a shot, never a verdict.
    """
    import hashlib

    config = load(root)
    here = config.root
    url, model = _server(config)
    if bool(pictures) == bool(video) or (video and not seconds):
        raise PolyweaveError(
            "fetch.missing-field",
            "a reading takes pictures, or a video with the seconds to read it at",
            "pass pictures, or video and seconds", given="video" if video else None)
    if video:
        source = here / video
        if not source.is_file():
            raise PolyweaveError("picture.no-vision", f"there is no video at {video}",
                                 "name a video under the project", given=video)
        asked = [({"video": provenance.relative(source, here), "at": float(at)},
                  lambda at=at: _frame_of(source, float(at))) for at in seconds]
    else:
        asked = []
        for one in pictures:
            path = here / str(one)
            if not path.is_file():
                raise PolyweaveError(
                    "picture.no-vision", f"there is no picture at {one}",
                    "name pictures under the project", given=str(one))
            asked.append(({"picture": provenance.relative(path, here)},
                          lambda path=path: path.read_bytes()))
    kept = config.path("paths.work") / "vision"
    slug = "".join(c if c.isalnum() else "-" for c in model)
    read, unread = [], []
    for where, frame in asked:
        try:
            body = frame()
            digest = hashlib.sha256(body).hexdigest()
            held = kept / f"{digest}.{slug}.v{SHOWN_VERSION}.json"
            if held.is_file():
                said, cached = json.loads(held.read_text(encoding="utf-8")), True
            else:
                answer = _ask(url, model, SHOWN, body)
                said = {"shows": str(answer.get("shows") or "").strip(),
                        "text": str(answer.get("text") or "").strip()}
                held.parent.mkdir(parents=True, exist_ok=True)
                held.write_text(json.dumps(said), encoding="utf-8")
                cached = False
            if boxes:
                said = {**said, "blocks": []}
                placed = kept / f"{digest}.{slug}.boxes.v{PLACED_VERSION}.json"
                if not said["text"]:
                    pass
                elif placed.is_file():
                    said["blocks"] = json.loads(placed.read_text(encoding="utf-8"))
                else:
                    said["blocks"] = _blocks(url, model, body)
                    placed.write_text(json.dumps(said["blocks"]), encoding="utf-8")
                    cached = False
        except PolyweaveError as missed:
            if read or unread:
                unread.append({**where, "why": missed.message})
                continue
            raise
        read.append({**where, "sha256": digest, **said, "cached": cached})
    return {"model": model, "frames": read, "unread": unread}
