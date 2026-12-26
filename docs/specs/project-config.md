# The project config

Binds **PW5**, and is read by every other spec here.

`polyweave.toml` at the project root. Everything the plugin would otherwise have to know
about a particular repository lives in this one file, and the plugin ships a default for all
of it. **A default that cannot be overridden is a defect.**

## Resolution order

Explicit call argument, then `polyweave.toml`, then the plugin default — evaluated **on every
call**, never cached at startup, so correcting this file does not need a session restart. The
file is read on each resolution rather than held; it is a few hundred bytes of TOML, and the
read is cheaper than the round trip a stale value costs.

**An unknown table or key is refused, never ignored**, with the near match named. A setting
that is silently dropped is one the caller believes is in effect and is not, which is the
same defect as a dropped argument (§3 of [tool-surface.md](tool-surface.md)). A value of the
wrong type is refused the same way.

**A table keyed by names the project chooses replaces the default rather than merging with
it.** `[render] samples` is keyed by `rungs`, so a project that renames its rungs would
otherwise inherit sample counts for rungs it does not have.

## The file

```toml
[project]
name = "cottony"
root = "."                      # everything below is relative to this
sells = false                   # true: game.release_check refuses a part a plan
                                # licensed for non-commercial use only (§PW448)

[paths]
blender  = "C:/Program Files/Blender Foundation/Blender 4.2/blender.exe"
godot    = "${GODOT}"           # an env var reference, resolved per call
tesseract = "tesseract"         # reads lettering back off a picture; optional
meshes     = "tools/art/3d"
references = "docs/design/references"   # prepared references, committed with the tree
renders    = "docs/design/art"
specs      = "docs/design/accept"
work       = ".polyweave"
purchases  = "polyweave.purchases.json"
loop       = "polyweave.loop.json"      # what one asset cost, made each way
audio      = "docs/design/audio"        # where a game's declared sounds land
vfx        = "game/vfx"                 # where vfx.build writes scenes; empty is beside each source
sittings   = "art/review"               # where every sitting is laid out; empty is each one's own place
fluidsynth = "fluidsynth"               # plays a score's General MIDI parts
soundfont  = "${SOUNDFONT}"             # the General MIDI library it plays; never bundled
surge      = ""                         # Surge XT's .vst3; empty finds the usual install
voicestudio = "voicestudio"             # starts VoiceStudio's backend when a take finds it closed

[render]
rungs        = ["sphere", "preview", "final"]
preview_size = 256
final_size   = 1024
samples      = { sphere = 32, preview = 64, final = 512 }
seed         = 20260922
max_parallel = 4

[tolerance]
alpha_floor        = 0.02      # what counts as a subject pixel
# below this, two renders are the same picture — keyed by rung, because the floor at
# thirty-two samples is not the floor at five hundred
render_noise       = { sphere = 0.025, preview = 0.020, final = 0.013 }
silhouette_iou     = 0.97
delta_e            = 2.0
background_delta_e = 12.0      # how far from the frame's edge colour is still ground
subject_coverage   = 0.12      # the least of the frame a photograph's subject may fill
subject_extent     = 0.05      # how far a rendered subject must reach across it

[cache]
max_bytes = 8_000_000_000

[provenance]
# what a person made, in a directory that otherwise holds produced work: matched against
# the path and against the bare name, so `*.png` excuses an extension everywhere
handmade = ["docs/design/art/brand/*"]
# folders that go out as they are, such as a package's images: a file there keeps its
# record under `records` at its own path, so the folder holds only what ships (§PW694)
shipped = ["site/assets"]
records = "polyweave.records"

[adoption.own]
# the project's own files that do what a polyweave call does, kept on purpose, each with
# why: project.adoption reports them, and project.check fails on any file not named here
"tools/art/make_assets.py" = "drawn 2D generation, which polyweave does not do"

[vision]
url   = "http://localhost:11434"   # a vision model served on this machine (PW696)
model = "qwen2.5vl:7b"             # as `ollama pull` names it; empty names none

[layers]
on = []                        # the layers this project uses; empty is every one

[extend]
measures = {}                  # the project's own, as [extend.measures.<name>] (PW517)
operations = {}                # and as [extend.operations.<name>] (PW518)

[review]
language = "en"                # the review page and its sittings: en or pt-BR, one
                               # catalog each in review_page/locales/

[engine]
fixed_fps = 60
frames    = 6000               # the frame budget a scene script is bounded by
timeout   = 180                # and the wall clock, for a run that never reaches a frame
leaks     = [4, 2]             # the leak at exit game.boot forgives: [objects, resources]
quiet     = true               # a capture's window starts minimised, out of sight

[driving]
idle = 600                     # seconds a driven game waits for a call before it quits

[trace]                        # two runs' entity traces, game.compare_runs (PW612)
time      = "frame"            # the key a trace line is stamped by: frame, or t in seconds
tolerance = { position = 0.5 } # how far a field may part; a field not named must be equal
pairs     = [{ one = "runs/play.jsonl", other = "runs/editor.jsonl" }]  # what a gate holds

[levels]                       # a game's levels: level.validate (PW203), level.probe (PW202)
schema      = "data/level.schema.json"      # the project's JSON Schema for one level file
files       = ["data/levels/*.json"]        # the level files held to it
compile     = ["python", "tools/compile_level.py", "{source}", "{out}"]  # level.compile
out         = "{dir}/{stem}.tres"            # where the command writes the game's file
timeout     = 120                            # seconds the command may take
probe       = "res://tools/level_probe.gd"  # prints level: seed=N name=value a seed
seeds       = 100              # seeds 1 to N a level is played over
probe_frames  = 0              # the probe's frame budget, 0 for [engine] frames
probe_timeout = 0              # the probe's wall clock in seconds, 0 for [engine] timeout
curve       = "scripts/level_set.gd"  # where a level past the files comes from: probed
                               # by number= and recorded against it (PW724)
percentiles = [10, 50, 90]     # each measure read at these and its mean
measures    = { won = { unit = "0 or 1", direction = "higher" } }  # what it prints

[service]
base    = "https://api.meshy.ai"
key_env = "MESHY_API_KEY"      # the NAME of the variable, never the value
schema  = "polyweave.service.toml"
prices  = {}                   # a quoted price per output, for a service with no balance
preserves = false              # true only where an edit leaves the unmasked pixels alone
adapter = ""                   # the adapter, where the base's host does not say: a
                               # server on this machine such as "voicestudio" (§PW729)
plan    = ""                   # the key's plan where the service does not report it:
                               # "free" is non-commercial, any other name commercial
terms   = ""                   # what the service's terms grant its files, in words: the
                               # licence provenance.credits all=true names (§PW660)
licences = []                  # the licences a stock file may come under; empty takes
                               # any (stock.fetch, §PW672)

[budget]
credits = 60
expires = "2026-12-31"

[sprites]
fps     = 12                   # the 2D half of a clip has its own rate
frames  = 0                    # or a count to hit, where zero means use the rate
trim    = true                 # one rectangle for the whole clip, never one per frame
columns = 0                    # frames across the sheet; zero lays them out square

[rig]
plan       = "plush"           # the body plan a fetched mesh is fitted with
influences = 4                 # one snaps every vertex to one bone, and tears
falloff    = 4.0               # both ends tear; four is the trough
pull       = 0.6               # how far a joint moves off the plan onto the mesh
tear_ratio = 2.0

[units]
pixels_per_unit = 0.0          # the weaker half; `source` is the stronger
source    = "scripts/board.gd:CELL"      # read the engine's scale where it keeps it
tolerance = 0.001

[reference]                    # a reference video's fixed places (fetching.md); write
size    = [1920, 1080]         # [reference.<name>] tables for more than one
regions = { radar = [480, 20, 1440, 70], score = [40, 1000, 400, 1060] }
minimap = "radar"              # the region read by reference.minimap
map     = "strip"              # strip: its ends meet; rect: a flat level from above
player  = "#00ff00"            # the player's blip, every other blip measured from it
blips   = { enemy = "#ff3030", human = "#30ff90" }
tolerance = 0.15               # how far from a blip's colour still counts
blip_size = [1, 64]            # the pixels of the source frame one blip covers

[capture]
declared   = ["locale", "resolution", "theme"]  # add your own; `theme` is this project's
locale     = "pt_BR"
resolution = [1920, 1080]
theme      = "dark"
reproducible = true            # a capture that stops reproducing is refused

[geometry]
outlines = "tools/art/outlines.py"   # where named shape generators come from

[finish]                             # a finish opened to the game's hand (PW569)
hue     = "instance"                 # each instance's hue, INSTANCE_CUSTOM.x
include = "res://game/world/backdrop_dim.gdshaderinc"
hold    = "dimmed_day"               # hold(colour, amount), from the include
amount  = "backdrop"                 # the instance uniform it reads
struck  = { give = 0.15, lifetime = 0.6 }  # gives where a strike lands, as vfx's do (PW574)

[style]
canon    = "docs/design/canon"     # pictures a person approved; only a verdict adds one
candidates = ["art/studies/*.png"] # what a person may admit from the page, ungated
palette  = ["#f2c14e", "#3a2e39"]  # as values, never names
skeleton = { medium = "flat vector", lighting = "soft" }   # every structured prompt's start
references = ["ada.png"]           # canon pictures sent as style references, on 3.0 (PW180)
cell     = [64, 64]                # the grid a picture is put on when it arrives
margin   = 2
anchor   = "centre"                # or "base", for what stands on the ground
filter   = "smooth"                # or "pixel": never smoothed, quantised to the palette
palette_source = { file = "tools/art/palette.py", names = ["PIPING", "CARD"] }  # a palette kept in code
borrow   = { root = "../cottony", family = "", lightness = -0.1, saturation = 0.0, pinned = "" }  # another project's, shifted
rig      = { azimuth = 35.0, elevation = 25.0, seen = 64 }  # a mesh family's render (PW451)

[stock]
dir      = "stock"                 # where a cut's stock clips land, by service and id (PW675)

[sound]                            # or [sound.<family>], one table per family
kind     = "loop"                  # loop, stinger or effect
format   = "ogg"                   # wav, ogg, flac, mp3 or opus
folder   = ""                      # under [paths] audio; empty is that folder
duration = 90.0                    # the target, in seconds; zero states none
loudness = -18.0                   # the target, RMS dBFS; zero states none
cues     = ["music_calm"]          # each lands at <folder>/<cue>.<format>

[licence."GeneralUser-GS.sf2"]     # keyed by a library's file name; the project's to declare
terms  = "GeneralUser GS License v2.0: any music use, commercial included"
credit = ""                        # the credit it requires; empty owes none
note   = "the author cannot vouch for the origin of every sample"

[words]
table    = "i18n/strings.csv"      # Godot's translation CSV, one column per locale
speaker  = "_speaker"              # the column naming who speaks, as a world entity id
ordinary = ["START", "OK"]         # capitalised words that are not names
ordinary_in = { pt_BR = ["VIDAS"] } # and those of one locale alone (PW329)
copy     = { "art/store/page.md" = "en", "site/index.html" = "en" }  # store and site
                                   # copy, each in its locale, held to the names (PW419)
canon    = "docs/design/lines.json"  # a person's verdicts on lines; only a verdict adds
voiced   = "audio/voice/{locale}/{key}.ogg"  # where voice.lines puts a take (PW322)
fonts    = [{ path = "fonts/Nunito.ttf" }, { path = "fonts/Orbitron.ttf", keys = ["TITLE*"] }]

[perf.title]                       # a scene's performance budget, engine.perf (PW365)
scene     = "res://title.tscn"
frames    = 300                    # frames measured after a short settling
p95_ms    = 16.6                   # frame time at the 95th and 99th percentile
p99_ms    = 33.3
load_ms   = 1500                   # loading the scene and putting it in place
memory_mb = 512                    # peak static memory
nodes     = 4000                   # peak node count

[flashes]                          # what measure.flashes holds a captured run to (PW354)
limit     = 3                      # flashes allowed in any one second
luminance = 0.1                    # a general flash's change of relative luminance
dark      = 0.8                    # and the darker state is below this
red       = 20.0                   # a red flash's change of (R - G - B) * 320
area      = 0.0277                 # share of the screen: a quarter of a 10° field

[voice]                            # what a spoken take is held to (PW323)
lead_silence = 0.25                # seconds before the first word; zero bounds nothing
tail_silence = 0.4                 # and after the last
rate         = [8.0, 20.0]         # characters of the line per second spoken
loudness     = [-24.0, -14.0]      # dBFS, where the project's effects sit
trim         = true                # cut a bought take's silence to the bounds above
interjections = ["uhuu", "vamo"]   # said however a transcription spells them (PW414)
aliases = { WordPress = ["word press"] }  # a word's declared spellings: a timed word
                                   # heard so is an alias, any other uncertain (PW703)
transcriber  = "large-v3-turbo"    # the faster-whisper model a take is heard with; empty
                                   # is "base", quick and worse outside English (PW742)
draft_engine = "piper"             # the free rung: piper or espeak-ng (PW324)
draft_model  = "tools/voices/pt_BR-faber-medium.onnx"  # piper's downloaded model
draft_voice  = "pt-br"             # espeak-ng's voice

[voxels]
budget        = 4000           # the most cells a model may have; zero is no ceiling
thread        = 3              # the longest run one cell thick before it is reported
extent        = []             # [x, y, z] a model should span; a document's own wins
near_symmetry = 0.9            # this symmetric in x and short of whole is reported
cell          = 0.25           # every declaration's cell unless it states its own; 0 is none
```

