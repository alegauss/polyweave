# Improvements

## Block A — What a tool call costs the turn

## Block B — Seeing the result cheaply

## Block C — The asset compiler

## Block D — Fetching from a paid service without surprise

### §PW730 Gating art a person supplied

Jogarei (D:\Git\japode\jogarei), 2026-11-25: buying a 3D TV host (Capi) from the owner's
own art, a front view the owner drew and supplied, not a picture polyweave bought.

`mesh.buy` refuses a picture `picture.gate` never passed, and `picture.gate` requires
`--outline`, "the declared silhouette they must match". For owner art there is no other
silhouette: the drawing is the canon. The call that worked:

```
polyweave picture.gate --candidates design/3d/capi/front.png --outline design/3d/capi/front.png
```

It passed with `silhouette_iou: 1.0`, a check that compares the picture with itself and
so checks nothing; the only real checks left were "a drawing, real alpha, touches no
edge".

Expected: a way to gate supplied art honestly, e.g. `picture.gate --supplied` (or
`--outline` optional) that runs the drawing checks (alpha, margin, coverage) and records
in the gate entry that the outline is the picture itself because a person supplied it,
so the ledger says what was and was not checked. Workaround: the picture passed as its
own outline, recorded in jogarei's commit d7d3e7c.

Guard: an agent could call `supplied` on a picture it bought and skip the silhouette,
which is an agent passing its own look. So `supplied` is refused where the picture's
lineage reaches a purchase (what `provenance.generated` already computes), `mesh.buy`'s
`views` are gated the same way, and the gate entry says `outline: supplied`. Tests:
owner art passes with that entry; a bought picture under `supplied` is refused.

### §PW731 A quote that re-derives the price row

