"""Lines voiced on VoiceStudio, a free service on this machine (§PW729).

The server is never reached: the shared transport is replaced, so a test can say what
each request carried and answer it with a real WAV and the server's licence registry.
"""

from __future__ import annotations

import re
import shutil

import pytest

from polyweave.kernel import provenance
from polyweave.kernel.errors import PolyweaveError
from polyweave.layers.sound import sound_buy
from polyweave.services import client, purchase, voicestudio
from polyweave.services import service as S
from test_sound import tone, written

LOCAL = ('[service.voicestudio]\nbase = "http://127.0.0.1:3900"\n'
         'adapter = "voicestudio"\n')
NC = "CC-BY-NC (version unspecified)"
TAKE = "narration/pt_BR/intro.wav"

SCRIPT = """{
 "voice": "profile-7", "model": "omnivoice", "out": "narration/{locale}/{key}.wav",
 "lines": [{"key": "intro", "locale": "pt_BR", "text": "Busca, sem um plugin."}]
}"""

#: What the server's registry says, as GET /models answers it.
MODELS = {"models": [
    {"engines": ["omnivoice", "omnivoice-subprocess"], "license_info": {
        "license": NC, "license_category": "noncommercial"}},
    {"engines": ["voxcpm2"], "license_info": {
        "license": "Apache-2.0", "license_category": "commercial"}},
]}


class Server:
    """VoiceStudio as a test sees it: each form sent, and a WAV for every line."""

    def __init__(self, wav: bytes):
        self.wav, self.sent, self.down = wav, [], False

    def send(self, url, *, method="GET", data=None, headers=None, timeout=0):
        import json

        if self.down:
            raise client.Unreached("connection refused")
        if url.endswith(voicestudio.MODELS):
            return client.Answer(200, json.dumps(MODELS).encode(), {})
        fields = dict(re.findall(rb'name="([^"]+)"\r\n\r\n(.*?)\r\n', data))
        self.sent.append({"url": url, "headers": dict(headers or {}),
                          "timeout": timeout,
                          **{k.decode(): v.decode() for k, v in fields.items()}})
        # A second of work a character, so the pace a plan reads is plain.
        took = str(float(len(fields.get(b"text", b"").decode())))
        return client.Answer(200, self.wav, {"X-Audio-Id": f"take-{len(self.sent)}",
                                             "X-Seed": "4242", "X-Gen-Time": took,
                                             "X-Audio-Duration": "1.0"})


@pytest.fixture
def server(tmp_path, monkeypatch):
    (tmp_path / "polyweave.toml").write_text(LOCAL, encoding="utf-8")
    (tmp_path / "script.json").write_text(SCRIPT, encoding="utf-8")
    fake = Server(written(tmp_path / "t.wav", tone(1.0)).read_bytes())
    monkeypatch.setattr(client, "send", fake.send)
    return fake


def test_a_line_is_voiced_free_with_no_key_and_no_budget(tmp_path, server):
    plan = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert plan["price"] == 0.0 and plan["free"] is True
    assert server.sent == []
    done = sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert [one["out"] for one in done["voiced"]] == ["narration/pt_BR/intro.wav"]
    [sent] = server.sent
    assert sent["url"] == "http://127.0.0.1:3900/generate"
    assert "Authorization" not in sent["headers"]
    assert (sent["text"], sent["profile_id"], sent["engine"], sent["language"]) == (
        "Busca, sem um plugin.", "profile-7", "omnivoice", "pt")
    assert sent["timeout"] == voicestudio.TIMEOUT
    # The WAV landed as it came, since the out asked for a WAV.
    assert (tmp_path / "narration/pt_BR/intro.wav").read_bytes() == server.wav
    [entry] = purchase.read(tmp_path)
    assert (entry["service"], entry["credits"], entry["task_id"]) == (
        "voicestudio", 0.0, "voicestudio:take-1")
    assert purchase.owed(tmp_path) == []


