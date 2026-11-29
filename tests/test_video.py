"""A teaser cut from captured runs, scored, encoded and measured (§PW429)."""

from __future__ import annotations

import json
import shutil
import wave
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from polyweave.kernel.errors import PolyweaveError
from polyweave.layers.store import video
from polyweave.loop import accept
from polyweave.surface.commands import Quiet

QUIET = Quiet()

needs_ffmpeg = pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg"
)


def _run(
    folder: Path,
    *,
    seconds: float,
    fps: int = 30,
    still: float = 0.0,
    colour=(200, 60, 40),
    audio: bool = False,
) -> Path:
    """A folder as capture.movie writes one: numbered frames, sequence.json, audio.wav.
    The square stands for `still` seconds, then moves across."""
    folder.mkdir(parents=True)
    frames = []
    for n in range(int(seconds * fps)):
        image = Image.new("RGB", (320, 180), (20, 22, 28))
        moving = max(0.0, n / fps - still)
        x = int(20 + moving * 120) % 260
        image.paste(colour, (x, 60, x + 50, 110))
        name = f"{n + 1:04d}.png"
        image.save(folder / name)
        frames.append({"file": name, "tick": n, "sha256": ""})
    if audio:
        _tone(folder / "audio.wav", seconds, 330.0)
    (folder / "sequence.json").write_text(
        json.dumps(
            {
                "format": 1,
                "fps": fps,
                "count": len(frames),
                "dropped": [],
                "audio": audio,
                "frames": frames,
            }
        ),
        encoding="utf-8",
    )
    return folder


def _tone(path: Path, seconds: float, pitch: float) -> None:
    rate = 48000
    t = np.arange(int(seconds * rate)) / rate
    samples = (0.3 * np.sin(2 * np.pi * pitch * t) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples.tobytes())


def _project(tmp_path: Path) -> Path:
    (tmp_path / "polyweave.toml").write_text("", encoding="utf-8")
    return tmp_path


@needs_ffmpeg
def test_two_runs_crossfade_under_music_into_an_mp4_that_measures_what_it_is(tmp_path):
    here = _project(tmp_path)
    _run(here / "caps" / "a", seconds=3, still=1.0)
    _run(here / "caps" / "b", seconds=3, colour=(40, 160, 220), audio=True)
    _tone(here / "theme.wav", 8, 220.0)
    (here / "teaser.cut.toml").write_text(
        '[video]\nout = "store/teaser.mp4"\nsize = [640, 360]\nfps = 30\n'
        'music = "theme.wav"\nclip_audio = true\nfade_out = 0.5\n\n'
        '[[clip]]\nfrom = "caps/a"\nstart = 0.5\nlength = 2.0\n\n'
        '[[clip]]\nfrom = "caps/b"\nstart = 0.0\nlength = 2.0\nfade_in = 0.5\n',
        encoding="utf-8",
    )
    said = video.cut(QUIET, "teaser.cut.toml", root=str(here))
    assert said["file"] == "store/teaser.mp4"
    assert (said["video_width"], said["video_height"]) == (640, 360)
    assert said["video_seconds"] == pytest.approx(3.5, abs=0.1)
    assert said["video_fps"] == pytest.approx(30)
    # the first clip starts half a second in, and its run holds still for a second
    assert said["first_motion"] == pytest.approx(0.5, abs=0.1)
    assert said["audio"] is True
    assert (here / said["sheet"]).is_file()
    record = json.loads((here / "store" / "teaser.mp4.prov.json").read_text("utf-8"))
    assert {one["path"] for one in record["inputs"]} >= {
        "caps/a/sequence.json",
        "caps/b/sequence.json",
        "theme.wav",
    }

    (here / "teaser.accept.toml").write_text(
        'asset = "teaser"\n\n[[predicate]]\nid = "short"\nmeasure = "video_seconds"\n'
        'max = 30\n\n[[predicate]]\nid = "plays-soon"\nmeasure = "first_motion"\n'
        'max = 3\n\n[[predicate]]\nid = "full-hd"\nmeasure = "video_width"\n'
        "min = 1920\n",
        encoding="utf-8",
    )
    checked = accept.checked("teaser.accept.toml", "store/teaser.mp4", root=str(here))
    assert checked["failed"] == ["full-hd"]


@needs_ffmpeg
def test_a_clip_asking_more_than_its_run_holds_is_refused_before_ffmpeg_runs(tmp_path):
    here = _project(tmp_path)
    _run(here / "caps" / "a", seconds=1)
    (here / "t.cut.toml").write_text(
        '[[clip]]\nfrom = "caps/a"\nstart = 0.5\nlength = 1.0\n', encoding="utf-8"
    )
    with pytest.raises(PolyweaveError) as refused:
        video.cut(QUIET, "t.cut.toml", root=str(here))
    assert refused.value.code == "video.short-sequence"


def test_a_cut_is_refused_on_what_it_cannot_hold(tmp_path):
    here = _project(tmp_path)
    _run(here / "caps" / "a", seconds=2)
    for body, code in [
        (
            '[video]\nsize = [1921, 1080]\n[[clip]]\nfrom = "caps/a"\nlength = 1\n',
            "video.bad-cut",
        ),
        (
            '[video]\nspeed = 2\n[[clip]]\nfrom = "caps/a"\nlength = 1\n',
            "video.bad-cut",
        ),
        ('[[clip]]\nfrom = "caps/a"\nlength = 1\nfade_in = 0.5\n', "video.bad-cut"),
        ('[[clip]]\nfrom = "caps/none"\nlength = 1\n', "video.no-sequence"),
        ("[video]\nfps = 30\n", "video.bad-cut"),
    ]:
        (here / "t.cut.toml").write_text(body, encoding="utf-8")
        with pytest.raises(PolyweaveError) as refused:
            video.read(here / "t.cut.toml", here)
        assert refused.value.code == code, body


