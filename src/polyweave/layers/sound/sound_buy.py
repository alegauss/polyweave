"""Buying a realistic effect, or a line spoken aloud, under the project's ceiling.

§PW190 bought effects; §PW314 speaks a given line in a named voice, through the same
doors and the same service.

Footsteps, glass or rain are not what a synthesiser does well, and a paid fetch without
a ceiling is the surprise Block D exists to prevent. So a bought sound goes through the
doors a picture and a mesh go through:

    1. the price is the project's `prices` row for the model, never the caller's figure
    2. `purchase.allow` is asked against the service's own ceiling, before any request
    3. the answer is captured before anything else: written, hashed and ledgered

The service is ElevenLabs' sound generation: one JSON request, answered with the audio.
Its client is `services/elevenlabs.py`, and every purchase here goes through
`services.service.buy` (§PW516). A spoken line may instead be made on a free service on
this machine, VoiceStudio (`services/voicestudio.py`, §PW729), which the service table's
`adapter` names. Each answers its own format (ElevenLabs MP3, VoiceStudio WAV), so a
sound for a cue declared in another is transcoded by ffmpeg before it is captured, and
the file on record is the one the game plays.

A `prices` row may be by the character, `{ per = "character", rate }` (§PW320): the
words sent are counted before anything is, and where the service's subscription answers
its `character_count` before and after, the spend is the difference times the rate and
the entry is `measured`. The quoted rate stays as the fallback, and says it was quoted.

No budget means no spend, and the decision to spend stays with a person: a ceiling is
written into `[budget.<name>]` by a person and never proposed by the plugin.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import urllib.parse
from pathlib import Path
from typing import Annotated, Any

from polyweave.kernel import provenance
from polyweave.kernel.config import load
from polyweave.kernel.describe import Param, operation
from polyweave.kernel.errors import PolyweaveError
from polyweave.services import client, elevenlabs, purchase
from polyweave.services import service as S
from polyweave.services.elevenlabs import FORMAT, ROUTE, SAVE, SPEAK

from . import sound

_CUE = Param("a cue [sound] declares; the file lands where it does")
_OUT = Param("or a path for it under the project, with its suffix")
_SECONDS = Param("how long, 0.5 to 30; the service's choice if unset", lo=0.5, hi=30)


@operation("sound.buy", kind="fetch", injects=("report",), spends=True)
def buy(
    report=None,
    prompt: Annotated[str, Param("the sound, in words: footsteps on gravel")] = None,
    *,
    cue: Annotated[str, _CUE] = None,
    out: Annotated[str, _OUT] = None,
    seconds: Annotated[float, _SECONDS] = None,
    influence: Annotated[
        float, Param("how closely it follows the words, 0 to 1", lo=0.0, hi=1.0)
    ] = 0.3,
    loop: Annotated[bool, Param("ask for a sound that loops, such as rain")] = False,
    model: Annotated[str, Param("the service's model, priced in [service]")] = (
        "eleven_text_to_sound_v2"
    ),
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Buy one sound effect from words, at a declared cue's file, against the ceiling.

    Returns the ledger entry and where the file landed. The `prices` row for `model`
    decides whether it may be spent, and nothing is sent when it may not.
    """
    if not prompt:
        raise PolyweaveError(
            "fetch.missing-field",
            "a sound was asked for without words",
            "pass prompt, the sound described as a sound designer would",
        )
    request: dict = {"text": prompt, "model_id": model, "prompt_influence": influence}
    if seconds is not None:
        request["duration_seconds"] = float(seconds)
    if loop:
        request["loop"] = True
    return _bought(
        report, f"{ROUTE}?output_format={FORMAT}", request, words=prompt, cue=cue,
        out=out, model=model, service=service, root=root,
        details={"cue": cue, "seconds": seconds, "influence": influence, "loop": loop},
    )


#: How each delivery setting is named in the service's `voice_settings`.
DELIVERY = {
    "stability": "stability",
    "similarity": "similarity_boost",
    "style": "style",
    "speed": "speed",
}

#: The delivery settings a model takes and never applies (§PW717): eleven_v3 answers a
#: `speed` without error and speaks at its own pace, measured on three takes of one line
#: in viglet/marketing at none, 1.12 and 1.2 (14.28s, 13.30s, 14.04s).
IGNORED: dict[str, tuple[str, ...]] = {"eleven_v3": ("speed",)}


def _applied(model: str, delivery: dict) -> None:
    """Refuse a delivery setting `model` ignores, before anything is priced or bought,
    so a take is never paid for and recorded at a setting it never got (§PW717)."""
    ignored = [k for k in IGNORED.get(model, ()) if DELIVERY[k] in delivery]
    if ignored:
        raise PolyweaveError(
            "sound.setting-ignored",
            f"{model} ignores {', '.join(ignored)}: a take would be bought and "
            "recorded at a setting it never got",
            f"drop {', '.join(ignored)}; to change the pace, stretch the take after, "
            "or speak it on a model that applies it; nothing was bought",
            given=ignored[0], allowed=[k for k in DELIVERY if k not in ignored])


def _heeded(model: str, delivery: dict) -> dict:
    """A recorded delivery as the model applied it: what it ignores never made a take
    differ, so it never makes one stale (§PW717)."""
    return {k: v for k, v in (delivery or {}).items()
            if k not in {DELIVERY[n] for n in IGNORED.get(model, ())}}


#: The models the service lets a call hold to one language, by `language_code`; any
#: other answers the field with an error (§PW412).
LANGUAGE_HELD = ("eleven_v3", "eleven_turbo_v2_5", "eleven_flash_v2_5")


def language_of(locale: str) -> str:
    """The ISO 639-1 code a table's column speaks: `pt_BR` is `pt`, `en` is `en`."""
    return re.split(r"[_-]", str(locale), maxsplit=1)[0].lower()


_UNIT = Param("0 to 1; the voice's own if unset", lo=0.0, hi=1.0)