## A tolerance has one home

`[tolerance]` is the only table whose values also appear as arguments all through the code,
and that is where a second home for a number grows. It had one: `alpha_floor` was 0.02 here
and 0.0 in the signature of every function that used it, so an operation that resolved the
setting measured the subject the project asked for and one that forgot measured the whole
frame, background included, with nothing reporting that a choice had been made.

**A library function takes the number and never defaults it.** The functions that do the
measuring are pure — they read no files, which is what lets them run inside Blender — so a
default in one of them is a value nobody chose. They require it instead, and a call that
states none is refused (`post.tolerance-unstated`) rather than answered.

**An operation resolves, once.** Anything holding a `root` reads `Config.tolerances()` and
passes the numbers down: `measure`, `accept.check`, `normalise.ingest`, `render.bake`,
`outline.image`. The resolution order is the usual one — the explicit argument, then this
file, then the plugin default — so stating a floor for one call still works and is the only
way a second value ever enters.

All six resolve together, as one object, for two reasons: an operation cannot pick up a
stale sibling of the number it wanted, and a record written beside an artefact can carry the
values that were actually in force rather than whatever this file holds when it is read back.

**`render_noise` is keyed by rung**, like `[render] samples` and for the same reason: the
noise floor is not one number. Two seeds of one unchanged sphere measured 0.0234 apart at the
sphere rung, 0.0195 at preview and 0.0122 at final, against the single 0.004 this used to
hold — so every comparison at every rung read as a change (§PW44). `Config.tolerances(rung)`
resolves it to the one number the comparing code wants; naming no rung takes the strictest,
which is the safe way to be wrong **for comparing two renders**, since too tight costs a look
and too loose is a wrong answer.