@needs_ffmpeg
def test_a_still_is_held_and_moved_and_a_video_file_is_cut_in(tmp_path):
    """§PW671: Dumont held its cards and cut its B-roll with ffmpeg calls of its own."""
    import subprocess

    here = _project(tmp_path)
    card = Image.new("RGB", (640, 360), (30, 30, 36))
    card.paste((230, 200, 40), (80, 80, 560, 280))
    card.save(here / "card.png")
    _run(here / "caps" / "a", seconds=2, still=0.0)
    subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-y", "-framerate", "30", "-i",
         str(here / "caps" / "a" / "%04d.png"), "-pix_fmt", "yuv420p",
         str(here / "broll.mp4")], check=True)
    (here / "story.cut.toml").write_text(
        '[video]\nsize = [640, 360]\nfps = 30\n\n'
        '[[clip]]\nstill = "card.png"\nlength = 1.0\n\n'
        '[[clip]]\nstill = "card.png"\nlength = 1.0\n'
        'motion = { zoom = [1.0, 1.3], pan = "left" }\n\n'
        '[[clip]]\nvideo = "broll.mp4"\nstart = 0.5\nlength = 1.0\nfade_in = 0.25\n',
        encoding="utf-8",
    )
    said = video.cut(QUIET, "story.cut.toml", root=str(here))
    assert said["video_seconds"] == pytest.approx(2.75, abs=0.1)
    # The held card does not move; the zoom does, from its first second on.
    assert said["first_motion"] == pytest.approx(1.0, abs=0.15)
    record = json.loads((here / "story.mp4.prov.json").read_text("utf-8"))
    assert {one["role"] for one in record["inputs"]} == {"still", "video"}


