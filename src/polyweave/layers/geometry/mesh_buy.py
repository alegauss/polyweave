"""Buying a mesh, from words or from a picture that was settled first (§PW183).

Until now a consumer wrote its own Meshy client and polyweave took delivery: Starship's
`meshy.py` carried a bearer header, a poll, a balance read either side and its own error
handling, and every fix to them was made in a second repository. This is that client
once, going through the same doors a picture does:

    1. the price is the project's `prices` row for the model, never the caller's figure
    2. `purchase.allow` is asked against the service's own ceiling
    3. the balance is read, the task is sent and polled, the balance is read again
    4. the mesh is captured before anything else, because the service deletes it later

**A mesh bought from a picture needs the picture to have passed the gate.** The point
of drawing first is that the outline is settled for cents before thirty credits go on a
mesh (§PW168). A picture `picture.gate` never passed is refused here, so the rule is a
property of the call and not a habit.

The cost recorded is the difference between the two balance readings, which is a
measurement; the price row only decides whether the call may be made.

Those doors are `services.service.buy`'s, and each provider (Meshy, Tripo, Rodin) is an
adapter under `services/` found by the host its base is on (§PW516): this module says
what is asked and what the record keeps, and speaks to no service itself.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

from polyweave.kernel import provenance
from polyweave.kernel.config import load
from polyweave.kernel.describe import Param, operation
from polyweave.kernel.errors import PolyweaveError
from polyweave.layers.words.world import ENTITY, WORLD, from_world
from polyweave.services import client, purchase
from polyweave.services import service as S
from polyweave.services.meshy import MOST_ACTIONS, MOST_VIEWS, SKELETONS


@operation("mesh.buy", kind="fetch", injects=("report",), spends=True)
def buy(
    report=None,
    out: Annotated[str, Param("where the .glb is written, under the project")] = None,
    prompt: Annotated[str, Param("what to model, in words")] = None,
    *,
    picture_path: Annotated[
        str, Param("a picture picture.gate passed, to model from instead of words")
    ] = None,
    views: Annotated[
        list, Param("other views of the same thing, each gated too: a side, a top")
    ] = (),
    model: Annotated[
        str, Param("the service's model: meshy-6-lite, or Tripo's v2.5-20250123")
    ] = "meshy-6-lite",
    polycount: Annotated[int, Param("the triangles to aim at", lo=100)] = 8000,
    texture: Annotated[
        bool, Param("buy it painted, priced at the <model>:textured row; Meshy, "
                    "from a picture")
    ] = False,
    texture_prompt: Annotated[
        str, Param("what its colours are, in words, with texture")
    ] = "",
    entity: Annotated[str, ENTITY] = None,
    world: Annotated[str, WORLD] = None,
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Buy one mesh, from a prompt or a gated picture, against the ceiling.

    Untextured unless `texture` says otherwise: a toy that is what it is by its colours
    is bought painted from Meshy, from a picture, at the `<model>:textured` price row,
    its `texture_prompt` kept on the ledger (§PW627).

    Returns the ledger entry. The cost recorded is what two balance readings either side
    of the task say it was; the `prices` row for `model` only decides whether it may be
    spent. A picture is refused unless the gate passed it, so a mesh bought from a
    picture had its silhouette settled on the picture first.

    With `entity` and no picture, the prompt is the world's description of it, with the
    call's own words as detail (§PW198); either way the record names the entity.
    """
    if not out:
        raise PolyweaveError(
            "fetch.missing-field",
            "a mesh was asked for with nowhere to write it",
            "pass out, a .glb path under the project",
        )
    drawn_from = None
    if entity is not None:
        drawn_from, _, composed, _ = from_world(
            entity, world, root, None, prompt, None, structured=False
        )
        if picture_path is None:
            prompt = composed
    if (prompt is None) == (picture_path is None):
        raise PolyweaveError(
            "fetch.missing-field",
            "a mesh is bought from a prompt or a picture, and this call gave "
            + ("neither" if prompt is None else "both"),
            "pass prompt, or picture_path for a picture picture.gate passed",
        )
    if texture_prompt and not texture:
        raise PolyweaveError(
            "fetch.bad-choice",
            "a texture_prompt was given for a mesh bought untextured",
            "pass texture = true with it, or leave the prompt out",
            given="texture_prompt",
        )
    config = load(root)
    here = config.root
    name = config.service(service, model=model)
    about = config.services()[name]
    base, key = _reached(name, about)
    route = "text" if prompt is not None else "views" if views else "image"
    adapter = S.provider(base, "mesh", "meshy")
    if texture and (adapter.name != "meshy" or route == "text"):
        raise PolyweaveError(
            "fetch.bad-choice",
            "a textured mesh is bought from Meshy, from a picture"
            + (f", and {name} is {adapter.name}" if adapter.name != "meshy"
               else ", and this call gave words"),
            "draw it first and pass picture_path, gated, to a Meshy service; words "
            "alone are modelled untextured",
            given="texture",
        )
    price = _priced({"model": model, "texture": texture, "service": name},
                    config)["price"]
    tripo, rodin = adapter.name == "tripo", adapter.name == "rodin"
    many = picture_path is None or tripo or len(views) > MOST_VIEWS
    if views and not rodin and many:
        raise PolyweaveError(
            "fetch.bad-choice",
            "other views are sent with a front picture, to Meshy, three at most"
            if not tripo else "Tripo is sent one picture here, and views were given",
            "pass picture_path as the front and at most three views beside it"
            if not tripo else "buy from the Meshy service, or leave views out",
            given="views",
        )
    pictures = []
    if route != "text":
        pictures = [here / picture_path, *(here / one for one in views)]
        for one in pictures:
            _gated(one, here)
    order = S.Order(
        service=name, base=base, key=key, price=price, root=here,
        asked={"route": route, "prompt": prompt, "pictures": pictures, "model": model,
               "polycount": int(polycount), "texture": bool(texture),
               "texture_prompt": texture_prompt},
        kept={
            "out": out,
            "prompt": prompt,
            "reference": picture_path,
            "bought": "mesh",
            "engine": {"name": name, "model": model},
            "details": {
                "route": route,
                **({"views": list(views)} if views else {}),
                "model": model,
                "polycount": int(polycount),
                **({"texture": True, "texture_prompt": texture_prompt}
                   if texture else {}),
                "entity": drawn_from,
            },
            "inputs": [provenance.source("world", drawn_from["world"], root=here)]
            if drawn_from else None,
        },
    )
    return S.buy(adapter, order, report)