def test_a_take_keeps_its_engine_seed_and_licence_and_a_sold_game_sees_it(
    tmp_path, server
):
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    record = provenance.read(TAKE, tmp_path)
    assert record["engine"]["model"] == "omnivoice"
    assert record["engine"]["licence"] == NC
    assert record["engine"]["commercial"] is False
    assert record["details"]["seed"] == 4242
    assert not provenance.licensed_to_sell(record["engine"])
    said = provenance.credits(root=str(tmp_path))
    assert [one["file"] for one in said["non_commercial"]] == [TAKE]


def test_a_commercial_engine_is_recorded_as_one(tmp_path, server):
    (tmp_path / "script.json").write_text(
        SCRIPT.replace("omnivoice", "voxcpm2"), "utf-8")
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    engine = provenance.read(TAKE, tmp_path)["engine"]
    assert (engine["licence"], engine["commercial"]) == ("Apache-2.0", True)


def test_a_free_plan_says_how_long_its_lines_take_from_earlier_takes(tmp_path, server):
    """§PW735: a free set's cost is time on the GPU, read off the engine's own takes."""
    first = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert first["seconds"] is None and "no earlier take" in first["seconds_why"]
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    record = provenance.read(TAKE, tmp_path)
    assert (record["details"]["gen_seconds"], record["details"]["audio_seconds"]) == (
        21.0, 1.0)
    (tmp_path / "script.json").write_text(SCRIPT.replace(
        '"text": "Busca, sem um plugin."}]',
        '"text": "Busca, sem um plugin."}, '
        '{"key": "next", "locale": "pt_BR", "text": "Outra linha."}]'), "utf-8")
    plan = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [(one["key"], one["seconds"]) for one in plan["voice"]] == [("next", 12.0)]
    assert (plan["seconds"], plan["seconds_from"]) == (12.0, 1)


def test_a_current_take_is_not_voiced_again(tmp_path, server):
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    again = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [one["key"] for one in again["current"]] == ["intro"]
    assert again["voice"] == []


def test_a_setting_the_server_does_not_apply_is_refused_before_anything(
    tmp_path, server
):
    (tmp_path / "script.json").write_text(
        SCRIPT.replace('"model"', '"stability": 0.4, "model"'), "utf-8")
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", root=str(tmp_path))
    assert refused.value.code == "sound.setting-ignored"
    assert "stability" in refused.value.message
    assert refused.value.allowed == ["speed"]
    assert server.sent == []


def test_speed_is_sent_since_the_server_applies_it(tmp_path, server):
    (tmp_path / "script.json").write_text(
        SCRIPT.replace('"model"', '"speed": 0.9, "model"'), "utf-8")
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert server.sent[0]["speed"] == "0.9"


DIRECTED = SCRIPT.replace(
    '"model"', '"seed": 7, "model"').replace(
    '"text": "Busca, sem um plugin."}]',
    '"text": "Busca, sem um plugin."}, {"key": "ask", "locale": "pt_BR", '
    '"text": "Busca o quê?", "seed": 9, "instruct": "rise at the end, a question"}]')


def test_a_seed_and_an_instruction_are_sent_and_kept(tmp_path, server):
    """§PW737: a take's seed and instruction reach /generate and its record, the line's
    own over the file's."""
    (tmp_path / "script.json").write_text(DIRECTED, "utf-8")
    plan = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [one.get("take") for one in plan["voice"]] == [
        {"seed": 7}, {"seed": 9, "instruct": "rise at the end, a question"}]
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    first, second = server.sent
    assert (first["seed"], "instruct" not in first) == ("7", True)
    assert (second["seed"], second["instruct"]) == ("9", "rise at the end, a question")
    record = provenance.read("narration/pt_BR/ask.wav", tmp_path)
    assert record["details"]["take"] == {
        "seed": 9, "instruct": "rise at the end, a question"}
    again = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [one["key"] for one in again["current"]] == ["intro", "ask"]


