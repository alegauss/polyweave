"""What a paid call would cost, asked before it runs (§PW308)."""

from __future__ import annotations

import pytest

from polyweave.kernel import describe
from polyweave.kernel.errors import PolyweaveError
from polyweave.services import purchase
from polyweave.surface import revision
from polyweave.surface.quote import quote

PROJECT = (
    '[service.ideogram]\nbase = "https://api.ideogram.ai"\n'
    'key_env = "POLYWEAVE_TEST_I"\n'
    'prices = { "4.0" = 0.08, "4.0:QUALITY" = 5.0, "describe" = 0.01, '
    '"edit" = 0.06 }\n\n'
    '[budget.ideogram]\namount = 1.0\nunit = "USD"\nexpires = "2099-12-31"\n'
)


@pytest.fixture
def project(tmp_path):
    (tmp_path / "polyweave.toml").write_text(PROJECT, encoding="utf-8")
    return tmp_path


def test_the_registry_marks_every_operation_that_spends():
    paid = sorted(o["operation"] for o in describe.describe() if o.get("spends"))
    assert paid == [
        "mesh.animate", "mesh.buy", "mesh.rig", "picture.batch", "picture.buy",
        "picture.describe",
        "picture.upscale", "picture.vary", "sound.buy",
        "sound.speak", "style.train", "video.buy", "voice.compare", "voice.design",
        "voice.lines",
    ]


def test_a_call_is_priced_as_the_operation_prices_itself(project):
    plain = quote("picture.buy", {"prompt": "a star"}, root=str(project))
    found = (plain["service"], plain["model"], plain["price"])
    assert found == ("ideogram", "4.0", 0.08)
    assert plain["left"] == 1.0 and plain["after"] == 0.92
    assert plain["affordable"] is True
    assert plain["cheaper"] == "picture.fit"
    dear = quote(
        "mcp__polyweave__picture_buy", {"rendering_speed": "QUALITY"}, root=str(project)
    )
    assert dear["price"] == 5.0 and dear["affordable"] is False
    assert quote("picture.describe", {}, root=str(project))["price"] == 0.01
    assert quote("picture.vary", {}, root=str(project))["price"] == 0.06


PRICED = (
    '[service.meshy]\nbase = "https://api.meshy.ai"\nkey_env = "POLYWEAVE_TEST_M"\n'
    'prices = { "meshy-7.1" = 20, "meshy-7.1:textured" = 30 }\n\n'
    '[service.ideogram]\nbase = "https://api.ideogram.ai"\n'
    'key_env = "POLYWEAVE_TEST_I"\n'
    'prices = { "remix" = 0.06, "remove-background" = 0.01 }\n\n'
    '[service.scenario]\nbase = "https://api.cloud.scenario.com"\n'
    'key_env = "POLYWEAVE_TEST_S"\nprices = { "flux.2-dev-lora:train" = 5.0 }\n\n'
    '[service.voicestudio]\nbase = "http://127.0.0.1:3900"\nadapter = "voicestudio"\n\n'
    '[budget.meshy]\namount = 100\nunit = "credits"\nexpires = "2099-12-31"\n'
)


@pytest.fixture
def priced(tmp_path):
    (tmp_path / "polyweave.toml").write_text(PRICED, encoding="utf-8")
    return str(tmp_path)


def test_a_textured_mesh_is_quoted_at_its_own_row(priced):
    """§PW731: Jogarei was quoted 20 for a mesh the ledger then charged 30."""
    plain = quote("mesh.buy", {"model": "meshy-7.1"}, root=priced)
    painted = quote("mesh.buy", {"model": "meshy-7.1", "texture": True}, root=priced)
    assert (plain["price"], painted["price"]) == (20.0, 30.0)
    assert painted["after"] == 70.0


def test_a_training_run_is_quoted_by_its_kind(priced):
    found = quote("style.train", {"service": "scenario"}, root=priced)
    assert (found["model"], found["price"]) == ("flux.2-dev-lora", 5.0)


def test_a_variation_cut_from_its_background_is_quoted_with_the_cut(priced):
    alone = quote("picture.vary", {"change": "remix", "service": "ideogram",
                                   "transparent": False}, root=priced)
    cut = quote("picture.vary", {"change": "remix", "service": "ideogram",
                                 "transparent": True}, root=priced)
    assert (alone["price"], cut["price"]) == (0.06, 0.07)
    assert (cut["variation"], cut["cut"]) == (0.06, 0.01)


def test_a_line_on_a_free_local_service_is_quoted_at_nothing(priced):
    found = quote("sound.speak", {"text": "Busca.", "service": "voicestudio",
                                  "model": "omnivoice"}, root=priced)
    assert (found["service"], found["price"]) == ("voicestudio", 0.0)


def test_an_operation_quotes_the_price_it_then_spends_with():
    """Each pricer is the function its operation prices through, not a copy."""
    import inspect

    from polyweave.layers.geometry import mesh_buy
    from polyweave.layers.picture import scenario, variation

    describe.load()
    for module, pricer in ((mesh_buy, "_priced("), (scenario, "_train_priced("),
                           (variation, "_vary_priced(")):
        assert inspect.getsource(module).count(pricer) >= 2
    assert {"mesh.buy", "style.train", "picture.vary", "sound.speak",
            "voice.lines", "sound.buy"} <= set(purchase.PRICERS)


def test_a_free_operation_has_no_price(project):
    with pytest.raises(PolyweaveError) as refused:
        quote("picture.fit", {}, root=str(project))
    assert refused.value.code == "fetch.not-paid"
    assert "picture.buy" in refused.value.as_dict()["allowed"]


def test_a_revision_asks_every_paid_call_and_ties_its_spend(project):
    from PIL import Image

    from polyweave.kernel import provenance

    (project / "art").mkdir()
    Image.new("RGBA", (4, 4)).save(project / "art" / "icon.png")
    provenance.write(
        provenance.build("picture", project / "art" / "icon.png", root=project),
        root=project,
    )
    asked = revision.ask("art/icon.png", "warmer", root=str(project))["revision"]
    made = revision.settings(asked, root=str(project))
    assert "mcp__polyweave__picture_buy" in made["permissions"]["ask"]
    assert made["env"] == {"POLYWEAVE_REVISION": asked}
    purchase.append(
        {"service": "ideogram", "credits": 0.08, "revision": asked,
         "artefact": "x.png"},
        root=project,
    )
    closed = revision.close(asked, withdrawn="enough", root=str(project))
    assert closed["spent"] == {"ideogram": 0.08}
