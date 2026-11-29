"""Rigging a mesh on Meshy, as a purchase like any other (§PW732).

The service is replaced, as `test_mesh_buy` replaces it, with answers in the shape
Meshy's rigging reference documents.
"""

from __future__ import annotations

import pytest

from polyweave.kernel import config as C
from polyweave.kernel import provenance
from polyweave.kernel.errors import PolyweaveError
from polyweave.layers.geometry import mesh_buy
from polyweave.services import purchase
from polyweave.services import service as S
from polyweave.surface.quote import quote

GLB = b"glTF" + b"\x00" * 60
RIGGED = b"glTF" + b"\x01" * 60
PROJECT = (
    '[service.meshy]\nbase = "https://api.meshy.ai"\nkey_env = "POLYWEAVE_TEST_M"\n'
    'prices = { "meshy-6-lite" = 5, "rig" = 5, "rig:quadruped" = 8, "animate" = 3 }\n\n'
    '[budget.meshy]\namount = 60\nexpires = "2099-12-31"\n'
)

#: Two entries as Meshy's library answers them.
LIBRARY = [
    {"action_id": 0, "name": "Idle", "key": "Idle", "category": "BodyMovements",
     "sub_category": "Idle", "preview_url": "https://m/0.gif", "rig_type": "biped"},
    {"action_id": 1055, "name": "Walk", "key": "Dog_Walk", "category": "dog",
     "sub_category": "", "preview_url": "https://m/1.gif", "rig_type": "quadruped"},
]


class Meshy:
    """A balance, a mesh task, and a rig task that succeeds or fails refunded."""

    def __init__(self):
        self.balance, self.sent, self.rig = 100.0, [], "SUCCEEDED"

    def __call__(self, method, url, key, payload=None):
        if url.endswith("/openapi/v1/balance"):
            return {"balance": self.balance}
        if url.endswith("/animations/library") or "/library?" in url:
            self.sent.append((url, None))
            return LIBRARY
        if method == "POST" and url.endswith("/animations"):
            self.sent.append((url, payload))
            self.balance -= 3.0 * len(payload["action_ids"])
            return {"result": "anim-1"}
        if "/animations/" in url:
            return {"status": "SUCCEEDED", "consumed_credits": 6,
                    "result": {"animation_glb_url": "https://m/animated.glb"}}
        if method == "POST":
            self.sent.append((url, payload))
            rigging = url.endswith("/rigging")
            if not (rigging and self.rig == "FAILED"):
                self.balance -= 5.0
            return {"result": "rig-1" if rigging else "mesh-1"}
        if "/rigging/" in url:
            if self.rig == "FAILED":
                return {"status": "FAILED", "task_error": {"message": "no pose"},
                        "consumed_credits": 0}
            return {"status": "SUCCEEDED", "consumed_credits": 5, "result": {
                "rigged_character_glb_url": "https://m/rigged.glb",
                "basic_animations": {"walking_glb_url": "https://m/w.glb",
                                     "walking_armature_glb_url": "https://m/wa.glb",
                                     "running_glb_url": "https://m/r.glb"}}}
        return {"status": "SUCCEEDED", "model_urls": {"glb": "https://m/x.glb"}}


@pytest.fixture
def meshy(tmp_path, monkeypatch):
    (tmp_path / C.FILENAME).write_text(PROJECT, encoding="utf-8")
    monkeypatch.setenv("POLYWEAVE_TEST_M", "msy")
    fake = Meshy()
    monkeypatch.setattr(S, "call", fake)
    monkeypatch.setattr(S, "POLL_EVERY", 0)
    monkeypatch.setattr(
        S, "download",
        lambda link: RIGGED if "rigged" in link else ANIMATED if "animated" in link
        else GLB)
    return fake


ANIMATED = b"glTF" + b"\x02" * 60


def test_a_mesh_meshy_sold_is_rigged_by_its_task_and_recorded_against_it(
    tmp_path, meshy
):
    mesh_buy.buy(out="m/host.glb", prompt="a tv host", root=tmp_path)
    entry = mesh_buy.rig(mesh="m/host.glb", out="m/host.rigged.glb", height=1.6,
                         root=tmp_path)
    url, payload = meshy.sent[-1]
    assert url == "https://api.meshy.ai/openapi/v1/rigging"
    assert payload == {"animation_type": "biped", "input_task_id": "mesh-1",
                       "skeleton_template": "meshyrig", "height_meters": 1.6}
    assert (tmp_path / "m" / "host.rigged.glb").read_bytes() == RIGGED
    assert (entry["task_id"], entry["credits"]) == ("meshy:rig-1", 5.0)
    record = provenance.read("m/host.rigged.glb", tmp_path)
    assert record["details"]["rig"]["of"] == "m/host.glb"
    assert record["details"]["rig"]["sent"] == "task"
    assert record["details"]["basic_animations"] == ["running", "walking"]
    assert "m/host.glb" in [one["path"] for one in record["inputs"]]