Jogarei (D:\Git\japode\jogarei), 2026-11-25. The project's `[service.meshy] prices = {
"meshy-7.1" = 20, "meshy-7.1:textured" = 30 }`.

```
polyweave purchase.quote --operation mesh.buy --arguments @design/3d/capi/meshy-order.json
```

with `"texture": true, "model": "meshy-7.1"` in the file answered `price: 20.0, after:
80.0`: the plain row. The `mesh.buy` that followed with `--texture true` was charged 30
(balance 1765 to 1735, `expected_credits: 30.0` on the ledger), so the buy itself read
the textured row and only the quote did not.

The cause is wider than texture. `surface/quote.py` re-derives the row itself and passes
only `rendering_speed` as the variant, so every operation that picks its row another way
is quoted wrong: `mesh.buy` reads `<model>:textured`, `style.train` reads `<kind>:train`
and has no `model` parameter at all, and `picture.vary` with a cut adds the `CUT` row.

Expected: each paid operation registers how it prices its arguments, and the quote calls
that rather than guessing, so the number before a spend is the one the ledger expects.
Tests: a textured mesh, a training run and a variation with a cut, each quoted at what
the call's own pricing returns.

### §PW732 Meshy's auto-rig and animation library as operations

Jogarei (D:\Git\japode\jogarei), 2026-11-25: after buying a textured mesh of a TV host
through `mesh.buy`, the next step was Meshy's auto-rig, and polyweave has no operation
for it.

Meshy's docs (docs.meshy.ai/en/api/rigging, /animation, /pricing, read that day): `POST
/openapi/v1/rigging` with `input_task_id` (a Meshy task) or `model_url` (a .glb),
`animation_type` biped or quadruped, `skeleton_template` (meshyrig 24 bones, mixamo,
blender_rigify_basic_human, ...), `height_meters`; returns `rigged_character_glb_url` /
`_fbx_url` and basic walk/run animations; 5 credits a request, refunded on failure; the
face must point +Z; 422 when pose estimation fails. Animations: `POST
/openapi/v1/animations` with `rig_task_id` and up to 10 `action_ids` from `GET
/openapi/v1/animations/library` (free), 3 credits an action.

Without an operation the rig would be bought by calling the API directly: outside the
ledger, the budget and the balance reading either side, which is what polyweave is for.
The project paused 3D before doing so (jogarei JO188), so no workaround exists.

Expected: `mesh.rig` (a ledgered mesh's task or a .glb, skeleton and type as parameters,
the rigged .glb recorded against the mesh it rigs) and `mesh.animate` (library actions
by id, the library free to list), priced and ledgered like `mesh.buy`. Both go through
`S.provider` so Tripo's rig can follow. The free local fit (`layers/motion/skeleton.py`)
is named as `cheaper`. Tests: a 422 or a refunded failure leaves no charge.

## Block E — One world with the engine

## Block F — Motion

## Block G — Geometry as a declaration

## Block H — Proof on a real game

## Block I — Voxel models from a declaration

## Block J — A bar a person sets once

## Block K — Reached without reading the source

### §PW449 Driven from a second MCP client

The server is MCP and nothing in the protocol ties it to Claude Code, but everything
that teaches an agent to use it arrives with the Claude Code plugin: the skill, and the
hook that guards derived files. Another client, such as Cursor or Codex, gets the tools
list and nothing else. Whether an agent there gets a call right the first time, which is
the project's one test of a feature, has never been tried.

MCP directories in 2026 compare Blender, Godot and Unity servers side by side, and they
are where a developer looks for one. Being listed there is free reach, but only honest
once the surface has been driven from a client without the skill.

The run is the line: set the server up in Claude Desktop, the client the owner has
(2026-10-15), ask it for one asset end to end, and file what it got wrong as friction.
Two findings are expected and are the reason to do it before any listing. Whatever the
skill alone teaches has to move into tool descriptions or `describe`. And every promise
that relies on the skill or a hook, rather than the server, is named; PW443 is the first
of those.

Evidence that it landed: a second client builds, checks and offers one asset for a
verdict, and each gap it met is a filed line.

## Block L — What a run leaves as evidence

## Block M — What a game needs beyond the look

## Block N — Pictures held to a canon

## Block O — A person sees and answers

### §PW733 A timed overlay burned in by video.cut

Found in Jogarei TV's Steam deals pilot (2026-11): a price block had to stay readable
over a moving trailer. `video.cut` joins footage and voice and muxes subtitles as a
selectable `mov_text` track (`layers/store/video.py`), but has nothing that burns a
graphic over a clip, so the pilot burned an ASS track with FFmpeg after the cut, outside
its record. The same gap holds for any title, caption or lower third.

Wanted: an overlay table in the `.cut.toml`, either a project-owned `.ass` file or a
placed picture with an absolute interval, composited in the same encode and recorded as
a visual input. The table is a format change, so it goes in `docs/specs/video.md`. An
`.ass` overlay is held, before encoding, to the check `video.safe_area` already runs
(`layers/store/safe.py`), and an interval preview (PW713) shifts the overlay with the
rest. Subtitles stay muxed.

Tests: a block shown through its two intervals with the uncovered footage between them,
an overlay outside the safe box refused before ffmpeg runs, and a preview window that
starts mid-overlay.

### §PW734 A local vision description of each frame

Found in urdido (UR93, 2026-11-29), from Jogarei's Radar de Ofertas. To pin "olha o
tamanho desse bicho" to the monster in a store trailer, the agent needed the second
where the monster first appears. It pulled a contact sheet with ffmpeg, looked at it,
and read 41.5 s off a frame by eye. urdido now indexes a clip's shot cuts, black and
still stretches (`urdido footage`), but a shot still has no words saying what it shows,
so a pin cannot name what it wants.

What exists in polyweave:

- `picture.faults` (`layers/picture/faults.py`) already reaches the local `[vision]`
  server (Ollama, refused when not on this machine), but asks only its fixed fault list.
- `picture.describe` is a paid Ideogram call that turns an approved picture into a
  `json_prompt`; it spends per frame and is meant for re-drawing, not for finding.

Wanted: an operation that asks the local model what each frame of a batch shows, one
sentence plus the on-screen text, taking pictures or a video with times. It shares
`picture.faults`' client (`_server`, `_sized`, `_asked`) and its local-only refusal, and
caches by sha256, model and prompt version under `.polyweave/`, since a frame urdido
extracts has no record. urdido would extract one key frame per shot and store the
sentences in its footage index; a pin (`at = { find = "the big monster" }`) then picks
the best-matching shot.

No workaround was written in urdido: the remainder of UR93 waits on this line.

## Block P — Music and sound a game can ship

### §PW729 A local voice service beside ElevenLabs

Found trying VoiceStudio 0.5.8 (github.com/debpalash/VoiceStudio) in place of ElevenLabs
for urdido narration and Jogarei's /tv/ (2026-11-24).

**Today.** `voice.lines` and `sound.speak` resolve `[service]`, but every purchase is
`S.buy(elevenlabs.SERVICE, ...)` (`layers/sound/sound_buy.py`), where `mesh.buy`
dispatches by `S.provider`. The fix is that dispatch, with a `speech` medium so
`sound.buy` refuses a service that only speaks, and a service with no balance to read.
Jogarei worked round it with `site/scripts/tv-voice.mjs`, which shells out to the
VoiceStudio CLI per line and keeps its own cache and manifest outside polyweave's
ledger.

**VoiceStudio.** A local backend, address in `%APPDATA%\VoiceStudio\backend.json`
(default `http://127.0.0.1:3900`, no key on loopback). `POST /generate` takes `text`,
`profile_id`, `engine`, `language`, `seed`, `instruct`; `POST /v1/audio/speech` is
OpenAI-compatible. Voices are local profile ids; the engine is chosen per request.

