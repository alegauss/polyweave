// Generated from `python -m polyweave describe` by tools/operations_ts.py (§PW377).
// Do not edit: run `python tools/operations_ts.py`. tests/test_operations_ts.py
// fails when this file and describe disagree.

import type { Client } from './client'

/** Check one picture against one spec: each predicate's value, verdict and margin. */
export interface AcceptCheckArgs {
  /** the acceptance spec, as a path under the project */
  spec: string
  /** the picture to check, as a path under the project */
  subject: string
  /** the rung the picture was made at, if known */
  rung?: "sphere" | "preview" | "final" | ""
  /** the project the paths resolve against; default "." */
  root?: string
}

/** The same spec, held to where the asset stands in a capture (§PW112). */
export interface AcceptCheckScreenArgs {
  /** the acceptance spec, as a path under the project */
  spec: string
  /** the project the spec and capture are under; default "." */
  root?: string
}

/** Measure a picture and write its first spec, never over one (§PW637). */
export interface AcceptFirstArgs {
  /** the picture to measure, under the project */
  artefact: string
  /** predicates without min or max: {"measure": "luma_p99", "bound": "max"}, bound min, max or both */
  predicates: unknown[]
  /** the asset; the picture's name if unset */
  asset?: string
  /** the share of each value a bound leaves; from 0 to …; default 0.1 */
  room?: number
  /** where the spec goes; [paths] specs if unset */
  specs?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Every spec under `[paths] specs` against the artefact it names (§PW111). */
export interface AcceptVerifyArgs {
  /** the project the specs and artefacts are under; default "." */
  root?: string
  /** where the specs are; [paths] specs by default */
  under?: string
}

/** Where one item stands, in one read: shape, bar, artefact, verdict and budget. */
export interface AssetBriefArgs {
  /** the asset's name, or an id project.inventory gave the item */
  asset: string
  /** the project the asset is in; default "." */
  root?: string
}

/** Write a calibration's proposed bounds into the spec, leaving a person's alone. */
export interface CalibrateApplyArgs {
  /** the acceptance spec the proposal was measured on */
  spec: string
  /** what calibrate.run returned */
  proposal: Record<string, unknown>
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Render an accepted picture again under harmless changes, and propose its bounds. */
export interface CalibrateRunArgs {
  /** the acceptance spec, as a path under the project */
  spec: string
  /** the render a person accepted, with its record */
  accepted: string
  /** how many spreads of noise a bound leaves; from 0 to …; default 3.0 */
  multiple?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Take a recorded picture again from its record, only the environment changed. */
export interface CaptureAgainArgs {
  /** a picture capture.run recorded, under the project */
  picture: string
  /** settings that change, such as {"locale": "pt_BR"}; the rest are the record's */
  environment?: Record<string, unknown>
  /** the project the engine runs; default "." */
  root?: string
  /** refuse, as require does, rather than report a failed run; default false */
  strict?: boolean
}

/** Render a local HTML card to a still, after its fonts and pictures have loaded. */
export interface CaptureCardArgs {
  /** the card's HTML file, under the project */
  html: string
  /** where the still is written, as a .png */
  out: string
  /** its width and height in CSS px, as [2048, 1152]; default [1920, 1080] */
  viewport?: unknown[]
  /** device pixels per CSS px; from 0.5 to …; default 1.0 */
  scale?: number
  /** CSS selectors whose elements' boxes are answered */
  bounds?: unknown[]
  /** the box the named elements stay in, [l, t, r, b] in CSS px */
  safe?: unknown[]
  /** areas the elements must not reach, by name, [l, t, r, b] */
  exclude?: Record<string, unknown>
  /** URL parts or console words that may fail without refusing it */
  allow?: unknown[]
  /** CSS selectors whose text is checked as a viewer meets it */
  guard?: unknown[]
  /** names a line break must not split, as WordPress */
  names?: unknown[]
  /** the project the paths resolve against; default "." */
  root?: string
}

/** The settings this project says a picture depends on. */
export interface CaptureDeclaredArgs {
  /** the project whose [capture] declared is read; default "." */
  root?: string
}

/** Plan, bring up, reset, take down or read a declared product instance (§PW710). */
export interface CaptureInstanceArgs {
  /** the *.instance.toml, under the project */
  fixture: string
  /** what to do with it; default "plan" */
  action?: "plan" | "up" | "reset" | "down" | "status"
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Every frame between two marks the script prints, at the engine's fixed rate. */
export interface CaptureMovieArgs {
  /** the scene script that flies the shot */
  script: string
  /** the folder the frames go to, under the project */
  out: string
  /** the project the engine runs; default "." */
  root?: string
  /** the settings to take it in; [capture] where unset */
  environment?: Record<string, unknown>
  /** the script's own arguments; default [] */
  args?: unknown[]
  /** write the sequence's record; default true */
  record?: boolean
}

/** Take a picture in a stated environment, and check it was the stated one. */
export interface CaptureRunArgs {
  /** the scene script, as a path under the project */
  script: string
  /** the line naming the picture, as a pattern */
  expect: string
  /** the project the engine runs; default "." */
  root?: string
  /** the settings to take it in; [capture] where unset */
  environment?: Record<string, unknown>
  /** write the environment beside the picture; default true */
  record?: boolean
  /** refuse, as require does, rather than report a failed run; default false */
  strict?: boolean
  /** the script's own arguments, e.g. ["--boss", "--frames=420"]; they go after the engine's and after --, beside the environment's; default [] */
  args?: unknown[]
  /** a group the script reports with a `visible: <group>` line; the run is taken again until it does */
  until_visible?: string
  /** how many runs until_visible may take; from 1 to 20; default 3 */
  tries?: number
  /** the frame budget; [engine] frames if unset; from 1 to 1e+07 */
  frames?: number
  /** the wall clock; [engine] timeout if unset; from 1 to …; in s */
  timeout?: number
}

/** Film a web page as a clip, playing the declared steps in a recording browser. */
export interface CaptureWebArgs {
  /** the *.web.toml, as a path under the project */
  source: string
  /** where the WebM is written; the visit's own out otherwise */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Build a declared camera move, its shots cut one to the next, into a Godot scene. */
export interface ClipCameraArgs {
  /** the *.camera.toml, relative to the project */
  source: string
  /** the folder the scene is written to; beside the source if unset */
  out?: string
  /** the project the clip belongs to; default "." */
  root?: string
}

/** What a written file actually carries, read back off the file itself. */
export interface ClipCompiledArgs {
  /** a compiled animation file */
  path: string
}

/** One clip, checked for being motion at all. */
export interface ClipNewArgs {
  /** what the clip is called */
  name: string
  /** how long it lasts; from 0 to …; in s */
  duration: number
  /** the rate it is authored at; from 1 to …; default 24 */
  fps?: number
  /** each joint's keyed properties, if any */
  channels?: Record<string, unknown>
  /** the easing between keys; default "linear" */
  easing?: "linear" | "step" | "ease"
}

/** Read one back, refusing a file that is TOML and is not a clip. */
export interface ClipReadArgs {
  /** the clip file, as a path under the project */
  path: string
  /** the project the path resolves against; default "." */
  root?: string
}

/** The same shape over a different span — the change that gets made most. */
export interface ClipRetimeArgs {
  /** the clip, as clip.read or clip.new returns it */
  subject: Record<string, unknown>
  /** the new span; from 0 to …; in s */
  duration: number
}

/** A key set or replaced, as a new clip. The change an agent makes directly. */
export interface ClipSetKeyArgs {
  /** the clip, as clip.read or clip.new returns it */
  subject: Record<string, unknown>
  /** the joint keyed */
  joint: string
  /** the property keyed on it */
  prop: string
  /** where in the clip; from 0 to …; in s */
  when: number
  /** the value at that moment */
  value: unknown
  /** the easing into this key; the clip's if empty */
  ease?: string
}

/** Frame every shot of a camera clip in the running game and lay them out to judge. */
export interface ClipShotsArgs {
  /** the *.camera.toml the game's camera was built from */
  source: string
  /** the folder the shots and the sitting are written to */
  out: string
  /** the built camera's node in the running game; or give clip */
  camera?: string
  /** the built clip's .tscn, stood up when the game is not playing it */
  clip?: string
  /** with clip: anchor to node path, where the node is not so named */
  anchors?: Record<string, unknown>
  /** with clip: Path:method placing a point, for a world not Cartesian */
  place?: string
  /** a game.open session, opened with display */
  session?: string
  /** the game's own flags */
  args?: unknown[]
  /** how far through each shot's hold it is framed; from 0 to 1; default 0.5 */
  into?: number
  /** shot number to a path under the project, each written with its record so capture.again frames it again */
  keep?: Record<string, unknown>
  /** node paths hidden while framing, as a cutscene hides its HUD */
  hide?: unknown[]
  /** frames a second of a loop of the whole clip played on the page; 0 for none; from 0 to 30; default 0 */
  loop?: number
  /** the project the clip belongs to; default "." */
  root?: string
}

/** Build keyed tracks of a scene's own properties into a scene the game plays. */
export interface ClipTimelineArgs {
  /** the *.timeline.toml, relative to the project */
  source: string
  /** the folder the scene is written to; beside the source if unset */
  out?: string
  /** the project the timeline belongs to; default "." */
  root?: string
}

/** Write the authored clip, the source and not an export, and say where. */
export interface ClipWriteArgs {
  /** the clip, as clip.read or clip.new returns it */
  subject: Record<string, unknown>
  /** where the clip file is written */
  path: string
  /** the project the path resolves against; default "." */
  root?: string
}

/** An asset put where it will actually be seen, written with its record. */
export interface ComposePlaceArgs {
  /** the asset's picture, by path */
  asset: string
  /** the scene or background it is put in, by path */
  into: string
  /** where the composed picture is written */
  out: string
  /** where it stands, [x, y] in pixels; default [0, 0] */
  at?: unknown[]
  /** the width it is drawn at, if not its own */
  width?: number
  /** what `at` names; default "footprint" */
  anchor?: "footprint" | "centre"
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Several pictures laid out on one sheet, in order, written with its record. */
export interface ComposeSheetArgs {
  /** the pictures, each a path or {"path", "box", "scale"}: box [x0, y0, x1, y1] pixels, shares of 1 or a region the capture printed */
  tiles: unknown[]
  /** where the sheet is written */
  out: string
  /** how many across; square if unset */
  columns?: number
  /** each tile's cell; from 8 to …; in px; default 256 */
  cell?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** What a file costs the game to draw: the numbers a cost predicate bounds. */
export interface CostReadArgs {
  /** the mesh, voxel model or texture, under the project */
  of: string
  /** the project the path resolves against; default "." */
  root?: string
}

/** Every reference that resolves to nothing and every script that does not parse. */
export interface EngineCheckArgs {
  /** the Godot project: the folder of project.godot; default "." */
  root?: string
  /** repoint moved references and remove orphaned .uid and .import; default false */
  fix?: boolean
  /** import headless and parse every script, where an engine is set; default true */
  parse?: boolean
}

/** What a change costs: one timing script on two builds, and how sure the gap is. */
export interface EngineCostArgs {
  /** the timing script, as a path under the project */
  script: string
  /** the line holding its numbers, as a pattern; name=number pairs */
  expect: string
  /** the revision to compare with; default "HEAD" */
  against?: string
  /** the revision measured; the working tree if unset */
  on?: string
  /** runs each side, alternating; from 2 to 20; default 5 */
  runs?: number
  /** the script's own arguments, after --; default [] */
  args?: unknown[]
  /** only these names off the line; default [] */
  measures?: unknown[]
  /** no window, for a CPU-only script; default false */
  headless?: boolean
  /** each run's frame budget; the project's */
  frames?: number
  /** each run's wall clock; in s */
  timeout?: number
  /** the project the engine runs; default "." */
  root?: string
}

/** The engine binary: what the project names, then $GODOT, then PATH. */
export interface EngineFindArgs {
  /** the project whose [paths] godot is read; default "." */
  root?: string
}

/** Each declared scene measured and held to its budget and this machine's baseline. */
export interface EnginePerfArgs {
  /** the [perf.<name>] budgets to run; every one declared where unset; default [] */
  scenes?: unknown[]
  /** write this run as the baseline for this machine and device; default false */
  rebase?: boolean
  /** the Godot project whose scenes these are; default "." */
  root?: string
}

/** For each preset, the settings that fit its frame budget and lose least (§PW367). */
export interface EnginePresetSearchArgs {
  /** the scene searched, as res://… */
  scene: string
  /** each preset's frame budget at p95, in ms: {low: 33.3, high: 8.3} */
  budgets: Record<string, unknown>
  /** the values each setting may take, full quality first */
  grid?: Record<string, unknown>
  /** frames timed in each run; from 10 to …; default 120 */
  frames?: number
  /** the Godot project the scene is in; default "." */
  root?: string
}

/** Run one scene script and say what happened: the verdict, not the log. */
export interface EngineRunArgs {
  /** the scene script, as a path under the project */
  script: string
  /** the line that means it worked, as a pattern */
  expect: string
  /** the project the engine runs; default "." */
  root?: string
  /** the named groups of expect that are paths it must have written; default [] */
  produces?: unknown[]
  /** the frame budget; the project's if unset */
  frames?: number
  /** the wall clock; the project's if unset; in s */
  timeout?: number
  /** run with no window; default false */
  headless?: boolean
  /** user arguments passed after the script; default [] */
  args?: unknown[]
}

/** Run a game's declared engine runs, each judged by the line it prints (§PW467). */
export interface EngineRunDeclaredArgs {
  /** the [run.<name>] names to run; every one if empty; default [] */
  runs?: unknown[]
  /** the project whose polyweave.toml declares them; default "." */
  root?: string
}

/** Every state machine the game's scripts write, held to reach and leave each state. */
export interface EngineStatesArgs {
  /** the Godot project whose scripts are read; default "." */
  root?: string
}

/** Run one script over every combination of arguments, and keep the runs that show a pattern (§PW250). */
export interface EngineSweepArgs {
  /** the scene script, as a path under the project */
  script: string
  /** each argument's values, as {"seed": [1, 2], "policy": ["a"]} */
  grid: Record<string, unknown>
  /** the log line a run must show to be a hit */
  pattern: string
  /** the project the engine runs; default "." */
  root?: string
  /** user arguments every run is given as well; default [] */
  args?: unknown[]
  /** stop after this many hits; 0 runs all; from 0 to …; default 0 */
  first?: number
  /** how many runs at once; from 1 to 16; default 4 */
  lanes?: number
  /** each run's frame budget; the project's */
  frames?: number
  /** fly it again though this build was swept; default false */
  again?: boolean
  /** draw each run, as capture.run does; default false */
  display?: boolean
}

/** Send several commands to a held game in one call, answering each (§PW271). */
export interface GameBatchArgs {
  /** the session game.open answered */
  session: string
  /** the commands in order, each as the driver takes it: {"cmd": "input", "click": {"path": "UI/Play"}} */
  commands: unknown[]
  /** carry on past a refused command; default false */
  keep_going?: boolean
  /** the project the game belongs to; default "." */
  root?: string
}

/** Boot the game's main scene headless, quit, and say what it printed (§PW469). */
export interface GameBootArgs {
  /** the Godot project to boot; default "." */
  root?: string
}

/** Call a method the game exposes for setup, and answer what it returned. */
export interface GameCallArgs {
  /** the session game.open answered */
  session: string
  /** the node the method is on */
  path: string
  /** a method the game exposes for setup */
  method: string
  /** its arguments; default [] */
  args?: unknown[]
  /** the project the game belongs to; default "." */
  root?: string
}

/** End the game, and say whether it ended when asked. */
export interface GameCloseArgs {
  /** the session game.open answered */
  session: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Whether two runs' entity traces agree, and if not, which entity parted first, on which field, when and by how much (§PW612). */
export interface GameCompareRunsArgs {
  /** the first run's trace, .jsonl under the project */
  one?: string
  /** the second run's trace, held against the first */
  other?: string
  /** a distance per field, over [trace] tolerance; exact if unnamed */
  tolerance?: Record<string, unknown>
  /** the project the paths resolve against; default "." */
  root?: string
}

/** What a crash left: its error, script and line, the state and the log (§PW361). */
export interface GameCrashReadArgs {
  /** a capture a person sent; the newest on this machine where unset */
  capture?: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Each export preset built and launched, as a player would launch it (§PW363). */
export interface GameExportSmokeArgs {
  /** a kept flow to run in each export, through to the menu and back */
  flow?: string
  /** the presets to export; every one for this machine where unset; default [] */
  presets?: unknown[]
  /** frames the plain run plays before it quits; from 1 to …; default 120 */
  frames?: number
  /** also draw the first screen in a window, kept; default false */
  shot?: boolean
  /** the project the game belongs to; default "." */
  root?: string
}

/** Press an action or key, click, drag, turn the wheel or type; it lands next frame. */
export interface GameInputArgs {
  /** the session game.open answered */
  session: string
  /** an input action, pressed and released */
  action?: string
  /** a key by name, e.g. Space */
  key?: string
  /** a node's path to click at the centre of */
  click?: string
  /** a point in the viewport to click, or to turn the wheel at, [x, y]; default [] */
  at?: unknown[]
  /** press the action or key and keep it held; default false */
  hold?: boolean
  /** release an action or key held before; default false */
  release?: boolean
  /** the button a click or a drag presses: left, right or middle */
  button?: string
  /** make the click a double click; default false */
  double?: boolean
  /** modifiers on a key, click, drag or wheel: shift, ctrl, alt, meta; default [] */
  mods?: unknown[]
  /** a node's path a drag presses on, at its centre */
  drag?: string
  /** a point a drag presses on, [x, y]; default [] */
  drag_at?: unknown[]
  /** a node's path a drag lets go on, at its centre */
  to?: string
  /** a point a drag lets go on, [x, y]; default [] */
  to_at?: unknown[]
  /** points a drag passes through on its way, [[x, y], ...]; default [] */
  through?: unknown[]
  /** the frames a drag moves over, one motion each; from 1 to …; default 10 */
  frames?: number
  /** wheel steps, up above 0 and down below, at `at` or over `over`; default 0 */
  wheel?: number
  /** a node's path the wheel turns over */
  over?: string
  /** a string typed into the focused control */
  text?: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Write what the session did as a flow that replays without an agent (§PW214). */
export interface GameKeepArgs {
  /** the session game.open answered */
  session: string
  /** the flow file to write, under the project's tests */
  out: string
  /** what the flow proves, in a sentence */
  proves: string
  /** the steps of queries whose values the flow must see again; default [] */
  expect?: unknown[]
  /** the steps that were wrong turns, left out; default [] */
  drop?: unknown[]
  /** the project the game belongs to; default "." */
  root?: string
}

/** Launch the game held at its first frame, and answer the session to drive it with. */
export interface GameOpenArgs {
  /** the project the game belongs to; default "." */
  root?: string
  /** a scene to load instead of the main one, res:// */
  scene?: string
  /** seed for the global random functions; 0 leaves it; default 0 */
  seed?: number
  /** draw real pixels, through the offscreen route, so game.shot works; default false */
  display?: boolean
  /** [width, height] of the window; [capture]'s where unset */
  resolution?: unknown[]
  /** the game's language; [capture]'s if unset */
  locale?: string
  /** the game's own flags */
  args?: unknown[]
}

/** Export a preset as a pack and list what landed in it (§PW470). */
export interface GamePackArgs {
  /** the export preset, by its name in export_presets.cfg */
  preset: string
  /** the Godot project to export; default "." */
  root?: string
  /** the most the pack may weigh; nothing is held to one if unset; in MB */
  ceiling_mb?: number
}

/** The nodes a path, group or class finds, with their properties, the game held. */
export interface GameQueryArgs {
  /** the session game.open answered */
  session: string
  /** a node's path, from /root or from the main scene */
  path?: string
  /** a group, every node in it */
  group?: string
  /** a class, engine or script, every node of it */
  of_class?: string
  /** the properties to read; a default set if unset; default [] */
  properties?: unknown[]
  /** names the state kit declares, or ['*'] for every one; default [] */
  state?: unknown[]
  /** the project the game belongs to; default "." */
  root?: string
}

/** A run a player recorded, written as a flow game.replay runs in the gate (§PW360). */
export interface GameRecordFlowArgs {
  /** a record PolyweaveRecorder saved, as a path */
  record: string
  /** the flow file to write, under the project's tests */
  out: string
  /** what the flow proves, in a sentence */
  proves: string
  /** {path, property, equals} the run must end on, the bug's place; default [] */
  expect?: unknown[]
  /** the project the game belongs to; default "." */
  root?: string
}

/** Put a selector in place of each generated path an older flow reaches by (§PW276). */
export interface GameRekeyArgs {
  /** the flow file to re-key, as game.keep wrote it */
  flow: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Whether the driver could ship to a player: presets, autoloads, a pack (§PW215). */
export interface GameReleaseCheckArgs {
  /** the project the game belongs to; default "." */
  root?: string
  /** an exported .pck to look inside, or the macOS .app or .zip of one */
  pack?: string
  /** refuse on the first finding, as a gate; default false */
  strict?: boolean
}

/** Run a kept flow in one launch, no agent: every expectation held or the first that broke, with the frame it broke on (§PW214). */
export interface GameReplayArgs {
  /** the flow file game.keep wrote */
  flow: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** The determinism kit's run flown at several frame rates, each held tick by tick to the first, naming the first tick and name that differ (§PW640). */
export interface GameReplayRatesArgs {
  /** frame rates, the first the one the rest are held to */
  rates?: unknown[]
  /** the game, with the determinism kit installed; default "." */
  root?: string
}

/** Set a property for setup, such as the seed of a generator the game made itself. */
export interface GameSetArgs {
  /** the session game.open answered */
  session: string
  /** the node the property is on */
  path: string
  /** the property; a nested one as rng:seed */
  prop: string
  /** the value to set, as JSON; a vector or colour a list */
  value: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Save the screen as it is now, answering the path and size, not the picture. */
export interface GameShotArgs {
  /** the session game.open answered */
  session: string
  /** where the PNG goes, under the project */
  out: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Let a number of frames pass, then hold the game again. */
export interface GameStepArgs {
  /** the session game.open answered */
  session: string
  /** how many frames pass; from 1 to …; default 1 */
  frames?: number
  /** the project the game belongs to; default "." */
  root?: string
}

/** Every test of a game, run headless the one way, and what failed with its line. */
export interface GameTestArgs {
  /** test scripts to run; every one the convention finds where unset; default [] */
  scripts?: unknown[]
  /** the Godot project the tests are in; default "." */
  root?: string
}

/** Every visible Label and Button, and whether its text fits on screen (§PW336). */
export interface GameTextFitArgs {
  /** the session game.open answered */
  session: string
  /** a locale to switch the game to first, such as pt_BR */
  locale?: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Let frames pass until a signal fires, a node exists or a value is reached. */
export interface GameWaitArgs {
  /** the session game.open answered */
  session: string
  /** the most frames the wait may spend; from 1 to …; default 60 */
  frames?: number
  /** the node the signal or property is on */
  path?: string
  /** a signal of that node to wait for */
  signal?: string
  /** a path or group that must come to exist */
  node?: string
  /** a property of that node to wait on */
  prop?: string
  /** the value the property must reach, as JSON */
  equals?: string
  /** the project the game belongs to; default "." */
  root?: string
}

/** Build one declaration and say what came out; a refusal is an answer too. */
export interface GeometryBuildArgs {
  /** the declaration, as a path under the project */
  source: string
  /** where to write; in [paths] work if unset */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** params by name, or fields as voxels.cell */
  given?: Record<string, unknown>
  /** also write a cheap look: a silhouette; default false */
  preview?: boolean
  /** build even where the stamp still matches; default true */
  force?: boolean
  /** write the .glb beside a voxel build's cells; false for the cells alone; default true */
  mesh?: boolean
}

/** Every declaration under a folder, skipping the ones whose stamp still matches. */
export interface GeometryBuildAllArgs {
  /** the folder whose declarations are built */
  folder: string
  /** where to write; in [paths] work if unset */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** params or fields, for every declaration */
  given?: Record<string, unknown>
  /** also write a cheap look for each; default false */
  preview?: boolean
  /** write the .glb beside a voxel build's cells; false for the cells alone; default true */
  mesh?: boolean
}

/** Two voxel models compared cell by cell, materials by name (§PW240). */
export interface GeometryCompareArgs {
  /** a .voxels.json, or a voxel declaration to build, under the project */
  first: string
  /** the other one, either kind */
  second: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** A declaration read back in words, with its warnings, and nothing built. */
export interface GeometryDescribeArgs {
  /** the declaration, as a path under the project */
  source: string
  /** values set for the declaration's params */
  given?: Record<string, unknown>
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Fit a voxel declaration's [search] parameters to a drawing or a mesh (§PW230). */
export interface GeometryFitArgs {
  /** the voxel declaration, as a path under the project */
  source: string
  /** a drawing or a mesh under the project to fit its proportions to */
  reference: string
  /** the views scored, of front, side and top; a drawing is front only */
  views?: unknown[]
  /** how many samples the search may build; from 1 to …; default 400 */
  budget?: number
  /** the grid points per parameter; from 2 to …; default 7 */
  points?: number
  /** where the best model's contact sheet goes */
  sheet?: string
  /** put the best values into the declaration's [params]; default false */
  write?: boolean
  /** score shape inside each view's box, not the box itself; default false */
  boxed?: boolean
  /** a part of a drawing: {colours: [hex], materials: [name]} */
  region?: Record<string, unknown>
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Build, render, spec and check every piece of a kit, and sit them for a person. */
export interface GeometryKitArgs {
  /** the folder whose declarations make the kit */
  folder: string
  /** where the meshes go; beside each if unset */
  out?: string
  /** where the renders go; [paths] renders if unset */
  renders?: string
  /** where the specs are; [paths] specs if unset */
  specs?: string
  /** the rung each piece is rendered at; default "preview" */
  rung?: "sphere" | "preview" | "final"
  /** the share over its triangles a first spec allows; from 0 to …; default 0.25 */
  headroom?: number
  /** more bounds a first spec holds, as {"sharp_edge_share": {"max": 0.02}} */
  bounds?: Record<string, unknown>
  /** the sitting's folder; <work>/kit/<folder> if unset */
  sitting?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** The members a declaration names beside itself, one per variant. */
export interface GeometryVariantsArgs {
  /** the declaration, as a path under the project */
  source: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Copy an addon into a Godot project's `addons/`, replacing an older copy. */
export interface GodotInstallArgs {
  /** the Godot project to install into */
  project: string
  /** which addon; default "polyweave_voxels" */
  addon?: string
}

/** Build a declared icon set at each size, held to its legibility bounds (§PW331). */
export interface IconsBuildArgs {
  /** the *.icons.toml declaration under the project */
  source: string
  /** the folder the set lands in; else its declaration's out, or where its records say */
  out?: string
  /** lay the set out for a person's verdict on the review page; default true */
  sitting?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Land one kit in the game and prove it there, in one call (§PW341). */
export interface KitInstallArgs {
  /** the kit, as kit.list names it */
  name: string
  /** false answers what it would do and writes nothing; default true */
  write?: boolean
  /** the Godot project the kit lands in; default "." */
  root?: string
  /** parts to leave out, as kit.list names them; kept on a later install */
  without?: unknown
}

/** The kits the plugin carries, each its name, version, summary and requirements. */
export interface KitListArgs {
  /** unused; kits are the plugin's own; default "." */
  root?: string
}

/** Every kit installed into its own fixture and proved there (§PW342). */
export interface KitProveArgs {
  /** one kit; every kit the plugin carries if unset */
  name?: string
  /** unused; a kit is proved in its own fixture; default "." */
  root?: string
}

/** Bring an installed kit to the version the plugin carries, proved or not at all. */
export interface KitUpdateArgs {
  /** an installed kit */
  name: string
  /** false answers what it would do, writing nothing; default true */
  write?: boolean
  /** the Godot project the kit is installed in; default "." */
  root?: string
}

/** Turn one level source into the file the game loads, checked and recorded. */
export interface LevelCompileArgs {
  /** the level source to compile, under the project */
  level: string
  /** the project whose level this is; default "." */
  root?: string
}

/** A level set's difficulty held to the shape its spec declares (§PW204). */
export interface LevelCurveArgs {
  /** the set spec, a *.levels.toml under the project */
  set: string
  /** the project whose levels these are; default "." */
  root?: string
}

/** Each field of the project's level schema, for a game's own editor (§PW608). */
export interface LevelFieldsArgs {
  /** where to write them as JSON, under the project; nowhere if empty */
  out?: string
  /** add each help's key missing from [words] table, untranslated; default false */
  strings?: boolean
  /** the project whose level schema this is; default "." */
  root?: string
}

/** Play one level with the game's own probe and read back what it measured. */
export interface LevelProbeArgs {
  /** the level file the probe plays, under the project */
  level?: string
  /** level numbers the game builds from its curve, in place of a file */
  numbers?: unknown[]
  /** how many seeds, from 1; [levels] seeds where 0; from 0 to …; default 0 */
  seeds?: number
  /** the Godot project the probe is in; default "." */
  root?: string
}

/** Write the typed reader a game loads its levels through, from its schema. */
export interface LevelReaderArgs {
  /** where the script goes, a .gd under the project */
  out: string
  /** the project whose level schema this is; default "." */
  root?: string
}

/** What players met in a level: each event per second and in all, and how many were alive, averaged over the runs their traces record (§PW327). */
export interface LevelTraceArgs {
  /** the runs' event traces under the project */
  traces: unknown[]
  /** the event an alive thing starts at; default "spawn" */
  starts?: string
  /** the event that ends it, paired by id; default "kill" */
  ends?: string
  /** where to write the answer, recorded; nowhere if empty */
  out?: string
  /** the project the traces are under; default "." */
  root?: string
}

/** Every declared level file held to the project's schema and its world. */
export interface LevelValidateArgs {
  /** one level file; every [levels] files match if empty */
  level?: string
  /** the project whose levels these are; default "." */
  root?: string
}

/** Every asset the ledger has a run for. */
export interface LoopAssetsArgs {
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Which bounds a person overruled, which way, and with what values (§PW108). */
export interface LoopBoundsArgs {
  /** the project whose ledger this is; default "." */
  root?: string
  /** one asset only; every asset where unset */
  asset?: string
}

/** Every change an asset has been measured through, in the order first recorded. */
export interface LoopChangesArgs {
  /** the asset */
  asset: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** The two ways side by side, with what changed between them. */
export interface LoopCompareArgs {
  /** the asset made both ways */
  asset: string
  /** the project whose ledger this is; default "." */
  root?: string
  /** the change to compare after; the first port where unset */
  change?: string
}

/** Close the run and append it to the ledger, which is append-only. */
export interface LoopFinishArgs {
  /** the open run, as loop.start returned it, or just its id */
  run: Record<string, unknown>
  /** the project whose ledger this is; default "." */
  root?: string
  /** whether it was accepted; the last verdict where unset */
  accepted?: boolean
}

/** One result, as the tool called it and as a person called it. */
export interface LoopJudgedArgs {
  /** the open run, as loop.start returned it, or just its id */
  run: Record<string, unknown>
  /** whether the tool passed the result */
  tool_passed: boolean
  /** whether a person accepted it */
  person_accepted: boolean
  /** the person's sentence */
  why?: string
  /** what accept.check said of the result */
  check?: Record<string, unknown>
  /** the predicates the person blamed; default [] */
  named?: unknown[]
  /** the project whose ledger this is; default "." */
  root?: string
  /** the asset this verdict is about, where the run is a family's */
  member?: string
}

/** Which assets wait on a person's look, and where every asset stands (§PW110). */
export interface LoopPendingArgs {
  /** the project whose ledger this is; default "." */
  root?: string
}

/** What the records say polyweave did here, per asset and in total (§PW444). */
export interface LoopReportArgs {
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Every run recorded, oldest first. */
export interface LoopRunsArgs {
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Add to what this run has cost so far. Called as the work happens. */
export interface LoopSpentArgs {
  /** the open run, as loop.start returned it, or just its id */
  run: Record<string, unknown>
  /** fresh renders spent; from 0 to …; default 0 */
  renders?: number
  /** tool calls spent; from 0 to …; default 0 */
  calls?: number
  /** service credits spent; from 0 to …; default 0 */
  credits?: number
  /** wall-clock spent; from 0 to …; in s; default 0 */
  seconds?: number
  /** a person's own time spent; from 0 to …; in min; default 0 */
  person_minutes?: number
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Begin recording one asset made one way. */
export interface LoopStartArgs {
  /** the asset being made */
  asset: string
  /** which of the two ways */
  way: "before" | "after"
  /** the project whose ledger this is; default "." */
  root?: string
  /** what was asked for, in a sentence */
  brief?: string
  /** who is doing the work */
  who?: string
  /** the change to a ported asset this run measures, if any */
  change?: string
  /** the costs this run will not measure, from seconds, renders, calls, credits and person_minutes; default [] */
  unmeasured?: unknown[]
}

/** What can be measured now, and what is declared and still ahead of its code. */
export interface MeasureAvailableArgs {
  /** the project whose own measures are listed too; default "." */
  root?: string
}

/** How well each target stands out from the ring around it, the worst named. */
export interface MeasureContrastArgs {
  /** the picture, as a path under the project */
  picture: string
  /** each {at: [x, y], radius} or {box: [l, t, r, b]}, in pixels */
  targets?: unknown[]
  /** a `target: x y [r]` log or JSON list of targets, instead */
  log?: string
  /** the frame without its text, for text lines */
  behind?: string
  /** the surround's width; from 1 to …; in px; default 6 */
  ring?: number
  /** a point's default radius; from 0 to …; in px; default 3.0 */
  radius?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Whether the outline moved or only the look: two short hashes a later session can compare without the pictures (§PW141). */
export interface MeasureDigestArgs {
  /** a picture, as a path under the project */
  subject: string
  /** the rung it was baked at; else its record's */
  rung?: string
  /** the alpha below which a pixel is background; the project's if unset */
  alpha_floor?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** The worst second of flashes in a captured run, held to the guidance's limit. */
export interface MeasureFlashesArgs {
  /** the folder capture.movie wrote, its sequence.json, or PNG frames */
  capture: string
  /** the frames' rate; sequence.json's, or [engine] fixed_fps; from 0 to …; default 0.0 */
  fps?: number
  /** the project the path resolves against; default "." */
  root?: string
}

/** Whether the worlds offered on each tier of a route are worth the same (§PW385). */
export interface MeasureLevelArgs {
  /** the chart's tiers in order, each {world: its events, or their file} */
  tiers: unknown[]
  /** how far a world's total threat may be from its tier's first world's, as a share of it; from 0 to …; default 0.1 */
  band?: number
  /** the kind whose count every world of a tier must share, such as what is saved; none if empty */
  count?: string
  /** refuse where a world is off, as a gate; default false */
  strict?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** A wave timeline's threat per second, in its two bounding cases, and its gaps. */
export interface MeasurePressureArgs {
  /** the events, each {second, kind, weight, until} */
  events?: unknown[]
  /** or a JSON file of them under the project, as the game wrote it */
  file?: string
  /** an earlier timeline, laid beside this one */
  compare?: unknown[]
  /** or the earlier timeline's file */
  compare_file?: string
  /** seconds an enemy warps in before it can be shot; from 0 to …; in s; default 0.0 */
  warp?: number
  /** the gap past which a gap is named; 0 names none; from 0 to …; in s; default 0.0 */
  window?: number
  /** a JSON file under the project to keep it in */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Whether two renders are the same picture, with a tolerance rather than equality. */
export interface MeasureSameArgs {
  /** a picture, as a path under the project */
  subject: unknown
  /** the other picture, as a path under the project */
  against: unknown
  /** the distance still called the same; measured or the rung's */
  tolerance?: number
  /** the colour difference a pixel may move by */
  delta?: number
  /** where to measure: frame, subject, a rectangle, or a mask file */
  region?: unknown
  /** the alpha below which a pixel is background; the project's if unset */
  alpha_floor?: number
  /** a second render of the unchanged scene, to measure the floor */
  twin?: unknown
  /** the rung both were rendered at */
  rung?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Take measurements of a picture, each with the region and rung it was taken at. */
export interface MeasureTakeArgs {
  /** a picture, as a path under the project */
  subject: string
  /** the measures to take, by name; default ["saturation", "luma", "alpha_coverage"] */
  measures?: unknown[]
  /** where to measure: frame, subject, a rectangle, or a mask file */
  region?: unknown
  /** the alpha below which a pixel is background; the project's if unset */
  alpha_floor?: number
  /** the rung the picture was made at, if known */
  rung?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the colour delta_e is measured to */
  target?: string
  /** the picture a silhouette or distance compares with */
  against?: string
  /** the size luma_bands counts at */
  display?: unknown[]
  /** the difference changed_fraction counts */
  delta?: number
  /** what contrast_min, contrast_median, delta_e_min and text_contrast_min measure: a list of {at: [x, y], radius}, {box: [...]} or {text: [...]}, or a log or JSON file of them under the project */
  targets?: unknown
  /** the pixels around a target its contrast is read against; from 1 to … */
  ring?: number
  /** a point target's radius where it gives none; from 0 to … */
  radius?: number
  /** the frame without its text, for text_contrast_min */
  behind?: string
}

/** Animate a rig with library actions, priced per action by the `animate` row. */
export interface MeshAnimateArgs {
  /** a rigged .glb mesh.rig wrote */
  rig?: string
  /** library action ids, one to ten; none lists the library free; default [] */
  actions?: unknown[]
  /** where the animated .glb lands */
  out?: string
  /** with no actions: words to find actions by */
  search?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** A bought mesh brought down to a game's triangle and texture budget (§PW634). */
export interface MeshBudgetArgs {
  /** the .glb to bring to a game's budget */
  path: string
  /** where the slimmed .glb is written */
  out: string
  /** the most triangles it may keep; 0 keeps all; from 0 to …; default 0 */
  triangles?: number
  /** the longest edge of any texture, in pixels; 0 keeps them; from 0 to …; default 0 */
  texture?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Buy one mesh, from a prompt or a gated picture, against the ceiling. */
export interface MeshBuyArgs {
  /** where the .glb is written, under the project */
  out?: string
  /** what to model, in words */
  prompt?: string
  /** a picture picture.gate passed, to model from instead of words */
  picture_path?: string
  /** other views of the same thing, each gated too: a side, a top; default [] */
  views?: unknown[]
  /** the service's model: meshy-6-lite, or Tripo's v2.5-20250123; default "meshy-6-lite" */
  model?: string
  /** the triangles to aim at; from 100 to …; default 8000 */
  polycount?: number
  /** buy it painted, priced at the <model>:textured row; Meshy, from a picture; default false */
  texture?: boolean
  /** what its colours are, in words, with texture */
  texture_prompt?: string
  /** a world entity to compose the prompt from */
  entity?: string
  /** the *.world.toml, needed only among several */
  world?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Rig a mesh on the service, against the ceiling, as a purchase (§PW732). */
export interface MeshRigArgs {
  /** the .glb to rig, under the project */
  mesh?: string
  /** where the rigged .glb lands, under the project */
  out?: string
  /** two legs or four; default "biped" */
  kind?: "biped" | "quadruped"
  /** a biped's bones, as the service names them; default "meshyrig" */
  skeleton?: "meshyrig" | "mixamo" | "ue5_mannequin" | "max_biped" | "unity_humanoid" | "maya_human_ik" | "blender_rigify_basic_human" | "cc5_hd_neutral_base" | "daz_genesis9"
  /** its height in metres; the service's own if unset; from 0 to … */
  height?: number
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Fit, weight, compile and bake one clip on one mesh, by name. */
export interface MotionBakeArgs {
  /** the clip file, as a path under the project */
  clip: string
  /** the mesh the clip moves, a .glb under the project */
  mesh: string
  /** where to write, without a suffix: <out>.glb and <out>.png */
  out: string
  /** the body plan to fit; the project's [rig] plan if unset */
  plan?: string
  /** the rung the sheet's frames render at; default "preview" */
  rung?: "sphere" | "preview" | "final"
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Draft an editable score from a recording: stems heard as notes, then drafted. */
export interface MusicFromAudioArgs {
  /** the recording, relative to the project */
  track: string
  /** the *.music.toml to write; beside the track if unset */
  out?: string
  /** four: hear drums, bass, other and vocals apart (Demucs); none: the mix as one part, no drums; default "four" */
  split?: "four" | "none"
  /** the tempo if known; found from the mix if 0; default 0.0 */
  bpm?: number
  /** steps a quarter note the notes are quantised to; default 4 */
  grid?: number
  /** bars a section is read in, to find repeats; default 4 */
  phrase?: number
  /** write over a score already there; default false */
  replace?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Draft an editable score from a MIDI file: tempo, key, tracks and repeats found. */
export interface MusicFromMidiArgs {
  /** the .mid to draft from, relative to the project */
  midi: string
  /** the *.music.toml to write; beside the MIDI if unset */
  out?: string
  /** steps a quarter note the notes are quantised to; default 4 */
  grid?: number
  /** bars a section is read in, to find repeats; default 4 */
  phrase?: number
  /** write over a score already there; default false */
  replace?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Render a valid score to the formats a game loads through Surge XT and FluidSynth. */
export interface MusicRenderArgs {
  /** the *.music.toml, relative to the project */
  source: string
  /** where to write, without a suffix; beside the score if unset */
  out?: string
  /** the project the score belongs to; default "." */
  root?: string
  /** the formats the game loads, wav and/or ogg; its cue's if unset */
  formats?: unknown[]
}

/** Write a valid score as a Standard MIDI File a DAW opens, one track per part. */
export interface MusicToMidiArgs {
  /** the *.music.toml, relative to the project */
  source: string
  /** where the .mid goes; beside the score if unset */
  out?: string
  /** the project the score belongs to; default "." */
  root?: string
}

/** Waveform peaks and an estimated beat grid beside a track polyweave did not render, for a game's own tools to draw and snap to (§PW611). */
export interface MusicTrackArgs {
  /** the track a game plays, .ogg or .wav */
  audio: string
  /** the file to write; <track>.track.json beside it if unset */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Compile a score and answer every problem at once, each with its line and fix. */
export interface MusicValidateArgs {
  /** the *.music.toml, relative to the project */
  source: string
  /** the project the score belongs to; default "." */
  root?: string
}

/** A mesh brought to the conventions: upright, centred, sized, and recorded. */
export interface NormaliseIngestArgs {
  /** the mesh a service or a person made */
  path: string
  /** where the normalised mesh is written */
  out?: string
  /** a drawing to orient it by, if any */
  against?: string
  /** the size it is scaled to; from 0 to …; default 1.0 */
  height?: number
  /** which extent height means; default "height" */
  size_on?: "height" | "length" | "longest"
  /** where its origin goes; default "base" */
  origin?: "base" | "centre"
  /** the drawing's alpha floor, if any */
  alpha_floor?: number
  /** the project the paths resolve against; default "." */
  root?: string
  /** an acceptance spec whose cost bounds are the engine-ready bar */
  ready?: string
}

/** Which routes draw on this machine, proved rather than assumed. */
export interface OffscreenRoutesArgs {
  /** the project whose engine is probed; default "." */
  root?: string
  /** probe again rather than read the last; default false */
  recheck?: boolean
}

/** Build declared menu panels and screen wipes for the engine, each recorded. */
export interface PanelBuildArgs {
  /** the *.panel.toml, relative to the project */
  source: string
  /** one panel; left out, every one */
  panel?: string
  /** the folder the textures are written to; beside the source if unset */
  out?: string
  /** also write each panel as a canvas shader, with a material a state; default false */
  shader?: boolean
  /** the project the panels belong to; default "." */
  root?: string
}

/** Film each panel's shader in each state, and each wipe at each progress step. */
export interface PanelCaptureArgs {
  /** the *.panel.toml, relative to the project */
  source: string
  /** the folder the stills go to, under the project */
  out: string
  /** how many stills of a wipe, from progress 0 to 1; from 2 to 32; default 5 */
  steps?: number
  /** screen pixels to one of a panel's; from 1 to 8; default 2 */
  scale?: number
  /** [w, h]s in panel pixels to film each state at; default [] */
  sizes?: unknown[]
  /** also write each wipe as a muted .capture.mp4 a sitting plays; default false */
  loop?: boolean
  /** the project the panels belong to; default "." */
  root?: string
}

/** What a variation changed that it was not asked to, against its parent. */
export interface PictureAgainstParentArgs {
  /** a picture picture.vary bought, under the project */
  variation: string
  /** the asset family, needed only among several */
  family?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Plan a batch of pictures before it spends, then buy exactly what the plan named. */
export interface PictureBatchArgs {
  /** each picture as picture.buy takes it: out, prompt, … */
  entries?: unknown[]
  /** say what would be bought and its cost; buy nothing; default true */
  plan?: boolean
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Buy one picture against the service's ceiling and keep it before anything else. */
export interface PictureBuyArgs {
  /** where it is written, under the project */
  out?: string
  /** what it shows, as text the service may rewrite */
  prompt?: string
  /** what it shows, structured, which 4.0 draws without rewriting */
  json_prompt?: Record<string, unknown>
  /** cut from its background; a style family's pictures are if unset */
  transparent?: boolean
  /** 4.0 or 3.0; on Scenario, a public model's id; default "4.0" */
  model?: string
  /** as 16x9; 4.0 is sent its size of that shape */
  aspect_ratio?: string
  /** as the service spells it */
  rendering_speed?: string
  /** for a picture that can be asked for again */
  seed?: number
  /** the asset family whose [style] it is held to */
  family?: string
  /** a world entity to compose the prompt from */
  entity?: string
  /** the *.world.toml, needed only among several */
  world?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** why the picture at out is bought again, kept on the one replaced */
  replaces_because?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Take delivery of a picture that was paid for and never arrived (§PW179). */
export interface PictureCollectArgs {
  /** the purchase's task id, as the refusal named it */
  task_id: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Cut every copy a table declares, each recorded with its source and the table. */
export interface PictureCopiesArgs {
  /** the *.copies.toml, as a path under the project */
  source: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Turn an approved picture into the structured prompt 4.0 draws it from (§PW165). */
export interface PictureDescribeArgs {
  /** an approved picture, under the project */
  picture: string
  /** where the description goes; beside it if unset */
  out?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** The faults generated photos have, read off each picture by a local model. */
export interface PictureFaultsArgs {
  /** the pictures to check, under the project */
  pictures: unknown[]
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Put a picture on its family's grid: defringed, trimmed, fitted and anchored. */
export interface PictureFitArgs {
  /** the picture as it arrived, under the project */
  picture: string
  /** where the fitted picture the engine loads is written */
  out: string
  /** the asset family, needed only among several */
  family?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Settle the silhouette on the pictures, before a mesh is bought from one (§PW168). */
export interface PictureGateArgs {
  /** the pictures bought for one asset, by path */
  candidates: unknown[]
  /** the declared silhouette they must match */
  outline?: string
  /** a person's own art, its own outline; refused if polyweave made it; default false */
  supplied?: boolean
  /** the asset family whose canon they are held to */
  family?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Read the lettering back off a picture and hold it to what was asked (§PW169). */
export interface PictureLettersArgs {
  /** the picture, under the project */
  picture: string
  /** the lettering it must carry; its record's text elements if unset */
  texts?: unknown[]
  /** the reader's languages, as tesseract names them */
  languages?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Sew a picture's silhouette with the seam a panel is sewn with, and record it. */
export interface PictureSewArgs {
  /** the picture to sew, relative to the project */
  source: string
  /** the sewn picture's path, relative to the project */
  out: string
  /** the seam, as a panel's: thread, inset, dash, gap, width, shading, shadow, holes, jitter, seed */
  seam: Record<string, unknown>
  /** the project the picture belongs to; default "." */
  root?: string
}

/** What each picture or video frame shows, in a sentence, read by a local model. */
export interface PictureShowsArgs {
  /** pictures under the project; default [] */
  pictures?: unknown[]
  /** or a video under the project, read at seconds */
  video?: string
  /** with video: the seconds of each frame; default [] */
  seconds?: unknown[]
  /** also each text block's box; default false */
  boxes?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Buy a larger copy of a picture from a Scenario upscaler (§PW689). */
export interface PictureUpscaleArgs {
  /** the picture to enlarge, under the project */
  source?: string
  /** where the larger picture goes */
  out?: string
  /** how many times larger each side becomes; default 2 */
  factor?: number
  /** a Scenario upscaler's id; default "model_upscale-v3" */
  model?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Buy a variation of an approved picture, with its parent on the record. */
export interface PictureVaryArgs {
  /** the approved picture, under the project */
  parent: string
  /** where the variation is written, under the project */
  out: string
  /** what the variation should show; a reframe takes none */
  prompt?: string
  /** remix the whole, edit in a mask, or reframe; default "edit" */
  change?: "remix" | "edit" | "reframe"
  /** for a reframe: the new frame, as WIDTHxHEIGHT the service offers */
  resolution?: string
  /** for an edit: the described element to change, by its words */
  region?: string
  /** for an edit: a mask file, black where it may change */
  mask?: string
  /** for a remix: how much of the parent is kept */
  strength?: number
  /** as the service spells it */
  rendering_speed?: string
  /** cut it from its background; unset, as the parent is */
  transparent?: boolean
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Draw a vector to a PNG at a width, filters and masks included, with its record. */
export interface PictureVectorArgs {
  /** the SVG, as a path under the project */
  source: string
  /** where the whole picture is written, as a PNG */
  out: string
  /** the width to draw at; from 1 to 16384; in px */
  width: number
  /** each layer's name to the element it draws alone: #id, or its place among the top-level elements from 1 */
  layers?: Record<string, unknown>
  /** one attribute moved over frames: element (#id, or a list), attribute, from, to (left out, so the loop closes), frames */
  sweep?: Record<string, unknown>
  /** with a sweep, also pack each layer's frames into one strip; default false */
  strip?: boolean
  /** write the whole picture too; false writes the layers alone; default true */
  whole?: boolean
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Port a family from its file: build, search as one, bake if every member passes. */
export interface PortRunArgs {
  /** the family file, as a path under the project */
  family: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** an open loop run every render counts into */
  run?: Record<string, unknown>
  /** search even where the kept rig passes; default false */
  fresh?: boolean
  /** the members to port and bake alone; every one if empty; default [] */
  members?: unknown[]
}

/** What the project's own code still does that a polyweave call already does. */
export interface ProjectAdoptionArgs {
  /** the adopted project whose own code is read; default "." */
  root?: string
}

/** Every gap between this tree and a working adoption, each with its remedy. */
export interface ProjectCheckArgs {
  /** the adopted project; default "." */
  root?: string
}

/** Propose polyweave.toml from what the project's tree already holds. */
export interface ProjectInitArgs {
  /** the project whose tree is read; default "." */
  root?: string
  /** write it, not only propose it; default false */
  write?: boolean
  /** add only the tables a file lacks; default false */
  merge?: boolean
  /** wire the agent: server, AGENTS.md; default false */
  agent?: boolean
}

/** Every item the project governs, by kind, in one bounded read (§PW299). */
export interface ProjectInventoryArgs {
  /** the project to list; default "." */
  root?: string
  /** only this kind */
  kind?: "mesh" | "picture" | "sound" | "music" | "vfx" | "clip" | "line" | "capture"
  /** rows to skip: the last answer's next; from 0 to …; default 0 */
  offset?: number
  /** rows to return; from 1 to …; default 200 */
  limit?: number
}

/** A new game, created already adopted: Godot project, repository files, config, agent, base kits each proved, a first test and a gate, in one call (§PW369). */
export interface ProjectNewArgs {
  /** the folder the game is made in, empty or not there */
  root: string
  /** the game's name, as Godot shows it */
  name: string
  /** the kits it starts with; input, menus, options, saves and tests */
  kits?: unknown[]
  /** start a git repository, where git is here; default true */
  git?: boolean
}

/** Copy an artefact another project made into this one, recording where from. */
export interface ProvenanceBorrowArgs {
  /** the file to bring in: another project's, as an absolute path */
  path: string
  /** where it lands here, as a path under the project */
  out: string
  /** the licence it comes under, e.g. CC-BY-4.0 */
  licence?: string
  /** the credit its licence requires; the credits screen shows it */
  credit?: string
  /** who or what made the original outside any project, e.g. a service */
  origin?: string
  /** the original it was made from: a file, hashed, or a URL */
  original?: string
  /** the project the records are under; default "." */
  root?: string
}

/** The credits a game owes, and what else its licences say. */
export interface ProvenanceCreditsArgs {
  /** the project the records are under; default "." */
  root?: string
  /** write the answer here for the game's credits screen, as JSON */
  out?: string
  /** answer whether the file at `out` still matches the records; default false */
  check?: boolean
  /** also list every recorded file with its source and licence; default false */
  all?: boolean
  /** only the files under this folder, as a package's credits */
  under?: string
}

/** Every artefact whose record names this file as an input (§PW119). */
export interface ProvenanceDependentsArgs {
  /** the input file, under the project */
  path: string
  /** the project the records are under; default "." */
  root?: string
}

/** Which files a build ships a paid generator made, and through what (§PW248). */
export interface ProvenanceGeneratedArgs {
  /** the files a build ships, or folders of them, under the project; default [] */
  paths?: unknown[]
  /** a Godot project's export preset to read what ships off; the first */
  preset?: string
  /** the project the records are under; default "." */
  root?: string
}

/** Artefacts made from a file that has changed since, and not made again (§PW119). */
export interface ProvenanceOutdatedArgs {
  /** the project the records are under; default "." */
  root?: string
  /** only artefacts under this path */
  under?: string
  /** refuse with prov.stale when any is left; default false */
  strict?: boolean
}

/** Read a record, by its own path or by the path of the artefact it describes. */
export interface ProvenanceReadArgs {
  /** an artefact, or its .prov.json, under the project */
  path: string
  /** the project the records are under; default "." */
  root?: string
}

/** Produced files carrying no record — the half `verify` could not ask about. */
export interface ProvenanceUnrecordedArgs {
  /** the project the records are under; default "." */
  root?: string
}

/** Is every artefact the records claim to hold present, and still what it was. */
export interface ProvenanceVerifyArgs {
  /** the project the records are under; default "." */
  root?: string
}

/** Bring a ledger somebody else kept into this one, spending nothing (§PW55). */
export interface PurchaseAdoptArgs {
  /** another ledger's entries, or the file holding them */
  entries: unknown
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Refuse a spend that would pass the ceiling. Never asks; the answer is the file. */
export interface PurchaseAllowArgs {
  /** what the spend would cost, in the service's own unit; from 0 to … */
  cost: number
  /** the project whose ledger this is; default "." */
  root?: string
  /** the date the ceiling is judged on; today if unset */
  today?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
}

/** The entry for a file, looked up by **its hash rather than a remote id**. */
export interface PurchaseFindArgs {
  /** the sha256 of the file bought */
  sha: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Is everything this project paid for still here, and still what it was. */
export interface PurchaseHeldArgs {
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Everything this project has bought, oldest first. */
export interface PurchaseLedgerArgs {
  /** the project whose ledger this is; default "." */
  root?: string
  /** answer per file: the purchase it holds and the ones it replaced; default false */
  by_path?: boolean
}

/** What one paid call would cost, and what the ceiling leaves, spending nothing. */
export interface PurchaseQuoteArgs {
  /** the paid operation, as describe names it */
  operation: string
  /** the arguments the call would pass */
  arguments?: Record<string, unknown>
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Hold each quoted price against what the service's usage export says it billed. */
export interface PurchaseReconcileArgs {
  /** the service's usage rows, each {at, cost, count}, or their file */
  rows: unknown
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** What is left of one service's ceiling, against what was spent on that service. */
export interface PurchaseRemainingArgs {
  /** the project whose ledger this is; default "." */
  root?: string
  /** the date the ceiling is judged on; today if unset */
  today?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
}

/** What this project has spent against one service's ceiling, by its own ledger. */
export interface PurchaseSpentArgs {
  /** the project whose ledger this is; default "." */
  root?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
}

/** A rebuilt level's capture laid against the reference video it copies. */
export interface ReferenceCompareArgs {
  /** the reference video's frames folder, or its frames.json */
  reference: string
  /** the game's capture's frames folder, or its frames.json */
  capture: string
  /** the kinds of object counted, as reference.objects takes them */
  kinds: Record<string, unknown>
  /** the game's own kinds where its colours differ; kinds if empty */
  capture_kinds?: Record<string, unknown>
  /** seconds the game runs ahead of the reference; in s; default 0.0 */
  offset?: number
  /** align by this instead of offset */
  anchor?: "" | "first"
  /** objects the two sides may differ by before a second is a gap; from 0 to …; default 2 */
  bound?: number
  /** the rebuilt level's declared events, as measure.pressure reads them, each {second, kind, weight, until} */
  wave?: unknown[]
  /** or the file the game wrote them to */
  wave_file?: string
  /** the reference's second the wave's zero falls on; in s; default 0.0 */
  wave_at?: number
  /** the project both are under; default "." */
  root?: string
}

/** Hold a capture to its concept painting region by region, across a layout change. */
export interface ReferenceConceptArgs {
  /** the *.concept.toml naming painting and regions */
  concept: string
  /** the capture held to it, a path under the project */
  capture: string
  /** the folder each region's sheet is written to; none if unset */
  out?: string
  /** the long side both regions are resampled to; from 16 to 1024; in px; default 256 */
  size?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** A draft level from a transcription accepted row by row (§PW609). */
export interface ReferenceDraftArgs {
  /** the transcription a person answered */
  sheet: string
  /** the project's mapping of a row into its level */
  mapping: string
  /** where the draft level goes, .toml or .json */
  out: string
  /** the project the files are under; default "." */
  root?: string
}

/** A timeline of a reference video's events, to split it into stretches at. */
export interface ReferenceEventsArgs {
  /** the folder reference.frames wrote, or its frames.json */
  frames: string
  /** the [reference.<name>] with the regions; the only one if empty */
  reference?: string
  /** the regions holding a number to read: score, a counter; default [] */
  numbers_in?: unknown[]
  /** the region flashes are looked for in; the whole frame if empty */
  play?: string
  /** read the soundtrack's onsets and music sections too; default true */
  sound?: boolean
  /** the project the frames are under; default "." */
  root?: string
}

/** A reference video sampled into frames and contact sheets an agent can read. */
export interface ReferenceFramesArgs {
  /** a reference.register name, or the gameplay video's path; it is never copied in */
  video: string
  /** frames a second across the video; from 0.01 to …; default 2.0 */
  rate?: number
  /** denser stretches: [start, end, rate] in seconds and per second */
  ranges?: unknown[]
  /** keep a frame only where it differs by this share; 0 keeps all; from 0 to 1; default 0.0 */
  changed?: number
  /** [left, top, right, bottom] pixels: a second sheet of that strip */
  crop?: unknown[]
  /** the folder under the project the frames land in */
  out?: string
  /** the project the frames are written into; default "." */
  root?: string
}

/** Each blip on a minimap per frame placed and measured from the player. */
export interface ReferenceMinimapArgs {
  /** the folder reference.frames wrote, or its frames.json */
  frames: string
  /** the [reference.<name>] with the minimap; the only one if empty */
  reference?: string
  /** the project the frames are under; default "." */
  root?: string
}

/** Count and follow what moves in a reference video's frames, by kinds you declare. */
export interface ReferenceObjectsArgs {
  /** the folder reference.frames wrote, or its frames.json */
  frames: string
  /** each kind of object by name: {"colour": "#rrggbb", "size": [least, most] pixels, "tolerance": 0 to 1, "samples": [crops under the project], "match": 0 to 1} */
  kinds: Record<string, unknown>
  /** [left, top, right, bottom] pixels of the play area; all if empty */
  area?: unknown[]
  /** the most an object moves a second, as a share of the frame's width; from 0 to …; in 1/s; default 0.5 */
  speed?: number
  /** seconds apart two tracks may be born and be one group; from 0 to …; in s; default 0.5 */
  together?: number
  /** how far apart, as a share of the frame's width, two tracks may be born and be one group; from 0 to …; default 0.25 */
  apart?: number
  /** keep only what moved against the scene's scroll by this share of the widest colour distance; 0 is off; from 0 to 1; default 0.0 */
  motion?: number
  /** keep only a track seen in at least this many frames; from 1 to …; default 1 */
  lasting?: number
  /** the project the frames are under; default "." */
  root?: string
}

/** Which of several pictures is the one to fetch from, and why. */
export interface ReferencePickArgs {
  /** the pictures to choose between, by path */
  candidates: unknown[]
  /** the project the paths resolve against; default "." */
  root?: string
}

/** A photograph cut from its background and sized, ready to send to the service. */
export interface ReferencePrepareArgs {
  /** the photograph, as a path under the project */
  photo: string
  /** where the prepared reference is written */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** how far from the edge colour is still background */
  tolerance?: number
  /** the least of the frame it fills */
  coverage?: number
  /** the longest side it is sized to; from 16 to …; default 1024 */
  longest?: number
  /** edge stops at the subject's edge, colour takes every pixel near the ground's colour; default "edge" */
  mode?: "edge" | "colour"
}

/** Each region a reference declares, laid out enlarged on sheets of its own. */
export interface ReferenceRegionsArgs {
  /** the folder reference.frames wrote, or its frames.json */
  frames: string
  /** the [reference.<name>] with the regions; the only one if empty */
  reference?: string
  /** how many times each region is enlarged; from 1 to …; default 4 */
  scale?: number
  /** the project the frames are under; default "." */
  root?: string
}

/** Register a reference video once, so later calls name it and a changed file is refused (§PW407). */
export interface ReferenceRegisterArgs {
  /** the gameplay video, anywhere; it is never copied in */
  video: string
  /** what later calls name it by; the video's file name if empty */
  name?: string
  /** the project the registry is kept in; default "." */
  root?: string
}

/** Cut a kind's sample from the frame nearest a second, and read its colour. */
export interface ReferenceSampleArgs {
  /** the folder reference.frames wrote, or its frames.json */
  frames: string
  /** the second of the frame to cut from; from 0 to …; in s */
  at: number
  /** [left, top, right, bottom] pixels of the kind */
  box: unknown[]
  /** the kind's name, which the sample is written as */
  name: string
  /** the project the frames are under; default "." */
  root?: string
}

/** Which rows of a transcription a person answered, and what they corrected. */
export interface ReferenceTranscribedArgs {
  /** the transcription file the sitting was laid out from */
  sheet: string
  /** the project the sheet is under; default "." */
  root?: string
}

/** A transcription read from a reference video, laid out for a person row by row. */
export interface ReferenceTranscriptionArgs {
  /** the transcription file, JSON or TOML, under the project */
  sheet: string
  /** the folder the sitting is laid out in; review/<sheet> if empty */
  out?: string
  /** the project the sheet is under; default "." */
  root?: string
}

/** Render one subject at the cheapest rung that can answer the question. */
export interface RenderBakeArgs {
  /** where to write the picture, under the project */
  out: string
  /** the mesh to render; not read at the sphere rung */
  model?: string
  /** a spec whose subject's build is the mesh */
  spec?: string
  /** which rung to render at */
  rung?: "sphere" | "preview" | "final"
  /** the measures the answer has to carry, if no rung is named; default [] */
  asking?: unknown[]
  /** the lowest rung a verdict may be taken at */
  floor?: "sphere" | "preview" | "final"
  /** Principled BSDF inputs; with over = true, set on the mesh's own */
  material?: Record<string, unknown>
  /** which measurements to take of the render, in the same call; default [] */
  measures?: unknown[]
  /** where to measure: frame, subject, a rectangle, or a mask file */
  region?: string
  /** carry the picture back too, base64 encoded; default true */
  inline?: boolean
  /** serve an identical render already paid for; default true */
  cached?: boolean
  /** where the camera sits around the subject; from -360 to 360; in deg; default 35.0 */
  azimuth?: number
  /** how far above the subject; from -89 to 89; in deg; default 20.0 */
  elevation?: number
  /** how much room around the subject; from 1 to 4; default 1.15 */
  margin?: number
  /** camera focal length; from 8 to 400; in mm; default 50.0 */
  focal_mm?: number
  /** key light power; from 0 to 10000; in W at the sphere rung's size; default 400.0 */
  key?: number
  /** fill light power; from 0 to 10000; in W at the sphere rung's size; default 120.0 */
  fill?: number
  /** rim light power; from 0 to 10000; in W at the sphere rung's size; default 200.0 */
  rim?: number
  /** how far the lights sit, in subject radii; from 1 to 20; default 3.0 */
  light_distance?: number
  /** world lighting; from 0 to 10; default 0.25 */
  ambient?: number
  /** the world light's colour, #RRGGBB; Blender's own if unset */
  ambient_colour?: string
  /** film exposure; from -10 to 10; in stops; default 0.0 */
  exposure?: number
  /** leave the background empty; default true */
  transparent?: boolean
  /** one flat colour is what was wanted, not a failure; default false */
  allow_uniform?: boolean
  /** undo shading a service painted into the mesh's texture; default false */
  scrub?: boolean
  /** mesh steps: dedust, settle, fill, custom; default [] */
  prepare?: unknown[]
  /** project passes over the picture: file.py:fn or {pass, args}; default [] */
  after?: unknown[]
  /** the world rectangle it stands for: [width, height] centred, or [x0, y0, x1, y1] seen from the front; default [] */
  covers?: unknown[]
  /** the scale it is baked at; the project's if unset; default 0.0 */
  pixels_per_unit?: number
  /** false for a logo or HUD piece, at its own pixels_per_unit; default true */
  on_grid?: boolean
  /** the path tracer's seed; the project's if negative; default -1 */
  seed?: number
  /** samples per pixel; the rung's if zero; from 0 to …; default 0 */
  samples?: number
  /** the square's side; the rung's if zero; from 0 to …; in px; default 0 */
  size?: number
  /** materials masked, as <out>.<name>.mask.png; default [] */
  masks?: unknown[]
  /** the project to resolve settings against; default "." */
  root?: string
}

/** Draw a baked model again in the game's own engine, at the bake's rig. */
export interface RenderInGameArgs {
  /** a picture render.bake drew, under the project */
  bake: string
  /** the game's light against the derived match, 1 as derived; from 0 to …; default 1.0 */
  light_scale?: number
  /** the colour distance a person accepts, 0 to 1; 0 gives no verdict; from 0 to 1; default 0.0 */
  tolerance?: number
  /** the game's project, holding project.godot; default "." */
  root?: string
}

/** Which rung will answer, how big it will be, and why that one. */
export interface RenderPlanArgs {
  /** the rung to render at, if the caller names it */
  rung?: string
  /** the measures the answer has to carry, if no rung is named */
  asking?: unknown[]
  /** the lowest rung a verdict on this asset may be taken at */
  floor?: string
  /** the project to resolve settings against; default "." */
  root?: string
}

/** The page's one write, marks turned into masks and then verdict.judge, refused where this process runs older code than the package on disk. */
export interface ReviewAnswerArgs {
  /** the answer as the page sends it: sitting, family, choice, why and marks (member: the one picked); or gate and picture; or admit or withdraw, with canon */
  body: Record<string, unknown>
  /** the project the sitting belongs to; default "." */
  root?: string
}

/** Each style family's canon board, as the page's canon tab draws it. */
export interface ReviewCanonArgs {
  /** the project the page is for; default "." */
  root?: string
}

/** Where two pictures differ above the noise floor, as a map the page shows. */
export interface ReviewCompareArgs {
  /** the picture before, under the project */
  old: string
  /** the picture after, under the project */
  new: string
  /** the project the pictures belong to; default "." */
  root?: string
}

/** Everything the decision screen shows, as the page reads it: the language, what waits on a person, the sittings, their answers, the gate runs and the turntables. */
export interface ReviewStateArgs {
  /** the project the page is for; default "." */
  root?: string
}

/** The words the decision screen reads, in the project's language: the review catalog's page and every kind of sitting's, so a screen holds no copy (§PW400). */
export interface ReviewWordsArgs {
  /** the project the screen is for; default "." */
  root?: string
}

/** Keep a person's request to change one item, against what they were looking at. */
export interface RevisionAskArgs {
  /** the item, by the id project.inventory gives it */
  item: string
  /** what the person asked for, in their words */
  words: string
  /** a mask under the project, black where the change is wanted */
  mask?: string
  /** for a sound, [start, end] in seconds; in s; default [] */
  span?: unknown[]
  /** for a picture, boxes drawn on it: {box: [left, top, right, bottom]}, in its own pixels; default [] */
  marks?: unknown[]
  /** the project the item is in; default "." */
  root?: string
}

/** The item's own checks, run on it as it now stands (§PW307). */
export interface RevisionCheckArgs {
  /** the revision, by the id revision.ask gave it */
  revision: string
  /** the project the item is in; default "." */
  root?: string
}

/** End one revision: answered by a run and a sitting, or withdrawn with a reason. */
export interface RevisionCloseArgs {
  /** the revision, by the id revision.ask gave it */
  revision: string
  /** the id of the loop run that answered it */
  run?: string
  /** the sitting the person judged the answer in */
  sitting?: string
  /** why it is closed with no answer */
  withdrawn?: string
  /** the project the item is in; default "." */
  root?: string
}

/** The revisions still open, each with its item's brief and whether it has moved. */
export interface RevisionOpenArgs {
  /** only this item's; every open one if empty */
  item?: string
  /** the project the item is in; default "." */
  root?: string
}

/** The files a revision's session wrote outside its item from the shell (§PW378). */
export interface RevisionOutsideArgs {
  /** the revision, by the id revision.ask gave it */
  revision: string
  /** the project the item is in; default "." */
  root?: string
}

/** The Claude Code settings a session on this revision runs under (§PW307). */
export interface RevisionSettingsArgs {
  /** the revision, by the id revision.ask gave it */
  revision: string
  /** the project the item is in; default "." */
  root?: string
}

/** Keep one turn of the conversation a revision is worked through (§PW306). */
export interface RevisionTurnArgs {
  /** the revision, by the id revision.ask gave it */
  revision: string
  /** what was said, whole */
  text: string
  /** who said it; default "person" */
  by?: "person" | "session"
  /** the project the item is in; default "." */
  root?: string
}

/** The fields an invalid value was actually refused for, and nothing else. */
export interface SchemaProvedArgs {
  /** a schema, as schema.read returns it */
  schema: Record<string, unknown>
}

/** What this project has learned of one service, or nothing if it never has. */
export interface SchemaReadArgs {
  /** the project whose schema this is; default "." */
  root?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
}

/** Refuse a payload here, before sending, against what the service takes. */
export interface SchemaValidateArgs {
  /** the request about to be sent */
  payload: Record<string, unknown>
  /** the project whose schema this is; default "." */
  root?: string
  /** a schema to use instead of the learned one */
  schema?: Record<string, unknown>
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
}

/** Search a spec's permitted parameters by actually rendering, and return the best. */
export interface SearchSweepArgs {
  /** the acceptance spec, as a path under the project */
  spec: string
  /** where each sample's picture is written */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** how many renders it may spend; from 1 to …; default 24 */
  budget?: number
  /** points per axis in a pass; from 2 to …; default 3 */
  points?: number
  /** the rung, or the spec's own where empty */
  rung?: string
  /** render arguments held still, such as the model */
  fixed?: Record<string, unknown>
  /** where to write what it rejected, as <name>.json and .png */
  trace?: string
  /** what makes each sample: a layer's producer by name; default "render" */
  producer?: string
  /** declared [run.<name>]s made after each sample, behind an import; default [] */
  then?: unknown[]
  /** the file the spec checks, such as their capture; out if empty */
  judged?: string
}

/** Whether four handles beat four waits, for a render that costs this much. */
export interface SearchWorthParallelArgs {
  /** what one render costs at this rung; from 0 to …; in s */
  seconds_per_render: number
  /** how many run at once; from 1 to …; default 4 */
  lanes?: number
  /** what a worker costs before it renders; from 0 to …; in s; default 0.85 */
  start_s?: number
}

/** Does this shape hold against the drawing that asked for it. */
export interface ShapeCheckArgs {
  /** the mesh, as a path under the project */
  subject: unknown
  /** the drawing its silhouette must match */
  against: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the least IoU that passes; the project's if unset */
  threshold?: number
  /** where the silhouette render is written */
  out?: string
  /** the rung the silhouette is rendered at; default "preview" */
  rung?: string
}

/** A mesh's silhouette, rendered and cut to its alpha, from the rig's own camera. */
export interface ShapeSilhouetteArgs {
  /** the mesh, as a path under the project */
  mesh: string
  /** where the silhouette is written */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the rung it is rendered at; default "preview" */
  rung?: string
}

/** A mesh turned at the rig's own camera, for the review page (§PW176). */
export interface ShapeTurntableArgs {
  /** the mesh, as a path under the project */
  mesh: string
  /** the folder the frames are written into */
  out: string
  /** the drawing to lay over the front view */
  against?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the rung the frames are rendered at; default "preview" */
  rung?: string
  /** how many frames round the up axis; from 1 to …; default 8 */
  frames?: number
}

/** The bone names a written file carries, read back off the file itself. */
export interface SkeletonJointsInArgs {
  /** a rigged file */
  path: string
}

/** One body plan, checked for being a skeleton at all. */
export interface SkeletonPlanArgs {
  /** the body plan, such as plush */
  named: string
}

/** Import what was written, turn one joint by name, and see if the mesh moved. */
export interface SkeletonPlaysArgs {
  /** a rigged file */
  path: string
  /** the joint turned */
  joint: string
  /** the turn, [x, y, z] in degrees; default [0.0, 0.0, 30.0] */
  turn?: unknown[]
}

/** Which joints two plans have in common, which is what can be retargeted. */
export interface SkeletonSharedArgs {
  /** one body plan */
  one: string
  /** the other */
  other: string
}

/** Buy one sound effect from words, at a declared cue's file, against the ceiling. */
export interface SoundBuyArgs {
  /** the sound, in words: footsteps on gravel */
  prompt?: string
  /** a cue [sound] declares; the file lands where it does */
  cue?: string
  /** or a path for it under the project, with its suffix */
  out?: string
  /** how long, 0.5 to 30; the service's choice if unset; from 0.5 to 30 */
  seconds?: number
  /** how closely it follows the words, 0 to 1; from 0 to 1; default 0.3 */
  influence?: number
  /** ask for a sound that loops, such as rain; default false */
  loop?: boolean
  /** the service's model, priced in [service]; default "eleven_text_to_sound_v2" */
  model?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** The audio a game declares: each cue's file, measured, and what is missing. */
export interface SoundDeclaredArgs {
  /** one sound family; left out, every one */
  family?: string
  /** the project whose [sound] is read; default "." */
  root?: string
}

/** Cut a recorded track into a loop on its beat grid and prove its seam. */
export interface SoundLoopArgs {
  /** the recorded track, intro to outro, in the project */
  track: string
  /** the loop to write, .ogg or .wav, under the project */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the Vorbis quality of an Ogg loop; from 0 to 10; default 5 */
  quality?: number
  /** the bar the file opens on, from the first beat; from 0 to …; default 0 */
  start?: number
}

/** A sound's seam, loudness, peak and length: what a sound predicate bounds. */
export interface SoundMeasureArgs {
  /** the sound, as a path under the project */
  subject: string
  /** the project the path resolves against; default "." */
  root?: string
}

/** Put sounds on the review page, each new one beside the one it replaces. */
export interface SoundSittingArgs {
  /** each member: name and new, and optionally old (the sound it replaces, or a committed one as HEAD:<path>), loop, spec, its *.accept.toml, and line, the words a spoken take should say */
  members: unknown[]
  /** the folder the sitting is laid out in */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** what the person should know, under the summary: what changed and what to listen for */
  about?: string
  /** the one slot all members are alternatives for */
  pick?: string
}

/** Speak one line aloud in a named voice, at a cue's file, against the ceiling. */
export interface SoundSpeakArgs {
  /** the line, word for word: Viglet Games */
  text?: string
  /** the service's voice id that speaks it */
  voice?: string
  /** a cue [sound] declares; the file lands where it does */
  cue?: string
  /** or a path for it under the project, with its suffix */
  out?: string
  /** 0 to 1; the voice's own if unset; from 0 to 1 */
  stability?: number
  /** 0 to 1; the voice's own if unset; from 0 to 1 */
  similarity?: number
  /** 0 to 1; the voice's own if unset; from 0 to 1 */
  style?: number
  /** how fast, 0.7 to 1.2; the voice's own if unset; from 0.7 to 1.2 */
  speed?: number
  /** the service's model, priced in [service]; default "eleven_multilingual_v2" */
  model?: string
  /** a world entity, whose voice speaks it */
  entity?: string
  /** the *.world.toml, where the project has several */
  world?: string
  /** draft speaks it free on a local engine; paid buys it; default "paid" */
  rung?: "paid" | "draft"
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** A spoken take held to its line and the project's `[voice]` bounds (§PW323). */
export interface SoundSpeechArgs {
  /** the spoken take, as a path under the project */
  take: string
  /** the line it should say; its record's where unset */
  text?: string
  /** the project the path resolves against; default "." */
  root?: string
}

/** Split a recorded track into stems, each saying where it plays. */
export interface SoundStemsArgs {
  /** the recorded track, in the project */
  track: string
  /** the stems' folder; <track>.stems if unset */
  out?: string
  /** vocals: vocals, no_vocals; four: drums, bass, other, vocals; default "vocals" */
  split?: "vocals" | "four"
  /** the stems' format; default "wav" */
  format?: "wav" | "ogg"
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Make retro effects from a seed with sfxr, each at its declared cue's file. */
export interface SoundSynthArgs {
  /** the *.sfx.toml, relative to the project */
  source: string
  /** one effect; left out, every one */
  effect?: string
  /** the project the effects belong to; default "." */
  root?: string
}

/** Whether the two outputs came from the same clip, which is the whole claim. */
export interface SpritesMatchedArgs {
  /** the compiled animation, or its record */
  animation: unknown
  /** the sheet's atlas, as a path or its table */
  atlas: unknown
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Bring one excerpt of a public video in, refused unless its licence allows reuse. */
export interface StockClipArgs {
  /** the public video's page, as a YouTube watch URL */
  url: string
  /** where the excerpt is written, as an .mp4 */
  out: string
  /** seconds into the video it begins; from 0 to …; default 0.0 */
  start?: number
  /** seconds into the video it ends; from 0 to … */
  end?: number
  /** the project it is brought into; default "." */
  root?: string
}

/** Bring one picture in from Wikimedia Commons, with its author, licence and page. */
export interface StockCommonsArgs {
  /** the file's title or page, as File:Name.jpg */
  title: string
  /** where it is written, under the project */
  out: string
  /** the project it is brought into; default "." */
  root?: string
}

/** Bring one stock picture, video or piece of music in, recorded with its page and licence. */
export interface StockFetchArgs {
  /** the hit's id, as stock.find answered it */
  id: number
  /** where it is written, under the project */
  out: string
  /** a picture or a video; default "picture" */
  kind?: "picture" | "video" | "music"
  /** the stock service; default "pixabay" */
  service?: "pixabay" | "pexels" | "jamendo"
  /** a video's rendition; large if neither this nor height */
  rendition?: "large" | "medium" | "small" | "tiny"
  /** a video's smallest rendition at least this tall, in px */
  height?: number
  /** the project it is brought into; default "." */
  root?: string
}

/** Search a stock service's pictures or videos, downloading nothing. */
export interface StockFindArgs {
  /** what it shows: a quiet harbour at dawn */
  words: string
  /** a picture or a video; default "picture" */
  kind?: "picture" | "video" | "music"
  /** the stock service; default "pixabay" */
  service?: "pixabay" | "pexels" | "jamendo"
  /** the service's own filters, as it spells them */
  filters?: Record<string, unknown>
  /** how many hits, 3 to 80; from 3 to 80; default 20 */
  count?: number
  /** a *.library.toml whose decisions mark each hit */
  library?: string
  /** the project the search is kept in; default "." */
  root?: string
}

/** Cut a store's whole capsule set from one key art and a logo, each recorded. */
export interface StoreCapsulesArgs {
  /** the key art every capsule is cut from */
  key_art: string
  /** the game's logo, a picture with alpha */
  logo: string
  /** the folder the capsules are written into */
  out: string
  /** a store this plugin knows, such as steam, or a store file's path; default "steam" */
  store?: string
  /** the point every crop keeps, as fractions [x, y] of the key art; default [0.5, 0.5] */
  focus?: unknown[]
  /** only these of the store's shapes; all if unset */
  shapes?: unknown[]
  /** the project the paths resolve against; default "." */
  root?: string
}

/** A bounded description: summary, chapters and the credits the used files owe. */
export interface StoreDescriptionArgs {
  /** the files the video uses, under the project */
  files: unknown[]
  /** what the video is, as its first paragraph */
  summary?: string
  /** each {at, title}, the first at 0 seconds */
  chapters?: unknown[]
  /** sources kept whole, as video.claims' citations */
  cited?: unknown[]
  /** the platform's character limit; from 1 to …; default 5000 */
  limit?: number
  /** where the text is written, if anywhere */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Hold a thumbnail to its title and to a feed's size, before it is published. */
export interface StoreThumbnailArgs {
  /** the thumbnail, under the project */
  picture: string
  /** the video's title, as published */
  title: string
  /** its lines, as text or {text, box: [l, t, r, b]}; OCR if unset */
  texts?: unknown[]
  /** the title's language, as en or pt-BR; default "en" */
  language?: string
  /** the most words it may carry; from 1 to …; default 6 */
  max_words?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Hold each variant to store.thumbnail and lay the first passing ones for a person. */
export interface StoreThumbnailsArgs {
  /** the variants the layout drew, each a path or {picture, texts} */
  variants: unknown[]
  /** the video's title, as published */
  title: string
  /** the title's language, as en or pt-BR; default "en" */
  language?: string
  /** the most words each may carry; from 1 to …; default 6 */
  max_words?: number
  /** how many passing variants are laid out; from 1 to …; default 3 */
  keep?: number
  /** the sitting's folder; the project's if unset */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Refuse a picture that drifts from its family's canon by number, saying which way. */
export interface StyleDriftArgs {
  /** the picture, under the project */
  picture: string
  /** the asset family, needed only among several */
  family?: string
  /** the project whose style this is; default "." */
  root?: string
}

/** One family's declared style and the pictures a person admitted to its canon. */
export interface StyleReadArgs {
  /** the asset family; needed only among several */
  family?: string
  /** the project whose style this is; default "." */
  root?: string
}

/** Train a Scenario model on one family's canon, against the ceiling (§PW450). */
export interface StyleTrainArgs {
  /** the family whose canon trains the model */
  family?: string
  /** the kind of model trained; default "flux.2-dev-lora" */
  kind?: "flux.2-dev-lora" | "flux.1-lora"
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Every row of every declared table held to its schema, and each typed script. */
export interface TablesCheckArgs {
  /** the project whose tables these are; default "." */
  root?: string
  /** write each table's typed script for the game to load; default false */
  write?: boolean
}

/** Whether the repair shows at this rung, measured rather than assumed. */
export interface TextureWorthScrubbingArgs {
  /** the rung the render is at */
  rung: string
}

/** Read a trace back, which is what makes a past search arguable. */
export interface TraceReadArgs {
  /** the trace's .json, as search.sweep wrote it */
  path: string
}

/** Does the asset's scale agree with the engine's, and with its own pixels. */
export interface UnitsCheckArgs {
  /** the asset's declaration: covers and pixels_per_unit, or a file */
  source: unknown
  /** the picture made, [width, height], if any */
  size?: unknown[]
  /** the project whose scale this is; default "." */
  root?: string
  /** the scale baked at, where the declaration omits it; from 0 to … */
  pixels_per_unit?: number
  /** how far apart two scales may be; the project's where unset */
  tolerance?: number
}

/** The pixels per unit the engine draws at, and where that number came from. */
export interface UnitsEngineScaleArgs {
  /** the project whose scale this is; default "." */
  root?: string
}

/** One number, out of the file the project says holds it. */
export interface UnitsReadNumberArgs {
  /** path/to/file:NAME, relative to the project */
  address: string
  /** the project whose scale this is; default "." */
  root?: string
}

/** A verdict a person gave in conversation, answering a sitting by name (§PW375). */
export interface VerdictAnswerArgs {
  /** the sitting, as its manifest or the folder the page lists it in */
  sitting: string
  /** what the person said of it */
  choice: "accept" | "look" | "number"
  /** the person's own sentence, as they said it */
  why: string
  /** one family; every family where empty */
  family?: string
  /** the alternative picked */
  member?: string
  /** the project the sitting belongs to; default "." */
  root?: string
  /** the code the review page shows for the sitting, as the person said it; an accept from conversation needs it */
  code?: string
}

/** The answers a person gave on the review page since a time, to resume from. */
export interface VerdictAnswersArgs {
  /** the `latest` of the last read; everything if empty */
  since?: string
  /** the open loop run to carry each answer into */
  run?: Record<string, unknown>
  /** the project the paths resolve against; default "." */
  root?: string
}

/** What a person said of a family, carried into the ledger and the spec. */
export interface VerdictJudgeArgs {
  /** each member: name, spec and new, and optionally old, capture with box, shown, canon, the style family an accepted picture joins, bought, true for a bought picture kept through a reworded prompt, motion, a loop to play, and model, a .glb */
  members: unknown[]
  /** what the person said of the family */
  choice: "accept" | "look" | "number"
  /** the person's own sentence, as they said it */
  why: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the open loop run the verdict is recorded in */
  run?: Record<string, unknown>
  /** with no run: the asset a run is opened and closed for, here */
  asset?: string
  /** the predicates the person blamed, for look; default [] */
  named?: unknown[]
  /** the date of the verdict; today where empty */
  when?: string
  /** the code the review page shows for the sitting, as the person said it; an accept from conversation needs it */
  code?: string
}

/** Move a sitting laid out in the wrong folder, its answers with it (§PW436). */
export interface VerdictMoveArgs {
  /** the sitting, as its manifest or the folder the page lists it in */
  sitting: string
  /** the folder it moves to, under the project, not there */
  to: string
  /** the project the sitting belongs to; default "." */
  root?: string
}

/** Put an accepted member where the game loads it, with its own record (§PW549). */
export interface VerdictPlaceArgs {
  /** the sitting's manifest or folder */
  sitting: string
  /** the accepted member's name */
  member: string
  /** where the game loads it, under the project */
  to: string
  /** the project the sitting belongs to; default "." */
  root?: string
}

/** A refused picture a person accepted after all, from wherever they said it. */
export interface VerdictPromoteArgs {
  /** the gate run the picture was refused in, by its id */
  gate: string
  /** the refused picture, as the gate run lists it */
  picture: string
  /** the person's own sentence, as they said it */
  why: string
  /** a style family it joins too, if the person said so */
  canon?: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the code the review page shows above its lanes, as the person said it */
  code?: string
}

/** The family on one picture: old beside new at the size shown, and what failed. */
export interface VerdictSheetArgs {
  /** each member: name, spec and new, and optionally old, capture with box, shown, canon, the style family an accepted picture joins, bought, true for a bought picture kept through a reworded prompt, motion, a loop to play, and model, a .glb */
  members: unknown[]
  /** where the sheet is written, under the project */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Every pending family's sheet in one folder, so a person looks once (§PW110). */
export interface VerdictSittingArgs {
  /** each family's name to its members, as for a sheet */
  families: Record<string, unknown>
  /** the folder every family's sheet is written into */
  out: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** what the person should know, under the summary */
  about?: string
  /** the loop ledger's asset the sitting answers for, as port.run's family is named */
  asset?: string
}

/** The bar a person says a look must reach, written into its spec (§PW620). */
export interface VerdictTargetArgs {
  /** each member: name, spec and new, and optionally old, capture with box, shown, canon, the style family an accepted picture joins, bought, true for a bought picture kept through a reworded prompt, motion, a loop to play, and model, a .glb */
  members: unknown[]
  /** each predicate's id, or a member's name for all its predicates, to the number the person said it must reach, or {"toward": 0.5}, that share of the way to the measure's ideal */
  targets: Record<string, unknown>
  /** the person's own sentence, as they said it */
  why: string
  /** the project the paths resolve against; default "." */
  root?: string
  /** the open loop run the verdict is recorded in */
  run?: Record<string, unknown>
  /** with no run: the asset a run is opened and closed for, here */
  asset?: string
  /** the date of the verdict; today where empty */
  when?: string
  /** the code the review page shows for the sitting, as the person said it; an accept from conversation needs it */
  code?: string
}

/** Build declared particle, ribbon and sheet effects into Godot scenes, recorded. */
export interface VfxBuildArgs {
  /** the *.vfx.toml, relative to the project */
  source: string
  /** one effect; left out, every one */
  effect?: string
  /** the folder the scenes go to; [paths] vfx, else beside the source */
  out?: string
  /** the project the effects belong to; default "." */
  root?: string
}

/** Watch each effect over its life on a neutral grey, as a sitting for a person. */
export interface VfxPreviewArgs {
  /** the *.vfx.toml, relative to the project */
  source: string
  /** the folder the sitting is laid out in */
  out: string
  /** one effect; left out, every one */
  effect?: string
  /** frames on each sheet; from 2 to 12; default 6 */
  stills?: number
  /** each effect's scene as the game draws it now, filmed above it */
  against?: Record<string, unknown>
  /** what the person should know, under the summary */
  about?: string
  /** the project the effects belong to; default "." */
  root?: string
}

/** Buy one generated clip from a Scenario video model against the ceiling (§PW692). */
export interface VideoBuyArgs {
  /** where the clip is written, under the project */
  out?: string
  /** what happens in it, in words */
  prompt?: string
  /** a Scenario video model's id */
  model?: string
  /** a still under the project it starts from, if the model takes one */
  image?: string
  /** seconds, as the model declares them; from 0 to … */
  duration?: number
  /** as 16x9 */
  aspect_ratio?: string
  /** for a clip that can be asked for again */
  seed?: number
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Every finding a cut would refuse with, at once, before anything renders (§PW712). */
export interface VideoCheckArgs {
  /** the *.cut.toml, as a path under the project */
  source: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Read a narration's claims against their evidence, anchors and reviews (§PW716). */
export interface VideoClaimsArgs {
  /** the *.claims.toml, as a path under the project */
  path: string
  /** the *.cut.toml that speaks them, to anchor each */
  cut?: string
  /** where a Markdown review page is written, if anywhere */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Cut captured runs together, score and encode them as one MP4, and measure it. */
export interface VideoCutArgs {
  /** the *.cut.toml, as a path under the project */
  source: string
  /** where the MP4 is written; the cut's own out otherwise */
  out?: string
  /** only [start, end] seconds of the cut, for a review */
  interval?: unknown[]
  /** seconds kept before and after the interval; from 0 to …; default 0.0 */
  context?: number
  /** the interval as a clip or a voice line, as clip[3] or voice[2] */
  around?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Every pair of labels on screen at once, and every named entity left unshown. */
export interface VideoLabelsArgs {
  /** each {id, kind, text, start, end, entities, source, take, beat} */
  labels: unknown[]
  /** each stretch {id, start, end, source, entities} it is shown over */
  footage?: unknown[]
}

/** Read a library of fetched media and the ranges people accepted or rejected, or add a file to it as an unreviewed candidate (§PW714). */
export interface VideoLibraryArgs {
  /** the *.library.toml, as a path under the project */
  path: string
  /** a fetched file to add as an unreviewed candidate */
  add?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** One report on an exported video, bound to its exact bytes (§PW707). */
export interface VideoMeasureArgs {
  /** an exported video, under the project */
  video: string
  /** seconds from the start whose frame times are listed; from 0 to …; default 3.0 */
  opening?: number
  /** where its first frame is written; the work area's if unset */
  out?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** The longest motionless stretch inside each screen recording of a cut (§PW707). */
export interface VideoPausesArgs {
  /** an exported video, under the project */
  video: string
  /** the recordings in it: {name, start, end, source_start, holds} */
  clips: unknown[]
  /** the longest a recording may hold still; from 0 to …; default 2.0 */
  max_seconds?: number
  /** the share of pixels a frame must change to move; from 0 to 1; default 0.002 */
  threshold?: number
  /** px across the frames are sampled at; from 32 to …; default 160 */
  side?: number
  /** how cursor-only motion counts; default "moves" */
  cursor?: "moves" | "still"
  /** the cursor's size in the video's px, for cursor = still; from 1 to …; default 48 */
  cursor_px?: number
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Which burned-in lines reach outside the safe box or under a platform's controls. */
export interface VideoSafeAreaArgs {
  /** the .ass file burned into the video */
  subtitles: string
  /** the video's width and height in px, as [1080, 1920] */
  size?: unknown[]
  /** a platform's observed bounds; default "youtube-shorts" */
  preset?: "youtube-shorts" | "none"
  /** the box text stays in, [left, top, right, bottom] in px */
  safe?: unknown[]
  /** areas the platform covers, by name, each [l, t, r, b] in px */
  exclude?: Record<string, unknown>
  /** a folder holding the styles' font files */
  fonts?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** One still per declared beat, beside its narration and labels (§PW708). */
export interface VideoSheetArgs {
  /** each {source, at, label, words, captions, interval, tags, kind} */
  samples: unknown[]
  /** the folder the stills and index.html are written to */
  out: string
  /** the sheet's heading; default "Review sheet" */
  title?: string
  /** the project the paths resolve against; default "." */
  root?: string
}

/** Keep the preview a person accepted as its entity's voice, written in the world. */
export interface VoiceChooseArgs {
  /** the accepted preview, or its sitting */
  preview: string
  /** the *.world.toml, where the project has several */
  world?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Speak one line in several voices and lay the takes for a person to pick one (§PW719). */
export interface VoiceCompareArgs {
  /** the line each voice speaks, word for word */
  text?: string
  /** the service's voice ids, two or more */
  voices?: unknown[]
  /** the folder the takes and the sitting go in */
  out?: string
  /** buy the takes; a priced plan otherwise; default false */
  spend?: boolean
  /** the service's model, priced in [service]; default "eleven_multilingual_v2" */
  model?: string
  /** the [service] table it is bought through */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Previews of an entity's described voice, laid out for a person to hear. */
export interface VoiceDesignArgs {
  /** the world entity whose voice is described */
  entity?: string
  /** the line the previews speak; the voice's own */
  sample?: string
  /** the folder the previews and the sitting go in */
  out?: string
  /** the service's model, priced in [service]; default "eleven_multilingual_ttv_v2" */
  model?: string
  /** a locale's own voice, from its table; the shared if unset */
  locale?: string
  /** the *.world.toml, where the project has several */
  world?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Search the service's shared voice library, spending nothing (§PW719). */
export interface VoiceFindArgs {
  /** the language, as pt or en */
  language?: string
  /** the accent's locale, as pt-BR */
  locale?: string
  /** young, middle_aged or old */
  age?: string
  /** male, female or neutral */
  gender?: string
  /** what it is for, as narrative_story */
  use?: string
  /** words its name or description holds */
  words?: string
  /** how many, at most; from 1 to 100; default 20 */
  count?: number
  /** the [service] table it is asked through */
  service?: string
  /** the project the search is kept in; default "." */
  root?: string
}

/** Voice the string table's lines as a set, each in its speaker's voice (§PW322). */
export interface VoiceLinesArgs {
  /** only this entity's lines; all if unset */
  speaker?: string
  /** only this locale's column; every one if unset */
  locale?: string
  /** only these keys of the table */
  keys?: unknown[]
  /** send them; false answers the plan alone; default false */
  spend?: boolean
  /** the folder the takes' sitting goes in */
  out?: string
  /** the service's model, priced in [service]; default "eleven_multilingual_v2" */
  model?: string
  /** the *.world.toml, where the project has several */
  world?: string
  /** the [service.<name>] to use; needed only where there are several */
  service?: string
  /** a plain lines file to speak in place of the game's table */
  script?: string
  /** take over the adoptable takes sound.speak bought, buying none; default false */
  adopt?: boolean
  /** keys bought again though current */
  retake?: unknown[]
  /** why the retakes are bought, kept in each record */
  reason?: string
  /** the project whose ledger this is; default "." */
  root?: string
}

/** Hold every line of the string table, and of the copy [words] copy names, in every locale, to the world's names and rules; each finding names its line and rule. */
export interface WordsCheckArgs {
  /** the *.world.toml; needed only where the project holds several */
  world?: string
  /** the project whose text this is; default "." */
  root?: string
}

/** Every character a line needs that the font drawing it lacks (§PW335). */
export interface WordsGlyphsArgs {
  /** the project whose text this is; default "." */
  root?: string
}

/** Put every spoken line no verdict covers on the review page, one family a line. */
export interface WordsSheetArgs {
  /** the folder the sitting is laid out in */
  out: string
  /** approved lines shown beside each, per speaker; from 0 to 12; default 3 */
  examples?: number
  /** only lines someone says; false, every row; default true */
  spoken?: boolean
  /** what the person should know, under the summary */
  about?: string
  /** the *.world.toml; needed only where the project holds several */
  world?: string
  /** the project whose text this is; default "." */
  root?: string
}

/** The literal texts in the project's scenes that are not keys of the string table. */
export interface WordsUnlistedArgs {
  /** the project whose text this is; default "." */
  root?: string
}

/** The world's entities and rules as the project declares them, or one entity. */
export interface WorldReadArgs {
  /** one entity's id; every entity where unset */
  entity?: string
  /** the *.world.toml; needed only where the project holds several */
  world?: string
  /** the project the world belongs to; default "." */
  root?: string
}

/** Everything wrong with the world file, each finding on its own line with a remedy. */
export interface WorldValidateArgs {
  /** the *.world.toml; needed only where the project holds several */
  world?: string
  /** the project the world belongs to; default "." */
  root?: string
}

/** Every operation by its dotted name, with the arguments it takes. */
export interface Operations {
  "accept.check": AcceptCheckArgs
  "accept.check_screen": AcceptCheckScreenArgs
  "accept.first": AcceptFirstArgs
  "accept.verify": AcceptVerifyArgs
  "asset.brief": AssetBriefArgs
  "calibrate.apply": CalibrateApplyArgs
  "calibrate.run": CalibrateRunArgs
  "capture.again": CaptureAgainArgs
  "capture.card": CaptureCardArgs
  "capture.declared": CaptureDeclaredArgs
  "capture.instance": CaptureInstanceArgs
  "capture.movie": CaptureMovieArgs
  "capture.run": CaptureRunArgs
  "capture.web": CaptureWebArgs
  "clip.camera": ClipCameraArgs
  "clip.compiled": ClipCompiledArgs
  "clip.new": ClipNewArgs
  "clip.read": ClipReadArgs
  "clip.retime": ClipRetimeArgs
  "clip.set_key": ClipSetKeyArgs
  "clip.shots": ClipShotsArgs
  "clip.timeline": ClipTimelineArgs
  "clip.write": ClipWriteArgs
  "compose.place": ComposePlaceArgs
  "compose.sheet": ComposeSheetArgs
  "cost.read": CostReadArgs
  "engine.check": EngineCheckArgs
  "engine.cost": EngineCostArgs
  "engine.find": EngineFindArgs
  "engine.perf": EnginePerfArgs
  "engine.preset_search": EnginePresetSearchArgs
  "engine.run": EngineRunArgs
  "engine.run_declared": EngineRunDeclaredArgs
  "engine.states": EngineStatesArgs
  "engine.sweep": EngineSweepArgs
  "game.batch": GameBatchArgs
  "game.boot": GameBootArgs
  "game.call": GameCallArgs
  "game.close": GameCloseArgs
  "game.compare_runs": GameCompareRunsArgs
  "game.crash_read": GameCrashReadArgs
  "game.export_smoke": GameExportSmokeArgs
  "game.input": GameInputArgs
  "game.keep": GameKeepArgs
  "game.open": GameOpenArgs
  "game.pack": GamePackArgs
  "game.query": GameQueryArgs
  "game.record_flow": GameRecordFlowArgs
  "game.rekey": GameRekeyArgs
  "game.release_check": GameReleaseCheckArgs
  "game.replay": GameReplayArgs
  "game.replay_rates": GameReplayRatesArgs
  "game.set": GameSetArgs
  "game.shot": GameShotArgs
  "game.step": GameStepArgs
  "game.test": GameTestArgs
  "game.text_fit": GameTextFitArgs
  "game.wait": GameWaitArgs
  "geometry.build": GeometryBuildArgs
  "geometry.build_all": GeometryBuildAllArgs
  "geometry.compare": GeometryCompareArgs
  "geometry.describe": GeometryDescribeArgs
  "geometry.fit": GeometryFitArgs
  "geometry.kit": GeometryKitArgs
  "geometry.variants": GeometryVariantsArgs
  "godot.install": GodotInstallArgs
  "icons.build": IconsBuildArgs
  "kit.install": KitInstallArgs
  "kit.list": KitListArgs
  "kit.prove": KitProveArgs
  "kit.update": KitUpdateArgs
  "level.compile": LevelCompileArgs
  "level.curve": LevelCurveArgs
  "level.fields": LevelFieldsArgs
  "level.probe": LevelProbeArgs
  "level.reader": LevelReaderArgs
  "level.trace": LevelTraceArgs
  "level.validate": LevelValidateArgs
  "loop.assets": LoopAssetsArgs
  "loop.bounds": LoopBoundsArgs
  "loop.changes": LoopChangesArgs
  "loop.compare": LoopCompareArgs
  "loop.finish": LoopFinishArgs
  "loop.judged": LoopJudgedArgs
  "loop.pending": LoopPendingArgs
  "loop.report": LoopReportArgs
  "loop.runs": LoopRunsArgs
  "loop.spent": LoopSpentArgs
  "loop.start": LoopStartArgs
  "measure.available": MeasureAvailableArgs
  "measure.contrast": MeasureContrastArgs
  "measure.digest": MeasureDigestArgs
  "measure.flashes": MeasureFlashesArgs
  "measure.level": MeasureLevelArgs
  "measure.pressure": MeasurePressureArgs
  "measure.same": MeasureSameArgs
  "measure.take": MeasureTakeArgs
  "mesh.animate": MeshAnimateArgs
  "mesh.budget": MeshBudgetArgs
  "mesh.buy": MeshBuyArgs
  "mesh.rig": MeshRigArgs
  "motion.bake": MotionBakeArgs
  "music.from_audio": MusicFromAudioArgs
  "music.from_midi": MusicFromMidiArgs
  "music.render": MusicRenderArgs
  "music.to_midi": MusicToMidiArgs
  "music.track": MusicTrackArgs
  "music.validate": MusicValidateArgs
  "normalise.ingest": NormaliseIngestArgs
  "offscreen.routes": OffscreenRoutesArgs
  "panel.build": PanelBuildArgs
  "panel.capture": PanelCaptureArgs
  "picture.against_parent": PictureAgainstParentArgs
  "picture.batch": PictureBatchArgs
  "picture.buy": PictureBuyArgs
  "picture.collect": PictureCollectArgs
  "picture.copies": PictureCopiesArgs
  "picture.describe": PictureDescribeArgs
  "picture.faults": PictureFaultsArgs
  "picture.fit": PictureFitArgs
  "picture.gate": PictureGateArgs
  "picture.letters": PictureLettersArgs
  "picture.sew": PictureSewArgs
  "picture.shows": PictureShowsArgs
  "picture.upscale": PictureUpscaleArgs
  "picture.vary": PictureVaryArgs
  "picture.vector": PictureVectorArgs
  "port.run": PortRunArgs
  "project.adoption": ProjectAdoptionArgs
  "project.check": ProjectCheckArgs
  "project.init": ProjectInitArgs
  "project.inventory": ProjectInventoryArgs
  "project.new": ProjectNewArgs
  "provenance.borrow": ProvenanceBorrowArgs
  "provenance.credits": ProvenanceCreditsArgs
  "provenance.dependents": ProvenanceDependentsArgs
  "provenance.generated": ProvenanceGeneratedArgs
  "provenance.outdated": ProvenanceOutdatedArgs
  "provenance.read": ProvenanceReadArgs
  "provenance.unrecorded": ProvenanceUnrecordedArgs
  "provenance.verify": ProvenanceVerifyArgs
  "purchase.adopt": PurchaseAdoptArgs
  "purchase.allow": PurchaseAllowArgs
  "purchase.find": PurchaseFindArgs
  "purchase.held": PurchaseHeldArgs
  "purchase.ledger": PurchaseLedgerArgs
  "purchase.quote": PurchaseQuoteArgs
  "purchase.reconcile": PurchaseReconcileArgs
  "purchase.remaining": PurchaseRemainingArgs
  "purchase.spent": PurchaseSpentArgs
  "reference.compare": ReferenceCompareArgs
  "reference.concept": ReferenceConceptArgs
  "reference.draft": ReferenceDraftArgs
  "reference.events": ReferenceEventsArgs
  "reference.frames": ReferenceFramesArgs
  "reference.minimap": ReferenceMinimapArgs
  "reference.objects": ReferenceObjectsArgs
  "reference.pick": ReferencePickArgs
  "reference.prepare": ReferencePrepareArgs
  "reference.regions": ReferenceRegionsArgs
  "reference.register": ReferenceRegisterArgs
  "reference.sample": ReferenceSampleArgs
  "reference.transcribed": ReferenceTranscribedArgs
  "reference.transcription": ReferenceTranscriptionArgs
  "render.bake": RenderBakeArgs
  "render.in_game": RenderInGameArgs
  "render.plan": RenderPlanArgs
  "review.answer": ReviewAnswerArgs
  "review.canon": ReviewCanonArgs
  "review.compare": ReviewCompareArgs
  "review.state": ReviewStateArgs
  "review.words": ReviewWordsArgs
  "revision.ask": RevisionAskArgs
  "revision.check": RevisionCheckArgs
  "revision.close": RevisionCloseArgs
  "revision.open": RevisionOpenArgs
  "revision.outside": RevisionOutsideArgs
  "revision.settings": RevisionSettingsArgs
  "revision.turn": RevisionTurnArgs
  "schema.proved": SchemaProvedArgs
  "schema.read": SchemaReadArgs
  "schema.validate": SchemaValidateArgs
  "search.sweep": SearchSweepArgs
  "search.worth_parallel": SearchWorthParallelArgs
  "shape.check": ShapeCheckArgs
  "shape.silhouette": ShapeSilhouetteArgs
  "shape.turntable": ShapeTurntableArgs
  "skeleton.joints_in": SkeletonJointsInArgs
  "skeleton.plan": SkeletonPlanArgs
  "skeleton.plays": SkeletonPlaysArgs
  "skeleton.shared": SkeletonSharedArgs
  "sound.buy": SoundBuyArgs
  "sound.declared": SoundDeclaredArgs
  "sound.loop": SoundLoopArgs
  "sound.measure": SoundMeasureArgs
  "sound.sitting": SoundSittingArgs
  "sound.speak": SoundSpeakArgs
  "sound.speech": SoundSpeechArgs
  "sound.stems": SoundStemsArgs
  "sound.synth": SoundSynthArgs
  "sprites.matched": SpritesMatchedArgs
  "stock.clip": StockClipArgs
  "stock.commons": StockCommonsArgs
  "stock.fetch": StockFetchArgs
  "stock.find": StockFindArgs
  "store.capsules": StoreCapsulesArgs
  "store.description": StoreDescriptionArgs
  "store.thumbnail": StoreThumbnailArgs
  "store.thumbnails": StoreThumbnailsArgs
  "style.drift": StyleDriftArgs
  "style.read": StyleReadArgs
  "style.train": StyleTrainArgs
  "tables.check": TablesCheckArgs
  "texture.worth_scrubbing": TextureWorthScrubbingArgs
  "trace.read": TraceReadArgs
  "units.check": UnitsCheckArgs
  "units.engine_scale": UnitsEngineScaleArgs
  "units.read_number": UnitsReadNumberArgs
  "verdict.answer": VerdictAnswerArgs
  "verdict.answers": VerdictAnswersArgs
  "verdict.judge": VerdictJudgeArgs
  "verdict.move": VerdictMoveArgs
  "verdict.place": VerdictPlaceArgs
  "verdict.promote": VerdictPromoteArgs
  "verdict.sheet": VerdictSheetArgs
  "verdict.sitting": VerdictSittingArgs
  "verdict.target": VerdictTargetArgs
  "vfx.build": VfxBuildArgs
  "vfx.preview": VfxPreviewArgs
  "video.buy": VideoBuyArgs
  "video.check": VideoCheckArgs
  "video.claims": VideoClaimsArgs
  "video.cut": VideoCutArgs
  "video.labels": VideoLabelsArgs
  "video.library": VideoLibraryArgs
  "video.measure": VideoMeasureArgs
  "video.pauses": VideoPausesArgs
  "video.safe_area": VideoSafeAreaArgs
  "video.sheet": VideoSheetArgs
  "voice.choose": VoiceChooseArgs
  "voice.compare": VoiceCompareArgs
  "voice.design": VoiceDesignArgs
  "voice.find": VoiceFindArgs
  "voice.lines": VoiceLinesArgs
  "words.check": WordsCheckArgs
  "words.glyphs": WordsGlyphsArgs
  "words.sheet": WordsSheetArgs
  "words.unlisted": WordsUnlistedArgs
  "world.read": WorldReadArgs
  "world.validate": WorldValidateArgs
}

/** The operations whose every argument may be left out. */
export type Bare = "accept.verify" | "capture.declared" | "engine.check" | "engine.find" | "engine.perf" | "engine.run_declared" | "engine.states" | "game.boot" | "game.compare_runs" | "game.crash_read" | "game.export_smoke" | "game.open" | "game.release_check" | "game.replay_rates" | "game.test" | "kit.list" | "kit.prove" | "level.fields" | "level.probe" | "level.validate" | "loop.assets" | "loop.bounds" | "loop.pending" | "loop.report" | "loop.runs" | "measure.available" | "measure.pressure" | "mesh.animate" | "mesh.buy" | "mesh.rig" | "offscreen.routes" | "picture.batch" | "picture.buy" | "picture.shows" | "picture.upscale" | "project.adoption" | "project.check" | "project.init" | "project.inventory" | "provenance.credits" | "provenance.generated" | "provenance.outdated" | "provenance.unrecorded" | "provenance.verify" | "purchase.held" | "purchase.ledger" | "purchase.remaining" | "purchase.spent" | "render.plan" | "review.canon" | "review.state" | "review.words" | "revision.open" | "schema.read" | "sound.buy" | "sound.declared" | "sound.speak" | "style.read" | "style.train" | "tables.check" | "units.engine_scale" | "verdict.answers" | "video.buy" | "voice.compare" | "voice.design" | "voice.find" | "voice.lines" | "words.check" | "words.glyphs" | "words.unlisted" | "world.read" | "world.validate"

/** Every operation `describe` listed when this file was written. */
export const OPERATIONS = [
  "accept.check",
  "accept.check_screen",
  "accept.first",
  "accept.verify",
  "asset.brief",
  "calibrate.apply",
  "calibrate.run",
  "capture.again",
  "capture.card",
  "capture.declared",
  "capture.instance",
  "capture.movie",
  "capture.run",
  "capture.web",
  "clip.camera",
  "clip.compiled",
  "clip.new",
  "clip.read",
  "clip.retime",
  "clip.set_key",
  "clip.shots",
  "clip.timeline",
  "clip.write",
  "compose.place",
  "compose.sheet",
  "cost.read",
  "engine.check",
  "engine.cost",
  "engine.find",
  "engine.perf",
  "engine.preset_search",
  "engine.run",
  "engine.run_declared",
  "engine.states",
  "engine.sweep",
  "game.batch",
  "game.boot",
  "game.call",
  "game.close",
  "game.compare_runs",
  "game.crash_read",
  "game.export_smoke",
  "game.input",
  "game.keep",
  "game.open",
  "game.pack",
  "game.query",
  "game.record_flow",
  "game.rekey",
  "game.release_check",
  "game.replay",
  "game.replay_rates",
  "game.set",
  "game.shot",
  "game.step",
  "game.test",
  "game.text_fit",
  "game.wait",
  "geometry.build",
  "geometry.build_all",
  "geometry.compare",
  "geometry.describe",
  "geometry.fit",
  "geometry.kit",
  "geometry.variants",
  "godot.install",
  "icons.build",
  "kit.install",
  "kit.list",
  "kit.prove",
  "kit.update",
  "level.compile",
  "level.curve",
  "level.fields",
  "level.probe",
  "level.reader",
  "level.trace",
  "level.validate",
  "loop.assets",
  "loop.bounds",
  "loop.changes",
  "loop.compare",
  "loop.finish",
  "loop.judged",
  "loop.pending",
  "loop.report",
  "loop.runs",
  "loop.spent",
  "loop.start",
  "measure.available",
  "measure.contrast",
  "measure.digest",
  "measure.flashes",
  "measure.level",
  "measure.pressure",
  "measure.same",
  "measure.take",
  "mesh.animate",
  "mesh.budget",
  "mesh.buy",
  "mesh.rig",
  "motion.bake",
  "music.from_audio",
  "music.from_midi",
  "music.render",
  "music.to_midi",
  "music.track",
  "music.validate",
  "normalise.ingest",
  "offscreen.routes",
  "panel.build",
  "panel.capture",
  "picture.against_parent",
  "picture.batch",
  "picture.buy",
  "picture.collect",
  "picture.copies",
  "picture.describe",
  "picture.faults",
  "picture.fit",
  "picture.gate",
  "picture.letters",
  "picture.sew",
  "picture.shows",
  "picture.upscale",
  "picture.vary",
  "picture.vector",
  "port.run",
  "project.adoption",
  "project.check",
  "project.init",
  "project.inventory",
  "project.new",
  "provenance.borrow",
  "provenance.credits",
  "provenance.dependents",
  "provenance.generated",
  "provenance.outdated",
  "provenance.read",
  "provenance.unrecorded",
  "provenance.verify",
  "purchase.adopt",
  "purchase.allow",
  "purchase.find",
  "purchase.held",
  "purchase.ledger",
  "purchase.quote",
  "purchase.reconcile",
  "purchase.remaining",
  "purchase.spent",
  "reference.compare",
  "reference.concept",
  "reference.draft",
  "reference.events",
  "reference.frames",
  "reference.minimap",
  "reference.objects",
  "reference.pick",
  "reference.prepare",
  "reference.regions",
  "reference.register",
  "reference.sample",
  "reference.transcribed",
  "reference.transcription",
  "render.bake",
  "render.in_game",
  "render.plan",
  "review.answer",
  "review.canon",
  "review.compare",
  "review.state",
  "review.words",
  "revision.ask",
  "revision.check",
  "revision.close",
  "revision.open",
  "revision.outside",
  "revision.settings",
  "revision.turn",
  "schema.proved",
  "schema.read",
  "schema.validate",
  "search.sweep",
  "search.worth_parallel",
  "shape.check",
  "shape.silhouette",
  "shape.turntable",
  "skeleton.joints_in",
  "skeleton.plan",
  "skeleton.plays",
  "skeleton.shared",
  "sound.buy",
  "sound.declared",
  "sound.loop",
  "sound.measure",
  "sound.sitting",
  "sound.speak",
  "sound.speech",
  "sound.stems",
  "sound.synth",
  "sprites.matched",
  "stock.clip",
  "stock.commons",
  "stock.fetch",
  "stock.find",
  "store.capsules",
  "store.description",
  "store.thumbnail",
  "store.thumbnails",
  "style.drift",
  "style.read",
  "style.train",
  "tables.check",
  "texture.worth_scrubbing",
  "trace.read",
  "units.check",
  "units.engine_scale",
  "units.read_number",
  "verdict.answer",
  "verdict.answers",
  "verdict.judge",
  "verdict.move",
  "verdict.place",
  "verdict.promote",
  "verdict.sheet",
  "verdict.sitting",
  "verdict.target",
  "vfx.build",
  "vfx.preview",
  "video.buy",
  "video.check",
  "video.claims",
  "video.cut",
  "video.labels",
  "video.library",
  "video.measure",
  "video.pauses",
  "video.safe_area",
  "video.sheet",
  "voice.choose",
  "voice.compare",
  "voice.design",
  "voice.find",
  "voice.lines",
  "words.check",
  "words.glyphs",
  "words.sheet",
  "words.unlisted",
  "world.read",
  "world.validate",
] as const

/** Call one operation with the arguments describe says it takes. */
export function call<K extends Bare>(
  client: Client, operation: K, args?: Operations[K]): Promise<unknown>
export function call<K extends keyof Operations>(
  client: Client, operation: K, args: Operations[K]): Promise<unknown>
export function call(
  client: Client, operation: keyof Operations, args?: object,
): Promise<unknown> {
  return client.call(operation, { ...(args ?? {}) })
}