@operation("sound.speak", kind="fetch", injects=("report",), spends=True)
def speak(
    report=None,
    text: Annotated[str, Param("the line, word for word: Viglet Games")] = None,
    *,
    voice: Annotated[str, Param("the service's voice id that speaks it")] = None,
    cue: Annotated[str, _CUE] = None,
    out: Annotated[str, _OUT] = None,
    stability: Annotated[float, _UNIT] = None,
    similarity: Annotated[float, _UNIT] = None,
    style: Annotated[float, _UNIT] = None,
    speed: Annotated[
        float, Param("how fast, 0.7 to 1.2; the voice's own if unset", lo=0.7, hi=1.2)
    ] = None,
    model: Annotated[str, Param("the service's model, priced in [service]")] = (
        "eleven_multilingual_v2"
    ),
    entity: Annotated[str, Param("a world entity, whose voice speaks it")] = None,
    world: Annotated[str, Param("the *.world.toml, where the project has several")] = (
        None
    ),
    rung: Annotated[
        str, Param("draft speaks it free on a local engine; paid buys it",
                   choices=("paid", "draft"))
    ] = "paid",
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Speak one line aloud in a named voice, at a cue's file, against the ceiling.

    `entity` speaks it in the voice the world gives that entity (§PW321), its delivery
    the voice's own where the call sets none; an entity with no voice id is refused.

    Text to speech is billed by the character, so its `prices` row is one by the
    character (§PW320) and the line is counted before anything is sent. The record
    keeps the words, the voice, the model and the delivery, so the take can be made
    again (§PW314).
    """
    if not text or not text.strip():
        raise PolyweaveError(
            "fetch.missing-field",
            "a line was asked to be spoken without its words",
            "pass text, the line exactly as it is to be said",
        )
    if rung == "draft":
        return _drafted(text, cue=cue, out=out, entity=entity, root=root)
    drawn_from, own = None, {}
    if entity:
        from polyweave.layers.words.world import voiced

        drawn_from, own = voiced(entity, world, root)
        if voice and voice != own["id"]:
            raise PolyweaveError(
                "world.voice-mismatch",
                f"{entity} speaks in {own['id']!r} in the world, and the call named "
                f"{voice!r}",
                "leave voice unset, so every line of theirs is in their own voice",
                given=voice,
                allowed=[own["id"]],
            )
        voice = own["id"]
    if not voice:
        raise PolyweaveError(
            "fetch.missing-field",
            "a line was asked to be spoken in no voice",
            "pass voice, the id of one of the service's voices, or entity, one the "
            "world gives a voice",
        )
    called = {"stability": stability, "similarity": similarity, "style": style,
              "speed": speed}
    delivery = {
        DELIVERY[name]: float(called[name] if called[name] is not None else own[name])
        for name in DELIVERY
        if called[name] is not None or own.get(name) is not None
    }
    # One the call asked for is refused; an entity's own, set for another model, is
    # dropped.
    _applied(model, {DELIVERY[k]: v for k, v in called.items() if v is not None})
    delivery = _heeded(model, delivery)
    request: dict = {"text": text, "model_id": model}
    if delivery:
        request["voice_settings"] = delivery
    route = SPEAK.format(voice=urllib.parse.quote(voice, safe=""))
    return _bought(
        report, f"{route}?output_format={FORMAT}", request, words=text, cue=cue,
        out=out, model=model, service=service, root=root,
        details={"cue": cue, "voice": voice, "delivery": delivery, "spoken": True,
                 "entity": drawn_from},
        inputs=[provenance.source("world", drawn_from["world"], root=load(root).root)]
        if drawn_from
        else None,
    )


def _adapter(about: dict, spoken: bool) -> S.Service:
    """The adapter a sound or a spoken line is made through (§PW729): the one the
    service's `adapter` names, else the one its base's host says, else ElevenLabs."""
    return S.provider(str(about.get("base") or ""), "speech" if spoken else "sound",
                      elevenlabs.SERVICE.name, str(about.get("adapter") or ""))


def _reached(name: str, about: dict, adapter: S.Service) -> tuple[str, str]:
    """Where the service is and its key; a keyless one on this machine needs none."""
    base = str(about.get("base") or "")
    if adapter.keyless and not about.get("key_env") and S.on_this_machine(base):
        return base, ""
    return client.reached(name, about)


def _awake(adapter: S.Service, about: dict) -> dict:
    """Whether a server on this machine answers, for a plan, which starts nothing: the
    take that spends is what starts it (§PW739)."""
    base = str(about.get("base") or "")
    if adapter.up is None or not S.on_this_machine(base):
        return {}
    return {"backend": {"base": base, "up": bool(adapter.up(base))}}


def _priced(adapter: S.Service, name: str, about: dict, model: str, text: str | None,
            bought: str) -> dict:
    """What one take costs: nothing on a free adapter, which has no row to read, and
    the project's row otherwise, counted by the words where it is by the character."""
    if adapter.free:
        return {"price": 0.0, "per": "call"}
    return client.priced(name, about.get("prices") or {}, model, None,
                         None if text is None else len(text), bought=bought)


def _pace(here: Path, name: str, model: str) -> tuple[float | None, int]:
    """Seconds of work a character costs on a free service's engine, read off the
    project's own takes on it, and how many takes said so (§PW735).

    The median, not the mean: the first take after the engine loads is slow, and one
    slow take would put an afternoon on a set that takes an hour.
    """
    import statistics

    rates = []
    for record in provenance._records(here):
        engine = record.get("engine") or {}
        took = (record.get("details") or {}).get("gen_seconds")
        said = str(record.get("prompt") or "")
        if (engine.get("name") == name and engine.get("model") == model and said
                and isinstance(took, int | float) and took > 0):
            rates.append(float(took) / len(said))
    return (statistics.median(rates) if rates else None), len(rates)


def _timed(plan: list[dict], answer: dict, adapter: S.Service, here: Path, name: str,
           model: str) -> None:
    """A free service's plan, with the seconds each line and the set will take where
    earlier takes on the engine say, and why not where none does (§PW735)."""
    if not adapter.free:
        return
    rate, takes = _pace(here, name, model)
    if rate is None:
        answer["seconds"] = None
        answer["seconds_why"] = (f"no earlier take on {model} in this project to time "
                                 "it by; the first set's takes will")
        return
    for one in plan:
        one["seconds"] = round(rate * one["characters"], 1)
    answer["voice"] = [{**shown, **({"seconds": one["seconds"]})}
                       for shown, one in zip(answer["voice"], plan, strict=True)]
    answer["seconds"] = round(sum(one["seconds"] for one in plan), 1)
    answer["seconds_from"] = takes


def _quoted(args: dict, config, *, spoken: bool) -> dict:
    """One call as `purchase.quote` prices it, through `_priced` as the call does
    (§PW731): a free local service at nothing, never refused as unpriced."""
    model = str(args.get("model") or "")
    name = config.service(args.get("service") or None, model=model)
    about = config.services()[name]
    words = args.get("text") if spoken else args.get("prompt")
    found = _priced(_adapter(about, spoken), name, about, model,
                    words if isinstance(words, str) else None,
                    "spoken line" if spoken else "sound")
    return {"service": name, "model": model, **found}


for _name, _spoken in (("sound.buy", False), ("sound.speak", True),
                       ("voice.lines", True)):
    purchase.priced_by(_name)(
        lambda args, config, spoken=_spoken: _quoted(args, config, spoken=spoken))


def _ignored_by(adapter: S.Service, delivery: dict) -> None:
    """Refuse a delivery setting the adapter does not apply, before anything is made,
    as `_applied` refuses one a model ignores (§PW717)."""
    if adapter.applies is None:
        return
    named = {service_name: own for own, service_name in DELIVERY.items()}
    ignored = [one for one in (named.get(k, k) for k in delivery)
               if one not in adapter.applies]
    if ignored:
        raise PolyweaveError(
            "sound.setting-ignored",
            f"{adapter.name} does not apply {', '.join(ignored)}: a take would be "
            "recorded at a setting it never got",
            f"drop {', '.join(ignored)}, or speak it on a service that applies it; "
            "nothing was made",
            given=ignored[0], allowed=list(adapter.applies))


#: What a lines file may direct one take by, beside its delivery (§PW737): `seed` reads
#: an unchanged line the same way on every run, and `instruct` says how to say it.
DIRECTED = ("seed", "instruct")


def _undirected(adapter: S.Service, named) -> None:
    """Refuse a take's direction the adapter does not send, before anything is made, so
    a take is never recorded under a seed or an instruction it never got (§PW737)."""
    unsent = [one for one in DIRECTED if one in named and one not in adapter.directs]
    if unsent:
        raise PolyweaveError(
            "sound.setting-ignored",
            f"{adapter.name} takes no {' or '.join(unsent)}: a take would be recorded "
            "under a direction it never got",
            f"drop {', '.join(unsent)}, or speak it on a service that takes "
            f"{'it' if len(unsent) == 1 else 'them'} (VoiceStudio does); nothing was "
            "made",
            given=unsent[0], allowed=list(adapter.directs))


def _bought(
    report, route: str, request: dict, *, words: str, cue, out, model: str,
    service, root, details: dict, inputs: list | None = None,
) -> dict:
    """One paid request for audio, priced, allowed, captured and ledgered.

    What `sound.buy` and `sound.speak` share: the price by the project's row for the
    model, counted by the words where it is by the character, the ceiling asked before
    anything is sent, and the spend read off the service's usage where it answers
    (§PW320).
    """
    config = load(root)
    here = config.root
    target = _target(config, cue, out)
    name = config.service(service, model=model)
    about = config.services()[name]
    spoken = bool(details.get("spoken"))
    adapter = _adapter(about, spoken)
    _ignored_by(adapter, details.get("delivery") or {})
    directed = details.get("take") or {}
    _undirected(adapter, directed)
    base, key = _reached(name, about, adapter)
    priced = _priced(adapter, name, about, model, words,
                     "spoken line" if spoken else "sound")
    price = priced["price"]
    answers = f".{adapter.answers}"
    if target.suffix.lower() != answers and not shutil.which("ffmpeg"):
        raise PolyweaveError(
            "sound.no-encoder",
            f"{target.name} wants {target.suffix[1:]}, the service answers "
            f"{adapter.answers.upper()}, and there is no ffmpeg on PATH to "
            "transcode it",
            f"put ffmpeg on PATH before spending, or ask for a {answers}",
        )
    trimming = bool(details.get("spoken")) and bool(config.get("voice.trim"))
    if trimming and not shutil.which("ffmpeg"):
        raise PolyweaveError(
            "sound.no-encoder",
            "[voice] trim asks for a take's silence to be cut, and there is no ffmpeg "
            "on PATH to cut it",
            "put ffmpeg on PATH before spending, or set [voice] trim = false",
        )

    def shaped(body: bytes, details: dict) -> tuple[bytes, dict]:
        # The file on record is the one the game plays: the cue's format, and a take's
        # silence cut where [voice] trim asks.
        played = body if target.suffix.lower() == answers else _transcoded(body, target)
        if trimming:
            played, cut = _trim(played, target, config.table("voice"))
            if cut:
                details = {**details, "trimmed": {
                    **cut, "sent_sha256": hashlib.sha256(body).hexdigest()}}
        return played, details

    order = S.Order(
        service=name, base=base, key=key, price=price, root=here,
        asked={"call": "audio", "route": route, "payload": request,
               "rate": priced["rate"] if priced["per"] == "character" else None,
               # The same take in words any adapter reads, beside ElevenLabs' request.
               "text": words, "voice": details.get("voice"), "model": model,
               "language": language_of(locale) if (locale := (
                   details.get("line") or {}).get("locale")) else None,
               "speed": (details.get("delivery") or {}).get("speed"),
               "seed": directed.get("seed"), "instruct": directed.get("instruct")},
        kept={
            "out": target.relative_to(here).as_posix(),
            "prompt": words,
            "bought": "sound",
            "engine": {"name": name, "model": model},
            "details": {**details, "format": target.suffix[1:]},
            "inputs": inputs,
        },
        priced=priced,
        shaped=shaped,
    )
    entry = S.buy(adapter, order, report)
    answer = {**entry, "file": target.relative_to(here).as_posix(),
              "measured": _measured(target)}
    if details.get("spoken"):
        # Held to its line before a person hears it (§PW323); a take that fails is
        # kept and said, never bought again here.
        answer["speech"] = _speech(target, words, config)
    return answer


def _trim(played: bytes, target: Path, bounds: dict) -> tuple[bytes, dict | None]:
    """A take with its lead and tail silence cut down to their bounds (§PW323).

    Only silence past a bound goes: speech is never cut, and a bound of zero cuts
    nothing on its side. Answers the bytes to keep and what was cut, or None.
    """
    import tempfile

    with tempfile.TemporaryDirectory() as scratch:
        held = Path(scratch) / f"take{target.suffix}"
        held.write_bytes(played)
        first, last, duration = sound._span(held)
    lead, tail = float(bounds.get("lead_silence") or 0), float(
        bounds.get("tail_silence") or 0)
    start = first - lead if lead and first > lead else 0.0
    end = last + tail if tail and duration - last > tail else duration
    if start <= 0 and end >= duration:
        return played, None
    done = subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-i", "pipe:0", "-ss", f"{start:.3f}",
         "-to", f"{end:.3f}", *_SHAPED[target.suffix.lower()], "pipe:1"],
        input=played, capture_output=True, check=False,
    )
    if done.returncode or not done.stdout:
        raise PolyweaveError(
            "fetch.nothing-arrived",
            f"ffmpeg could not cut the take's silence from {target.name}",
            "read the detail; nothing was ledgered, and [voice] trim = false keeps "
            "the take whole",
            detail=done.stderr[:400].decode("utf-8", "replace"),
        )
    return sound.sized(done.stdout), {"lead": round(start, 3),
                                      "tail": round(duration - end, 3)}