def test_a_file_clip_is_refused_on_what_it_cannot_hold(tmp_path):
    here = _project(tmp_path)
    Image.new("RGB", (64, 36)).save(here / "card.png")
    for body in (
        '[[clip]]\nstill = "card.png"\nfrom = "caps/a"\nlength = 1\n',
        '[[clip]]\nstill = "card.png"\nlength = 1\nmotion = { zoom = [0.5, 1.0] }\n',
        '[[clip]]\nstill = "card.png"\nlength = 1\nmotion = { pan = "sideways" }\n',
    ):
        (here / "t.cut.toml").write_text(body, encoding="utf-8")
        with pytest.raises(PolyweaveError) as refused:
            video.read(here / "t.cut.toml", here)
        assert refused.value.code == "video.bad-cut", body
    (here / "t.cut.toml").write_text('[[clip]]\nstill = "gone.png"\nlength = 1\n',
                                     encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        video.read(here / "t.cut.toml", here)
    assert refused.value.code == "video.no-source"


@needs_ffmpeg
def test_each_language_is_a_track_of_its_voices_over_the_music_with_subtitles(tmp_path):
    """§PW671: Dumont laid each language's narration over a looped bed by hand."""
    here = _project(tmp_path)
    Image.new("RGB", (640, 360), (30, 30, 36)).save(here / "card.png")
    _tone(here / "bed.wav", 1.0, 110.0)
    _tone(here / "en.wav", 0.8, 440.0)
    _tone(here / "pt.wav", 0.8, 550.0)
    (here / "en.srt").write_text(
        "1\n00:00:00,500 --> 00:00:01,500\nWelcome\n", encoding="utf-8")
    (here / "story.cut.toml").write_text(
        '[video]\nsize = [640, 360]\nfps = 30\nmusic = "bed.wav"\nmusic_loop = true\n'
        "music_gain = -12\n\n"
        '[[clip]]\nstill = "card.png"\nlength = 2.5\n\n'
        '[[track]]\nlanguage = "eng"\n\n[[track]]\nlanguage = "por"\n\n'
        '[[voice]]\nfile = "en.wav"\nat = 0.5\ntrack = "eng"\n\n'
        '[[voice]]\nfile = "pt.wav"\nat = 0.5\ntrack = "por"\n\n'
        '[[subtitles]]\nfile = "en.srt"\nlanguage = "eng"\n',
        encoding="utf-8",
    )
    said = video.cut(QUIET, "story.cut.toml", root=str(here))
    assert said["tracks"] == ["eng", "por"]
    assert (said["audio_tracks"], said["subtitle_tracks"]) == (2, 1)
    # The one-second bed loops under the whole cut.
    assert said["video_seconds"] == pytest.approx(2.5, abs=0.1)
    record = json.loads((here / "story.mp4.prov.json").read_text("utf-8"))
    assert {"voice", "subtitles", "music"} <= {one["role"] for one in record["inputs"]}


def test_a_voice_on_no_declared_track_is_refused(tmp_path):
    here = _project(tmp_path)
    Image.new("RGB", (64, 36)).save(here / "card.png")
    _tone(here / "en.wav", 0.5, 440.0)
    (here / "t.cut.toml").write_text(
        '[[clip]]\nstill = "card.png"\nlength = 1\n\n'
        '[[voice]]\nfile = "en.wav"\nat = 0\ntrack = "eng"\n', encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        video.read(here / "t.cut.toml", here)
    assert refused.value.code == "video.bad-cut"
    assert "no [[track]] declares" in refused.value.message


# -- a clip named by its stock id (§PW675) -------------------------------------------


@pytest.fixture
def stocked(tmp_path, monkeypatch):
    import io

    from polyweave.services import client

    here = _project(tmp_path)
    monkeypatch.setenv("PIXABAY_API_KEY", "px-key")
    hits = {"hits": [{"id": 4242, "pageURL": "https://pixabay.com/photos/4242/",
                      "user": "Ana", "user_id": 1, "tags": "trail",
                      "largeImageURL": "https://cdn.pixabay.com/4242.jpg"}]}
    calls = []

    def send(url, **_):
        calls.append(url)
        return client.Answer(200, json.dumps(hits).encode(), {})

    held = io.BytesIO()
    Image.new("RGB", (64, 36), (40, 90, 60)).save(held, "JPEG")
    monkeypatch.setattr(client, "send", send)
    monkeypatch.setattr(client, "download", lambda link: held.getvalue())
    return here, hits, calls


def test_a_stock_clip_is_fetched_once_and_reused_by_its_id(stocked):
    """§PW675: a cut named paths an earlier fetch wrote, so a checkout could not
    rebuild it."""
    here, _, calls = stocked
    (here / "t.cut.toml").write_text(
        '[[clip]]\nstock = { service = "pixabay", id = 4242, kind = "picture" }\n'
        "length = 1\n", encoding="utf-8")
    cut = video.read(here / "t.cut.toml", here)
    assert cut["clips"][0]["kind"] == "still"
    assert (here / "stock" / "pixabay-4242.jpg").is_file()
    asked = len(calls)
    # The kept search goes too, so only the copy on disk can answer the second read.
    from polyweave.kernel.config import load

    shutil.rmtree(load(here).path("paths.work") / "stock", ignore_errors=True)
    video.read(here / "t.cut.toml", here)
    assert len(calls) == asked


def test_a_stock_clip_the_service_removed_is_refused_by_name(stocked):
    here, hits, _ = stocked
    hits["hits"] = []
    (here / "t.cut.toml").write_text(
        '[[clip]]\nstock = { service = "pixabay", id = 9, kind = "picture" }\n'
        "length = 1\n", encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        video.read(here / "t.cut.toml", here)
    assert refused.value.code == "stock.gone"


# -- an encoded video held to a platform's bars (§PW697) -------------------------------


def _short(where: Path, *, sound: bool = True) -> Path:
    """Two seconds of moving picture, a cut to one second held still, and a tone."""
    import subprocess

    graph = ("testsrc=size=160x90:rate=10:duration=2[a];"
             "color=c=red:size=160x90:rate=10:duration=1[b];"
             "[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]")
    command = [shutil.which("ffmpeg"), "-v", "error", "-y", "-filter_complex", graph]
    if sound:
        command += ["-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                    "-map", "[v]", "-map", "0:a", "-c:a", "aac"]
    else:
        command += ["-map", "[v]"]
    subprocess.run([*command, str(where)], check=True)
    return where


@needs_ffmpeg
def test_an_encoded_video_answers_its_sound_its_still_end_and_its_longest_shot(
    tmp_path,
):
    said = video.measured(_short(tmp_path / "short.mp4"))
    assert said["video_frozen_end"] == pytest.approx(0.9, abs=0.15)
    assert said["video_longest_frozen"] == pytest.approx(0.9, abs=0.15)
    assert said["video_longest_shot"] == pytest.approx(2.0, abs=0.15)
    assert -40 < said["video_loudness"] < 0
    assert said["video_true_peak"] <= 0.5
    assert said["video_audio_gap"] < 0.1


@needs_ffmpeg
def test_a_spec_bounds_a_short_and_a_silent_one_is_refused_its_loudness(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    (here / "short.accept.toml").write_text(
        'asset = "short"\n\n[[predicate]]\nid = "loops"\nmeasure = "video_frozen_end"\n'
        'max = 0.5\n\n[[predicate]]\nid = "cut-often"\nmeasure = "video_longest_shot"\n'
        "max = 3\n",
        encoding="utf-8",
    )
    checked = accept.checked("short.accept.toml", "short.mp4", root=str(here))
    assert checked["failed"] == ["loops"]
    _short(here / "mute.mp4", sound=False)
    (here / "mute.accept.toml").write_text(
        'asset = "mute"\n\n[[predicate]]\nid = "loud"\nmeasure = "video_loudness"\n'
        "min = -15\n",
        encoding="utf-8",
    )
    with pytest.raises(PolyweaveError) as refused:
        accept.checked("mute.accept.toml", "mute.mp4", root=str(here))
    assert refused.value.code == "video.no-audio"


@needs_ffmpeg
def test_each_language_track_is_held_on_its_own_and_the_one_that_misses_is_named(
    tmp_path,
):
    import subprocess

    here = _project(tmp_path)
    subprocess.run([
        shutil.which("ffmpeg"), "-v", "error", "-y",
        "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10:duration=2",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=2,volume=-30dB",
        "-map", "0:v", "-map", "1:a", "-map", "2:a", "-c:a", "aac", "-pix_fmt",
        "yuv420p", "-metadata:s:a:0", "language=eng", "-metadata:s:a:1",
        "language=por", str(here / "two.mp4")], check=True)
    said = video.measured(here / "two.mp4")
    eng, por = said["audio_streams"]
    assert (eng["language"], por["language"]) == ("eng", "por")
    assert por["video_loudness"] < eng["video_loudness"] - 20
    (here / "two.accept.toml").write_text(
        'asset = "two"\n\n[[predicate]]\nid = "loud"\nmeasure = "video_loudness"\n'
        "min = -30\n",
        encoding="utf-8",
    )
    checked = accept.checked("two.accept.toml", "two.mp4", root=str(here))
    assert checked["failed"] == ["loud"]
    [result] = [one for one in checked["predicates"] if one["id"] == "loud"]
    assert "(por)" in result["of"]


# -- one report bound to an exported video's bytes (§PW707) ----------------------------


@needs_ffmpeg
def test_an_exported_video_is_measured_in_one_report_bound_to_its_hash(tmp_path):
    from polyweave.kernel import provenance

    here = _project(tmp_path)
    _short(here / "short.mp4")
    said = video.measure("short.mp4", opening=1.0, root=str(here))
    assert said["sha256"] == provenance.sha256_of(here / "short.mp4")[0]
    assert {one["kind"] for one in said["streams"]} == {"video", "audio"}
    assert said["video_frozen_end"] == pytest.approx(0.9, abs=0.15)
    assert said["frozen"][-1][1] == pytest.approx(3.0, abs=0.15)
    assert said["sha256"][:12] in said["first_frame"]
    assert (here / said["first_frame"]).is_file()
    times = said["opening"]["frame_times"]
    assert times[0] == pytest.approx(0.0, abs=0.05) and len(times) >= 9


@needs_ffmpeg
def test_a_video_that_changes_while_it_is_measured_is_refused(tmp_path, monkeypatch):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    real = video.measured

    def rewritten(path):
        found = real(path)
        _short(here / "short.mp4", sound=False)
        return found

    monkeypatch.setattr(video, "measured", rewritten)
    with pytest.raises(PolyweaveError) as refused:
        video.measure("short.mp4", root=str(here))
    assert refused.value.code == "video.changed"


@needs_ffmpeg
def test_a_frozen_page_inside_a_recording_is_its_longest_pause(tmp_path):
    """§PW707: a moving clip, then a page held still, then moving again."""
    import subprocess

    here = _project(tmp_path)
    graph = ("testsrc=size=160x90:rate=10:duration=1[a];"
             "color=c=white:size=160x90:rate=10:duration=2[b];"
             "testsrc=size=160x90:rate=10:duration=1[c];"
             "[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]")
    subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-y", "-filter_complex",
                    graph, "-map", "[v]", str(here / "rec.mp4")], check=True)
    said = video.pauses("rec.mp4", [{"name": "admin", "start": 0, "end": 4,
                                     "source_start": 10}],
                        max_seconds=1.5, root=str(here))
    [clip] = said["clips"]
    assert clip["longest"] == pytest.approx(2.0, abs=0.25)
    assert clip["cut"][0] == pytest.approx(1.0, abs=0.15)
    assert clip["source"][0] == pytest.approx(11.0, abs=0.15)
    assert clip["within"] is False and said["passed"] is False
    held = video.pauses("rec.mp4", [{"start": 0, "end": 4, "holds": [[0.8, 3.2]]}],
                        max_seconds=1.5, root=str(here))
    assert held["clips"][0]["within"] is True
    with pytest.raises(PolyweaveError) as refused:
        video.pauses("rec.mp4", [{"start": 3, "end": 1}], root=str(here))
    assert refused.value.code == "video.bad-cut"


# -- one still per beat, labelled (§PW708) --------------------------------------------


@needs_ffmpeg
def test_a_review_sheet_holds_each_beat_at_its_exact_time_with_its_labels(tmp_path):
    from polyweave.layers.store.sheet import sheet

    here = _project(tmp_path)
    _short(here / "short.mp4")
    Image.new("RGB", (32, 18), (10, 200, 10)).save(here / "card.png")
    said = sheet([
        {"source": "short.mp4", "at": 2.5, "label": "Red <hold>",
         "words": "o Git não aguentou", "tags": {"person": "Linus"}},
        {"source": "card.png", "label": "card", "kind": "output"},
        {"source": "short.mp4", "at": 99.0, "label": "past the end"},
    ], "review/sheet", title="Scion", root=str(here))
    assert said["samples"] == 3 and said["missing"] == [3]
    with Image.open(here / "review" / "sheet" / "001.png") as red:
        r, g, b = red.convert("RGB").getpixel((80, 45))
    assert r > 200 and g < 60
    assert said["stills"][1] == "002.png"
    page = (here / "review" / "sheet" / "index.html").read_text(encoding="utf-8")
    assert "Red &lt;hold&gt;" in page and "o Git não aguentou" in page
    assert 'class="output"' in page and "no frame at this time" in page
    rows = json.loads((here / "review" / "sheet" / "sheet.json").read_text("utf-8"))
    assert rows[0]["tags"] == {"person": "Linus"} and rows[1]["kind"] == "output"


def test_a_sample_with_no_source_is_refused(tmp_path):
    from polyweave.layers.store.sheet import sheet

    here = _project(tmp_path)
    with pytest.raises(PolyweaveError) as refused:
        sheet([{"source": "none.mp4", "at": 1}], "review/x", root=str(here))
    assert refused.value.code == "video.bad-sheet"


# -- every finding of a cut at once, before anything renders (§PW712) ------------------


@needs_ffmpeg
def test_a_preflight_names_every_independent_finding_and_renders_nothing(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    (here / "story.cut.toml").write_text(
        '[video]\nsize = [320, 180]\nmusic = "missing.ogg"\n\n'
        '[[clip]]\nvideo = "short.mp4"\nstart = 2.0\nlength = 5.0\n\n'
        '[[clip]]\nstill = "nowhere.png"\nlength = 1.0\n\n'
        '[[clip]]\nstock = { service = "pixabay", id = 42 }\nlength = 1.0\n\n'
        '[[clip]]\nvideo = "short.mp4"\nstart = 0.0\nlength = 1.0\n',
        encoding="utf-8")
    said = video.check("story.cut.toml", root=str(here))
    assert said["passed"] is False
    where = [one["at"] for one in said["findings"]]
    assert where == ["video", "clip[1]", "clip[2]", "clip[3]"]
    assert said["findings"][3]["code"] == "video.unfetched"
    assert not list(here.glob("stock/*"))
    assert not (here / "story.mp4").exists()


@needs_ffmpeg
def test_a_sound_cut_passes_its_preflight(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    (here / "ok.cut.toml").write_text(
        '[video]\nsize = [320, 180]\n\n[[clip]]\nvideo = "short.mp4"\nstart = 0.0\n'
        "length = 2.0\n", encoding="utf-8")
    said = video.check("ok.cut.toml", root=str(here))
    assert said["passed"] is True and said["seconds"] == 2.0


@needs_ffmpeg
def test_a_source_reused_past_its_declared_limits_is_named_with_its_clips(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    (here / "alias.mp4").write_bytes((here / "short.mp4").read_bytes())
    cut = ('[video]\nsize = [320, 180]\n\n'
           '[repetition]\nmax_overlap = 0.5\nmin_gap = 5\nadjacent = false\n\n'
           '[[clip]]\nvideo = "short.mp4"\nstart = 0.0\nlength = 2.0\n\n'
           '[[clip]]\nvideo = "alias.mp4"\nstart = 1.0\nlength = 2.0\n')
    (here / "rep.cut.toml").write_text(cut, encoding="utf-8")
    said = video.check("rep.cut.toml", root=str(here))
    repeated = [one for one in said["findings"] if one["code"] == "video.repeated"]
    messages = " ".join(one["message"] for one in repeated)
    assert "same 1s" in messages and "back to back" in messages
    assert "under min_gap" in messages
    (here / "rep.cut.toml").write_text(
        cut.replace("adjacent = false\n", 'adjacent = false\nexceptions = '
                    '[{ source = "short.mp4", why = "a continuous tutorial" }]\n'),
        encoding="utf-8")
    assert video.check("rep.cut.toml", root=str(here))["passed"] is True


# -- one interval of a cut, for a review (§PW713) -------------------------------------


@needs_ffmpeg
def test_a_review_renders_only_the_interval_from_the_cut_s_own_graph(tmp_path):
    import subprocess

    here = _project(tmp_path)
    Image.new("RGB", (64, 36), (220, 30, 30)).save(here / "red.png")
    Image.new("RGB", (64, 36), (30, 30, 220)).save(here / "blue.png")
    (here / "two.cut.toml").write_text(
        '[video]\nsize = [64, 36]\nfps = 10\n\n[[clip]]\nstill = "red.png"\n'
        'length = 2.0\n\n[[clip]]\nstill = "blue.png"\nlength = 2.0\n',
        encoding="utf-8")
    said = video.cut(QUIET, "two.cut.toml", interval=[1.5, 2.5], root=str(here))
    assert said["file"] == "two.preview-1.5-2.5.mp4"
    assert said["interval"] == {"asked": [1.5, 2.5], "rendered": [1.5, 2.5],
                                "offset": 1.5}
    assert said["video_seconds"] == pytest.approx(1.0, abs=0.15)

    def colour(at):
        raw = subprocess.run(
            [shutil.which("ffmpeg"), "-v", "error", "-ss", f"{at}", "-i",
             str(here / said["file"]), "-frames:v", "1", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return raw[0], raw[2]

    first, last = colour(0.1), colour(0.9)
    assert first[0] > first[1] and last[1] > last[0]
    widened = video.cut(QUIET, "two.cut.toml", interval=[1.5, 2.5], context=1.0,
                        root=str(here))
    assert widened["interval"]["rendered"] == [0.5, 3.5]
    with pytest.raises(PolyweaveError) as refused:
        video.cut(QUIET, "two.cut.toml", interval=[3.0, 9.0], root=str(here))
    assert refused.value.code == "video.bad-cut"


@needs_ffmpeg
def test_a_review_is_named_by_the_clip_it_shows(tmp_path):
    here = _project(tmp_path)
    Image.new("RGB", (64, 36), (220, 30, 30)).save(here / "red.png")
    Image.new("RGB", (64, 36), (30, 30, 220)).save(here / "blue.png")
    (here / "two.cut.toml").write_text(
        '[video]\nsize = [64, 36]\nfps = 10\n\n[[clip]]\nstill = "red.png"\n'
        'length = 2.0\n\n[[clip]]\nstill = "blue.png"\nlength = 2.0\n',
        encoding="utf-8")
    said = video.cut(QUIET, "two.cut.toml", around="clip[2]", context=0.5,
                     root=str(here))
    assert said["interval"]["asked"] == [2.0, 4.0]
    assert said["interval"]["rendered"] == [1.5, 4.0]
    with pytest.raises(PolyweaveError) as refused:
        video.cut(QUIET, "two.cut.toml", around="voice[1]", root=str(here))
    assert refused.value.code == "video.bad-cut"


# -- fetched media held to the ranges a person accepted (§PW714) ----------------------


def _library(here: Path, body: str) -> Path:
    """A library for short.mp4 with `body` appended as its ranges."""
    from polyweave.layers.store import library

    library.library("media.library.toml", add="short.mp4", root=str(here))
    where = here / "media.library.toml"
    text = where.read_text(encoding="utf-8").replace(
        'rights = "unreviewed"', 'rights = "cleared"\nrights_by = "Ana"')
    where.write_text(text + body, encoding="utf-8")
    return where


_ACCEPTED = ('\n[[source.range]]\nstart = 0.0\nend = 2.0\nverdict = "accepted"\n'
             'reason = "the test card, sharp"\nby = "Ana"\non = 2026-11-23\n')
_REJECTED = ('\n[[source.range]]\nstart = 2.0\nend = 3.0\nverdict = "rejected"\n'
             'reason = "a red frame, nothing in it"\nby = "Ana"\non = 2026-11-23\n')


@needs_ffmpeg
def test_a_file_is_added_unreviewed_and_added_again_answers_its_decisions(tmp_path):
    from polyweave.layers.store import library

    here = _project(tmp_path)
    _short(here / "short.mp4")
    said = library.library("media.library.toml", add="short.mp4", root=str(here))
    assert said["added"]["rights"] == "unreviewed"
    assert said["sources"][0]["usable"] is False
    _library(here, _ACCEPTED + _REJECTED)
    again = library.library("media.library.toml", add="short.mp4", root=str(here))
    assert "added" not in again
    assert again["held"]["rejected"][0]["reason"] == "a red frame, nothing in it"
    assert again["held"]["usable"] is True
    assert (here / "media.library.toml").read_text(encoding="utf-8").count(
        "[[source]]") == 1


@needs_ffmpeg
def test_a_range_nobody_decided_is_refused(tmp_path):
    from polyweave.layers.store import library

    here = _project(tmp_path)
    _short(here / "short.mp4")
    _library(here, '\n[[source.range]]\nstart = 0.0\nend = 1.0\nverdict = "accepted"\n')
    with pytest.raises(PolyweaveError) as raised:
        library.library("media.library.toml", root=str(here))
    assert raised.value.code == "video.bad-library"


@needs_ffmpeg
def test_a_cut_shows_only_accepted_ranges_and_names_who_accepted_them(tmp_path):
    from polyweave.kernel import provenance

    here = _project(tmp_path)
    _short(here / "short.mp4")
    _library(here, _ACCEPTED + _REJECTED)
    head = '[video]\nsize = [320, 180]\nlibrary = "media.library.toml"\n\n'
    (here / "ok.cut.toml").write_text(
        head + '[[clip]]\nvideo = "short.mp4"\nstart = 0.5\nlength = 1.0\n',
        encoding="utf-8")
    said = video.cut(QUIET, "ok.cut.toml", root=str(here))
    record = provenance.read(said["file"], root=str(here))
    assert record["params"]["approved"][0]["by"] == "Ana"
    assert record["params"]["approved"][0]["range"] == [0.0, 2.0]
    (here / "bad.cut.toml").write_text(
        head + '[[clip]]\nvideo = "short.mp4"\nstart = 1.5\nlength = 1.0\n\n'
        '[[clip]]\nvideo = "short.mp4"\nstart = 0.0\nlength = 1.0\n',
        encoding="utf-8")
    with pytest.raises(PolyweaveError) as raised:
        video.cut(QUIET, "bad.cut.toml", root=str(here))
    assert raised.value.code == "video.unapproved"
    assert "rejected" in raised.value.message
    found = video.check("bad.cut.toml", root=str(here))
    assert [one["at"] for one in found["findings"]] == ["clip[1]"]


@needs_ffmpeg
def test_a_changed_or_uncatalogued_file_is_refused_by_a_cut(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    _library(here, _ACCEPTED)
    (here / "other.mp4").write_bytes((here / "short.mp4").read_bytes())
    (here / "x.cut.toml").write_text(
        '[video]\nsize = [320, 180]\nlibrary = "media.library.toml"\n\n'
        '[[clip]]\nvideo = "other.mp4"\nstart = 0.0\nlength = 1.0\n\n'
        '[[clip]]\nvideo = "short.mp4"\nstart = 0.0\nlength = 1.0\n',
        encoding="utf-8")
    with (here / "short.mp4").open("ab") as grown:
        grown.write(b"\0")
    found = video.check("x.cut.toml", root=str(here))
    codes = {one["at"]: one["code"] for one in found["findings"]}
    assert codes == {"clip[1]": "video.unapproved",
                     "clip[2]": "video.library-changed"}

# -- a cut says where it got to while it runs (§PW715) ---------------------------------


class _Heard:
    """A report that keeps what it was told, in order."""

    def __init__(self):
        self.said = []

    def stage(self, stage, *, progress=None, note=None):
        self.said.append(("stage", stage, progress, note))

    def progress(self, value, *, note=None):
        self.said.append(("progress", None, value, note))

    def note(self, text):
        self.said.append(("note", None, None, text))


@needs_ffmpeg
def test_a_cut_reports_its_stages_and_how_much_it_has_encoded(tmp_path):
    here = _project(tmp_path)
    _short(here / "short.mp4")
    (here / "ok.cut.toml").write_text(
        '[video]\nsize = [320, 180]\n\n[[clip]]\nvideo = "short.mp4"\nstart = 0.0\n'
        "length = 3.0\n", encoding="utf-8")
    heard = _Heard()
    video.cut(heard, "ok.cut.toml", root=str(here))
    stages = [one[1] for one in heard.said if one[0] == "stage"]
    assert stages == ["building", "rendering"]
    fractions = [one[2] for one in heard.said if one[0] == "progress"]
    assert fractions == sorted(fractions) and fractions[-1] == 1.0
    assert any("encoded" in (one[3] or "") for one in heard.said)
    assert "measuring" in heard.said[-1][3]


def test_progress_prints_one_flushed_json_line_a_stage(capsys):
    import json as _json

    from polyweave.surface.commands import Spoken

    told = Spoken()
    told.stage("rendering", progress=0.0, note="encoding 3s")
    told.progress(0.5, note="encoded 1.5s of 3s")
    lines = [_json.loads(one) for one in capsys.readouterr().err.splitlines()]
    assert [one["stage"] for one in lines] == ["rendering", "rendering"]
    assert lines[1]["progress"] == 0.5 and "elapsed_s" in lines[1]


def test_a_failed_job_keeps_the_stage_it_reached(tmp_path):
    from polyweave.kernel.jobs.report import Report

    state = {"job": "j1", "kind": "capture", "started_ts": 0.0, "stage": "queued"}
    report = Report(tmp_path / "j1.json", state)
    report.stage("rendering", progress=0.4)
    report.finish("failed", error={"code": "video.encode-failed"})
    assert state["stage"] == "failed" and state["last_stage"] == "rendering"

# -- a narration's claims, their evidence and who reviewed them (§PW716) ---------------


def _narrated(here: Path) -> None:
    """A cut speaking one voice line at 4s, whose words are timed."""
    from polyweave.kernel import provenance

    _tone(here / "line.wav", 2.0, 220.0)
    (here / "line.wav.words.json").write_text(json.dumps({
        "sha256": provenance.sha256_of(here / "line.wav")[0],
        "words": [{"word": "Gutenberg", "start": 0.2, "end": 0.7},
                  {"word": "shipped", "start": 0.7, "end": 1.0},
                  {"word": "in", "start": 1.0, "end": 1.1},
                  {"word": "WordPress", "start": 1.1, "end": 1.5},
                  {"word": "5.0", "start": 1.5, "end": 1.9}]}), encoding="utf-8")
    (here / "story.cut.toml").write_text(
        '[[clip]]\nstill = "card.png"\nlength = 8.0\n\n'
        '[[voice]]\nfile = "line.wav"\nat = 4.0\n', encoding="utf-8")


_CLAIM = ('[[claim]]\nid = "launch"\nsays = "Gutenberg shipped in WordPress 5.0"\n'
          'kind = "fact"\nvoice = 1\nwords = "WordPress 5.0"\n'
          'source = "https://wordpress.org/news/2018/12/bebo/"\n'
          'excerpt = "WordPress 5.0, the block editor"\nhappened_on = 2018-12-06\n'
          'retrieved_on = 2026-11-20\n')


def test_a_claim_is_placed_on_its_words_and_approved_only_by_its_fingerprint(tmp_path):
    from polyweave.layers.store import claims

    here = _project(tmp_path)
    _narrated(here)
    (here / "story.claims.toml").write_text(_CLAIM, encoding="utf-8")
    said = claims.claims("story.claims.toml", cut="story.cut.toml", out="review.md",
                         root=str(here))
    row = said["claims"][0]
    assert row["status"] == "unreviewed" and row["at"] == pytest.approx(5.1)
    assert said["passed"] is False and said["citations"] == []
    assert row["fingerprint"] in (here / "review.md").read_text(encoding="utf-8")
    (here / "story.claims.toml").write_text(
        _CLAIM + f'\n[claim.review]\nby = "Ana"\non = 2026-11-21\nverdict = "approved"'
        f'\nfingerprint = "{row["fingerprint"]}"\n', encoding="utf-8")
    approved = claims.claims("story.claims.toml", cut="story.cut.toml", root=str(here))
    assert approved["passed"] is True
    assert approved["citations"] == [
        "https://wordpress.org/news/2018/12/bebo/ (2026-11-20)"]
    _tone(here / "line.wav", 2.0, 330.0)  # the narration is spoken again
    stale = claims.claims("story.claims.toml", cut="story.cut.toml", root=str(here))
    assert stale["claims"][0]["status"] == "stale"


def test_a_statistic_past_its_deadline_expires_and_footage_needs_its_own_date(tmp_path):
    from polyweave.layers.store import claims

    here = _project(tmp_path)
    _narrated(here)
    (here / "story.claims.toml").write_text(
        '[[claim]]\nid = "share"\nsays = "43% of the web"\nkind = "statistic"\n'
        'voice = 1\nnote = "W3Techs, read by hand"\npublished_on = 2024-01-01\n'
        'review_by = 2025-01-01\n\n'
        '[[claim]]\nid = "missing"\nsays = "the editor"\nkind = "fact"\nvoice = 1\n'
        'words = "block editor"\nnote = "seen"\nhappened_on = 2018-12-06\n',
        encoding="utf-8")
    said = claims.claims("story.claims.toml", cut="story.cut.toml", root=str(here))
    assert {r["id"]: r["status"] for r in said["claims"]} == {
        "share": "expired", "missing": "unanchored"}
    (here / "f.claims.toml").write_text(
        '[[claim]]\nid = "demo"\nsays = "the 2018 launch"\nkind = "footage"\n'
        'clip = 1\nnote = "a 2021 demonstration"\nhappened_on = 2018-12-06\n',
        encoding="utf-8")
    with pytest.raises(PolyweaveError) as raised:
        claims.claims("f.claims.toml", root=str(here))
    assert raised.value.code == "video.bad-claims"
    assert "published_on" in raised.value.message


def test_a_description_keeps_cited_sources_whole(tmp_path):
    from polyweave.kernel import provenance
    from polyweave.layers.store import description

    here = _project(tmp_path)
    (here / "a.png").write_bytes(b"x")
    provenance.write(provenance.build(
        "fetch", here / "a.png", engine={"name": "pixabay"},
        extra={"licence": "Pixabay"}, root=here), root=here)
    cited = "https://wordpress.org/news/2018/12/bebo/ (2018-12-06)"
    said = description.description(["a.png"], cited=[cited], root=str(here))
    assert f"Sources:\n{cited}" in said["text"]

# -- a review window rendered from the clips it needs (§PW725) -------------------------


def _frame(path: Path, at: float) -> np.ndarray:
    import subprocess

    raw = subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-ss", f"{at:.3f}", "-i", str(path),
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).astype(float)


def _loudness(path: Path, at: float, seconds: float) -> float:
    import subprocess

    raw = subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-ss", f"{at:.3f}", "-t",
         f"{seconds:.3f}", "-i", str(path), "-vn", "-ac", "1", "-ar", "8000", "-f",
         "s16le", "-"], capture_output=True, check=True).stdout
    samples = np.frombuffer(raw, dtype=np.int16).astype(float)
    return float(np.sqrt(np.mean(samples ** 2))) if samples.size else 0.0


@needs_ffmpeg
def test_a_late_window_is_cut_from_its_own_clips_and_matches_the_whole(tmp_path):
    here = _project(tmp_path)
    Image.new("RGB", (64, 36), (220, 30, 30)).save(here / "red.png")
    Image.new("RGB", (64, 36), (30, 30, 220)).save(here / "blue.png")
    Image.new("RGB", (64, 36), (30, 200, 60)).save(here / "green.png")
    _short(here / "short.mp4")
    _tone(here / "bed.wav", 20.0, 220.0)
    _tone(here / "line.wav", 2.0, 660.0)
    (here / "long.cut.toml").write_text(
        '[video]\nsize = [64, 36]\nfps = 10\nmusic = "bed.wav"\nmusic_gain = -12\n'
        'fade_out = 1.0\n\n'
        '[[clip]]\nstill = "red.png"\nlength = 2.0\n\n'
        '[[clip]]\nstill = "blue.png"\nlength = 3.0\nfade_in = 0.5\n'
        'motion = { zoom = [1.0, 1.5], pan = "left" }\n\n'
        '[[clip]]\nvideo = "short.mp4"\nstart = 0.0\nlength = 2.5\nfade_in = 0.5\n\n'
        '[[clip]]\nstill = "green.png"\nlength = 2.0\n\n'
        '[[track]]\nlanguage = "en"\ntitle = "English"\n\n'
        '[[voice]]\nfile = "line.wav"\nat = 5.5\ntrack = "en"\n', encoding="utf-8")
    whole = here / video.cut(QUIET, "long.cut.toml", root=str(here))["file"]
    declared = video.read(here / "long.cut.toml", here)
    # The clips start at 0, 1.5, 4.0 and 6.5 in the cut, which ends at 8.5 and fades
    # from 7.5.
    sliced, shift = video._slice(declared, (6.4, 7.0))
    assert len(sliced["clips"]) == 2 and shift == pytest.approx(4.0)
    assert sliced["voices"][0]["at"] == pytest.approx(1.5)
    sliced, shift = video._slice(declared, (6.6, 7.2))
    assert len(sliced["clips"]) == 1 and shift == pytest.approx(6.5)
    assert sliced["voices"][0]["seek"] == pytest.approx(1.0)
    assert sliced["fade_at"] == pytest.approx(1.0)
    for window in ((6.2, 7.0), (6.6, 7.2), (7.6, 8.0), (3.0, 3.8)):
        said = video.cut(QUIET, "long.cut.toml", interval=list(window),
                         out=f"w-{window[0]:g}.mp4", root=str(here))
        part = here / said["file"]
        for t in (0.15, 0.35):
            if window[0] + t > window[1] - 0.1:
                continue  # past the window's last frame at 10 a second
            shown = _frame(part, t)
            assert shown.size, (window, t, said["video_seconds"], said["interval"])
            gap = np.abs(shown - _frame(whole, window[0] + t)).mean()
            assert gap < 8, (window, t, gap)
        span = window[1] - window[0] - 0.1
        heard, kept = _loudness(part, 0.0, span), _loudness(whole, window[0], span)
        assert heard == pytest.approx(kept, rel=0.2, abs=50), window


# -- an overlay burned over the picture (§PW733) -------------------------------------

GREY = (90, 90, 90)


def _still_at(movie: Path, at: float) -> np.ndarray:
    import subprocess

    raw = subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-ss", f"{at}", "-i", str(movie),
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(36, 64, 3)


def _pixel(movie: Path, at: float, x: int, y: int) -> tuple[int, int, int]:
    return tuple(int(v) for v in _still_at(movie, at)[y, x])


def _overlay_project(tmp_path: Path, overlays: str, clips: str = "") -> Path:
    here = _project(tmp_path)
    Image.new("RGB", (64, 36), GREY).save(here / "grey.png")
    Image.new("RGBA", (16, 16), (255, 255, 255, 255)).save(here / "price.png")
    (here / "o.cut.toml").write_text(
        '[video]\nsize = [64, 36]\nfps = 10\n\n'
        + (clips or '[[clip]]\nstill = "grey.png"\nlength = 3.0\n') + "\n" + overlays,
        encoding="utf-8")
    return here


@needs_ffmpeg
def test_a_picture_overlay_shows_through_its_intervals_and_not_between(tmp_path):
    here = _overlay_project(
        tmp_path,
        '[[overlay]]\npicture = "price.png"\nat = 0.0\nuntil = 1.0\nx = 0\ny = 0\n\n'
        '[[overlay]]\npicture = "price.png"\nat = 2.0\nuntil = 3.0\nx = 40\ny = 10\n')
    said = video.cut(QUIET, "o.cut.toml", root=str(here))
    movie = here / said["file"]
    assert min(_pixel(movie, 0.5, 5, 5)) > 220
    assert max(_pixel(movie, 1.5, 5, 5)) < 140
    assert max(_pixel(movie, 1.5, 45, 15)) < 140
    assert min(_pixel(movie, 2.5, 45, 15)) > 220
    from polyweave.kernel import provenance

    record = provenance.read(said["file"], here)
    assert "overlay" in {one["role"] for one in record["inputs"]}


@needs_ffmpeg
def test_a_review_window_starting_mid_cut_keeps_the_overlay_on_the_cut_s_clock(
    tmp_path
):
    here = _overlay_project(
        tmp_path,
        '[[overlay]]\npicture = "price.png"\nat = 2.5\nuntil = 3.5\nx = 0\ny = 0\n',
        clips='[[clip]]\nstill = "grey.png"\nlength = 2.0\n\n'
              '[[clip]]\nstill = "grey.png"\nlength = 2.0\n')
    said = video.cut(QUIET, "o.cut.toml", interval=[2.2, 3.0], root=str(here))
    movie = here / said["file"]
    assert max(_pixel(movie, 0.05, 5, 5)) < 140  # 2.25s in the cut: not yet
    assert min(_pixel(movie, 0.5, 5, 5)) > 220  # 2.7s: shown


def test_an_overlay_off_the_frame_is_refused_before_anything_is_encoded(tmp_path):
    here = _overlay_project(
        tmp_path, '[[overlay]]\npicture = "price.png"\nat = 0.0\nuntil = 1.0\n'
        'x = 56\ny = 0\n')
    with pytest.raises(PolyweaveError) as refused:
        video.read(here / "o.cut.toml", here)
    assert refused.value.code == "video.overlay-unsafe"
    (here / "o.cut.toml").write_text(
        (here / "o.cut.toml").read_text("utf-8").replace("x = 56", "x = 0")
        .replace("until = 1.0", "until = 9.0"), "utf-8")
    with pytest.raises(PolyweaveError) as late:
        video.read(here / "o.cut.toml", here)
    assert late.value.code == "video.overlay-unsafe"


ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 64
PlayResY: 36

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, \
BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, \
BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,14,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,\
0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,Default,,0,0,0,,{\\pos(32,18)}$9
"""


def test_an_ass_overlay_reaching_past_the_frame_is_refused(tmp_path):
    here = _overlay_project(tmp_path, '[[overlay]]\nass = "price.ass"\n')
    (here / "price.ass").write_text(ASS.replace("\\pos(32,18)", "\\pos(300,300)"),
                                    encoding="utf-8")
    with pytest.raises(PolyweaveError) as refused:
        video.read(here / "o.cut.toml", here)
    assert refused.value.code == "video.overlay-unsafe"
    assert "$9" in refused.value.message


def _burns_ass() -> bool:
    import subprocess

    if not shutil.which("ffmpeg"):
        return False
    said = subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-filters"],
                          capture_output=True, text=True, check=False).stdout
    return any(line.split()[1:2] == ["ass"] for line in said.splitlines())


@pytest.mark.skipif(not _burns_ass(), reason="needs ffmpeg built with libass")
def test_an_ass_overlay_is_burned_in_on_its_own_lines_times(tmp_path):
    here = _overlay_project(tmp_path, '[[overlay]]\nass = "price.ass"\n')
    (here / "price.ass").write_text(ASS, encoding="utf-8")
    said = video.cut(QUIET, "o.cut.toml", root=str(here))
    movie = here / said["file"]

    def bright(at: float) -> int:
        return int((_still_at(movie, at)[6:30, 12:52].min(axis=2) > 200).sum())

    assert bright(0.5) > 5
    assert bright(1.5) == 0