**An operation that knows its rung names it, and the flatness check is why** (§PW62).
`render_noise` is also the bar below which one picture counts as flat, and there the strictest
number is the most permissive answer: a lower floor refuses less. `bake` resolved its
tolerances without naming the rung it had just chosen, so every render was judged at final's
0.013 — the sphere rung at four samples included, which has twice that much sampler noise in
it and is the rung §PW42's own evidence came from. One bar read two ways is the trap; the
door out is that the caller knows which rung it is on and says so.

**And a measured floor beats all of them.** Those defaults are what one machine measured,
which is still a guess about another. `measure.same` takes a `twin` — a second render of the
subject's own unchanged scene at another seed — and measures the floor from it, which costs
one render and is right at whatever sample count on whatever machine. The answer says which
of the three floors it used, because a verdict rests on its floor and one nobody can see is
a number nobody can argue with.

## Rules that are not defaults

**A secret is named, never stored.** `key_env` holds the name of an environment variable. A
config file carrying an API key is a config file that gets committed.

**Only a binary path may be absolute.** Everything else resolves under `[project] root`,
because a path pointing outside the tree is state a colleague cannot reproduce. A render's
engines and instrument libraries (`fluidsynth`, `soundfont`, `surge`) and a local
service's starter (`voicestudio`) count as binaries:
they are installed per machine, and a 30 MB SoundFont does not belong in a game's tree.