def test_a_changed_seed_or_instruction_is_voiced_again(tmp_path, server):
    (tmp_path / "script.json").write_text(DIRECTED, "utf-8")
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    (tmp_path / "script.json").write_text(
        DIRECTED.replace('"seed": 7', '"seed": 8').replace(
            "rise at the end", "rise sharply at the end"), "utf-8")
    plan = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [one["key"] for one in plan["voice"]] == ["intro", "ask"]
    assert plan["current"] == []


def test_a_take_with_no_direction_stays_current_beside_the_new_fields(
    tmp_path, server
):
    """A take bought before §PW737 kept no `take`, and still says its line."""
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert "take" not in provenance.read(TAKE, tmp_path)["details"]
    again = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert [one["key"] for one in again["current"]] == ["intro"]


@pytest.mark.parametrize(("field", "value"), [
    ("seed", '"7"'), ("seed", "-1"), ("seed", "true"), ("instruct", '"  "'),
    ("instruct", "3")])
def test_a_bad_seed_or_instruction_is_refused(tmp_path, server, field, value):
    (tmp_path / "script.json").write_text(
        SCRIPT.replace('"model"', f'"{field}": {value}, "model"'), "utf-8")
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", root=str(tmp_path))
    assert refused.value.code == "sound.bad-script"
    assert field in refused.value.message


def test_a_direction_the_service_does_not_take_is_refused_before_anything(tmp_path):
    (tmp_path / "polyweave.toml").write_text(
        '[service.eleven]\nbase = "https://api.elevenlabs.io"\n', encoding="utf-8")
    (tmp_path / "script.json").write_text(
        SCRIPT.replace('"model": "omnivoice", ', '"instruct": "softly", '), "utf-8")
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", root=str(tmp_path))
    assert refused.value.code == "sound.setting-ignored"
    assert "instruct" in refused.value.message and refused.value.allowed == []


def test_an_effect_is_not_bought_from_a_service_that_only_speaks(tmp_path, server):
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.buy(prompt="rain", out="sfx/rain.wav", root=str(tmp_path))
    assert refused.value.code == "fetch.bad-choice"
    assert "elevenlabs" in refused.value.allowed
    assert server.sent == []


def test_an_adapter_polyweave_lacks_is_refused_by_name():
    with pytest.raises(PolyweaveError) as refused:
        S.provider("http://127.0.0.1:3900", "speech", "elevenlabs", "voicestdio")
    assert refused.value.code == "fetch.bad-choice"
    assert refused.value.allowed == ["elevenlabs", "voicestudio"]


