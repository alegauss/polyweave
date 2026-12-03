"""VoiceStudio, a text-to-speech server on this machine (§PW729).

It speaks a line in a saved voice, a profile id, on the engine the call names
(OmniVoice, VoxCPM2, ...), and charges nothing: a take costs time on the local GPU,
not credits. So it has no price row and no ceiling, and its takes still go through
`services.service.buy`, which records and ledgers them as it does a bought one.

What licenses a take is the engine's weights, not a plan: OmniVoice's are
non-commercial, VoxCPM2's Apache-2.0. The server's `/models` says so per engine, and
each take's record keeps it, so a sold game's release check refuses a non-commercial
take as it refuses one from a free tier (§PW448).

What the domain asks is `text`, `voice` (the profile id), `model` (the engine),
`language` and `speed` where it sets one, and a take's `seed` and `instruct` where its
line names them (§PW737).
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import uuid

from polyweave.kernel.errors import PolyweaveError

from . import client
from . import service as S

GENERATE = "/generate"
MODELS = "/models"

#: Seconds a take may take: VoxCPM2 spoke ten seconds in about three and a half
#: minutes on an 8 GB GPU, so the paid services' two minutes would cut it off.
TIMEOUT = 1800

#: The licence categories the server's registry uses that forbid a sold game.
NON_COMMERCIAL = ("noncommercial",)
#: Those that allow one; any other (`conditions`, `unknown`) is recorded unjudged.
COMMERCIAL = ("commercial",)


def _headers(key: str) -> dict:
    return {"Authorization": f"Bearer {key}"} if key else {}


def _unreached(url: str, exc: client.Unreached) -> PolyweaveError:
    return PolyweaveError(
        "fetch.service-error",
        f"VoiceStudio could not be reached at {url}",
        "start VoiceStudio (its backend address is in %APPDATA%\\VoiceStudio\\"
        "backend.json) and set base under the service to it",
        detail=exc.reason,
    )


def _form(fields: dict) -> tuple[bytes, str]:
    """A multipart body of plain fields, as /generate reads its form."""
    boundary = uuid.uuid4().hex
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'
        f"{value}\r\n".encode()
        for name, value in fields.items() if value is not None
    ]
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def licence(base: str, key: str, engine: str) -> dict | None:
    """What the server's registry says licenses `engine`'s weights, or None where it
    does not say: the licence's words and its category."""
    try:
        answer = client.send(f"{base}{MODELS}", headers=_headers(key), timeout=30)
        said = json.loads(answer.body) if answer.status < 400 else None
    except (client.Unreached, OSError, ValueError):
        return None
    for model in (said or {}).get("models") or ():
        if engine in (model.get("engines") or ()):
            info = model.get("license_info") or {}
            return {"licence": info.get("license") or "",
                    "category": info.get("license_category") or "unknown"}
    return None


def submit(order: S.Order) -> dict:
    asked = order.asked
    url = f"{order.base}{GENERATE}"
    body, kind = _form({
        "text": asked["text"],
        "profile_id": asked["voice"],
        "engine": asked["model"],
        "language": asked.get("language"),
        "speed": asked.get("speed"),
        # A fixed seed reads an unchanged line the same way twice, and an instruction
        # tells VoxCPM2 how to say it, a question rising (§PW737).
        "seed": asked.get("seed"),
        "instruct": asked.get("instruct"),
    })
    try:
        answer = client.send(url, method="POST", data=body, timeout=TIMEOUT,
                             headers={**_headers(order.key), "Content-Type": kind})
    except client.Unreached as exc:
        raise _unreached(url, exc) from exc
    if answer.status >= 400:
        said = answer.body[:400].decode("utf-8", "replace")
        raise PolyweaveError(
            "fetch.service-error",
            f"VoiceStudio answered {answer.status}",
            "read the detail: a 400 names an engine it does not have, a 404 a "
            "profile id it does not hold, and a 503 a model still loading, which a "
            "second call waits out",
            detail=said,
        )
    return {"body": answer.body, "headers": answer.headers,
            "licence": licence(order.base, order.key, asked["model"])}


def deliver(order: S.Order, sent: dict, finished: dict) -> S.Delivery:
    body, headers = sent["body"], sent["headers"] or {}
    if not body:
        raise PolyweaveError(
            "fetch.nothing-arrived",
            "VoiceStudio answered with no audio",
            "ask again; nothing was ledgered",
        )
    details: dict = {}
    seed = str(headers.get("X-Seed", "")).strip()
    if seed.lstrip("-").isdigit():
        details["seed"] = int(seed)
    # The time the take cost on the GPU and how long it speaks, so a later plan can
    # say how long a set will take (§PW735).
    for header, kept in (("X-Gen-Time", "gen_seconds"),
                         ("X-Audio-Duration", "audio_seconds")):
        with contextlib.suppress(ValueError):
            details[kept] = round(float(str(headers.get(header, "")).strip()), 3)
    dropped = str(headers.get("X-OmniVoice-Dropped-Chunks", "")).strip()
    if dropped.isdigit() and int(dropped):
        # Some of the words produced no audio, which the speech check then names.
        details["dropped_chunks"] = int(dropped)
    engine: dict = {}
    found = sent.get("licence")
    if found:
        engine["licence"] = found["licence"]
        engine["licence_category"] = found["category"]
        engine["plan"] = found["licence"] or found["category"]
        if found["category"] in NON_COMMERCIAL:
            engine["commercial"] = False
        elif found["category"] in COMMERCIAL:
            engine["commercial"] = True
    return S.Delivery(
        task=str(headers.get("X-Audio-Id", "")).strip()
        or hashlib.sha256(body).hexdigest()[:16],
        body=body, reported=0.0, details=details, engine=engine,
    )


SERVICE = S.Service(
    name="voicestudio", media=("speech",), hosts=("voicestudio",),
    submit=submit, deliver=deliver,
    free=True, answers="wav", applies=("speed",), directs=("seed", "instruct"),
    keyless=True,
)
