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
from polyweave.services.meshy import MOST_VIEWS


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


