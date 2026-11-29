"""What a frame shows, read by a local model and kept by its bytes (§PW734).

The vision server is stood in for as `test_picture_faults` stands in for it: Ollama's
/api/generate, answered with the JSON the question asks for.
"""

from __future__ import annotations

import json
import shutil
import subprocess

import pytest
from PIL import Image

from polyweave.kernel.errors import PolyweaveError
from polyweave.layers.picture.faults import shows
from polyweave.services import client

PROJECT = '[vision]\nmodel = "qwen2.5vl:7b"\n'

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


@pytest.fixture
def project(tmp_path, monkeypatch):
    (tmp_path / "polyweave.toml").write_text(PROJECT, encoding="utf-8")
    (tmp_path / "art").mkdir()
    Image.new("RGB", (32, 32), (200, 40, 40)).save(tmp_path / "art" / "monster.png")
    Image.new("RGB", (32, 32), (40, 40, 200)).save(tmp_path / "art" / "menu.png")
    asked = []

    def send(url, **how):
        sent = json.loads(how["data"])
        asked.append((url, sent))
        said = ({"shows": "a large red creature looms over the player", "text": ""}
                if len(asked) == 1 else {"shows": "a game menu", "text": "PLAY  -40%"})
        return client.Answer(200, json.dumps({"response": json.dumps(said)}).encode(),
                             {})

    monkeypatch.setattr(client, "send", send)
    return tmp_path, asked


def test_each_picture_is_described_once_and_kept_by_its_bytes(project):
    root, asked = project
    said = shows(["art/monster.png", "art/menu.png"], root=str(root))
    url, sent = asked[0]
    assert url == "http://localhost:11434/api/generate" and sent["images"]
    first, second = said["frames"]
    assert first["picture"] == "art/monster.png"
    assert first["shows"] == "a large red creature looms over the player"
    assert (second["text"], first["cached"]) == ("PLAY  -40%", False)
    again = shows(["art/monster.png"], root=str(root))
    assert len(asked) == 2
    assert again["frames"][0]["cached"] is True
    assert again["frames"][0]["shows"] == first["shows"]


def test_a_vision_server_elsewhere_is_refused_before_anything_is_sent(project):
    root, asked = project
    (root / "polyweave.toml").write_text(
        PROJECT + 'url = "https://api.example.com"\n', encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        shows(["art/monster.png"], root=str(root))
    assert refused.value.code == "picture.vision-not-local"
    assert asked == []


def test_pictures_and_a_video_together_or_a_video_with_no_seconds_is_refused(project):
    root, _ = project
    for how in ({}, {"pictures": ["art/menu.png"], "video": "x.mp4", "seconds": [1]},
                {"video": "x.mp4"}):
        with pytest.raises(PolyweaveError) as refused:
            shows(root=str(root), **how)
        assert refused.value.code == "fetch.missing-field"


@needs_ffmpeg
def test_a_video_is_read_at_the_seconds_asked(project):
    root, asked = project
    subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-f", "lavfi", "-i",
         "color=c=red:s=64x36:d=2:r=10", str(root / "clip.mp4")], check=True)
    said = shows(video="clip.mp4", seconds=[0.5, 1.5], root=str(root))
    assert [(one["video"], one["at"]) for one in said["frames"]] == [
        ("clip.mp4", 0.5), ("clip.mp4", 1.5)]
    # Two frames of one colour are one picture, asked once.
    assert said["frames"][1]["cached"] is True and len(asked) == 1