def test_a_glb_from_elsewhere_is_sent_whole_and_four_legs_take_their_row(
    tmp_path, meshy
):
    (tmp_path / "dog.glb").write_bytes(GLB)
    mesh_buy.rig(mesh="dog.glb", out="dog.rigged.glb", kind="quadruped",
                 root=tmp_path)
    _, payload = meshy.sent[-1]
    assert payload["model_url"].startswith("data:model/gltf-binary;base64,")
    assert "skeleton_template" not in payload and "input_task_id" not in payload
    assert quote("mesh.rig", {"kind": "quadruped"}, root=str(tmp_path))["price"] == 8.0
    plain = quote("mesh.rig", {}, root=str(tmp_path))
    assert (plain["price"], plain["cheaper"]) == (5.0, "motion.bake")


def test_a_failed_rig_the_balance_shows_refunded_is_not_owed(tmp_path, meshy):
    (tmp_path / "x.glb").write_bytes(GLB)
    meshy.rig = "FAILED"
    with pytest.raises(PolyweaveError) as refused:
        mesh_buy.rig(mesh="x.glb", out="x.rigged.glb", root=tmp_path)
    assert "no pose" in refused.value.message
    assert purchase.owed(tmp_path) == []
    assert purchase.spent(tmp_path, "meshy") == 0.0


def test_a_rig_with_nowhere_new_to_land_or_nothing_to_rig_is_refused(tmp_path, meshy):
    (tmp_path / "x.glb").write_bytes(GLB)
    for how, code in (({"mesh": "nope.glb", "out": "y.glb"}, "fetch.no-reference"),
                      ({"mesh": "x.glb", "out": "x.glb"}, "fetch.missing-field"),
                      ({"mesh": "x.glb", "out": "x.fbx"}, "fetch.missing-field")):
        with pytest.raises(PolyweaveError) as refused:
            mesh_buy.rig(root=tmp_path, **how)
        assert refused.value.code == code
    assert meshy.sent == []


def test_a_rig_is_animated_with_library_actions_priced_per_action(tmp_path, meshy):
    (tmp_path / "x.glb").write_bytes(GLB)
    mesh_buy.rig(mesh="x.glb", out="x.rigged.glb", root=tmp_path)
    assert quote("mesh.animate", {"actions": [0, 5]},
                 root=str(tmp_path))["price"] == 6.0
    entry = mesh_buy.animate(rig="x.rigged.glb", actions=[0, 5], out="x.moves.glb",
                             root=tmp_path)
    url, payload = meshy.sent[-1]
    assert url == "https://api.meshy.ai/openapi/v1/animations"
    assert payload == {"rig_task_id": "rig-1", "action_ids": [0, 5]}
    assert (tmp_path / "x.moves.glb").read_bytes() == ANIMATED
    assert (entry["credits"], entry["task_id"]) == (6.0, "meshy:anim-1")
    record = provenance.read("x.moves.glb", tmp_path)
    assert record["details"]["animate"] == {"of": "x.rigged.glb", "actions": [0, 5]}


def test_the_library_is_listed_free_for_the_rigs_own_kind(tmp_path, meshy):
    (tmp_path / "dog.glb").write_bytes(GLB)
    mesh_buy.rig(mesh="dog.glb", out="dog.rigged.glb", kind="quadruped",
                 root=tmp_path)
    spent = purchase.spent(tmp_path, "meshy")
    listed = mesh_buy.animate(rig="dog.rigged.glb", root=tmp_path)
    assert listed == {"actions": [{"id": 1055, "name": "Walk", "category": "dog",
                                   "rig": "quadruped"}], "spent": False}
    assert purchase.spent(tmp_path, "meshy") == spent


def test_an_animation_of_what_mesh_rig_never_made_is_refused(tmp_path, meshy):
    (tmp_path / "x.glb").write_bytes(GLB)
    for how, code in (({"rig": "x.glb"}, "fetch.no-reference"),):
        with pytest.raises(PolyweaveError) as refused:
            mesh_buy.animate(actions=[0], out="y.glb", root=tmp_path, **how)
        assert refused.value.code == code
    mesh_buy.rig(mesh="x.glb", out="x.rigged.glb", root=tmp_path)
    with pytest.raises(PolyweaveError) as refused:
        mesh_buy.animate(rig="x.rigged.glb", actions=list(range(11)), out="y.glb",
                         root=tmp_path)
    assert refused.value.code == "fetch.bad-choice"
    assert not any(url.endswith("/animations") for url, _ in meshy.sent)


def test_a_service_that_rigs_nothing_is_refused_by_name(tmp_path, meshy):
    (tmp_path / C.FILENAME).write_text(
        PROJECT.replace("https://api.meshy.ai", "https://api.tripo3d.ai"), "utf-8")
    (tmp_path / "x.glb").write_bytes(GLB)
    with pytest.raises(PolyweaveError) as refused:
        mesh_buy.rig(mesh="x.glb", out="y.glb", root=tmp_path)
    assert refused.value.code == "fetch.bad-choice"
    assert refused.value.allowed == ["meshy"]
    assert meshy.sent == []
