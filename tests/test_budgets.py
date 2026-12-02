"""A ceiling on the reads every session makes (§PW129).

`describe()` and `capabilities()` are read at the start of a session, so their size is
paid on every one, and each operation registered makes them longer. Each ceiling here is
what was measured when it was set, plus headroom sized to the smallest regression it
has to catch: one more operation of average size, about 630 characters, fails, and a
typo fix does not. A raise is argued beside the number, never made silently.

Characters, not tokens: at the usual four characters a token, 47,500 is about 12,000.
The table prints on a green run too (`pytest -s`), because a figure seen only when the
build breaks goes stale.
"""

from __future__ import annotations

import argparse
import json

import pytest

from polyweave.kernel import config, describe, errors
from polyweave.kernel.errors import PolyweaveError
from polyweave.loop import search
from polyweave.loop.accept import Spec
from polyweave.surface import commands
from polyweave.surface.capabilities import capabilities

#: describe(): 74 operations measured 46,946. One more average operation is ~630.
#: Raised for asset.brief (§PW131), which took 435 and left 19: 75 measure 47,381.
#: Raised for measure.digest (§PW141), a bake's two hashes readable off any picture
#: by path: 48,154, with headroom under one more operation. Then 48,709 with cost.read
#: (§PW143) and port.run's `fresh` (§PW144), 49,694 with motion.bake (§PW160).
#: 50,895 with `service` on six purchase and schema operations (§PW162): no operation
#: was added, and a call that has to name its balance cannot do it without the field.
#: 52,311 with picture.buy (§PW163), a whole paid call and so wider than the average,
#: then 53,672 with purchase.reconcile (§PW164) and picture.describe (§PW165),
#: then 54,332 with style.read and picture.buy's `family` (§PW166), then 55,585
#: with style.drift (§PW167) and picture.gate (§PW168), 56,301 with picture.letters
#: (§PW169), 58,365 with picture.vary and picture.against_parent (§PW170), 59,062
#: with picture.fit (§PW171), 60,557 with verdict.answers (§PW173) and
#: shape.turntable (§PW176).
#: 62,294 with mesh.buy (§PW183), the plugin's own Meshy client.
#: 63,323 with world.read and world.validate (§PW196), the first of Block Q.
#: 64,142 with words.check and words.unlisted (§PW197).
#: 65,349 with words.sheet and entity= on picture.buy and mesh.buy (§PW198, §PW199).
#: 65,992 with project.init and its agent flag (§PW218, §PW219).
#: 66,720 with sound.declared (§PW185), the first operation of Block P.
#: 67,704 with music.validate and music.to_midi (§PW186): a score an agent repairs
#: against a validator needs both the check and the file a DAW opens.
#: 68,806 with music.render and sound.synth (§PW187, §PW189), the two that make audio.
#: 70,228 with sound.buy (§PW190), a whole paid call, wider than the average.
#: 70,842 with `mesh` on geometry.build and build_all (§PW226), the cells alone.
#: 72,121 with geometry.fit (§PW230), the fit that took a script to run.
#: 72,900 with capture.run's args and geometry.compare (§PW238, §PW240), a rewrite
#: proved unchanged without a script.
#: 79,034 with the eight game.* operations (§PW213), a held game's whole surface.
#: 80,425 with game.keep and game.replay (§PW214), a session kept as a test.
#: 80,996 with game.release_check (§PW215).
#: 81,995 with game.set and input's hold and release (§PW216, §PW217).
#: 82,466 with provenance.generated (§PW248), the lineage a content survey asks for.
#: 83,367 with capture.movie (§PW249), a shot kept frame by frame.
#: 84,737 with engine.sweep (§PW250), a script flown over a grid of arguments.
#: 85,806 with music.render's formats (§PW255) and sound.sitting (§PW256).
#: 86,492 with vfx.build (§PW259), an effect built from its declaration.
#: 87,415 with geometry.fit's boxed (§PW263), shape scored inside its box.
#: 88,254 with verdict.promote (§PW265), a promotion carried from conversation.
#: 89,346 with store.capsules (§PW268), a store's set from one key art.
#: 90,321 with game.batch (§PW271), many commands in one call.
#: 91,173 with measure.contrast (§PW272), a shot against its surround.
#: 91,755 with measure.contrast's default radius (§PW279).
#: 93,293 with engine.cost (§PW258), a change's frame cost on two builds.
#: 93,954 with a sitting's about, vfx.preview's against and words.sheet's spoken
#: (§PW287, §PW291): what a person reads before they judge.
#: 94,802 with render.bake's spec (§PW298) and project.inventory (§PW299), the one
#: read that lists what a project holds.
#: 96,845 with revision.ask, .open and .close (§PW301): a person's request kept
#: as a record rather than a chat line.
#: 97,728 with picture.vector (§PW315), a logo drawn whole and in layers.
#: 98,420 with panel.build (§PW316), a menu panel built from a declaration.
#: 99,402 with panel.capture and panel.build's shader (§PW316).
#: 100,063 with revision.turn (§PW306), a conversation kept on its revision.
#: 100,917 with revision.check and revision.settings (§PW307), a revision's harness.
#: 101,553 with purchase.quote and the `spends` mark (§PW308).
#: 103,372 with prices by the character (§PW320) and sound.speak (§PW314), a line
#: spoken aloud.
#: 105,461 with voice.design and voice.choose (§PW321), a character's voice.
#: 106,700 with voice.lines (§PW322), a string table voiced as a set.
#: 107,312 with sound.speech (§PW323), a take held to its line.
#: 108,057 with provenance.borrow (§PW325), a sibling project's artefact.
#: 109,374 with reference.frames (§PW328), a gameplay video read as sheets.
#: 110,664 with measure.pressure (§PW330), a wave timeline's threat per second.
#: 111,385 with icons.build (§PW331), a pad's button prompts as a declared set.
#: 112,103 with words.glyphs (§PW335), the characters a font lacks.
#: 112,930 with game.text_fit and game.open's environment (§PW336, §PW339).
#: 113,780 with kit.list and kit.install (§PW340, §PW341), a kit landed and proved.
#: 114,759 with kit.prove and kit.update (§PW342, §PW343).
#: 115,920 with measure.flashes (§PW354), a captured run's worst second of flashes.
#: 116,523 with engine.check (§PW358), a project's references and parse held.
#: 117,493 with game.record_flow (§PW360), a recorded run kept as a flow.
#: 118,408 with game.test (§PW362), a game's tests run the one way.
#: 119,156 with game.export_smoke (§PW363), each preset built and launched.
#: 120,213 with tables.check and engine.perf (§PW364, §PW365).
#: 121,070 with engine.preset_search (§PW367), each preset found by search.
#: 122,180 with engine.states and project.new (§PW368, §PW369).
#: 123,610 with clip.camera and verdict.answer, a sitting answered from chat (§PW372,
#: §PW375).
#: 125,405 with review.state, .canon, .compare and .answer (§PW377).
#: 127,191 with revision.outside and reference.objects (§PW378, §PW379).
#: 128,507 with reference.regions and reference.minimap (§PW380).
#: 129,502 with reference.events, a reference video's timeline (§PW381).
#: 130,809 with reference.compare, a rebuild laid against its reference (§PW382).
#: 131,848 with reference.transcription and reference.transcribed (§PW383).
#: 132,804 with measure.level, a tier's worlds held level (§PW385).
#: 133,519 with measure.take's targets, ring, radius and behind (§PW386).
#: 134,436 with review.words (§PW400), reference.objects' samples (§PW404) and
#: reference.compare's declared wave (§PW406).
#: 135,074 with reference.register and capture.run's internal refusal (§PW407).
#: 135,968 with capture.again (§PW418), vfx.build's sheet (§PW417) and voice.design's
#: locale (§PW413).
#: 137,026 with video.cut, a teaser cut from captured runs (§PW429).
#: 137,615 with verdict.move, a sitting moved with its answers (§PW436).
#: 138,229 with normalise.ingest's ready, a bought mesh held to a bar (§PW447).
#: 138,376 with provenance.generated's preset, what a Godot build ships (§PW455).
#: 139,142 with style.train, a canon trained into a Scenario model (§PW450).
#: 139,285 with render.bake's on_grid, a mark drawn at its own scale (§PW79).
#: 139,982 with sound.loop, a recorded track cut into a game's loop (§PW192).
#: 140,300 with project.adoption, what a project still does itself (§PW59).
#: 140,823 with the code an accept needs, on judge, answer and promote (§PW443).
#: 140,987 with sound.sitting's about, what changed and what to listen for (§PW464).
#: 141,288 with a sitting's ledger asset and a verdict's member (§PW465).
#: 141,752 with engine.run_declared, a game's runs declared (§PW467).
#: 142,053 with game.boot, the main scene booted and read (§PW469).
#: 142,641 with game.pack, an exported pack listed (§PW470).
#: 143,378 with picture.sew, a picture's silhouette sewn (§PW474).
#: 143,864 with picture.vector's sweep, strip and whole, one loop from one source.
#: 144,745 with reference.concept, a capture held to its painting (§PW477).
#: 144,952 with reference.objects' motion, a scene of the enemies' hue (§PW480).
#: 145,800 with reference.sample, a kind's crop and colour from a frame (§PW480).
#: 145,927 with panel.capture's sizes, the panel filmed grown (§PW490).
#: 148,402 with the layer each of 128 operations belongs to (§PW500).
#: 148,542 with search.sweep's producer, what makes each sample (§PW504).
#: 148,626 with the geometry build's four operations named as geometry's (§PW506).
#: 148,752 with measure.available's root, whose project measures it lists (§PW517).
#: 149,741 with clip.shots, the one call that puts a camera clip's framing in front of
#: a person, which the game alone can draw (§PW372).
#: 149,906 with kit.install's `without`, the store of a kit installed without its
#: screen and the kits only the screen needs (§PW535).
#: 150,191 with sound.sitting's pick and verdict.answer's member, alternatives for one
#: slot answered by the one a person picked, never every one accepted (§PW547).
#: 150,919 with verdict.place, an accepted take put where the game loads it with a
#: record of its own path, where an agent copied it by hand (§PW549).
#: 151,620 with clip.timeline, a scene's own properties keyed in a declared timeline
#: where a game kept its reveal's curves as constants (§PW554).
#: 152,478 with sound.stems, a voice taken out of a recorded track, which a project
#: otherwise ran by hand outside provenance (§PW558).
#: 153,587 with music.from_midi, a MIDI file drafted as a score, which a project
#: otherwise typed in by hand from a transcriber's notes (§PW559).
#: 154,876 with music.from_audio, the recording itself heard into that score, which a
#: project otherwise ran a transcriber per stem for in a scratch environment (§PW559).
#: 156,328 with geometry.kit, a kit built, rendered, specced and sat in one call, which
#: a project otherwise ran as a shell loop of five calls a piece (§PW568).
#: 156,982 with picture.copies, a site's resized copies recorded against their source,
#: which Cottony held to a hand-tuned percentile in a script of its own (§PW585).
#: 157,438 with clip.shots's clip, anchors and place, a cutscene framed with no menus
#: driven to it (§PW591).
#: 157,761 with clip.shots's keep and hide, a shot kept at a path with its record
#: (§PW597).
#: 158,151 with clip.shots's loop and panel.capture's, a move played on the page
#: (§PW600).
#: 159,772 with game.input's drag, wheel, text, button, double and mods, the gestures a
#: mouse tool is built on, which the driver could not send (§PW607).
#: 160,417 with music.track, a track's waveform peaks and beat grid beside it, which a
#: game could not read off an Ogg stream (§PW611).
#: 161,208 with game.compare_runs, two runs' entity traces held together and the first
#: entity to part named, which no check could say (§PW612).
#: 162,676 with verdict.target, the bar a person says a look must reach, which an agent
#: would otherwise type into a spec by hand (§PW620).
#: 163,031 with search.sweep's then and judged, a sample judged in the capture it
#: ends up in, which Cottony ran as a throwaway loop of four steps a seed (§PW621).
#: 163,512 with reference.prepare's mode and mesh.buy's texture and texture_prompt, a
#: painted toy bought through the ceiling rather than round it (§PW626, §PW627).
#: 164,551 with render.bake's masks (§PW630) and mesh.budget, a bought mesh brought to
#: a game's triangle and texture budget, which a project otherwise scripted in Blender
#: outside the record (§PW634).
#: 165,561 with accept.first, a picture's first spec measured and written, where an
#: agent picked each bound by hand and wrote the file (§PW637).
#: 166,112 with game.replay_rates, a run flown at several frame rates, which Spinhold
#: ran as a hand-run project script several at once (§PW640).
#: 166,645 with voice.lines' script, a plain lines file spoken outside a game, which
#: Dumont looped by hand over sound.speak (§PW665, 2026-10-31).
#: 167,959 with stock.find and stock.fetch, a Pixabay picture brought in with its page,
#: author and licence, which Dumont saved by hand (§PW673, 2026-10-31).
#: 168,565 with stock's kind, rendition and height, footage by length and resolution
#: (§PW674, 2026-10-31).
#: 169,039 with provenance.outdated's under and strict, a site's copies held to their
#: art in CI without the project's working files (§PW36, 2026-11-03).
#: 169,994 with render.in_game, a baked model drawn again in the game at the bake's rig
#: (§PW495, 2026-11-03).
#: 170,596 with level.probe, a level played by the game's own probe (§PW202,
#: 2026-11-03).
#: 171,500 with level.validate and level.compile (§PW203, 2026-11-03).
#: 171,952 with level.curve, a level set held to its declared shape (§PW204,
#: 2026-11-04).
#: 172,854 with level.trace, a playtest's events read per second (§PW327, 2026-11-04).
#: 173,320 with level.fields, a level schema's fields for a game's editor (§PW608,
#: 2026-11-04).
#: 174,483 with level.reader and reference.draft (§PW608, §PW609, 2026-11-04).
#: 175,549 with picture.batch, a batch planned before it spends (§PW680, 2026-11-04).
#: 176,857 with picture.upscale and a public Scenario model (§PW688, §PW689,
#: 2026-11-04).
#: 177,451 with capture.web, a web page filmed as a clip (§PW690, 2026-11-09).
#: 178,953 with video.buy, a clip bought from a Scenario video model (§PW692,
#: 2026-11-19).
#: 179,536 with picture.vary's transparent, credits' under, the ledger's by_path and
#: picture.buy's replaces_because (§PW693, §PW694, §PW695, 2026-11-19).
#: 180,695 with video.safe_area, burned-in text against a platform's controls
#: (§PW698, 2026-11-19).
#: 181,653 with store.thumbnail, a thumbnail against its title and a feed (§PW699,
#: 2026-11-19).
#: 182,768 with store.thumbnails (§PW699, 2026-11-19).
#: 184,172 with capture.card, an HTML card rendered to a still (§PW700, 2026-11-19).
#: 185,291 with capture.card's cache and guards and stock.clip (§PW700, §PW701,
#: 2026-11-19).
#: 186,089 with video.measure, one report bound to a video's bytes (§PW707,
#: 2026-11-23).
#: 187,439 with video.pauses (§PW707, 2026-11-23).
#: 188,161 with video.sheet, one labelled still per beat (§PW708, 2026-11-23).
#: 189,289 with video.labels and capture.instance (§PW709, §PW710, 2026-11-23).
#: 190,252 with store.description (§PW711, 2026-11-23).
#: 191,172 with video.check and picture.faults (§PW712, §PW696, 2026-11-23).
#: 192,249 with video.cut's around and video.library (§PW713, §PW714, 2026-11-23).
#: 193,100 with video.claims and store.description's cited (§PW716, 2026-11-23).
#: 196,026 with voice.find and voice.compare (§PW719, 2026-11-23).
#: about 197,650 with mesh.rig and picture.gate's supplied (§PW732, §PW730, 2026-11-29).
#: 199,007 with mesh.animate (§PW732, 2026-11-29).
#: 199,809 with picture.shows' boxes, where a frame's text is (§PW736, 2026-12-02).
DESCRIBE = 200_500
#: capabilities(probe=False), which carries describe() and the codes: 54,155, then
#: 54,590 with asset.brief (§PW131), then 55,225 with measure.digest (§PW141), then
#: 55,803 with cost.read, its code and `fresh` (§PW143, §PW144), then 56,825 with
#: motion.bake and rig.no-mesh (§PW160), then 58,501 with `service`, its three
#: refusals and the per-service keys and ceilings (§PW162), then 60,039 with
#: picture.buy and its five refusals (§PW163), then 61,418 with reconcile, describe,
#: fetch.unpriced and fetch.seed-unproved (§PW164, §PW165), then 62,247 with
#: style.read and the style area's four codes (§PW166), then 62,817 with style.drift
#: and style.no-subject (§PW167), then 63,520 with picture.gate (§PW168), then
#: 64,354 with picture.letters, the OCR probe and fetch.ocr-failed (§PW169), then
#: 66,456 with picture.vary, picture.against_parent and their two codes (§PW170),
#: then 67,153 with picture.fit (§PW171), then 68,672 with verdict.answers,
#: loop.unknown-sitting and shape.turntable (§PW173, §PW176), then 69,329 with
#: picture.collect and the reframe (§PW179, §PW181).
#: 70,456 with mesh.buy and fetch.picture-ungated (§PW183).
#: 71,792 with world.read, world.validate and the world area's codes (§PW196).
#: 72,851 with words.check, words.unlisted and the words area's codes (§PW197).
#: 74,101 with words.sheet, entity= and their two codes (§PW198, §PW199).
#: 74,761 with project.init, its agent flag and config.exists (§PW218, §PW219).
#: 75,899 with project.check and the adopt area's nine codes (§PW220).
#: 77,165 with sound.declared, music.validate, music.to_midi and the sound and music
#: areas' thirteen codes (§PW185, §PW186).
#: 77,800 with music.render, its two refusals and the three engine paths (§PW187),
#: before the render's own figures below settle.
#: 78,417 with sound.synth and its four codes (§PW189).
#: 79,860 with sound.buy and sound.unknown-cue (§PW190), then 80,535 with the codes
#: of PW221-PW225 and `mesh` on the two geometry builds (§PW226), then 81,814 with
#: geometry.fit (§PW230), then 82,593 with capture.run's args and geometry.compare
#: (§PW238, §PW240), then 89,098 with the game.* operations and the game and driver
#: codes (§PW213).
#: 90,505 with game.keep, game.replay and game.no-flow (§PW214).
#: 91,185 with game.release_check and its four codes (§PW215).
#: 92,166 with game.set and input's hold and release (§PW216, §PW217).
#: 92,637 with provenance.generated (§PW248).
#: 93,538 with capture.movie (§PW249).
#: 94,927 with engine.sweep and engine.bad-grid (§PW250).
#: 96,016 with music.render's formats, sound.sitting and music.bad-format.
#: 96,817 with vfx.build and its two codes (§PW259).
#: 97,618 with vfx.preview and vfx.unwatched (§PW259).
#: 98,728 with verdict.promote, op.crashed and verdict.bad-member (§PW261, §PW265).
#: 100,006 with store.capsules and its five codes (§PW268).
#: 100,981 with game.batch (§PW271).
#: 101,902 with measure.contrast and spec.no-targets (§PW272).
#: 102,578 with measure.contrast's radius and spec.ring-inside-target (§PW279).
#: 104,185 with engine.cost and its three codes (§PW258).
#: 104,869 with a sitting's about, against, spoken and config.bad-language (§PW287,
#: §PW291).
#: 105,920 with render.bake's spec and three spec.subject codes (§PW298), and
#: project.inventory (§PW299).
#: 108,082 with the revision operations and their six review codes (§PW301).
#: 109,006 with picture.vector and compose.no-vector, .no-layer (§PW315).
#: 109,719 with panel.build and compose.bad-panel (§PW316).
#: 110,721 with panel.capture and compose.unfilmed (§PW316).
#: 111,382 with revision.turn (§PW306).
#: 112,236 with revision.check and revision.settings (§PW307).
#: 112,890 with purchase.quote and fetch.not-paid (§PW308).
#: 114,749 with fetch.uncounted (§PW320) and sound.speak (§PW314).
#: 116,904 with voice.design, voice.choose and three world codes (§PW321).
#: 118,162 with voice.lines and words.no-voiced (§PW322).
#: 118,966 with sound.speak's draft rung and sound.no-speech-engine (§PW324).
#: 119,686 with provenance.borrow and geometry.fit's region (§PW325, §PW326).
#: 120,862 with reference.frames (§PW328).
#: 122,152 with measure.pressure (§PW330).
#: 122,894 with icons.build and compose.bad-icons (§PW331).
#: 123,630 with words.glyphs and words.no-fonts (§PW335).
#: 124,457 with game.text_fit and game.open's environment (§PW336, §PW339).
#: 125,435 with kit.list, kit.install and the kits codes (§PW340, §PW341).
#: 126,414 with kit.prove and kit.update (§PW342, §PW343).
#: 127,615 with measure.flashes and capture.no-frames, capture.no-rate (§PW354).
#: 128,425 with engine.check and its nine engine codes (§PW358).
#: 129,414 with game.record_flow and driver.no-state (§PW359, §PW360).
#: 130,367 with game.test and engine.no-tests (§PW362).
#: 131,133 with game.export_smoke and game.no-preset (§PW363).
#: 132,295 with tables.check, engine.perf and their codes (§PW364, §PW365).
#: 133,152 with engine.preset_search (§PW367).
#: 134,331 with engine.states, project.new and their codes (§PW368, §PW369).
#: 135,006 with clip.camera and its codes, driver.shot-not-written, and vfx.unshipped
#: and clip.unshipped, a scene that would not ship (§PW372-§PW374).
#: 137,676 with verdict.answer and the four review operations (§PW375, §PW377).
#: 139,483 with revision.outside, reference.objects and its two codes (§PW378, §PW379).
#: 140,907 with reference.regions, reference.minimap and their codes (§PW380).
#: 141,902 with reference.events (§PW381).
#: 143,209 with reference.compare (§PW382).
#: 144,277 with reference.transcription, reference.transcribed and their code (§PW383).
#: 145,278 with measure.level and spec.unlevel-tier (§PW385).
#: 145,993 with measure.take's contrast arguments (§PW386).
#: 146,910 with review.words, reference.objects' samples and reference.compare's wave
#: (§PW400, §PW404, §PW406).
#: 147,627 with reference.register and its three codes (§PW407).
#: 148,563 with capture.again and its code (§PW418), fetch.plan-lacks (§PW410) and
#: voice.design's locale (§PW413).
#: 150,033 with video.cut, a teaser cut from captured runs, and its area (§PW429).
#: 150,642 with verdict.move and verdict.bad-move (§PW436).
#: 151,324 with fetch.ledger-by-name, a lock read but never rewritten (§PW457).
#: 151,489 with prov.no-preset, a build with no export preset to read (§PW455).
#: 151,516 with compose.text-unoutlined, live text the engine would lose (§PW453).
#: 152,344 with style.train and its two refusals (§PW450).
#: 152,540 with render.bake's on_grid and render.no-scale, a mark's own scale (§PW79).
#: 153,297 with sound.loop and its three refusals, a recorded track's loop (§PW192).
#: 153,315 with saturation_hsv, a whole screen's vivid tail (§PW57).
#: 153,654 with project.adoption and adopt.own-surface (§PW59).
#: 154,203 with an accept's code and verdict.not-the-person (§PW443).
#: 154,388 with sound.sitting's about and review.restarting (§PW464, §PW463).
#: 154,689 with a sitting's ledger asset and a verdict's member (§PW465).
#: 155,193 with engine.run_declared and its two refusals (§PW467).
#: 155,494 with game.boot and [engine] leaks (§PW469).
#: 156,105 with game.pack and game.pack-unwritten (§PW470).
#: 156,862 with picture.sew and compose.bad-seam (§PW474).
#: 157,369 with picture.vector's sweep and compose.bad-sweep (§PW476).
#: 158,273 with reference.concept and capture.bad-concept (§PW477).
#: 158,320 with compose.empty-layer and compose.ambiguous-id (§PW478).
#: 158,527 with reference.objects' motion (§PW480).
#: 159,375 with reference.sample (§PW480).
#: 159,565 with panel.capture's sizes (§PW490).
#: 163,514 with each operation's layer, the layers and their state (§PW500).
#: 163,749 with search.sweep's producer and the layer codes since (§PW501-§PW504).
#: 163,855 with the geometry build's operations named as geometry's (§PW506).
#: 164,052 with what the session's tools/list costs and its dearest layers (§PW510).
#: 164,267 with measure.available's root and the project measure codes (§PW517).
#: 164,312 with the project operation codes (§PW518).
#: 165,301 with clip.shots, each camera shot framed in the running game (§PW372).
#: 165,482 with kit.install's `without` and the kits.no-part code (§PW535).
#: 165,784 with sound.sitting's pick, verdict.answer's member and loop.pick-one
#: (§PW547).
#: 166,604 with verdict.place and its two codes (§PW549).
#: 167,368 with clip.timeline and its two codes (§PW554).
#: 168,248 with sound.stems and sound.no-separator (§PW558).
#: 169,422 with music.from_midi and its two codes (§PW559).
#: 170,734 with music.from_audio and music.nothing-heard (§PW559).
#: 172,202 with geometry.kit and geom.bad-kit (§PW568).
#: 172,517 with adopt.build-beside, project.check's name for a build Godot would
#: import into the export (§PW583).
#: 173,111 with picture.copies and its three codes (§PW585).
#: 173,589 with clip.shots's clip and clip.anchor-absent (§PW591).
#: 173,912 with clip.shots's keep and hide (§PW597).
#: 174,255 with clip.shots's loop and panel.capture's (§PW600).
#: 175,912 with game.input's drag, wheel, text, button, double and mods (§PW607).
#: 176,625 with music.track (§PW611).
#: 177,451 with game.compare_runs and its two codes (§PW612).
#: 178,960 with verdict.target and loop.bad-target (§PW620).
#: 179,343 with search.sweep's then and judged and search.downstream-failed (§PW621).
#: 179,923 with fetch.no-expiry, fetch.bad-mode, reference.prepare's mode and
#: mesh.buy's texture (§PW625-§PW627).
#: 181,003 with render.bake's masks, render.unknown-mask, mesh.budget and
#: mesh.no-budget (§PW630, §PW634).
#: 182,048 with accept.first, spec.exists and spec.no-artefact (§PW637).
#: 182,640 with game.replay_rates, game.no-determinism and game.bad-rates (§PW640).
#: 183,020 with the codes of PW643-PW658: a capture's missing picture, the stale MCP
#: server, a headless sweep, frame-timed play, a sheet's tile and a copy's byte bound.
#: 184,785 with the codes of PW659-PW673 (an aspect that differs, a lines file, an
#: account out of credit) and stock.find and stock.fetch (§PW673, 2026-10-31).
#: 185,391 with stock's footage parameters (§PW674, 2026-10-31).
#: 185,918 with provenance.outdated's under and strict, and prov.stale (§PW36,
#: 2026-11-03).
#: 186,912 with render.in_game and render.not-a-bake and render.no-game (§PW495,
#: 2026-11-03).
#: 187,685 with level.probe and its five level.* codes (§PW202, 2026-11-03).
#: 188,649 with level.validate, level.compile and their three codes (§PW203,
#: 2026-11-03).
#: 189,136 with level.curve and level.bad-set (§PW204, 2026-11-04).
#: 190,038 with level.trace (§PW327, 2026-11-04).
#: 190,504 with level.fields (§PW608, 2026-11-04).
#: 191,714 with level.reader, reference.draft and its two codes (§PW608, §PW609,
#: 2026-11-04).
#: 192,780 with picture.batch and the bought judge (§PW679, §PW680, 2026-11-04).
#: 194,137 with picture.upscale and picture.quoted-over-price (§PW688, §PW689,
#: 2026-11-04).
#: 194,882 with capture.web and its five web.* codes (§PW690, 2026-11-09).
#: 196,452 with video.buy (§PW692, 2026-11-19).
#: 197,035 with the parameters of §PW693, §PW694 and §PW695 (2026-11-19).
#: 198,235 with video.safe_area and video.bad-subtitles (§PW698, 2026-11-19).
#: 199,215 with store.thumbnail and store.no-thumbnail (§PW699, 2026-11-19).
#: 200,330 with store.thumbnails (§PW699, 2026-11-19).
#: 201,750 with capture.card and web.bad-card (§PW700, 2026-11-19).
#: 202,909 with stock.clip and its two codes (§PW701, 2026-11-19).
#: 203,790 with video.measure and video.changed (§PW707, 2026-11-23).
#: 205,140 with video.pauses (§PW707, 2026-11-23).
#: 205,881 with video.sheet and video.bad-sheet (§PW708, 2026-11-23).
#: 207,115 with video.labels, capture.instance and their codes (§PW709, §PW710,
#: 2026-11-23).
#: 208,126 with store.description and its two codes (§PW711, 2026-11-23).
#: 209,132 with video.check, picture.faults and their codes (§PW712, §PW696,
#: 2026-11-23).
#: 210,275 with video.library and its three codes (§PW714, 2026-11-23).
#: 211,146 with video.claims and its code (§PW716, 2026-11-23).
#: 214,097 with stock.commons, voice.find and voice.compare (§PW718, §PW719,
#: 2026-11-23).
#: about 215,720 with mesh.rig, picture.gate's supplied and picture.not-supplied
#: (§PW732, §PW730, 2026-11-29).
#: 217,074 with mesh.animate (§PW732, 2026-11-29).
#: 217,900 with picture.shows' boxes (§PW736, 2026-12-02).
CAPABILITIES = 218_600
#: The largest refusal: an unknown code, its `allowed` cut to 40 names, 1,154.
ERROR = 1_400
#: One verb's `--help`: render.bake's thirty parameters, 3,847.
#: 4,072 with render.bake's `spec`, the one way to render the build a spec's subject
#: names without the caller reading its records for the path (§PW298).
#: 4,227 once a list flag takes the items after it, each list usage gaining its
#: `[LIST ...]`: `--keys A B C` had been refused as unrecognised (§PW414).
#: 4,460 with render.bake's `after`, the project's own passes over a render, which is
#: the only way its gloss or shadow reaches the record and the cache key (§PW439).
#: 4,628 with its `ambient_colour`, the world light's colour (§PW441).
#: 4,833 with its `on_grid`, a logo or a HUD piece at its own scale, which no rectangle
#: at the engine's scale can frame (§PW79).
#: 4,987 once a bool flag reads `--preview [BOOL]`: the bare flag is true, as `build
#: --all` takes it, where geometry.build had refused it (§PW587).
#: 5,107 once a verb that reports its stages takes --progress (§PW715, 2026-11-23).
HELP_VERB = 5_200
#: The top-level `--help`, naming every verb: 11,346. One more verb line is ~150.
#: 11,792 once measure.digest is a verb (§PW141), 11,933 with cost.read (§PW143),
#: 12,066 with motion.bake (§PW160), 12,216 with sound.measure (§PW113), 12,385
#: with picture.buy (§PW163), 12,712 with purchase.reconcile and picture.describe
#: (§PW164, §PW165), 13,013 with style.read and style.drift (§PW166, §PW167), 13,327
#: with picture.gate and picture.letters (§PW168, §PW169), 13,664 with picture.vary
#: and picture.against_parent (§PW170), 13,968 with picture.fit, the review verb and
#: verdict.answers (§PW171, §PW172, §PW173).
#: 14,416 with mesh.buy (§PW183).
#: 14,722 with world.read and world.validate (§PW196).
#: 15,116 with words.check and words.unlisted (§PW197).
#: 15,488 with words.sheet, project.init and the init verb (§PW199, §PW218).
#: 16,100 with sound.declared, music.validate and music.to_midi (§PW185, §PW186).
#: 16,538 with music.render, sound.synth and sound.buy (§PW187, §PW189, §PW190).
#: 17,001 with geometry.fit and geometry.compare (§PW230, §PW240).
#: 18,073 with the eight game.* operations (§PW213).
#: 18,433 with game.keep and game.replay (§PW214).
#: 18,745 with game.set (§PW217).
#: 18,944 with provenance.generated (§PW248).
#: 19,263 with capture.movie and engine.sweep (§PW249, §PW250).
#: 19,569 with vfx.build (§PW259).
#: 20,028 with store.capsules (§PW268).
#: 20,485 with game.batch, measure.contrast and game.rekey (§PW271, §PW272, §PW276).
#: 21,262 with project.inventory and revision.ask, .open and .close (§PW299, §PW301).
#: 21,720 with panel.build and panel.capture (§PW316).
#: 22,237 with revision.turn, .check, .settings and the hook verb (§PW306, §PW307).
#: 22,842 with sound.speak, voice.design and voice.choose (§PW314, §PW321).
#: 23,302 with voice.lines, sound.speech and provenance.borrow (§PW322-§PW325).
#: 23,916 with reference.frames, measure.pressure, icons.build and words.glyphs.
#: 24,640 with game.text_fit and the four kit verbs (§PW336, §PW340-§PW343).
#: 25,256 with measure.flashes, engine.check, game.record_flow and game.crash_read
#: (§PW354, §PW358, §PW360, §PW361).
#: 25,868 with game.test, game.export_smoke, tables.check and engine.perf.
#: 26,626 with clip.camera, a cutscene's camera declared and built (§PW372).
#: 27,598 with verdict.answer and the four review operations (§PW375, §PW377).
#: 28,236 with revision.outside and the three reference reads (§PW378-§PW380).
#: 28,940 with reference.events, .compare, .transcription and .transcribed
#: (§PW381-§PW383).
#: 29,686 with capture.again (§PW418).
#: 30,148 with video.cut, verdict.move and loop.report (§PW429, §PW436, §PW444).
#: 30,784 with project.adoption and engine.run_declared (§PW59, §PW467).
#: 30,929 with game.boot (§PW469).
#: 31,060 with game.pack (§PW470).
#: 31,210 with picture.sew (§PW474).
#: 31,375 with reference.concept (§PW477).
#: 31,531 with reference.sample (§PW480).
#: 31,620 with migrate, the one command that carries a project across the layout
#: break, which no adopter can do without (§PW520).
#: 31,771 with clip.shots (§PW372).
#: 31,930 with verdict.place (§PW549).
#: 32,077 with clip.timeline (§PW554).
#: 32,212 with sound.stems (§PW558).
#: 32,372 with music.from_midi (§PW559).
#: 32,532 with music.from_audio (§PW559).
#: 32,841 with picture.copies (§PW585).
#: 33,080 with music.track (§PW611).
#: 33,313 with game.compare_runs (§PW612).
#: 33,464 with verdict.target (§PW620).
#: 33,602 with mesh.budget (§PW634).
#: 33,999 with accept.first and game.replay_rates (§PW637, §PW640).
#: 34,288 with stock.find and stock.fetch (§PW673, 2026-10-31).
#: 34,573 with render.in_game and level.probe (§PW495, §PW202, 2026-11-03).
#: 34,871 with level.validate and level.compile (§PW203, 2026-11-03).
#: 35,251 with level.curve and level.trace (§PW204, §PW327, 2026-11-04).
#: 35,548 with level.fields and level.reader (§PW608, 2026-11-04).
#: 35,996 with picture.upscale (§PW689, 2026-11-04).
#: 36,295 with video.buy (§PW692, 2026-11-19).
#: 36,776 with video.safe_area, store.thumbnail and store.thumbnails (§PW698, §PW699,
#: 2026-11-19).
#: 37,393 with video.measure and video.pauses (§PW707, 2026-11-23).
#: 38,009 with video.sheet, video.labels, capture.instance and store.description
#: (§PW708 to §PW711, 2026-11-23).
#: 38,702 with video.library and video.claims (§PW714, §PW716, 2026-11-23).
#: 39,160 with stock.commons, voice.find and voice.compare (§PW718, §PW719).
HELP_TOP = 39_800
#: A search's answer over its default budget of 24 samples: 3,739.
#: 4,019 where it fails with its best on an edge, which `at_bound` and `stopped` now
#: say, so a range that cut the answer off is not read as unreachable (§PW442).
SEARCH = 4_200


