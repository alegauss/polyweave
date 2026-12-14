# Improvements

## Block A — What a tool call costs the turn

## Block B — Seeing the result cheaply

## Block C — The asset compiler

## Block D — Fetching from a paid service without surprise

### §PW741 Narrated-cut catalogue and claims leave for urdido

Where it showed up: urdido (UR34), the video framework extracted from marketing's
`video-maker/`. On 2026-12-14 the owner settled the boundary: urdido owns an authored
narrated cut (declaration, timeline, cards, mix, review, claims, publishing); polyweave
owns the media primitives (stock, capture, voice and word times, HTML to still,
measuring a finished file, frames, provenance, budgets).

PW714 and PW716 were filed from marketing before urdido existed and shipped
`video.library` (layers/store/library.py) and `video.claims` (layers/store/claims.py).
urdido keeps its own (`library.py`, `claims.py`), and no project calls polyweave's: a
search of urdido, marketing, games, Spinhold and Cottony finds none.

Not part of this: `video.cut` is PW429's teaser cut from captured runs, which Spinhold
RK223 still plans to use, and `video.check` (PW712), its interval review (PW713) and
progress (PW715) are that cut's own preflight and review over `*.cut.toml`. urdido reads
`video.toml`, so they duplicate nothing there; they stay.

What polyweave should do: mark `video.library` and `video.claims` deprecated in
`describe`, naming urdido as where a narrated cut keeps its catalogue and claims, and
drop them after one release. Their seams go with them: a cut's `[video] library` key
(refused with the same note once dropped) and `store.description`'s citing of claims.
Where either holds something a primitive needs (a sha256 or licence read urdido lacks),
move it into a primitive first and file the urdido side as a UR line.

Done when `describe` lists neither, `video.cut` still builds a teaser without them, and
urdido names each polyweave primitive its checks use.

## Block E — One world with the engine

### §PW740 Headless engine runs start with no window

Seen on 2026-12-04 from the jogarei session: another Claude Code session was running
`python -m pytest -q` in this checkout, and the owner saw Godot icons appearing and
vanishing in the Windows taskbar for the whole run. The process tree at that moment:

```
python -m pytest -q
  Godot_v4.7.1-stable_win64_console.exe --headless --path <pytest tmp>\test_a_broken_audio_runtime_fa0\game
      --quit-after 10000000 --script res://addons/polyweave/audio/proof.gd
    Godot_v4.7.1-stable_win64.exe  (same arguments)
```

PW296 made a *capture's* window start minimised; this is the other path, an engine run
with `--headless`, and the suite runs many of them.

Where: `engine._launch` in `src/polyweave/layers/engine/engine.py` starts nearly every
engine run (`run`, every `--import`, pack, frame cost, testing, integrity, export smoke)
with `subprocess.Popen` and no `creationflags`. With no parent console, Windows gives
the `_console.exe` wrapper a fresh console window. `kernel/jobs/process.py` already
passes `CREATE_NO_WINDOW`; `game.open`'s headless start in `driving.py` has its own
`Popen` and does not.

What polyweave should do: at that seam, not per caller, a Windows command holding
`--headless` starts with `creationflags=CREATE_NO_WINDOW` (a `STARTUPINFO` with
`SW_HIDE` if the GUI child still shows); `game.open` headless adds the flag beside its
process group. Output must still come back through the pipe. A capture that needs a
window keeps PW296's behaviour. Tests: the flag reaches `_launch` and `game.open` for a
headless command, and not for a windowed capture.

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

## Block P — Music and sound a game can ship

### §PW739 VoiceStudio started when it is not running

Found in Jogarei (JO388), 2026-12-04. VoiceStudio's headless backend, started through
its CLI (`voicestudio.exe voices list`), closes itself after a quiet spell; the next
`urdido prepare ... --service voicestudio --execute`, which calls `voice.lines`, is
refused with `fetch.service-error` "VoiceStudio could not be reached at
http://127.0.0.1:3900/generate". The remedy says to start VoiceStudio by hand.

Jogarei's reader (site/scripts/tv-voice.mjs, `ensureBackend`) and its urdido test driver
(site/scripts/tv-urdido.mjs) both work round it: probe `/v1/models`; if it does not
answer, run the CLI once (any command starts the backend headless) and wait up to five
minutes. `%APPDATA%\VoiceStudio\backend.json` holds the stage (`starting`, `ready`) and
the address while it runs.

Do: an optional start hook on the adapter, called by the service seam before `submit`
when the base is loopback and does not answer. VoiceStudio's starts the CLI, found as
`engine.find` finds Godot (`[paths] voicestudio`, then `$VOICESTUDIO_CLI`, then PATH),
detached and with no window (§PW740), waits for `backend.json` to read `ready`, and
refuses only when it does not come up, saying how long it waited and naming the address
`backend.json` gives where it differs from `base`. Only an executing buy starts it: a
plan starts nothing and reports whether the backend is up.

Tests: an unreached base starts the CLI once and the take goes through; no CLI found
keeps today's refusal with the lookup named; a plan never starts it; a remote base is
never started. Then both Jogarei workarounds go.

## Block Q — Words held to the world

## Block R — Levels measured before a person plays them

### §PW327 Playtest traces measured beside the declared curve

Found in starship while planning its Block V (RK176, RK177): the owner finds the waves
unbalanced and wants balance measured, not felt.

Two of the three parts it asked for have shipped. `level.trace`
(layers/engine/playtest.py) reads one trace or many, one event per line, and gives each
event per second and how many were alive, averaged over runs. `measure.pressure` (PW330,
layers/engine/pressure.py) gives a wave timeline's threat per second, entering and alive
in the two bounding cases (every enemy killed on landing; nothing killed until the wave
ends). PW205's `level.probe` and `level.curve` hold a phase's totals.

What is still missing:

- **The two on one axis.** A phase's trace and its declared pressure, second by second
  in one answer, so where players struggle is read against what the wave asked; the
  trace names its phase and wave, so the pairing is by those, not by file order.
- **A spec over both.** Bounds such as "alive pressure never above N" and "each phase's
  peak above the one before", checked by `accept.check` and failing with the rule
  named. A person sets the bounds; the feel stays a verdict.

It waits on Spinhold RK313, which writes the traces from real play; without them the
overlay has nothing measured to show. Until it lands, Spinhold keeps the per-second pass
in `dev/pressure.gd`, named against this line.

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