#: What a mesh is rigged as: two legs or four.
KINDS = ("biped", "quadruped")


@operation("mesh.rig", kind="fetch", injects=("report",), spends=True)
def rig(
    report=None,
    mesh: Annotated[str, Param("the .glb to rig, under the project")] = None,
    out: Annotated[str, Param("where the rigged .glb lands, under the project")] = None,
    *,
    kind: Annotated[str, Param("two legs or four", choices=KINDS)] = "biped",
    skeleton: Annotated[
        str, Param("a biped's bones, as the service names them", choices=SKELETONS)
    ] = "meshyrig",
    height: Annotated[
        float, Param("its height in metres; the service's own if unset", lo=0.0)
    ] = None,
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Rig a mesh on the service, against the ceiling, as a purchase (§PW732).

    Priced by the `rig` row (`rig:quadruped`); the mesh must face +Z. The rigged .glb
    is recorded against the mesh. `motion.bake` fits a skeleton locally, free.
    """
    config = load(root)
    here = config.root
    body = here / str(mesh or "")
    if not mesh or not body.is_file() or body.suffix.lower() != ".glb":
        raise PolyweaveError(
            "fetch.no-reference",
            f"there is no .glb at {body} to rig",
            "name a .glb under the project, such as one mesh.buy wrote",
            given=mesh,
        )
    if not out or Path(out).suffix.lower() != ".glb" or here / out == body:
        raise PolyweaveError(
            "fetch.missing-field",
            "a rig is written to a .glb of its own beside the mesh it rigs",
            "pass out, a new .glb path under the project",
            given=out,
        )
    name = config.service(service, model="rig")
    about = config.services()[name]
    base, key = _reached(name, about)
    adapter = _rigger(base, name)
    price = _rig_priced({"kind": kind, "service": name}, config)["price"]
    sold = purchase.find(provenance.sha256_of(body)[0], root=here) or {}
    task = (str(sold["task_id"]).removeprefix(f"{name}:")
            if sold.get("service") == name and str(sold.get("task_id", "")).startswith(
                f"{name}:") else None)
    asked = {"route": "rig", "mesh": body, "task": task, "animation_type": kind,
             "skeleton": skeleton, "height": height}
    rigged = {"of": provenance.relative(body, here), "kind": kind,
              "sent": "task" if task else "file", "height": height,
              **({"skeleton": skeleton} if kind == "biped" else {})}
    order = S.Order(
        service=name, base=base, key=key, price=price, root=here, asked=asked,
        kept={"out": out, "reference": rigged["of"], "bought": "mesh",
              "engine": {"name": name, "model": "rig"}, "details": {"rig": rigged}},
    )
    return S.buy(adapter, order, report)


@operation("mesh.animate", kind="fetch", injects=("report",), spends=True)
def animate(
    report=None,
    rig: Annotated[str, Param("a rigged .glb mesh.rig wrote")] = None,
    actions: Annotated[
        list, Param("library action ids, one to ten; none lists the library free")
    ] = (),
    out: Annotated[str, Param("where the animated .glb lands")] = None,
    *,
    search: Annotated[str, Param("with no actions: words to find actions by")] = "",
    service: Annotated[str, purchase.SERVICE] = None,
    root: Annotated[str, Param("the project whose ledger this is")] = ".",
) -> dict:
    """Animate a rig with library actions, priced per action by the `animate` row.

    With no actions, the service's library is answered for nothing: each action's
    id, name, category and rig (§PW732).
    """
    config = load(root)
    here = config.root
    name = config.service(service, model="animate")
    about = config.services()[name]
    base, key = _reached(name, about)
    adapter = _rigger(base, name)
    held = here / str(rig or "")
    record = _rigged_record(held, rig, here)
    if not actions:
        from polyweave.services import meshy

        kind = ((record or {}).get("details") or {}).get("rig", {}).get("kind", "")
        return {"actions": meshy.library(base, key, search, kind), "spent": False}
    if record is None:
        raise PolyweaveError(
            "fetch.no-reference",
            f"{rig} is not a rig mesh.rig made on {name}",
            "rig the mesh with mesh.rig first, and animate the .glb it wrote",
            given=rig,
        )
    if len(actions) > MOST_ACTIONS or len(set(actions)) != len(actions):
        raise PolyweaveError(
            "fetch.bad-choice",
            f"{len(actions)} actions were asked, and one task takes one to "
            f"{MOST_ACTIONS}, none twice",
            f"split them into tasks of at most {MOST_ACTIONS}",
            given=str(len(actions)),
        )
    if not out or Path(out).suffix.lower() != ".glb" or here / out == held:
        raise PolyweaveError(
            "fetch.missing-field",
            "an animation is written to a .glb of its own beside the rig",
            "pass out, a new .glb path under the project",
            given=out,
        )
    priced = _animate_priced({"actions": actions, "service": name}, config)
    task = str(record["task_id"]).removeprefix(f"{name}:")
    of = provenance.relative(held, here)
    order = S.Order(
        service=name, base=base, key=key, price=priced["price"], root=here,
        asked={"route": "animate", "task": task, "actions": list(actions)},
        kept={"out": out, "reference": of, "bought": "mesh",
              "engine": {"name": name, "model": "animate"},
              "details": {"animate": {"of": of,
                                      "actions": [int(one) for one in actions]}}},
        priced=priced,
    )
    return S.buy(adapter, order, report)


def _rigged_record(held: Path, rig, here: Path) -> dict | None:
    """The ledger entry of a rig mesh.rig bought, by the bytes at `held`, or None."""
    if not rig or not held.is_file():
        return None
    entry = purchase.find(provenance.sha256_of(held)[0], root=here) or {}
    try:
        record = provenance.read(str(held), root=here)
    except PolyweaveError:
        return None
    if (record.get("engine") or {}).get("model") != "rig" or not entry.get("task_id"):
        return None
    return {**record, "task_id": entry["task_id"]}


@purchase.priced_by("mesh.animate")
def _animate_priced(args: dict, config) -> dict:
    """What an animation costs: the `animate` row for each action (§PW732)."""
    name = config.service(args.get("service") or None, model="animate")
    each = client.priced(name, config.services()[name].get("prices") or {}, "animate",
                         None, bought="action")["price"]
    count = max(1, len(args.get("actions") or ()))
    return {"service": name, "model": "animate", "per": "action", "rate": each,
            "count": count, "price": round(each * count, 6)}


def _rigger(base: str, name: str) -> S.Service:
    """The adapter that rigs on this service's base, refused where its host belongs to
    a provider that rigs nothing, rather than sent another provider's request."""
    every = S.providers()
    hosted = [one for one in every.values() if any(h in base for h in one.hosts)]
    if hosted and not any("rig" in one.media for one in hosted):
        riggers = sorted(n for n, one in every.items() if "rig" in one.media)
        raise PolyweaveError(
            "fetch.bad-choice",
            f"{name} is {hosted[0].name}, which rigs nothing polyweave can ask for",
            f"rig on a service whose base is {', '.join(riggers)}'s, or with "
            "motion.bake locally",
            given=name,
            allowed=riggers,
        )
    return S.provider(base, "rig", "meshy")


@purchase.priced_by("mesh.rig")
def _rig_priced(args: dict, config) -> dict:
    """What one rig costs: the `rig` row, or `rig:quadruped` for four legs (§PW732)."""
    four = args.get("kind") == "quadruped"
    name = config.service(args.get("service") or None, model="rig")
    found = client.priced(name, config.services()[name].get("prices") or {}, "rig",
                          "quadruped" if four else None, bought="rig")
    return {"service": name, "model": "rig", **found}


@purchase.priced_by("mesh.buy")
def _priced(args: dict, config) -> dict:
    """What one mesh costs, as `mesh.buy` and `purchase.quote` both price it (§PW731).

    Painted costs more than grey, so a textured mesh is its own row,
    `<model>:textured`, and never the grey one's price.
    """
    model = str(args.get("model") or "")
    name = config.service(args.get("service") or None, model=model)
    found = client.priced(name, config.services()[name].get("prices") or {}, model,
                          "textured" if args.get("texture") else None, bought="mesh")
    return {"service": name, "model": model, **found}


def _gated(source: Path, here: Path) -> None:
    """Refuse a picture the gate never passed and no person promoted (§PW168, §PW208).

    The gate's bar is the project's, and a person who looks at a refused picture and
    says it is right after all is the door the refused lane exists for. So a picture
    passes here when the gate passed it, or when the gate saw exactly these bytes and a
    person's verdict on the review page promoted it.
    """
    from polyweave.kernel import provenance

    if not source.is_file():
        raise PolyweaveError(
            "fetch.no-reference",
            f"there is no picture at {source} to model from",
            "name the picture picture.gate chose, as a path under the project",
        )
    said = source.with_suffix(".gate.json")
    verdict = json.loads(said.read_text(encoding="utf-8")) if said.is_file() else None
    digest = provenance.sha256_of(source)[0]
    seen = bool(verdict) and verdict.get("sha256") == digest
    if seen and (verdict.get("passed") or _promoted(source, here)):
        return
    raise PolyweaveError(
        "fetch.picture-ungated",
        f"{source.name} has not passed picture.gate"
        + ("" if verdict else ", or was never put through it")
        + (", or changed since it was" if verdict and not seen else ""),
        "run picture.gate on it against the declared outline (or with supplied = true "
        "for a person's own drawing) and buy from the one it chooses, or have a "
        "person promote it from the review page's refused lane; a silhouette is "
        "settled on the picture before the mesh is paid for",
    )


def _promoted(source: Path, here: Path) -> bool:
    """Whether a person accepted this refused picture from a gate's lane on the page."""
    from polyweave.loop import verdict

    for answer in verdict.answers(root=str(here))["answers"]:
        if not str(answer.get("sitting", "")).startswith("gate:"):
            continue
        if answer.get("family") != source.stem:
            continue
        if any(m.get("person_accepted") for m in answer.get("members") or ()):
            return True
    return False


def _reached(name: str, about: dict) -> tuple[str, str]:
    return client.reached(name, about)