**Nothing is written outside the tree.** `[paths] work` is the only writable location the
plugin chooses for itself, and it belongs in `.gitignore`.

**Where a person looks is the project's to say** (§PW646). `[paths] sittings` names the
folder every sitting is laid out in, each under a folder of its own name:
`icons.build`'s set, `geometry.kit`'s family and `clip.shots`' clip. Spinhold keeps its
sittings beside its other review pictures, under `art/review`, and had to move each one
there by hand. Empty, the default, leaves each where it always was, in its operation's
own place. A call's own folder, `geometry.kit`'s `sitting`, still wins.

**`[budget]` is a person's decision, written down.** The plugin spends against it without
asking and refuses the call that would exceed it (§PW18). An expired or absent budget means
no spend at all, not an unlimited one — the absence of a ceiling is never read as permission.
**Credits without an expiry are not spendable either**, for the same reason: a ceiling with
no date is one nobody revisits, and an unbounded-in-time budget is not a decision anybody
made. Both halves are stated or nothing is spent.

## More than one paid service

A bare `[service]` and `[budget]` describe one service, which every call names as `default`.
A project buying from two writes each as a named table instead (§PW162):

```toml
[service.meshy]
base    = "https://api.meshy.ai"
key_env = "MESHY_API_KEY"
schema  = "polyweave.service.toml"     # a named service's default is polyweave.service.<name>.toml

[service.ideogram]
base    = "https://api.ideogram.ai"
key_env = "IDEOGRAM_API_KEY"
prices  = { "4.0" = 0.06, "4.0:TURBO" = 0.03 }   # per picture, in the ceiling's unit

[service.elevenlabs]
base    = "https://api.elevenlabs.io"
key_env = "ELEVENLABS_API_KEY"
# A row may be by the unit sent instead of the call (§PW320, fetching.md).
prices  = { "eleven_v3" = { per = "character", rate = 0.00003 } }

[budget.meshy]
amount  = 60
unit    = "credits"
expires = "2026-12-31"

[budget.ideogram]
amount  = 20.0
unit    = "USD"
expires = "2026-12-31"
```

**Ceilings never pool.** Credits and dollars are not one number, so a spend is judged only
against its own service's ceiling, in that ceiling's unit. A named service with no
`[budget.<name>]` may spend nothing, like a project with no `[budget]`.

