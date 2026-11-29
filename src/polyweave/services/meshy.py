"""Meshy, which sells meshes from words or pictures (§PW183, §PW516)."""

from __future__ import annotations

import base64
import json
from pathlib import Path

from polyweave.kernel.errors import PolyweaveError

from . import client
from . import service as S

#: The three routes a mesh is bought by, the rig of one (§PW732), and where each is
#: asked after.
ROUTES = {"text": "/openapi/v2/text-to-3d", "image": "/openapi/v1/image-to-3d",
          "views": "/openapi/v1/multi-image-to-3d", "rig": "/openapi/v1/rigging",
          "animate": "/openapi/v1/animations"}

#: The actions a rig can be animated with, listed free.
LIBRARY = "/openapi/v1/animations/library"

#: The most actions one animation task takes, each billed.
MOST_ACTIONS = 10

#: The skeletons Meshy rigs a biped to, as its rigging route names them; a quadruped
#: takes its own.
SKELETONS = ("meshyrig", "mixamo", "ue5_mannequin", "max_biped", "unity_humanoid",
             "maya_human_ik", "blender_rigify_basic_human", "cc5_hd_neutral_base",
             "daz_genesis9")

#: The most pictures one task takes beside the front: three other views.
MOST_VIEWS = 3


def _data_uri(source: Path) -> str:
    encoded = base64.b64encode(client.sent_bytes(source)).decode("ascii")
    return f"data:{client.mime(source)};base64,{encoded}"


def _rig_request(asked: dict) -> dict:
    """A rig of a mesh Meshy made, by its task, or of a .glb sent whole (§PW732)."""
    request: dict = {"animation_type": asked["animation_type"]}
    if asked.get("task"):
        request["input_task_id"] = asked["task"]
    else:
        request["model_url"] = (
            "data:model/gltf-binary;base64,"
            + base64.b64encode(Path(asked["mesh"]).read_bytes()).decode("ascii"))
    if asked["animation_type"] == "biped":
        request["skeleton_template"] = asked["skeleton"]
    if asked.get("height") is not None:
        request["height_meters"] = float(asked["height"])
    return request


def submit(order: S.Order) -> str:
    asked = order.asked
    route = asked["route"]
    if route == "rig":
        return S.call("POST", order.base + ROUTES[route], order.key,
                      _rig_request(asked)).get("result")
    if route == "animate":
        return S.call("POST", order.base + ROUTES[route], order.key,
                      {"rig_task_id": asked["task"],
                       "action_ids": [int(one) for one in asked["actions"]]}
                      ).get("result")
    request = {
        "ai_model": asked["model"],
        "topology": "triangle",
        "target_polycount": int(asked["polycount"]),
        "should_remesh": True,
    }
    if route == "text":
        request.update(mode="preview", prompt=asked["prompt"])
    elif route == "views":
        # The front first, which Meshy takes as the primary view.
        request.update(image_urls=[_data_uri(one) for one in asked["pictures"]])
    else:
        request.update(image_url=_data_uri(asked["pictures"][0]))
    if route != "text":
        # A toy that is what it is by its colours is bought textured (§PW627).
        textured = bool(asked.get("texture"))
        request["should_texture"] = textured
        if textured and asked.get("texture_prompt"):
            request["texture_prompt"] = str(asked["texture_prompt"])
    return S.call("POST", order.base + ROUTES[route], order.key, request).get("result")


def poll(order: S.Order, task: str, report) -> dict:
    route = order.base + ROUTES[order.asked["route"]]

    def ask() -> S.Asked:
        found = S.call("GET", f"{route}/{task}", order.key)
        state = str(found.get("status"))
        return S.Asked(
            state="done" if state == "SUCCEEDED"
            else "failed" if state in ("FAILED", "CANCELED") else state,
            found=found,
            said=state.lower() if state in ("FAILED", "CANCELED") else state,
            progress=float(found.get("progress") or 0) / 100.0,
            reason=(found.get("task_error") or {}).get("message") or "no reason given",
        )

    return S.waited(task, ask, report)


def deliver(order: S.Order, task: str, finished: dict) -> S.Delivery:
    if order.asked["route"] == "animate":
        link = (finished.get("result") or {}).get("animation_glb_url")
        spent = finished.get("consumed_credits")
        if link:
            # Billed per action, so the quote is per task and one task delivered.
            return S.Delivery(task=task, link=link,
                              reported=float(spent) if spent is not None else None)
    elif order.asked["route"] == "rig":
        result = finished.get("result") or {}
        link = result.get("rigged_character_glb_url")
        moves = sorted(k.removesuffix("_glb_url") for k, v in
                       (result.get("basic_animations") or {}).items()
                       if k.endswith("_glb_url") and "armature" not in k and v)
        details = {"basic_animations": moves} if moves else {}
        spent = finished.get("consumed_credits")
        if link:
            return S.Delivery(task=task, link=link, details=details,
                              reported=float(spent) if spent is not None else None)
    else:
        link = (finished.get("model_urls") or {}).get("glb")
    if not link:
        raise PolyweaveError(
            "fetch.nothing-arrived",
            f"task {task} finished with no .glb to take delivery of",
            "look at the task on the service; nothing was ledgered",
            detail=json.dumps(finished)[:400],
        )
    return S.Delivery(task=task, link=link)


def library(base: str, key: str, search: str = "", kind: str = "") -> list[dict]:
    """The actions a rig can be animated with, which Meshy lists for nothing: each
    action's id, name, category and the rig it fits (§PW732)."""
    import urllib.parse

    query = urllib.parse.urlencode({k: v for k, v in (("search", search),) if v})
    found = S.call("GET", base + LIBRARY + (f"?{query}" if query else ""), key)
    rows = found if isinstance(found, list) else []
    return [{"id": one.get("action_id"), "name": one.get("name"),
             "category": one.get("category"), "rig": one.get("rig_type")}
            for one in rows if not kind or one.get("rig_type") == kind]


def balance(base: str, key: str) -> float:
    """The account's credits now; read either side of a task, it is what it cost."""
    return float(S.call("GET", base + "/openapi/v1/balance", key).get("balance", 0.0))


SERVICE = S.Service(
    name="meshy", media=("mesh", "rig"), hosts=("meshy",),
    submit=submit, poll=poll, deliver=deliver, balance=balance,
)
