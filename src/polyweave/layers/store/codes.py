"""The store layer's error codes, declared beside the code that raises them (§PW507).

The kernel reads them through `Layer.codes`, so a code here is one `explain`
answers and `PolyweaveError` accepts.
"""

from __future__ import annotations

from polyweave.kernel.codes import Code

#: What each of this layer's areas is about.
AREAS: dict[str, str] = {
    "compose": "putting an asset where it will actually be seen",
    "store": "a store's capsule set, cut from one key art and a logo",
    "video": "a teaser cut together from captured runs, scored and encoded",
    "web": "a web page filmed as a clip from declared steps",
}

CODES: dict[str, Code] = {
    # -- compose: an asset where it will be seen ------------------------------
    "compose.no-tiles": Code(
        means="a contact sheet was asked for with nothing to put on it",
        when="an empty list of assets",
        doors=("pass the asset and the siblings it is seen beside",),
    ),
    "compose.bad-tile": Code(
        means="a sheet's tile names no picture, or a box or enlargement it cannot cut",
        when="a tile table with keys nothing reads, a box outside its picture, or a "
        "region the capture's record does not carry (§PW654)",
        doors=("give a tile as a path or {path, box, scale}",),
    ),
    "compose.unknown-anchor": Code(
        means="the anchor named is not one an asset can be placed by",
        when="a placement asking for something other than footprint or centre",
        doors=("anchor on the footprint, or on the centre",),
    ),
    "compose.outside": Code(
        means="the asset lands entirely outside the capture it was placed into",
        when="a position in the coordinates of a different capture, or of the asset",
        doors=("place it within the capture's own pixels",),
    ),
    # -- video: a teaser cut from captured runs (§PW429) -------------------------
    "video.no-source": Code(
        means="the cut named is not there, or is not TOML",
        when="video.cut given a path with no file, or a file that does not parse",
        doors=("name a *.cut.toml under the project", "fix the line the detail names"),
    ),
    "video.overlay-unsafe": Code(
        means="an overlay the cut burns in reaches outside the frame or its safe box",
        when="an [[overlay]] .ass line past its preset's or safe box, or a picture "
        "overlay off the frame or outside the cut's seconds (§PW733); refused before "
        "anything is encoded",
        doors=("move or shrink what the refusal names",),
    ),
    "video.bad-cut": Code(
        means="a cut declares something it cannot hold",
        when="a key the cut does not take, a size not two even numbers, no clip, a "
        "clip with no run or length, a first clip fading in, a fade as long as a clip "
        "it joins, a fade_out the whole teaser, music not there, or an out not an "
        ".mp4; or a video.pauses clip with no start before its end (§PW707)",
        doors=("fix the key the refusal names",),
    ),
    "video.no-sequence": Code(
        means="a clip names a folder capture.movie did not write",
        when="a clip's from holds no sequence.json",
        doors=("capture the run with capture.movie and name the folder it wrote",),
    ),
    "video.short-sequence": Code(
        means="a clip asks more of a run than it holds",
        when="start plus length past the run's frames at its rate",
        doors=("shorten the clip", "start it earlier", "capture a longer run"),
    ),
    "video.no-ffmpeg": Code(
        means="ffmpeg or ffprobe is not on PATH",
        when="video.cut, or a video bound in a spec, on a machine without ffmpeg",
        doors=("install ffmpeg and put it on PATH",),
    ),
    "video.encode-failed": Code(
        means="ffmpeg did not write the teaser",
        when="ffmpeg exits with an error; the detail is what it said",
        doors=("read the detail",),
    ),
    "video.unreadable": Code(
        means="a video is not there, or is not one ffprobe reads",
        when="a video bound in a spec on a path with no file, or a file that is not a "
        "video",
        doors=("cut it again with video.cut",),
    ),
    "web.bad-card": Code(
        means="an HTML card to render is not there, or the call cannot render it",
        when="capture.card on a missing .html, an out that is not .png, or a bad "
        "viewport (§PW700)",
        doors=("name the .html under the project", "write out as a .png",
               "give viewport as [width, height]"),
    ),
    "store.description-long": Code(
        means="a description is longer than the platform allows",
        when="store.description's text past its limit, required credits kept whole "
        "(§PW711)",
        doors=("shorten the summary or chapters", "use fewer files"),
    ),
    "store.bad-chapters": Code(
        means="a description's chapters or files are not ones it can write",
        when="no file named, chapters not {at, title}, the first not at 0, or times "
        "not rising (§PW711)",
        doors=("start chapters at 0 with rising times", "name the files used"),
    ),
    "store.no-thumbnail": Code(
        means="the thumbnail to check is not there",
        when="store.thumbnail on a path with no file (§PW699)",
        doors=("name the thumbnail under the project",),
    ),
    "video.bad-subtitles": Code(
        means="a subtitle file is not there or holds no line, or a size is wrong",
        when="video.safe_area on a missing .ass, one with no Dialogue, or a bad size "
        "(§PW698)",
        doors=("name the .ass burned into the video", "give size as [width, height]"),
    ),
    "web.bad-instance": Code(
        means="an instance a visit films is not declared in a way it can be run",
        when="no *.instance.toml, no Compose file, a project name with other "
        "characters, a ready that is not a URL, or a seed with no service or run "
        "(§PW710)",
        doors=("fix the key the refusal names",),
    ),
    "web.no-docker": Code(
        means="docker is not on PATH, and an instance is run with Docker Compose",
        when="capture.instance, or capture.web with an instance, without docker",
        doors=("install Docker and put it on PATH",),
    ),
    "web.instance-failed": Code(
        means="a docker call on the declared instance failed",
        when="compose up, down, exec or ps answered an error; the detail is docker's",
        doors=("read the detail",),
    ),
    "web.instance-not-ready": Code(
        means="the instance's ready URL did not answer in time",
        when="up, reset or a visit waiting past ready_seconds (§PW710)",
        doors=("bring it up with capture.instance action=up", "reset it"),
    ),
    "video.bad-labels": Code(
        means="the labels or footage video.labels was given are not records it reads",
        when="not a list, a key it does not take, a start not before its end, or "
        "entities not a list (§PW709)",
        doors=("fix the record the refusal names",),
    ),
    "video.bad-sheet": Code(
        means="a review sheet's samples are not ones video.sheet can lay out",
        when="no sample, a key it does not take, a source not under the project, an "
        "at not seconds from 0, or a kind not source or output (§PW708)",
        doors=("fix the sample the refusal names",),
    ),
    "video.repeated": Code(
        means="a cut reuses one source's footage past a declared [repetition] limit",
        when="video.check: overlap, screen time, back-to-back use or the gap between "
        "uses of the same bytes past [repetition] (§PW712)",
        doors=("use another source or stretch", "excuse the source with why"),
    ),
    "video.unfetched": Code(
        means="a stock clip has no copy yet, and a preflight never fetches",
        when="video.check on a cut naming stock with no copy under [stock] dir "
        "(§PW712)",
        doors=("fetch it with stock.fetch, or let the build fetch it",),
    ),
    "video.bad-claims": Code(
        means="a narration's claims file holds a claim it cannot check",
        when="a key it does not take, no id, says or kind, an id twice, a kind not "
        "fact, statistic, conclusion or footage, no voice or clip, a date its kind "
        "needs, a source with no excerpt or retrieved_on, or a review with no by, on, "
        "verdict or fingerprint (§PW716)",
        doors=("fix the claim the refusal names",),
    ),
    "video.bad-library": Code(
        means="a library of fetched media holds something it cannot keep",
        when="a key it does not take, a source with no file or sha256, rights not "
        "unreviewed, cleared or refused, or set with no rights_by, or a range with no "
        "verdict, reason, by or on, or ending before it starts (§PW714)",
        doors=("fix the source or range the refusal names",),
    ),
    "video.unapproved": Code(
        means="a cut shows a file no person accepted for it",
        when="[video] library set and a clip's file not in it, its rights not cleared, "
        "its stretch outside every accepted range or touching a rejected one (§PW714)",
        doors=("fit the clip inside an accepted range", "choose another source",
               "ask a person to review the file"),
    ),
    "video.library-changed": Code(
        means="a catalogued file is not the one its decisions were made on",
        when="a cut shows a library file that is gone or whose SHA-256 moved (§PW714)",
        doors=("have a person review the new file and add it afresh",),
    ),
    "video.changed": Code(
        means="a video changed while video.measure read it",
        when="its SHA-256 at the end differs from the one at the start (§PW707)",
        doors=("measure it again once whatever writes it has finished",),
    ),
    "video.no-audio": Code(
        means="a sound measure was asked of a video with no sound",
        when="video_loudness, video_true_peak or video_audio_gap bound on a silent "
        "video (§PW697)",
        doors=("mix its sound in and encode it again", "drop the predicate"),
    ),
    # -- web: a page filmed as a clip (§PW690) -----------------------------------
    "web.no-source": Code(
        means="the visit named is not there, or is not TOML",
        when="capture.web given a path with no file, or a file that does not parse",
        doors=("name a *.web.toml under the project", "fix the line the detail names"),
    ),
    "web.bad-visit": Code(
        means="a visit declares something it cannot play",
        when="a key it does not take, a url not http, a viewport not two numbers, no "
        "step, a step doing none or two things, a wait given seconds, a secret the "
        "environment lacks, or an out not a .webm",
        doors=("fix the key the refusal names",),
    ),
    "web.no-playwright": Code(
        means="Playwright or its Chromium is not installed",
        when="capture.web on a machine without the playwright package or its browser",
        doors=("pip install playwright", "python -m playwright install chromium"),
    ),
    "web.step-failed": Code(
        means="a step did not finish in the browser",
        when="a click, type or wait on a selector the page never showed in time, or a "
        "page that would not load; the detail is what the browser said",
        doors=("fix the selector the refusal names", "raise [web] timeout"),
    ),
    "web.text-missing": Code(
        means="a sentence a visit quotes is not on the page",
        when="a find or highlight step's sentence, whitespace folded, in no block "
        "its within names (§PW721)",
        doors=("quote the sentence as the page prints it now", "widen within"),
    ),
    "web.broken-page": Code(
        means="the page broke while it was filmed, so no clip was kept",
        when="a console error, an uncaught exception, a failed request, an error "
        "status or a broken image that [web] allow does not name",
        doors=("fix the page", "name what may fail in [web] allow"),
    ),
    # -- store: a store's capsules from one key art -------------------------------
    "store.unknown": Code(
        means="no store by that name, and no store file at that path",
        when="a misspelled store, or a project's store file that is not there",
        doors=("name a store this plugin knows", "pass a store file's path"),
    ),
    "store.bad-shape": Code(
        means="a store file's shape has no size in pixels or an unknown logo rule",
        when="a size that is not two whole numbers, or a logo other than centre, "
        "lower, only or none",
        doors=("write the shape as the remedy says",),
    ),
    "store.bad-focus": Code(
        means="the focus is not a point inside the key art",
        when="a focus that is not two fractions from 0 to 1",
        doors=("pass focus as [x, y], fractions of the key art",),
    ),
    "store.no-picture": Code(
        means="the key art or the logo is not there",
        when="a path to no file",
        doors=("name the picture as a path under the project",),
    ),
    "store.no-rasteriser": Code(
        means="a vector logo needs the engine to draw it, which is missing or failed",
        when="an .svg logo with no Godot binary, or an SVG the engine cannot read",
        doors=("set $GODOT or [paths] godot", "give the logo as a PNG with alpha"),
    ),
    "store.too-small": Code(
        means="the key art or logo is smaller than a shape needs, and nothing upscales",
        when="a key art narrower than a store's widest capsule, or a logo drawn larger "
        "than it is",
        doors=("give a larger key art or logo",),
    ),
    "store.internal-input": Code(
        means="a store page would be cut from a picture derived from internal footage",
        when="a key art or logo whose record, or an input's, says internal: frames "
        "of another game's video, or anything made from them",
        doors=("cut the capsules from the game's own key art and logo",),
    ),
    "compose.bad-icons": Code(
        means="an icon set's declaration cannot be drawn",
        when="a *.icons.toml missing or not TOML, a shape or key it does not know, a "
        "size out of range, or no icon at all (§PW331)",
        doors=("declare each icon with a shape the refusal lists",),
    ),
    "compose.empty-layer": Code(
        means="a vector's layer, or the whole picture, drew no pixel at all",
        when="picture.vector where every pixel of a layer came out transparent in "
        "every frame: the element is invisible, empty, or leans on a filter or mask "
        "that is not one (§PW478)",
        doors=(
            "check the element draws on its own",
            "check what it points at is the element meant",
        ),
    ),
    "compose.ambiguous-id": Code(
        means="an id in a vector means more than one element, or the wrong kind",
        when="picture.vector where a selector, a sweep or a url(#id) reference names "
        "an id two elements share, or a filter, mask or clip-path resolves to an "
        "element of another kind (§PW478)",
        doors=("give each element its own id", "point the reference at the one meant"),
    ),
    "compose.bad-sweep": Code(
        means="a vector's sweep cannot be drawn",
        when="picture.vector given a sweep naming an element no id in the SVG has, a "
        "key it does not take, a from or to that is not a number, or frames outside 2 "
        "to 256 (§PW476)",
        doors=(
            "name each element by an id the drawing holds; the refusal lists them",
            "write exactly element, attribute, from, to and frames",
        ),
    ),
    "compose.bad-seam": Code(
        means="a picture cannot be sewn with the seam asked for",
        when="picture.sew given a seam with no thread, a key nothing reads, a number "
        "out of its range, or a silhouette too small to lay a stitch inside (§PW474)",
        doors=(
            "name the thread's colour, and only the keys a panel's seam takes",
            "sew a larger picture, or a smaller inset",
        ),
    ),
    "compose.bad-panel": Code(
        means="a menu panel's declaration cannot be drawn",
        when="a *.panel.toml missing or not TOML, a key nothing reads, a colour or "
        "number that is not one, or a corner (cut, bracket) reaching past the "
        "nine-patch margin, which the stretch would bend (§PW316)",
        doors=(
            "name a declared key; the refusal says the nearest",
            "make the margin at least as wide as the cut plus the bracket",
        ),
    ),
    "compose.unfilmed": Code(
        means="a built panel or wipe could not be filmed by the engine",
        when="panel.capture where no display or offscreen route draws real pixels, or "
        "the run never reached its marks (§PW316)",
        doors=("run it where a display is, or through the offscreen route",),
    ),
    "compose.no-vector": Code(
        means="the vector picture named cannot be drawn",
        when="picture.vector given a path with no SVG, one that does not parse, or one "
        "stating neither a pixel width nor a viewBox (§PW315)",
        doors=("name an .svg under the project", "give its svg element a viewBox"),
    ),
    "compose.text-unoutlined": Code(
        means="an SVG's live text cannot be outlined, and the engine draws it blank",
        when="picture.vector or store.capsules on an SVG with text along a path, a "
        "font-family no declared or installed font has, a character its font lacks, "
        "or no fontTools (§PW453)",
        doors=("add the font to [words] fonts", "pip install fonttools",
               "convert the text to outlines in the editor"),
    ),
    "compose.no-layer": Code(
        means="a layer names an element the SVG does not have",
        when="picture.vector given a layer whose #id or place matches no top-level "
        "drawing element",
        doors=("name it by #id, or by its place counted from 1",),
    ),
}