**A call names its service wherever there is more than one.** `purchase.allow`,
`remaining`, `spent`, `schema.read` and `schema.validate` take `service`. Naming none is
refused with `fetch.service-unnamed` when several are declared, and a name nothing declares
with `fetch.unknown-service`. Guessing which balance to draw on is the one mistake a ceiling
exists to prevent. **A buy is not a guess where the project priced it** (§PW264):
`mesh.buy`, `picture.buy`, `picture.describe` and `sound.buy` naming no service take the
one whose `prices` has a row for the model they buy (a speed's row such as `4.0:TURBO`
counts for `4.0`), and are refused only where none or several do, the refusal naming them.

**Declaring one two ways is refused** (`config.services-mixed`): bare `[service]` keys beside
named tables, a bare `[budget]` beside named services, or a `[budget.<name>]` for no declared
service. A bare `[budget]` is always in credits, so a single service that bills in anything
else is declared as a named one.

**A free service on this machine needs no budget** (§PW729). `[service.<name>]` with
`adapter = "voicestudio"` and a loopback `base` voices `sound.speak` and `voice.lines`
lines on VoiceStudio: no `prices` row, no `key_env` and no `[budget.<name>]`, since it
charges nothing, and each take still lands with its record and a ledger entry at zero.
Having no price row, it is never chosen by the model a call buys, so the call names it as
`service`. The model is the engine (`omnivoice`, `voxcpm2`), the voice a saved profile id,
and the record keeps the engine's licence as VoiceStudio's `/models` states it, so a
non-commercial engine's take is refused by `game.release_check` where `[project] sells`.
Its cost is time, so each take keeps `gen_seconds` and `audio_seconds`, and a
`voice.lines` plan on it gives each line's `seconds` and the set's, at the median seconds
per character of the project's earlier takes on that engine (`seconds_from` says how
many); with none, `seconds` is null and `seconds_why` says so (§PW735). A `voice.lines`
lines file on it may name `seed` (a whole number from 0) and `instruct` (how to say the
line, such as a question rising), for the whole file or one line, the line's own
winning. Both are sent to `/generate`, kept in the take's record as `details.take`, and
counted in what makes a take current, so a changed seed or instruction voices the line
again; a service that takes neither refuses them with `sound.setting-ignored` (§PW737).

```toml
[service.voicestudio]
base    = "http://127.0.0.1:3900"
adapter = "voicestudio"
```

**The ledger entry names its service.** An entry from before it did is charged to the only
service a project declares. Once there are several, `spent` refuses such an entry with
`fetch.ledger-unattributed` rather than charging it to a ceiling it may not have drawn on, and
`held` names it under `unattributed`. `held` reports `against_ceiling` as one number for one
service and per service for several. `capabilities` reports each key under `services`, by the
variable's name and never its value, with each ceiling under `budgets`. The single-service
`service` and `budget` fields are null once there are several.

## A style declared once

What a project's pictures look like is declared in `[style]`, and never in the plugin: two
games have two looks (§PW166). A bare `[style]` is one family, `default`; a project with
several writes `[style.<family>]` tables, and a call names its family the way it names a
service. It is refused when several are declared and none is named (`style.family-unnamed`),
so a sprite sheet is never held to a title screen's canon.

- `canon`: a directory under the project holding pictures a person approved, each with its
  described prompt beside it where there is one, and `canon.json` saying which verdict
  admitted each;
- `palette`: the colours a picture may use, as `#rrggbb` values, refused as names;
- `skeleton`: the style block every structured prompt starts from, as the service spells it.

**A palette may live elsewhere** (§PW387). `palette_source = { file, names }` reads it off a
file of code, each `NAME = "#rrggbb"` constant, in the order `names` lists them or the
file's own where it lists none; a name the file does not hold is refused. `borrow = { root,
family, lightness, saturation, pinned }` takes another project's resolved palette (its
`[style]` or the named family) and moves each colour in HLS lightness and saturation for
this game, as a world at dusk does. `style.read` names what was borrowed and its `digest`;
a `pinned` digest that the source no longer matches makes `borrowed.moved` true, and
`style.drift` says `source_moved`, since the canon was judged against colours the source
has since left.

**Every picture carries it.** Where a project declares a style, `picture.buy` composes the
structured prompt over the family's skeleton. The skeleton's keys win over the prompt's, and
the family's palette is the palette. A text prompt is refused (`style.needs-structure`),
because it has nowhere to carry either. `style.read` returns a family's style and its canon.

**Canon pictures can go as style references** (§PW180). `references` names pictures the
family's canon holds, by file name, and every picture of the family sends them as repeated
`style_reference_images`. Only Ideogram 3.0 takes a reference (4.0's generate, async and
remix take none, checked 2026-10-13), and only beside a text prompt, so a family with
references is drawn on 3.0 from a text prompt with its skeleton and palette written into
the words (`Style: <key> <value>; ... Palette: #rrggbb, ...`), in a fixed order. A 4.0 call
for it is `style.references-need-3` and a structured one `style.references-take-text`,
never sent without the pictures. A name the canon lacks is `style.no-reference`, more than
the service's 50 MB together `style.references-too-large`, and each reference's digest is
on the picture's record under `details.references`, so a second call sends the same ones.
The owner chose 3.0 for this on 2026-10-13, over waiting for a model that takes both.