**Wanted.**
1. A `voicestudio` service: profile id as voice, `engine`, `language` and `seed` in the request, WAV converted to what `[words] voiced` asks.
2. Price zero and no balance, but the same ledger, records, `retake`, `adopt` and sitting as a bought take.
3. The record keeps `engine`, `seed` and the model's licence.
4. Licence is per engine: OmniVoice's weights are CC-BY-NC, VoxCPM2's Apache-2.0 (`voicestudio --json models list`, `license_info`). A non-commercial take is recorded as such, and `[project] sells` with `game.release_check` (PW448) refuses it.
5. VoxCPM2 took about 3.5 min per 10 s on an 8 GB GPU: a long per-line timeout, and a plan that states time, not price.

**Trap.** `voices design --engine voxcpm2` renders its reference with OmniVoice; design
through `/generate` with no profile, then clone that output.

## Block Q — Words held to the world

## Block R — Levels measured before a person plays them

### §PW327 Playtest traces measured beside the declared curve

Found in starship while planning its Block V (RK176, RK177): the owner finds the waves
unbalanced and wants balance measured, not felt.

PW205 measures what a wave declares: Spinhold's `dev/level_probe.gd` reads each
`phase_<n>.waves.toml` through `WaveFile`, so formations, rails, `follow` and `sway`
arrive as spawns, and reports the phase's threat, peak and median alive and longest gap
through `level.probe`, held as a curve by `game/waves/phases.levels.toml`. It cannot
measure what happened when a person played the phase, and it answers totals, not
seconds.

What starship still needs from polyweave:

- **A trace contract.** The game writes one event per line, each stamped with phase,
  wave and second: `spawn` (kind, weight), `kill` (kind, time alive), `hit` and
  `life_lost`. polyweave reads one trace or many and gives, per second, damage taken,
  kills and enemies alive, averaged across runs.
- **The declared curve beside it.** The same pressure per second, entering and alive in
  the two bounding cases (every enemy killed on landing; nothing killed until the time
  limit), laid under the trace so where players struggle is read against what the wave
  asked.
- **A spec over both.** Bounds such as "alive pressure never above N" and "each phase's
  peak above the one before", checked by `accept.check` and failing with the rule
  named. A person sets the bounds; the feel stays a verdict.

Until it lands, starship keeps the per-second pass in `dev/pressure.gd`, named against
this line.

## Block S — Playing the game, not only rendering it

## Block T — Adopting polyweave in a project

## Block U — A window on everything a project governs

### §PW311 The window proved on Starship

Every block here that reached a person was finished only when a real owner used it.
PW287 through PW295 were each found by Starship's owner on a review page that passed
every test. The window is the same kind of surface, so it is proved the same way.

On Starship, the owner does the following in their own language:
- opens the project in the window;
- finds one generated picture and one sound through the inventory, without typing a path;
- marks where the picture is wrong;
- asks for a change in their own words;
- answers the session's questions;
- judges the result in the sitting it ends on.

One of the two revisions should need a paid call, so the price stop (PW308) is exercised
on a real balance under a small ceiling. One should reach a dependent, so the scope
question (PW309) is seen.

The evidence is the two closed revision records, the screenshots of each step taken
before handing the window over, and every friction filed as its own line in this block.
It is not a test run. A change of plan that the owner asks for mid-way ("undo, try the
other palette") is part of what is being proved, because a revision a person refines
several times is the case this block exists for.

## Block V — Parts every game repeats, installed already proved

### §PW368 Declared states and transitions

Menus, characters and the flow of a game are each a state machine written by hand, and
the failure is structural: a state no transition reaches, or one with no way out that
was not meant to be final, found only by a person who walks into it.

A kit could let the project declare its states and transitions, generate the skeleton
the code fills in, and check in the gate that every state is reachable from the start
and has an exit unless it is declared final. The check is the valuable half, since it
needs no run.

It is the most opinionated kit in this block: games structure their state very
differently, and a skeleton that suits one may fight the next. So it stays an idea until
Starship and Cottony both show code it would replace, at which point the shape it should
take is read off that code rather than invented here.

## Block W — A core that grows by layers

## Block X — The site on the shared design system