def _size(value) -> int:
    return len(json.dumps(value, default=str))


def _largest_error() -> int:
    found = 0
    for refuse in (
        lambda: errors.explain("spec.unkown-measure"),
        lambda: config.load(".").get("render.nope"),
    ):
        with pytest.raises(PolyweaveError) as refused:
            refuse()
        found = max(found, _size(refused.value.as_dict()))
    return found


def _helps() -> tuple[int, int]:
    parser = argparse.ArgumentParser(prog="python -m polyweave")
    verbs = parser.add_subparsers(dest="command")
    commands.add_operations(verbs)
    widest = max(len(one.format_help()) for one in verbs.choices.values())
    return widest, len(parser.format_help())


def _search() -> int:
    spec = Spec(
        asset="star",
        rung=None,
        predicates=(),
        search={"exposure": {"min": -1, "max": 1}, "key": {"min": 100, "max": 900}},
    )

    def evaluate(values):
        return {
            "passed": False,
            "score": 0.5,
            "predicates": [
                {"id": "tone", "value": 0.4, "margin": 0.5, "passed": False}
            ],
            "failed": ["tone"],
        }

    return _size(search.search(spec, evaluate, budget=search.BUDGET))


def test_every_session_read_stays_under_its_ceiling(capsys):
    widest, top = _helps()
    measured = {
        "describe()": (_size(describe.describe()), DESCRIBE),
        "capabilities(probe=False)": (_size(capabilities(probe=False)), CAPABILITIES),
        "largest refusal": (_largest_error(), ERROR),
        "widest verb --help": (widest, HELP_VERB),
        "top-level --help": (top, HELP_TOP),
        "search answer, 24 samples": (_search(), SEARCH),
    }
    with capsys.disabled():
        print("\nread                          chars   ceiling")
        for name, (size, ceiling) in measured.items():
            print(f"{name:<28} {size:>7} {ceiling:>9}")
    over = {name: v for name, v in measured.items() if v[0] > v[1]}
    assert not over, f"over budget: {over}; argue a raise beside the constant"


def test_a_long_allowed_list_is_cut_to_the_nearest_names():
    with pytest.raises(PolyweaveError) as refused:
        errors.explain("spec.unkown-measure")
    wire = refused.value.as_dict()
    assert len(wire["allowed"]) == errors.ALLOWED_CAP
    assert wire["allowed_total"] > errors.ALLOWED_CAP
    assert wire["did_you_mean"] == "spec.unknown-measure"
    assert "spec.unknown-measure" in wire["allowed"]