def test_a_server_off_this_machine_needs_its_key(tmp_path, server):
    (tmp_path / "polyweave.toml").write_text(
        LOCAL.replace("127.0.0.1", "studio.example"), encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert refused.value.code == "fetch.service-unconfigured"
    assert server.sent == []


@pytest.fixture
def closed(tmp_path, server, monkeypatch):
    """§PW739: the backend closed itself, and a CLI is there to start it again."""
    binary = tmp_path / "voicestudio.exe"
    binary.write_bytes(b"")
    monkeypatch.setenv("VOICESTUDIO_CLI", str(binary))
    monkeypatch.setattr(voicestudio, "WAKE_EVERY", 0.0)
    started = []

    def start(found):
        started.append(found)
        server.down = False

    monkeypatch.setattr(voicestudio, "_started", start)
    server.down = True
    return started


def test_a_closed_backend_is_started_once_and_the_take_goes_through(
    tmp_path, server, closed
):
    done = sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert [one["out"] for one in done["voiced"]] == [TAKE]
    assert closed == [str(tmp_path / "voicestudio.exe")]
    assert len(server.sent) == 1


def test_a_plan_says_the_backend_is_down_and_starts_nothing(tmp_path, server, closed):
    plan = sound_buy.lines(script="script.json", root=str(tmp_path))
    assert plan["backend"] == {"base": "http://127.0.0.1:3900", "up": False}
    assert closed == []
    server.down = False
    assert sound_buy.lines(script="script.json", root=str(tmp_path))["backend"]["up"]


def test_the_project_named_cli_is_the_one_started(tmp_path, server, closed):
    own = tmp_path / "tools" / "vs.exe"
    own.parent.mkdir()
    own.write_bytes(b"")
    (tmp_path / "polyweave.toml").write_text(
        LOCAL + '[paths]\nvoicestudio = "tools/vs.exe"\n', encoding="utf-8")
    sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert closed == [str(own)]


def test_no_cli_keeps_the_refusal_and_names_where_it_looked(
    tmp_path, server, closed, monkeypatch
):
    monkeypatch.delenv("VOICESTUDIO_CLI")
    monkeypatch.setattr(voicestudio.shutil, "which", lambda word: None)
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert refused.value.code == "fetch.service-error"
    assert "voicestudio on PATH found none" in refused.value.message
    assert closed == [] and server.sent == []
    assert purchase.read(tmp_path) == [] and purchase.owed(tmp_path) == []


def test_a_backend_that_never_answers_is_refused_with_how_long_and_its_stage(
    tmp_path, server, closed, monkeypatch
):
    monkeypatch.setattr(voicestudio, "_started", lambda found: closed.append(found))
    monkeypatch.setattr(voicestudio, "WAKE_S", 0.0)
    appdata = tmp_path / "appdata"
    (appdata / "VoiceStudio").mkdir(parents=True)
    (appdata / "VoiceStudio" / "backend.json").write_text(
        '{"stage": "starting", "address": "http://127.0.0.1:3901"}', encoding="utf-8")
    monkeypatch.setenv("APPDATA", str(appdata))
    with pytest.raises(PolyweaveError) as refused:
        sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert "within 0s" in refused.value.message
    assert "'starting'" in refused.value.detail and "3901" in refused.value.detail
    assert len(closed) == 1 and server.sent == []


def test_a_server_off_this_machine_is_never_started(tmp_path):
    woken = []
    adapter = S.Service(
        name="far", media=("speech",), hosts=(), free=True,
        submit=lambda order: None, deliver=lambda *a: None,
        up=lambda base: False, wake=lambda base, root: woken.append(base))
    order = S.Order(service="far", base="https://studio.example", key="k", price=0.0,
                    asked={}, root=tmp_path)
    with pytest.raises(PolyweaveError):
        S.buy(adapter, order)
    assert woken == []
    assert S.on_this_machine("http://localhost:3900")
    assert S.on_this_machine("http://[::1]:3900")
    assert not S.on_this_machine("https://studio.example")


@pytest.mark.skipif(shutil.which("ffmpeg") is None,
                    reason="ffmpeg absent: it writes the take's mp3")
def test_a_wav_answer_is_written_as_the_mp3_the_take_names(tmp_path, server):
    """PW738: VoiceStudio answers WAV; an urdido take is an mp3, transcoded, not a
    KeyError."""
    (tmp_path / "script.json").write_text(
        SCRIPT.replace("{key}.wav", "{key}.mp3"), encoding="utf-8")
    done = sound_buy.lines(script="script.json", spend=True, root=str(tmp_path))
    assert [one["out"] for one in done["voiced"]] == ["narration/pt_BR/intro.mp3"]
    body = (tmp_path / "narration/pt_BR/intro.mp3").read_bytes()
    assert body[:3] == b"ID3" or body[0] == 0xFF


def test_a_take_in_a_format_polyweave_cannot_write_is_refused(tmp_path):
    from pathlib import Path

    with pytest.raises(PolyweaveError) as refused:
        sound_buy._transcoded(b"RIFF", Path("take.aiff"))
    assert refused.value.code == "sound.unknown-format"