def _speech(target: Path, words: str, config) -> dict:
    """What a spoken take measures against its line, or why it cannot be measured."""
    try:
        found = sound.speech(target, words, **sound.expected(target, config))
    except PolyweaveError as refused:
        return {"unmeasured": refused.message}
    return {**found, "failed": sound.held(found, config.table("voice"))}


#: The fewest characters ElevenLabs' voice design takes as the line it speaks; a
#: shorter one comes back a 422 after the call (§PW482). A service declares its own as
#: `voice_sample_least` in its table.
SAMPLE_LEAST = 100


def _sample_of(entity: str, world: str | None, root: str, locale: str | None = None,
               given: str | None = None) -> str | None:
    """The line a voice is designed on: the one given, or the entity's own sample."""
    if given:
        return given
    from polyweave.layers.words.world import brief, voice_in

    _, found = brief(entity, world, root)
    return voice_in(found, locale).get("sample")


@operation("voice.design", kind="fetch", injects=("report",), spends=True)
def design(
    report=None,
    entity: Annotated[str, Param("the world entity whose voice is described")] = None,
    *,
    sample: Annotated[str, Param("the line the previews speak; the voice's own")] = (
        None
    ),
    out: Annotated[str, Param("the folder the previews and the sitting go in")] = (
        None
    ),
    model: Annotated[str, Param("the service's model, priced in [service]")] = (
        "eleven_multilingual_ttv_v2"
    ),
    locale: Annotated[
        str, Param("a locale's own voice, from its table; the shared if unset")
    ] = None,
    world: Annotated[str, Param("the *.world.toml, where the project has several")] = (
        None
    ),
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Previews of an entity's described voice, laid out for a person to hear.

    Sends the world's `description` of the voice, speaking its `sample`, to the
    service's voice design, priced and ledgered as any purchase. Each preview lands as a
    sound with its record, and a sitting plays them; the person's verdict, not the
    agent's, is what `voice.choose` saves (§PW321). With `locale`, the words come from
    that locale's own table, `[entity.<id>.voice.<locale>]`, and the chosen preview is
    kept there (§PW413): a voice designed in English speaks Portuguese with an English
    mouth, so a language can have a voice born in it.
    """
    from polyweave.layers.words.world import brief, voice_in

    if not entity:
        raise PolyweaveError(
            "fetch.missing-field",
            "a voice was asked to be designed for no entity",
            "pass entity, one the world describes a voice for",
        )
    source, found = brief(entity, world, root)
    voice = voice_in(found, locale)
    table = f"[entity.{entity}.voice" + (f".{locale}]" if locale else "]")
    if not voice.get("description"):
        raise PolyweaveError(
            "world.no-voice",
            f"{entity} has no words about a voice to design it from",
            f'write description = "..." under {table}',
            given=entity,
        )
    sample = sample or voice.get("sample")
    if not sample:
        raise PolyweaveError(
            "fetch.missing-field",
            f"no line to hear {entity}'s voice on",
            f'pass sample, or write sample = "..." under {table}',
        )
    config = load(root)
    here = config.root
    name = config.service(service, model=model)
    about = config.services()[name]
    least = int(about.get("voice_sample_least", SAMPLE_LEAST))
    if len(sample) < least:
        # Refused before the call, never answered by the service after it (§PW482).
        raise PolyweaveError(
            "fetch.sample-short",
            f"{entity}'s sample is {len(sample)} characters, and {name}'s voice design "
            f"takes at least {least}",
            f"write a longer sample under {table}, a line in the voice that runs to "
            f"{least} characters or more, or pass one as sample",
            given=sample,
        )
    named = f"{entity}_{locale}" if locale else entity
    folder = _laid(config, out, named)
    base, key = client.reached(name, about)
    priced = client.priced(
        name, about.get("prices") or {}, model, None, len(sample), bought="voice design"
    )
    drawn_from = {
        "id": entity,
        "world": provenance.relative(source, here),
        "description": voice["description"],
        **({"locale": locale} if locale else {}),
    }
    laid_at = folder.relative_to(here).as_posix()
    order = S.Order(
        service=name, base=base, key=key, price=priced["price"], root=here,
        asked={
            "call": "design",
            "payload": {"voice_description": voice["description"], "text": sample,
                        "model_id": model},
            "rate": priced["rate"] if priced["per"] == "character" else None,
            "folder": laid_at,
            "named": named,
        },
        kept={
            "out": laid_at,
            "prompt": sample,
            "bought": "sound",
            "engine": {"name": name, "model": model},
            "details": {"entity": drawn_from, "format": "mp3"},
            "inputs": [provenance.source("world", source, root=here)],
        },
        priced=priced,
    )
    heard = [
        {"name": Path(entry["artefact"]).stem, "new": entry["artefact"], "line": sample}
        for entry in S.buy(elevenlabs.SERVICE, order, report)
    ]
    # One card of alternatives for the voice, so a person picks one and never accepts
    # every preview (§PW547).
    laid = sound.sitting(
        heard, out=provenance.relative(folder, here), root=str(here), pick=named
    )
    return {
        "entity": entity,
        **({"locale": locale} if locale else {}),
        "description": voice["description"],
        "sample": sample,
        "previews": [one["new"] for one in heard],
        "sitting": laid["sitting"],
        "says": f"{len(heard)} previews of {entity}'s voice"
        + (f" in {locale}" if locale else "")
        + " for a person to hear and pick one of; voice.choose takes the sitting and "
        "saves the one they picked",
    }


@operation("voice.choose", kind="fetch")
def choose(
    preview: Annotated[str, Param("the accepted preview, or its sitting")],
    *,
    world: Annotated[str, Param("the *.world.toml, where the project has several")] = (
        None
    ),
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Keep the preview a person accepted as its entity's voice, written in the world.

    Refused unless the preview's record holds a person's `accept` on those very bytes:
    the agent never picks a voice (§PW321). The service saves it as a voice, and its id
    is written under `[entity.<id>.voice]` with the preview it came from. Given the
    sitting voice.design laid, or its folder, the preview is the one its latest accept
    picked (§PW547), so no one is asked again in chat which it was.
    """
    config = load(root)
    here = config.root
    where = config.path("paths.work", _picked(preview, here))
    try:
        record = provenance.read(str(where), root=here)
    except PolyweaveError as missing:
        raise PolyweaveError(
            "world.voice-unchosen",
            f"{preview} has no record, so no one chose it",
            "run voice.design and choose from the previews it lays out",
            given=preview,
        ) from missing
    details = record.get("details") or {}
    drawn = details.get("entity") or {}
    if not details.get("voice_preview") or not drawn.get("id"):
        raise PolyweaveError(
            "world.voice-unchosen",
            f"{preview} is not a preview voice.design made",
            "choose from the previews voice.design lays out",
            given=preview,
        )
    digest = provenance.sha256_of(where)[0]
    said = [v for v in record.get("verdicts") or () if v.get("sha256") == digest]
    if not said or said[-1].get("choice") != "accept":
        raise PolyweaveError(
            "world.voice-unchosen",
            f"no person has accepted {preview} as {drawn['id']}'s voice",
            "lay the previews out with voice.design and let a person accept one on "
            "the review page; an agent does not choose a voice",
            given=preview,
        )
    name = config.service(service, model=str((record.get("engine") or {}).get("model")))
    base, key = client.reached(name, config.services()[name])
    saved = elevenlabs.asked_json(
        f"{base}{SAVE}", key,
        {"voice_name": drawn["id"], "voice_description": drawn.get("description", ""),
         "generated_voice_id": details["voice_preview"]},
    )
    if not saved.get("voice_id"):
        raise PolyweaveError(
            "fetch.nothing-arrived",
            "the service kept no voice from the preview",
            "ask again; the world was not changed",
        )
    from polyweave.layers.words.world import keep_voice

    # A preview designed for a locale's own voice is kept in its table (§PW413).
    kept = keep_voice(
        drawn["id"], saved["voice_id"], provenance.relative(where, here),
        world or drawn.get("world"), here, locale=drawn.get("locale"),
    )
    return {"entity": drawn["id"], "voice": saved["voice_id"], "world": kept,
            "from": provenance.relative(where, here),
            **({"locale": drawn["locale"]} if drawn.get("locale") else {})}


def _picked(preview: str, here: Path) -> str:
    """The preview a sitting's latest accept picked, where `preview` names a sitting or
    its folder; `preview` itself otherwise (§PW547)."""
    from polyweave.loop import verdict

    listed = preview.replace("\\", "/").rstrip("/")
    if not listed.endswith(verdict.MANIFEST):
        listed = f"{listed}/{verdict.MANIFEST}"
    if not (here / listed).is_file():
        return preview
    manifest = json.loads((here / listed).read_text(encoding="utf-8"))
    picks = {name for name, laid in manifest.get("families", {}).items()
             if laid.get("pick") == "one"}
    taken = [one for one in verdict.answering({**manifest, "manifest": listed},
                                              verdict.kept_answers(here))
             if one.get("family") in picks]
    if not taken or taken[-1].get("choice") != "accept" or not taken[-1].get("chosen"):
        raise PolyweaveError(
            "world.voice-unchosen",
            f"no person has picked a preview in {listed}",
            "let a person pick one on the review page, or pass verdict.answer the "
            "member they named; an agent does not choose a voice",
            given=preview,
        )
    last = taken[-1]
    members = manifest["families"][last["family"]]["members"]
    return next(str(one["new"]) for one in members if one["name"] == last["chosen"])


@operation("voice.lines", kind="fetch", injects=("report",), spends=True)
def lines(
    report=None,
    speaker: Annotated[str, Param("only this entity's lines; all if unset")] = None,
    *,
    locale: Annotated[str, Param("only this locale's column; every one if unset")] = (
        None
    ),
    keys: Annotated[list, Param("only these keys of the table")] = None,
    spend: Annotated[bool, Param("send them; false answers the plan alone")] = False,
    out: Annotated[str, Param("the folder the takes' sitting goes in")] = None,
    model: Annotated[str, Param("the service's model, priced in [service]")] = (
        "eleven_multilingual_v2"
    ),
    world: Annotated[str, Param("the *.world.toml, where the project has several")] = (
        None
    ),
    service: Annotated[str, purchase.SERVICE] = None,
    script: Annotated[
        str, Param("a plain lines file to speak in place of the game's table")
    ] = None,
    adopt: Annotated[
        bool, Param("take over the adoptable takes sound.speak bought, buying none")
    ] = False,
    retake: Annotated[list, Param("keys bought again though current")] = None,
    reason: Annotated[str, Param("why the retakes are bought, kept in each record")] = (
        None
    ),
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Voice the string table's lines as a set, each in its speaker's voice (§PW322).

    Without `spend` it sends nothing: each row it would voice with its characters and
    price, the takes still current, and the rows whose speaker has no voice. With it,
    the same selection is spoken until the ceiling stops it, the rest named as not
    voiced, and a sitting lays the new takes out by speaker for a person to hear.

    `script` speaks a plain lines file instead (§PW665), JSON or TOML: a `voice` id and
    an `out` pattern with `{key}` and `{locale}` for the whole file, an optional `model`
    and delivery (`stability`, `similarity`, `style`, `speed`), and `lines`, each a
    `key`, `locale` and `text`. A narration outside a game needs no table and no world.
    Its `[opening]` (`proof`, `word`, `max_seconds`, `wpm` by locale, `preamble`)
    refuses a script whose first proof is heard too late, plan or spend (§PW706).
    On a service that takes them (VoiceStudio), the file or a line may name `seed`, a
    whole number that reads an unchanged line the same way, and `instruct`, how to say
    it; a line's own wins. Each is sent, kept in the take's record as `take`, and a
    changed one makes the take not current (§PW737).

    A take sound.speak bought with a line's words, voice and model is `adoptable`
    (§PW691): listed apart, still priced in the plan, since it may differ where the
    model holds the language. `adopt` writes the line into its record and counts it
    current instead.

    `retake` names keys bought again though their take is current, a drift the words
    do not show (§PW720): each is planned and priced, its old take kept beside it as
    `<name>.retake-<time>.<ext>` with its record and timed words, and `reason`, which a
    retake must give, is kept in the new take's record. A failed purchase puts it back.
    """
    from polyweave.layers.words import words
    from polyweave.layers.words.world import declared, voice_digest, voice_in

    config = load(root)
    here = config.root
    retake = _retaking(retake, reason)
    if script:
        return _scripted(report, script, locale=locale, keys=keys, spend=spend, out=out,
                         model=model, service=service, adopt=adopt, config=config,
                         retake=retake, reason=reason)
    if not config.get("words.voiced"):
        raise PolyweaveError(
            "words.no-voiced",
            "the project says nowhere for a spoken line to land",
            'set [words] voiced = "audio/voice/{locale}/{key}.ogg" in polyweave.toml',
        )
    source, locales, rows = words.table(here)
    column = config.get("words.speaker")
    world_file, entities, _ = declared(world, here)
    if locale is not None and locale not in locales:
        raise PolyweaveError(
            "fetch.missing-field",
            f"the table has no {locale!r} column",
            f"name one of {', '.join(locales)}",
            given=locale,
            allowed=locales,
        )
    name = config.service(service, model=model)
    about = config.services()[name]
    adapter = _adapter(about, True)
    plan, current, unvoiced, adoptable = [], [], [], []
    table_at = provenance.relative(source, here)
    for row in rows:
        who = (row["cells"].get(column) or "").strip()
        if not who or (speaker and who != speaker):
            continue
        if keys and row["key"] not in keys:
            continue
        for one in [locale] if locale else locales:
            text = (row["cells"].get(one) or "").strip()
            if not text:
                continue
            at = {"key": row["key"], "locale": one, "speaker": who}
            # Each column in the voice its locale has, the shared one where it has none
            # of its own (§PW413).
            voice = voice_in(entities.get(who) or {}, one)
            price = _priced(adapter, name, about, model, text, "spoken line")["price"]
            if not voice.get("id"):
                # Priced all the same, so a set's cost is known before a voice is
                # bought for it (§PW414).
                unvoiced.append({**at, "code": "world.no-voice",
                                 "characters": len(text), "price": price})
                continue
            land = config.get("words.voiced").format(
                locale=one, key=re.sub(r"[^\w.-]+", "_", row["key"])
            )
            line = {"key": row["key"], "locale": one, "sha256": words.said_digest(text)}
            digest = voice_digest(entities[who], one)
            again = row["key"] in retake and (here / land).is_file()
            if not again and _still(here / land, line, digest, model, here):
                current.append({**at, "out": land})
                continue
            taken = _adoptable(here / land, text, digest, model, here)
            if taken and adopt:
                _adopted(taken, {**line, "table": table_at},
                         [provenance.source("world", world_file, root=here),
                          provenance.source("words", source, root=here)], here)
                current.append({**at, "out": land, "adopted": True})
                continue
            if taken:
                adoptable.append({**at, "out": land, **_offered(model)})
            plan.append({**at, "out": land, "text": text, "characters": len(text),
                         "price": price, "line": line,
                         **({"retake": True} if again else {}),
                         **({"draft": True} if _draft(here / land, here) else {})})
    total = round(sum(one["price"] for one in plan), 6)
    left = purchase.remaining(str(here), service=name)
    answer = {
        "voice": [{k: v for k, v in one.items() if k != "line"} for one in plan],
        "current": current,
        **({"adoptable": adoptable} if adoptable else {}),
        "unvoiced": unvoiced,
        "characters": sum(one["characters"] for one in plan),
        "price": total,
        # What the rows still waiting on a voice will cost once they have one.
        "unvoiced_characters": sum(one["characters"] for one in unvoiced),
        "unvoiced_price": round(sum(one["price"] for one in unvoiced), 6),
        "left": left["left"],
        "unit": left["unit"],
        "spent": False,
        # A service on this machine charges nothing and draws on no ceiling (§PW729).
        **({"free": True} if adapter.free else {}),
        **_awake(adapter, about),
    }
    _timed(plan, answer, adapter, here, name, model)
    if not spend or not plan:
        return answer
    voiced, stopped = [], []
    for index, one in enumerate(plan):
        drawn_from, own = (
            {"id": one["speaker"], "world": provenance.relative(world_file, here),
             "sha256": voice_digest(entities[one["speaker"]], one["locale"]),
             "of": "voice", "locale": one["locale"]},
            voice_in(entities[one["speaker"]], one["locale"]),
        )
        delivery = {
            DELIVERY[k]: float(own[k]) for k in DELIVERY if own.get(k) is not None
        }
        request: dict = {"text": one["text"], "model_id": model}
        if delivery:
            request["voice_settings"] = delivery
        # The column says the line's language, so a model that can be held to one is
        # told it: left to guess, a voice designed in English read Portuguese with an
        # English mouth (§PW412). The others refuse the field, so it is never sent them.
        if model in LANGUAGE_HELD:
            request["language_code"] = language_of(one["locale"])
        route = SPEAK.format(voice=urllib.parse.quote(own["id"], safe=""))
        moved = _aside(here / one["out"], here) if one.get("retake") else []
        try:
            took = _bought(
                report, f"{route}?output_format={FORMAT}", request, words=one["text"],
                cue=None, out=one["out"], model=model, service=name, root=here,
                details={"voice": own["id"], "delivery": delivery, "spoken": True,
                         "entity": drawn_from, "line": {**one["line"],
                                                        "table": table_at},
                         **_retook(moved, reason, here)},
                inputs=[provenance.source("world", world_file, root=here),
                        provenance.source("words", source, root=here)],
            )
        except PolyweaveError as refused:
            _back(moved)
            if refused.code not in ("fetch.over-budget", "fetch.budget-closed",
                                    "fetch.no-credit"):
                raise
            stopped = [{k: one[k] for k in ("key", "locale", "speaker", "price")}
                       for one in plan[index:]]
            answer["stopped_by"] = refused.message
            break
        voiced.append({**one, "failed": took["speech"].get("failed", [])})
    if voiced:
        heard = [
            {"name": f"{one['speaker']}.{one['key']}.{one['locale']}",
             "new": one["out"], "line": one["text"]}
            for one in sorted(voiced, key=lambda one: one["speaker"])
        ]
        folder = _laid(config, out, "lines")
        answer["sitting"] = sound.sitting(
            heard, out=provenance.relative(folder, here), root=str(here)
        )["sitting"]
    answer.update({
        "spent": True,
        "voiced": [{k: one[k] for k in ("key", "locale", "speaker", "out", "failed")}
                   for one in voiced],
        "not_voiced": stopped,
    })
    return answer


def _script(path: Path) -> dict:
    """A plain lines file, read and held to the shape `voice.lines` speaks (§PW665)."""
    import tomllib

    def bad(what: str) -> PolyweaveError:
        return PolyweaveError("sound.bad-script", f"{path.name} {what}",
                              "fix it; voice.lines describes the file's fields",
                              given=str(path))

    try:
        text = path.read_text(encoding="utf-8-sig")
        said = tomllib.loads(text) if path.suffix == ".toml" else json.loads(text)
    except (OSError, ValueError) as unread:
        raise bad(f"is not there or not readable as {path.suffix[1:] or 'JSON'}") \
            from unread
    if not isinstance(said, dict) or not str(said.get("voice") or "").strip():
        raise bad("names no voice")
    if "{key}" not in str(said.get("out") or ""):
        raise bad("has no out pattern with {key} for where each take lands")
    listed = said.get("lines", said.get("line"))
    if not isinstance(listed, list) or not listed:
        raise bad("has no lines")
    for one in listed:
        if not (isinstance(one, dict) and all(
                str(one.get(k) or "").strip() for k in ("key", "locale", "text"))):
            raise bad(f"has a line with no key, locale or text: {one!r}")
    for one in [said, *listed]:
        wrong = _misdirected(one)
        if wrong:
            raise bad(wrong)
    opening = said.get("opening")
    if opening is not None:
        if not isinstance(opening, dict) or not str(opening.get("proof") or "").strip():
            raise bad("has an [opening] naming no proof, the key of the take that "
                      "carries the first proof")
        for key in ("word", "max_seconds"):
            value = opening.get(key, 0)
            if isinstance(value, bool) or not isinstance(value, int | float) or (
                    value < 0):
                raise bad(f"has [opening] {key} = {value!r}, not a number from 0")
        wpm = opening.get("wpm")
        if not isinstance(wpm, dict) or not wpm or not all(
                isinstance(v, int | float) and not isinstance(v, bool) and v > 0
                for v in wpm.values()):
            raise bad("has an [opening] with no wpm, the narrator's words a minute by "
                      "locale, as { pt-BR = 150 }")
        if not isinstance(opening.get("preamble", []), list):
            raise bad("has an [opening] preamble that is not a list of phrases")
    return {**said, "lines": listed}


def _misdirected(one: dict) -> str | None:
    """What is wrong with a file's or a line's `seed` and `instruct`, or None
    (§PW737)."""
    where = f"line {one['key']!r}" if "key" in one and "text" in one else "the file"
    seed = one.get("seed")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)
                             or seed < 0):
        return f"has seed = {seed!r} on {where}, not a whole number from 0"
    instruct = one.get("instruct")
    if instruct is not None and not (isinstance(instruct, str) and instruct.strip()):
        return f"has instruct = {instruct!r} on {where}, not words saying how to say it"
    return None


def _directed(said: dict, one: dict) -> dict:
    """The direction one take is made under: the line's `seed` and `instruct`, else the
    file's (§PW737)."""
    picked = {}
    for k in DIRECTED:
        value = one[k] if one.get(k) is not None else said.get(k)
        if value is not None:
            picked[k] = value.strip() if isinstance(value, str) else value
    return picked


def _spoken_words(text: str) -> list[str]:
    """The words a line says aloud: its `[delivery tags]` are not spoken (§PW668)."""
    return re.findall(r"[\w']+", re.sub(r"\[[^\[\]]*\]", " ", text))


def _opening(said: dict, locale: str | None) -> dict | None:
    """When each locale's first proof is heard, refused past the declared limit or on a
    declared preamble phrase, before anything is bought (§PW706).

    The words spoken before the proof (the lines before its take, in the file's order,
    and `word` words into it) over the locale's narrator `wpm`. A mechanical check of
    the editor's declared proof, never a verdict on the script.
    """
    import unicodedata

    declared = said.get("opening")
    if not declared:
        return None

    def folded(text: str) -> str:
        apart = unicodedata.normalize("NFKD", text.casefold())
        return " ".join("".join(c for c in apart if not unicodedata.combining(c))
                        .split())

    proof, word = str(declared["proof"]), int(declared.get("word", 0))
    limit = float(declared.get("max_seconds", 0))
    locales = sorted({str(one["locale"]) for one in said["lines"]})
    found = {}
    for one_locale in [locale] if locale else locales:
        ordered = [one for one in said["lines"] if str(one["locale"]) == one_locale]
        keys = [str(one["key"]) for one in ordered]
        if proof not in keys:
            raise PolyweaveError(
                "sound.opening-late",
                f"the {one_locale} lines have no {proof!r}, the take [opening] names "
                "as the first proof", "add its translation, or name a key every locale "
                "has", given=proof, allowed=keys)
        at = keys.index(proof)
        before = [_spoken_words(str(one["text"])) for one in ordered[:at]]
        carrying = _spoken_words(str(ordered[at]["text"]))
        if word > len(carrying):
            raise PolyweaveError(
                "sound.opening-late",
                f"[opening] word is {word}, and {proof!r} says {len(carrying)} "
                f"words in {one_locale}",
                "give word as the words spoken before the proof in that take",
                given=word)
        rate = (declared["wpm"].get(one_locale)
                or declared["wpm"].get(one_locale.split("-")[0].split("_")[0]))
        if not rate:
            raise PolyweaveError(
                "sound.opening-late", f"[opening] wpm names no pace for {one_locale}",
                f"add {one_locale} = <words a minute> to [opening] wpm",
                given=one_locale, allowed=sorted(declared["wpm"]))
        spoken = sum(len(one) for one in before) + word
        seconds = round(spoken / float(rate) * 60, 2)
        heard = " ".join(" ".join(one) for one in [*before, carrying[:word]])
        said_first = [phrase for phrase in declared.get("preamble") or ()
                      if folded(str(phrase)) and folded(str(phrase)) in folded(heard)]
        if said_first:
            raise PolyweaveError(
                "sound.opening-preamble",
                f"the {one_locale} opening says {said_first[0]!r} before its first "
                "proof, a phrase [opening] preamble refuses", "cut the phrase and open "
                "on the proof; nothing was bought", given=said_first[0])
        if limit and seconds > limit:
            raise PolyweaveError(
                "sound.opening-late",
                f"the {one_locale} first proof comes after {spoken} spoken words, "
                f"about {seconds:g}s at {rate:g} words a minute, past [opening] "
                f"max_seconds of {limit:g}",
                "cut or reorder what comes before it; nothing was bought",
                given=seconds)
        found[one_locale] = {"words": spoken, "seconds": seconds, "max": limit or None}
    return found


def _scripted(report, script: str, *, locale, keys, spend, out, model, service,
              adopt, config, retake=(), reason=None) -> dict:
    """`voice.lines` over a plain lines file (§PW665): Dumont's narration was spoken by
    a loop of its own over sound.speak, skipping the takes already current."""
    from polyweave.layers.words.words import said_digest

    here = config.root
    where = Path(script) if Path(script).is_absolute() else here / script
    said = _script(where)
    # Before any line is priced or bought, plan or spend alike (§PW706).
    opening = _opening(said, locale)
    model = str(said.get("model") or model)
    voice = str(said["voice"]).strip()
    delivery = {DELIVERY[k]: float(said[k]) for k in DELIVERY
                if said.get(k) is not None}
    _applied(model, delivery)
    name = config.service(service, model=model)
    about = config.services()[name]
    adapter = _adapter(about, True)
    # Before any line is planned, as a model's ignored setting is (§PW729).
    _ignored_by(adapter, delivery)
    _undirected(adapter, {k for one in [said, *said["lines"]] for k in DIRECTED
                          if one.get(k) is not None})
    plan, current, adoptable = [], [], []
    script_at = provenance.relative(where, here)
    for one in said["lines"]:
        if (locale and one["locale"] != locale) or (keys and one["key"] not in keys):
            continue
        text = str(one["text"]).strip()
        land = str(said["out"]).format(
            locale=one["locale"], key=re.sub(r"[^\w.-]+", "_", str(one["key"])))
        at = {"key": str(one["key"]), "locale": str(one["locale"]), "out": land}
        line = {"key": at["key"], "locale": at["locale"], "sha256": said_digest(text)}
        take = _directed(said, one)
        again = at["key"] in retake and (here / land).is_file()
        if not again and _still(here / land, line, None, model, here,
                                said_by=(voice, delivery, take)):
            current.append(at)
            continue
        taken = None if again else _adoptable(here / land, text, None, model, here,
                                              said_by=(voice, delivery, take))
        if taken and adopt:
            _adopted(taken, {**line, "script": script_at},
                     [provenance.source("words", where, root=here)], here)
            current.append({**at, "adopted": True})
            continue
        if taken:
            adoptable.append({**at, **_offered(model)})
        price = _priced(adapter, name, about, model, text, "spoken line")["price"]
        plan.append({**at, "text": text, "characters": len(text), "price": price,
                     "line": line, **({"take": take} if take else {}),
                     **({"retake": True} if again else {})})
    left = purchase.remaining(str(here), service=name)
    answer = {
        "voice": [{k: v for k, v in one.items() if k != "line"} for one in plan],
        "current": current, **({"adoptable": adoptable} if adoptable else {}),
        "unvoiced": [],
        "characters": sum(one["characters"] for one in plan),
        "price": round(sum(one["price"] for one in plan), 6),
        "left": left["left"], "unit": left["unit"], "spent": False,
        **({"opening": opening} if opening else {}),
        **({"free": True} if adapter.free else {}),
        **_awake(adapter, about),
    }
    _timed(plan, answer, adapter, here, name, model)
    if not spend or not plan:
        return answer
    route = SPEAK.format(voice=urllib.parse.quote(voice, safe=""))
    request_base: dict = {"model_id": model,
                          **({"voice_settings": delivery} if delivery else {})}
    voiced, stopped = [], []
    for index, one in enumerate(plan):
        request = {"text": one["text"], **request_base}
        if model in LANGUAGE_HELD:
            request["language_code"] = language_of(one["locale"])
        moved = _aside(here / one["out"], here) if one.get("retake") else []
        try:
            took = _bought(
                report, f"{route}?output_format={FORMAT}", request, words=one["text"],
                cue=None, out=one["out"], model=model, service=name, root=here,
                details={"voice": voice, "delivery": delivery, "spoken": True,
                         "line": {**one["line"], "script": script_at},
                         **({"take": one["take"]} if one.get("take") else {}),
                         **_retook(moved, reason, here)},
                inputs=[provenance.source("words", where, root=here)],
            )
        except PolyweaveError as refused:
            _back(moved)
            if refused.code not in ("fetch.over-budget", "fetch.budget-closed",
                                    "fetch.no-credit"):
                raise
            stopped = [{k: o[k] for k in ("key", "locale", "price")}
                       for o in plan[index:]]
            answer["stopped_by"] = refused.message
            break
        voiced.append({**one, "failed": took["speech"].get("failed", [])})
    if voiced:
        heard = [{"name": f"{one['key']}.{one['locale']}", "new": one["out"],
                  "line": one["text"]} for one in voiced]
        folder = _laid(config, out, "lines")
        answer["sitting"] = sound.sitting(
            heard, out=provenance.relative(folder, here), root=str(here))["sitting"]
    answer.update({
        "spent": True,
        "voiced": [{k: one[k] for k in ("key", "locale", "out", "failed")}
                   for one in voiced],
        "not_voiced": stopped,
    })
    return answer


def _laid(config, out: str | None, named: str) -> Path:
    """The folder a voice sitting goes in: `out` under the project, or `voices/<named>`
    in the work area. Never the project's root, where an engine imports the sheets as
    the game's own assets (§PW416)."""
    if out:
        return config.path("paths.work", out)
    return config.path("paths.work") / "voices" / named


def _draft(where: Path, here: Path) -> bool:
    """Whether the take at a path is a free draft still to be bought (§PW324)."""
    if not where.is_file():
        return False
    try:
        record = provenance.read(str(where), root=here)
    except PolyweaveError:
        return False
    return (record.get("params") or {}).get("rung") == "draft"


def _retaking(retake: Any, reason: str | None) -> tuple[str, ...]:
    """The keys to buy again though current, refused without a reason (§PW720)."""
    keys = tuple(str(one) for one in retake or () if str(one).strip())
    if keys and not str(reason or "").strip():
        raise PolyweaveError(
            "fetch.missing-field", f"{', '.join(keys)} would be bought again with no "
            "reason", "pass reason, what is wrong with the current take, as the "
            "person heard it; it is kept in the new take's record", given="reason")
    return keys


def _aside(take: Path, here: Path) -> list[tuple[Path, Path]]:
    """Move a take, its record and its timed words aside as `<name>.retake-<time>`, so
    the new take lands where the old one was and the old is kept beside it (§PW720)."""
    import time as _time

    stamp = _time.strftime("%Y%m%dT%H%M%S")
    kept = take.with_name(f"{take.stem}.retake-{stamp}{take.suffix}")
    moved = []
    for one, to in ((take, kept),
                    (provenance.sidecar(take, here), provenance.sidecar(kept, here)),
                    (take.with_name(take.name + ".words.json"),
                     kept.with_name(kept.name + ".words.json"))):
        if one.is_file():
            to.parent.mkdir(parents=True, exist_ok=True)
            one.replace(to)
            moved.append((one, to))
    return moved


def _back(moved: list[tuple[Path, Path]]) -> None:
    """Put a take moved aside back, where its purchase failed."""
    for one, to in reversed(moved):
        if to.is_file():
            to.replace(one)


def _retook(moved: list[tuple[Path, Path]], reason: str | None, here: Path) -> dict:
    """What a retake's record keeps: why, and where the take it replaced now is."""
    if not moved:
        return {}
    return {"retake": {"reason": str(reason).strip(),
                       "replaced": provenance.relative(moved[0][1], here)}}


def _take(where: Path, voice: str | None, model: str, here: Path,
          said_by: tuple[str, dict, dict] | None) -> dict | None:
    """The record of a bought take at a path, in this voice on this model and still the
    file it describes, or None. A lines file's `said_by` is its voice id, its delivery
    and the take's direction, so a changed seed or instruction is not current
    (§PW737)."""
    if not where.is_file():
        return None
    try:
        record = provenance.read(str(where), root=here)
    except PolyweaveError:
        return None
    if (record.get("params") or {}).get("rung") == "draft":
        # A placeholder never satisfies a line, so a game cannot ship it by accident.
        return None
    details = record.get("details") or {}
    spoken_by = (
        (details.get("voice"), _heeded(model, details.get("delivery")),
         details.get("take") or {}) == (
            said_by[0], _heeded(model, said_by[1]), said_by[2])
        if said_by is not None
        else (details.get("entity") or {}).get("sha256") == voice
    )
    if not (
        spoken_by
        and (record.get("engine") or {}).get("model") == model
        and provenance.sha256_of(where)[0] == (record.get("artefact") or {}).get(
            "sha256"
        )
    ):
        return None
    return record


def _still(where: Path, line: dict, voice: str | None, model: str, here: Path,
           *, said_by: tuple[str, dict, dict] | None = None) -> bool:
    """Whether a take already says this line, in this voice, on this model: the world's
    voice by its digest, or, for a lines file, `said_by`'s voice id and delivery."""
    record = _take(where, voice, model, here, said_by)
    said = ((record or {}).get("details") or {}).get("line") or {}
    return record is not None and said.get("sha256") == line["sha256"]


def _adoptable(where: Path, text: str, voice: str | None, model: str, here: Path,
               *, said_by: tuple[str, dict, dict] | None = None) -> dict | None:
    """The record of a take sound.speak bought with this line's words, voice and model,
    which voice.lines can take over rather than buy again (§PW691), or None.

    sound.speak keeps the words as `prompt` and no `details.line`, so `_still` never
    counts it. Its words are compared stripped, as voice.lines strips a line.
    """
    record = _take(where, voice, model, here, said_by)
    if record is None:
        return None
    details = record.get("details") or {}
    if details.get("line") or not details.get("spoken"):
        return None
    return record if str(record.get("prompt") or "").strip() == text else None


def _adopted(record: dict, line: dict, inputs: list[dict], here: Path) -> None:
    """Write a line into a take's record, so later plans count it current (§PW691)."""
    held = {(one.get("role"), one.get("path")) for one in record.get("inputs") or []}
    record["inputs"] = [*(record.get("inputs") or []),
                        *(one for one in inputs
                          if (one["role"], one["path"]) not in held)]
    record["details"] = {**(record.get("details") or {}), "line": line, "adopted": True}
    provenance.write(record, root=here)


def _offered(model: str) -> dict:
    """How an adoptable take differs from one voice.lines would buy: who bought it, and
    whether its language was held, None where the model cannot hold one (§PW412)."""
    return {"bought_by": "sound.speak",
            "language_held": False if model in LANGUAGE_HELD else None}


#: How to install each local engine, for a refusal to say.
_INSTALL = {
    "espeak-ng": "winget install eSpeak-NG.eSpeak-NG (or apt install espeak-ng)",
    "piper": "pip install piper-tts, and download a model for [voice] draft_model",
}


def _drafted(text: str, *, cue, out, entity, root) -> dict:
    """A line spoken free on a local engine, at the cue's file, recorded as a draft.

    The free rung (§PW324): wording and timing are judged in a plain voice before a
    character is billed. It needs no budget and never moves to the paid rung by itself;
    `voice.lines` reports a draft as a take still to be bought.
    """
    import tempfile

    config = load(root)
    here = config.root
    target = _target(config, cue, out)
    engine = _engine(config)
    with tempfile.TemporaryDirectory() as scratch:
        wav = Path(scratch) / "draft.wav"
        _local_speech(engine, text, wav)
        body = wav.read_bytes()
    if target.suffix.lower() != ".wav":
        if not shutil.which("ffmpeg"):
            raise PolyweaveError(
                "sound.no-encoder",
                f"{target.name} wants {target.suffix[1:]}, the engine writes WAV, and "
                "there is no ffmpeg on PATH to transcode it",
                "put ffmpeg on PATH, or draft to a .wav",
            )
        done = subprocess.run(
            [shutil.which("ffmpeg"), "-v", "error", "-i", "pipe:0",
             *_SHAPED[target.suffix.lower()], "pipe:1"],
            input=body, capture_output=True, check=False,
        )
        body = sound.sized(done.stdout)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    record = provenance.build(
        "sound", target, engine={"name": engine["name"], "draft": True},
        params={"rung": "draft", "line": text, "entity": entity,
                **{k: v for k, v in engine.items() if k in ("model", "voice") and v}},
        measurements=_measured(target),
        root=here,
    )
    provenance.write(record, here)
    return {"file": target.relative_to(here).as_posix(), "rung": "draft",
            "engine": engine["name"], "spent": 0,
            "speech": _speech(target, text, config),
            "says": "a draft on a local engine, free; buy the take with rung=paid "
                    "once its words and timing are settled"}


def _engine(config) -> dict:
    """The local engine the project names, or the first one installed, or a refusal."""
    named = config.get("voice.draft_engine") or ""
    model = config.get("voice.draft_model") or ""
    voice = config.get("voice.draft_voice") or ""
    model_at = str(config.path("voice.draft_model")) if model else ""
    order = [named] if named else ["piper", "espeak-ng"]
    for name in order:
        found = shutil.which(name) or (shutil.which("espeak") if name == "espeak-ng"
                                       else None)
        if name == "piper" and found and model_at and Path(model_at).is_file():
            return {"name": "piper", "path": found, "model": model}
        if name == "espeak-ng" and found:
            return {"name": "espeak-ng", "path": found, "voice": voice}
    wanted = named or "espeak-ng"
    raise PolyweaveError(
        "sound.no-speech-engine",
        "no local speech engine is installed to draft the line"
        + (f": [voice] draft_engine names {named}" if named else ""),
        f"install one: {_INSTALL.get(wanted, _INSTALL['espeak-ng'])}; the paid rung "
        "is the person's call, never taken in its place",
        given=named or None,
    )


def _local_speech(engine: dict, text: str, wav: Path) -> None:
    """Speak `text` into a WAV with the local engine."""
    if engine["name"] == "piper":
        argv = [engine["path"], "--model", engine["model"], "--output_file", str(wav)]
        done = subprocess.run(argv, input=text.encode("utf-8"), capture_output=True,
                              check=False)
    else:
        argv = [engine["path"], "-w", str(wav)]
        if engine.get("voice"):
            argv += ["-v", engine["voice"]]
        done = subprocess.run([*argv, text], capture_output=True, check=False)
    if done.returncode or not wav.is_file():
        raise PolyweaveError(
            "sound.no-speech-engine",
            f"{engine['name']} did not speak the line",
            "read the detail; check its model or voice in [voice]",
            detail=done.stderr[:400].decode("utf-8", "replace"),
        )


def _target(config, cue: str | None, out: str | None) -> Path:
    """Where the sound lands: its declared cue's file, or the path the call names."""
    if (cue is None) == (out is None):
        raise PolyweaveError(
            "fetch.missing-field",
            "a sound lands at a cue or a path, and this call gave "
            + ("neither" if cue is None else "both"),
            "pass cue, a name [sound] declares, or out, a path under the project",
        )
    if cue is not None:
        declared = config.cue_files()
        if cue not in declared:
            raise PolyweaveError(
                "sound.unknown-cue",
                f"no [sound] family declares a cue named {cue!r}",
                "add it to a family's cues, or pass out instead",
                given=cue,
                allowed=sorted(declared),
            )
        return declared[cue]
    target = config.path("paths.work", out)
    if target.suffix.lower() not in sound.SUFFIXES:
        raise PolyweaveError(
            "fetch.missing-field",
            f"{out} is not a sound file's name",
            f"end it in one of {', '.join(sound.SUFFIXES)}",
        )
    return target


#: How ffmpeg writes each format a cue may declare.
# PW738: every format a take or a cue may be written as; .mp3 sat in two local copies
# only, so a WAV answer (VoiceStudio) written to an mp3 target raised a KeyError.
_SHAPED = {".mp3": ["-f", "mp3"], ".wav": ["-f", "wav", "-c:a", "pcm_s16le"],
           ".ogg": ["-f", "ogg", "-c:a", "libvorbis", "-q:a", "6"],
           ".flac": ["-f", "flac"], ".opus": ["-f", "opus", "-c:a", "libopus"]}


def _transcoded(body: bytes, target: Path) -> bytes:
    """The service's audio in the format the cue declares, through ffmpeg's pipes."""
    if target.suffix.lower() not in _SHAPED:
        raise PolyweaveError(
            "sound.unknown-format",
            f"{target.name}: polyweave writes no "
            f"{target.suffix or 'suffix-less'} audio",
            f"name the take with one of {', '.join(sorted(_SHAPED))}",
            given=target.suffix.lower(), allowed=sorted(_SHAPED),
        )
    done = subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-i", "pipe:0",
         *_SHAPED[target.suffix.lower()], "pipe:1"],
        input=body, capture_output=True, check=False,
    )
    if done.returncode or not done.stdout:
        raise PolyweaveError(
            "fetch.nothing-arrived",
            f"ffmpeg could not turn the service's audio into {target.suffix[1:]}",
            "read the detail; nothing was ledgered",
            detail=done.stderr[:400].decode("utf-8", "replace"),
        )
    # A pipe leaves a WAV's sizes as placeholders, which the game would be handed
    # (§PW635).
    return sound.sized(done.stdout)


def _measured(target: Path) -> dict:
    """What the sound measures, or why it cannot be measured yet."""
    try:
        return sound.measure(target)
    except PolyweaveError as refused:
        return {"unmeasured": refused.message}