**The canon grows only by a person's verdict.** A `verdict.judge` member carrying `canon`, the
family's name, joins that family's canon when the verdict accepts the look. The picture and
its `<name>.prompt.json` are copied in, and the verdict's choice, sentence and date are
written to `canon.json`. Admission is not an operation, so no other call can add to a canon.
An agent that could admit its own output would make its drift the standard.

**Drift is refused by number before a person looks** (§PW167). `style.drift` measures a
picture and every canon picture of its family, always at a percentile of the subject, never
a mean: the palette distance (each pixel's ΔE to the nearest declared colour, at the 95th),
value and saturation (5th and 95th), line weight (stroke width from repeated erosion of the
ink, the subject's darker half where its tones span at least 20 L*), the edge (fringe width
and halo ΔE) and the direction light falls from. **The floor is the canon's own spread**:
how far its approved pictures sit from their median. A family with fewer than two canon
pictures has no spread, so its report is `judged: false` and says so, rather than inventing a
floor. A refusal says which way each measure went (warmer, thicker lines, light turned 40
degrees), because the next prompt is corrected from that. `not_checked` names what a number
cannot see, such as whether it is still the same character, and that stays the person's.

**A family's members may be meshes** (§PW451). A `.glb` joins a canon the same way, through
a `verdict.judge` member whose `new` is the mesh, and only that way. `style.drift` given a
`.glb` holds it to the family's meshes alone, never to its pictures. Each mesh is rendered
at the family's `rig`, which takes render.bake's camera and light settings (`azimuth`,
`elevation`, `margin`, `focal_mm`, `key`, `fill`, `rim`, `light_distance`, `ambient`,
`ambient_colour`, `exposure`, `rung`, preview by default) and `seen`, the width in pixels
a player sees one at (64 by default). Any other key is `style.bad-rig`. The render, kept
under the work folder by the mesh's digest and the rig, is measured as a picture is. To
that is added the mesh's own measures:

- `height_to_width` and `depth_to_width`, its bounding box's proportions as stored;
- `silhouette_fill`, the share of the render drawn at the `seen` width;
- `materials`, how many it uses;
- `hue_degrees`, the saturation-weighted mean hue, so a family that declares no palette
  still hears that a member was painted another colour.

The floor is again the canon's spread. `neighbour` names the canon member nearest the
candidate, each measure's gap counted in its own floor, with that member's render, so the
person judging a drift sees the mesh it drifts from beside it. The answer carries the
candidate's own `render`. One render cannot say how a mesh reads from another side, and
`not_checked` says so. On Spinhold, with the drone, keeper and seeker admitted by verdict,
the gunship passes beside the seeker. The same gunship painted blue is refused as drifting
from the seeker: its hue turned 100 degrees, and it is more saturated and darker.

## What a game needs to hear

A game's audio is a list the game owns: music per level or state, and a sound per event
(§PW185). It is declared in `[sound]`, shaped like `[style]`: a bare table is one family,
`default`, and `[sound.<family>]` tables are as many as the project writes. Each family is
a list of `cues` sharing a `kind`, a `format` and a `folder` under `[paths] audio`, so a
cue lands at `<folder>/<cue>.<format>`. One folder is the default because Cottony keeps
its music and its effects side by side.

- `kind` decides which measures mean anything: a `loop` has a seam, and a `stinger` or
  an `effect` plays once and has none;
- `duration` and `loudness` are what the cue is made to. **Bounds stay in the file's
  `*.accept.toml`**, which already reads the `sound.*` measures: the declaration says
  what exists and where, and the spec says what passes;
- a cue is a bare name, refused with a folder in it, and two cues landing on one file
  are refused (`sound.cue-twice`), since making one would overwrite the other.

`sound.declared` answers every family, or the one named, with each cue's file, whether it
is there and what it measures (without a seam unless the kind is `loop`), and `missing`
lists the declared files that are absent. A file that cannot be measured says why in its
own entry rather than failing the read. Nothing about Cottony is compiled in: a project
that declares no `[sound]` needs no audio.

**`[capture] declared` is the list that matters.** Every name in it is an environment setting
a capture must state explicitly, and a capture leaving one to chance is refused. §PW25 is why:
the same script on two machines produced two different images because the game read its
language from the machine and nothing said which language the picture was in.

**`[capture]` and `[licence]` are the two tables a project may add its own keys to.** The
settings a picture depends on are per project, and a project that cannot name its own is
back to leaving them to the machine; a name in `declared` takes its value from a key of the
same name here, or from the call. `[licence]` is keyed by the file names of the libraries a
render plays through (§PW191), each with `terms`, and `credit`, `note` and `url` where they
apply. Everywhere else, an unknown key is still a typo and is refused.

## Starting the file

A project is not configured by reading this spec first. `python -m polyweave init`, and
`project.init` behind it, proposes the file from what the tree already holds:

- `[project] name` from `project.godot`'s `config/name`, or the directory's name;
- `[paths] godot` as `${GODOT}` where that variable is set in a tree with a
  `project.godot`, and never a binary's absolute path, which belongs to one desk;
  Blender and Godot are otherwise found when called;
- `[paths] meshes` and `renders` from folders that exist (`assets/models`), otherwise
  the defaults in a Godot project and nothing elsewhere, and `specs` only as the folder
  of the first `*.accept.toml`, since an input stated and missing is what the check
  below reports;
- `[style] canon` only where a folder named `canon` exists, and `[words] table` only
  where a CSV has a Godot `.import` file saying `importer="csv_translation"`;
- a `[service]` only for `MESHY_API_KEY`, `IDEOGRAM_API_KEY` or `ELEVENLABS_API_KEY`
  already set, one bare table for one key and named tables for several. A key set turns
  on the layer its service buys for (geometry, picture, sound), since a project about to
  buy has nothing in its tree yet (§PW666). ElevenLabs bills by a published rate, so its
  table carries `prices` for `eleven_multilingual_v2` by the character, and the answer's
  `check` says a person holds it to their plan.

It answers with the proposal and writes nothing. `--write` writes it and refuses an
existing file with `config.exists`; `--write --merge` adds only the tables that file
lacks and changes no value a person wrote. The text is checked by the loader every call
uses before it is written.

**`[budget]` is never proposed.** The answer's `missing` names it, and says a person
fills it: a ceiling set by the agent that spends against it is no ceiling.

    python -m polyweave init --write

**`--agent` wires the project's agent to it**, each step idempotent:

- the server goes into `.mcp.json` (`python -m polyweave serve`) and, where the project
  lists them, into `enabledMcpjsonServers` in `.claude/settings.json`, every other server
  and key kept. Where `enabledPlugins` already enables polyweave, nothing is declared,
  because two servers would give every tool twice;
- `AGENTS.md` gets the project's section between `<!-- polyweave:begin -->` and
  `<!-- polyweave:end -->`, stamped with the version that wrote it: where specs, renders,
  meshes, ledgers, canons, the string table and the world live, which budget a person
  sets, and the rules (brief first, a look is a person's, a refusal is the answer). Text
  outside the markers is never touched, and a `CLAUDE.md` that does not import
  `AGENTS.md` gets `@AGENTS.md`;
- every operation the section names is checked against the registry as it is written, so
  a renamed operation is a refusal (`op.unknown`) rather than stale advice.

    python -m polyweave init --write --agent

**`--check` (and `project.check`) says what an adoption is missing**, writes nothing and
repairs nothing. It answers `clean`, `errors`, `warnings` and `findings`, each in the
refusal shape with a `severity`, and exits non-zero on any error, so a project can gate
on it:

| Code | Severity | What it finds |
|---|---|---|
| `adopt.not-adopted` | error | no `polyweave.toml` |
| any `config.` code | error | a config that does not load, or a key nothing declares |
| `adopt.path-missing` | error | a stated input path (`specs`, `references`) that is not there; outputs are made on first write |
| `engine.not-found` | error | an engine that does not resolve through `engine.find`, where the project is a Godot one |
| `adopt.no-server`, `adopt.server-twice` | error | a server declared by neither `.mcp.json` nor the plugin, or by both |
| `adopt.no-agent-section` | error, or warning where AGENTS.md speaks of polyweave in text init did not write | no stamped section |
| `adopt.stale-section` | warning for another version's stamp, error for a named operation the registry lacks | a section to rewrite |
| `adopt.key-unset` | error | a service's `key_env` not set, checked by name and never read |
| `adopt.budget-lapsed` | error once expired, warning where none is written | a service that can spend nothing |
| `adopt.unrecorded` | error | produced files with no provenance record |
| `adopt.build-beside` | error in a Godot project, warning elsewhere | a geometry build's `.build.json` beside the declaration it was built from, which an engine importing that folder takes in; a build with no `out` lands under `[paths] work` |
| `adopt.own-surface` | error | a file of the project's own that starts Godot, drives Blender, calls a generative service or holds a picture to a statistic and exits on it, not named under `[adoption] own` |

**What the project still does itself is a read of its own** (§PW59). `project.adoption`
reads every `.py` under the root, outside the work area and hidden or dependency
folders, for the four surfaces by what the code does: `subprocess` with Godot's own
flags (`engine`), `import bpy` (`render`), a generative service's API host (`fetch`),
and a picture opened, a percentile, quantile or median taken and the script exiting
(`measure`). Per surface it answers `own` and `kept`, the second with each file's
reason, and `adopted` counts the surfaces with neither, so a file kept on purpose still
says what is left. A side-by-side sheet has no signature a test would not share, and
the answer names it under `unread`. A kept path that no longer exists is `stale`. It
answers `clean`, false while `own` holds anything, and the command exits non-zero then,
so a project whose `project.check` is not clean yet for other reasons can still gate on
this one.

What `init --write --agent` writes checks clean, and so does an adoption written by hand
(Starship's, with the plugin enabled and its own AGENTS.md), with one warning.

    python -m polyweave init --check

## Adding a key

A new key here is the cheap answer to "Cottony needs X and no other project would". The
expensive answer is a change inside the plugin, and PW36 is the line that measures how often
the cheap one was enough. The list of keys that had to be added during that adoption is the
plugin's real interface, discovered rather than designed.

## Which layer owns each table

The kernel declares the tables every project has: `[project]`, `[paths]`, `[tolerance]`,
`[cache]`, `[provenance]`, `[adoption]`, `[review]`, `[service]`, `[budget]` and
`[extend]`, whose `[extend.measures.<name>]` are the project's own measures (PW517, see
[measurements.md](measurements.md#a-projects-own-measure)). Every
other table is declared by the layer that reads it, in that layer's `settings.py`, and
the kernel's schema is the union (PW508). A key for a layer's table is added there.

| Layer | Tables |
|---|---|
| geometry | `[render]`, `[geometry]`, `[finish]`, `[voxels]`, `[units]` |
| engine | `[engine]`, `[perf]`, `[run]`, `[driving]`, `[trace]`, `[capture]`, `[flashes]` |
| kits | `[kit]` |
| picture | `[style]` |
| sound | `[sound]`, `[licence]`, `[voice]` |
| words | `[words]` |
| motion | `[sprites]`, `[rig]` |
| reference | `[reference]` |

`[layers] on` names the layers a project uses (PW509), such as
`on = ["picture", "sound", "words", "engine"]`. The server lists, and the command line
runs, only those layers' operations beside the kernel's and the loop's; an off layer's
operation is still described, marked `off`, and calling it answers `layer.off` with the
line to add. A table of an off layer is refused by the layer's name. Without `[layers]`,
or with `on` empty, every layer is on.

## A project's own operations

A generator only one game has, such as a rig that bakes its sprites, is declared under
`[extend.operations.<name>]` (PW518) and served as `x.<project>.<name>`, beside
polyweave's own operations. Its measures are declared the same way, under
`[extend.measures]` ([measurements.md](measurements.md#a-projects-own-measure)).

```toml
[extend.operations.tile_sheet]
fn       = "tools/art/tiles.py:sheet"   # called with the parameters by name
about    = "cut a sprite sheet into tiles"
why      = "polyweave cuts no sheet"      # the built-in it stands in for
produces = "picture"                    # what it answers as `artefact` is recorded
kind     = "fetch"                      # a job kind: it runs as a job; none waits
producer = true                         # search.sweep may turn it; it takes `out`
[extend.operations.tile_sheet.params]
source = { type = "str", about = "the sheet" }
size   = { type = "int", about = "tile edge", lo = 8, hi = 256, unit = "px" }
```

- It is a tool (`x_<project>_<name>`), a command with flags and a `describe` answer,
  all from this file alone; describing it never imports the project's code.
- A call is held to `params` by the rules every operation is, then runs in a separate
  interpreter, or as a job where it declares a `kind`.
- Where the function answers an `artefact` and the operation `produces` something, the
  file is recorded (`kind = "extend"`) with the function's source as its `fn` input, so
  a changed function makes it outdated.
- `why` is required: the built-in it stands in for. `project.adoption` lists every
  `[extend.*]` entry under `not_yet_polyweave`, with how often the records show it used
  and the day polyweave.toml first declared it (PW519), and an asset's brief says when
  its build rests on one.
- Its tools count in the session's tools/list under `project`, so a project's surface
  cannot grow without the number showing it.
- A declaration that cannot be served is `config.bad-operation`, a `project.check`
  finding, and the project's operations are left off the list until it is fixed.
- A producer's sample may be judged where the game shows it rather than as drawn
  (PW621): `search.sweep(spec, out=, producer=, then=["board"], judged=<capture>)`
  imports the project after each sample, makes the declared `[run.<name>]`s in `then`,
  and checks the spec on `judged`. A run that fails refuses the sweep
  (`search.downstream-failed`). Its `seed` is its own parameter, a layout, and may be
  searched: `search.noise-axis` holds only a built-in renderer's seed, samples and size.
