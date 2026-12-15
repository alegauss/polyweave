"""Running a scene script and coming back with a verdict rather than a log.

The evidence is §PW22: **Godot's exit code cannot be trusted.** It exits zero after a
script error and non-zero after a clean quit, so the only honest verdict is

- the line the script printed,
- the absence of an error in the output,
- and the existence of the file it claims to have written.

Cottony's capture driver encodes exactly that — a pattern for the success line,
another for the spellings of a script error, a frame budget and a wall-clock timeout —
and so does its test runner, and so does every other project that drives the engine. It
belongs here once.

**The bounds are part of the contract.** A capture settles in a few dozen frames, so a
script still running after several thousand is hung, and the run says so instead of
sitting there until the wall clock. Both bounds are set, because they catch different
failures: the frame budget ends a script the engine would otherwise loop in forever, and
the wall clock ends a run that never reaches a frame at all.

The success line is the caller's, which is what makes one runner serve a capture, a test
and a measurement run — they are the same problem with a different line printed at the
end. Nothing about any one project's spelling is compiled in here; the only pattern that
is, is the engine's own vocabulary for an error.

`run` reports. `require` is the same thing as a gate, and raises. Which one an operation
wants depends on whether a failed run is an outcome or a stop.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Annotated, Any

from polyweave.kernel.config import load
from polyweave.kernel.describe import Param, operation
from polyweave.kernel.errors import PolyweaveError
from polyweave.kernel.files import write_atomic
from polyweave.kernel.jobs import children

#: Every spelling the engine has for "the script is broken". This is the engine's own
#: vocabulary and not a project's convention, which is why it is the one pattern here.
#: A formatting error prints without the word SCRIPT and still aborts its own block.
#: A shader that would not compile is one of them (§PW489): the panel film came back
#: with white stills of the bare rect, and only a pixel assertion noticed.
ERRORS = re.compile(
    r"SCRIPT ERROR|Parse Error|Compile Error|String formatting error|SHADER ERROR"
)

#: Where in the script an error came from, as the engine prints it. The output line it
#: was on says where to look in the log; this says where to look in the code.
AT = re.compile(r"\((res://[^\s:]+:\d+)\)")

#: How a script reports how far it got. Read only where the script prints it: inferring
#: a frame count from how the process ended is a guess, and a guess in a verdict is the
#: whole thing this replaces.
FRAMES = re.compile(r"\bframes: *(\d+)\b")


@operation("engine.find")
def find(
    root: Annotated[str, Param("the project whose [paths] godot is read")] = ".",
) -> str:
    """The engine binary: what the project names, then $GODOT, then PATH."""
    settings = load(root)
    named = str(settings.get("paths.godot") or "").strip()
    if settings.declared("paths.godot"):
        # A binary is the one setting allowed outside the tree, so `path` hands it back
        # unresolved. One written relative still means relative to the project.
        stated = settings.path("paths.godot")
        if not stated.is_absolute():
            stated = settings.root / stated
        if not stated.is_file():
            raise PolyweaveError(
                "engine.not-found",
                f"[paths] godot is {stated}, and there is no binary there",
                "point it at the console build, or remove it to use $GODOT or PATH",
            )
        return str(stated)
    found = os.environ.get("GODOT") or shutil.which(named or "godot")
    if not found:
        raise PolyweaveError(
            "engine.not-found",
            "no engine binary was found to run the script with",
            "set [paths] godot to the console build, set $GODOT, or put godot on PATH",
        )
    return found


def _as_res(path: Path, root: Path) -> str:
    """A script as the engine is told it: res:// inside the project, its own path out.

    A script outside the project runs too, which is how the driver polyweave carries
    drives a game that installed nothing (§PW216).
    """
    try:
        return "res://" + path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _under(named: str, root: Path) -> Path:
    """A path the script printed, back as a path on this machine."""
    cleaned = named.removeprefix("res://")
    where = Path(cleaned)
    return where if where.is_absolute() else root / where


def _errors(output: str, pattern: re.Pattern) -> list[dict]:
    """Every error line, with where in the output and where in the script it began."""
    out = []
    lines = output.splitlines()
    for number, line in enumerate(lines, start=1):
        if pattern.search(line):
            # Godot names the place on the line after the error, "at: GDScript::reload
            # (res://...:12)", as often as on its own (§PW484).
            after = lines[number] if number < len(lines) else ""
            found = AT.search(line) or (AT.search(after) if "at:" in after else None)
            out.append(
                {
                    "text": line.strip(),
                    "at": found.group(1) if found else "",
                    "output_line": number,
                }
            )
    return out


def windowless(command: list[str]) -> int:
    """The creation flags that keep a headless run off the desktop (§PW740).

    With no console of its own to inherit (pytest under an agent's shell, a worker),
    Windows gives Godot's `_console.exe` wrapper a fresh console window, so every
    headless run flashed one in the taskbar. `CREATE_NO_WINDOW` gives the wrapper a
    console nobody sees, which still relays the output through the pipe. A run with a
    window (a capture) is left alone: PW296 keeps that one minimised.
    """
    if sys.platform != "win32" or "--headless" not in command:
        return 0
    return subprocess.CREATE_NO_WINDOW


def _launch(
    command: list[str], *, cwd: Path, timeout: float, env: dict | None = None
) -> tuple[str, int]:
    """Start the engine and wait for it, leaving a trail first.

    `Popen` rather than `subprocess.run` for one reason: the pid has to be written down
    **before** anything waits on it (§PW37). A worker killed while waiting here takes
    its handle to this process with it, and on Windows nothing then connects the two —
    so the pid in the job's trail is all a later sweep has to go on.
    """
    with subprocess.Popen(
        command,
        cwd=cwd,
        env={**os.environ, **env} if env else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=windowless(command),
    ) as running:
        children.watch(running.pid)
        try:
            output, _ = running.communicate(timeout=timeout)
        except subprocess.TimeoutExpired as expired:
            running.kill()
            # `communicate` raises with nothing attached, and what the engine printed
            # before it hung is the most useful part of a timeout. Read it after the
            # kill and put it back on the exception the caller already handles.
            expired.stdout, _ = running.communicate()
            raise
    return output or "", int(running.returncode)


def run(
    script: str | Path,
    *,
    expect: str | re.Pattern,
    root: str | Path = ".",
    produces: tuple[str, ...] = (),
    errors: str | re.Pattern = ERRORS,
    frames: int | None = None,
    timeout: float | None = None,
    fixed_fps: int | None = None,
    headless: bool = False,
    args: tuple[str, ...] = (),
    through: tuple[str, ...] = (),
    binary: str = "",
    launch: Any = None,
    env: dict | None = None,
) -> dict:
    """Run one scene script and say what happened, in one structure.

    `expect` is the line that means the script did what it was for, as a pattern. Its
    named groups come back in `found`, and every name in `produces` is read as a path
    that has to exist — a script that printed its line before finishing the write is a
    failure, and the exit code will not say so.

    `through` is a command the engine is launched inside, for a run that needs
    something standing up around it — a display server, most of all. `binary` names the
    engine where the caller has already resolved it, or where the project being run is
    not the project whose settings named it. `env` is laid over the process's own
    environment, which is how a driven game gets a user folder of its own (§PW217).

    Nothing here raises on a failed run. The verdict is the answer.
    """
    settings = load(root)
    where = settings.root
    # `expect` is a line, so `^` and `$` are a line's ends: searched over the whole log
    # without this, `^SHOT` only ever matched a log whose first line was the shot, and
    # Starship's first capture through polyweave printed it and still failed (§PW210).
    wanted = re.compile(expect, re.MULTILINE) if isinstance(expect, str) else expect
    bad = re.compile(errors) if isinstance(errors, str) else errors
    budget = int(settings.get("engine.frames", frames))
    clock = float(settings.get("engine.timeout", timeout))
    fps = int(settings.get("engine.fixed_fps", fixed_fps))

    path = Path(script)
    if not path.is_absolute():
        path = where / path
    if not path.is_file():
        raise PolyweaveError(
            "engine.no-script",
            f"there is no scene script at {path}",
            "write the path relative to the project root",
        )

    command = [*through, binary or find(root)]
    if headless:
        command.append("--headless")
    command += ["--path", str(where)]
    # Zero leaves the engine on the wall clock, which a timing run needs (§PW258).
    if fps > 0:
        command += ["--fixed-fps", str(fps)]
    command += ["--quit-after", str(budget), "--script", _as_res(path, where)]
    command += list(args)

    started = time.monotonic()
    timed_out = False
    try:
        output, code = (launch or _launch)(
            command, cwd=where, timeout=clock, **({"env": env} if env else {})
        )
    except subprocess.TimeoutExpired as exc:
        output = _text(exc.stdout) + _text(exc.stderr)
        code, timed_out = None, True
    seconds = round(time.monotonic() - started, 3)

    log = settings.path("paths.work") / "engine" / f"{path.stem}.log"
    write_atomic(log, output)

    return _verdict(
        output=output,
        code=code,
        timed_out=timed_out,
        seconds=seconds,
        wanted=wanted,
        bad=bad,
        produces=produces,
        where=where,
        budget=budget,
        clock=clock,
        command=command,
        log=log,
        script=path,
    )


def _text(raw: Any) -> str:
    if raw is None:
        return ""
    return raw if isinstance(raw, str) else raw.decode("utf-8", "replace")


def _verdict(**about: Any) -> dict:
    """Read the run's output into the four answers the exit code cannot give."""
    output = about["output"]
    found = about["wanted"].search(output)
    reported = FRAMES.search(output)
    elapsed = int(reported.group(1)) if reported else None
    failures = _errors(output, about["bad"])

    fields = found.groupdict() if found else {}
    artefacts, missing = [], []
    for name in about["produces"]:
        named = fields.get(name) or ""
        if not named:
            continue
        artefact = _under(named, about["where"])
        (artefacts if artefact.is_file() else missing).append(str(artefact))

    result = {
        "ok": False,
        "verdict": "",
        "why": "",
        "script": str(about["script"]),
        "found": fields,
        "artefacts": artefacts,
        "missing": missing,
        "errors": failures,
        "frames": elapsed,
        "frame_budget": about["budget"],
        # True only where it can be told: the wall clock fired, or the script itself
        # said how far it got and it got all the way to the budget.
        "bounded": bool(
            about["timed_out"] or (elapsed is not None and elapsed >= about["budget"])
        ),
        "exit_code": about["code"],
        "seconds": about["seconds"],
        "command": list(about["command"]),
        "log": str(about["log"]),
    }
    if about["timed_out"]:
        return {
            **result,
            "verdict": "timed-out",
            "why": f"the run was still going after {about['clock']:g} s",
        }
    if failures:
        first = failures[0]
        return {
            **result,
            "verdict": "script-error",
            "why": f"{len(failures)} error(s) in the output, the first at "
            f"{first['at'] or 'no line the engine named'}: {first['text']}",
        }
    if found is None:
        # The budget ends a run in silence (Godot prints nothing at --quit-after and
        # exits 0), so it is named whenever it could be why (§PW251): certainly where
        # the script's own frame count reached it, possibly where it said nothing.
        why = _silent(output, about["code"], about["budget"], result["bounded"])
        # Where the script's own count reached the budget, the budget ended it, and
        # that is its own verdict: read as no-signal, Cottony's sweep took seven
        # budget-killed runs for runs that never printed (§PW487).
        verdict = "budget" if result["bounded"] else "no-signal"
        return {**result, "verdict": verdict, "why": why}
    if missing:
        return {
            **result,
            "verdict": "missing-artefact",
            "why": f"it said it wrote {', '.join(missing)}, which is not there",
        }
    return {**result, "ok": True, "verdict": "ok"}


def _silent(output: str, code: int | None, budget: int, bounded: bool) -> str:
    """Why a run never printed its line, as far as the run can tell."""
    if bounded:
        return (
            f"the frame budget of {budget} ended the run before the script printed "
            "its line; pass a larger frames"
        )
    if code:
        # A script that quit non-zero on its own said why on its way out, and the
        # budget never exits that way (§PW471).
        last = _last_said(output)
        if not last:
            return f"the script exited with code {code} on its own and printed nothing"
        return (
            f"the script exited with code {code} on its own, and its last lines were: "
            + " | ".join(last)
        )
    return (
        "the script never printed the line that says it worked; if its moment "
        f"comes late, the frame budget of {budget} may have ended it first, "
        "and a larger frames lets it run on"
    )


def _last_said(output: str, count: int = 3) -> list[str]:
    """The script's own last non-blank lines, the engine's banner left out."""
    lines = output.splitlines()
    for at, line in enumerate(lines):
        if line.startswith("Godot Engine v"):
            lines = lines[at + 1 :]
            break
    said = [line.strip() for line in lines if line.strip()]
    return said[-count:]


#: Which code each verdict closes with, so a gate never invents one.
REFUSALS = {
    "timed-out": "engine.timed-out",
    "script-error": "engine.script-error",
    "no-signal": "engine.no-signal",
    "budget": "engine.budget-ended",
    "missing-artefact": "engine.missing-artefact",
}


def require(script: str | Path, **how: Any) -> dict:
    """The same run, as a gate: anything but a clean verdict stops here.

    The refusal carries the log, because "the capture failed" is not actionable and a
    file somebody can open is.
    """
    found = run(script, **how)
    if found["ok"]:
        return found
    raise PolyweaveError(
        REFUSALS[found["verdict"]],
        f"{Path(found['script']).name} did not report a result: {found['why']}",
        f"read {found['log']}, which holds everything the run printed",
        detail="\n".join(error["text"] for error in found["errors"][:5]) or None,
    )


def _build(root: Path) -> str:
    """What the project is built from now, as git names it, or "" outside a repository.

    The commit and the hash of what is uncommitted: a sweep flown on the same build
    answers the same, and any edit, committed or not, is another build.
    """
    import hashlib

    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True,
            check=True,
        ).stdout.strip()
        # polyweave's own work folder is left out: the sweep's record and its logs land
        # there, and a build must not change because it was swept.
        work = load(root).path("paths.work")
        leave = (
            [f":(exclude){work.relative_to(root).as_posix()}"]
            if work.is_relative_to(root)
            else []
        )
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", ".", *leave],
            cwd=root, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""
    return head + ":" + hashlib.sha256(dirty.encode("utf-8")).hexdigest()[:16]


#: A script that saves what it drew, which a headless run has nothing of (§PW655).
_DRAWS = re.compile(r"\bsave_(?:png|jpg|webp|exr)\s*\(|get_viewport\(\)\.get_texture\(")


def _filled(arg: str, combo: dict) -> str:
    """An argument with each `{name}` the combination names put in, so each run writes
    its own picture: `--out=shots/{habitat}-{seed}.png`."""
    for name, value in combo.items():
        arg = arg.replace("{" + str(name) + "}", str(value))
    return arg


def _named(path: Any, here: Path) -> str:
    one = Path(str(path))
    try:
        return one.resolve().relative_to(here.resolve()).as_posix()
    except ValueError:
        return str(one)


@operation("engine.sweep")
def sweep(
    script: Annotated[str, Param("the scene script, as a path under the project")],
    *,
    grid: Annotated[
        dict, Param('each argument\'s values, as {"seed": [1, 2], "policy": ["a"]}')
    ],
    pattern: Annotated[str, Param("the log line a run must show to be a hit")],
    root: Annotated[str, Param("the project the engine runs")] = ".",
    args: Annotated[list, Param("user arguments every run is given as well")] = (),
    first: Annotated[int, Param("stop after this many hits; 0 runs all", lo=0)] = 0,
    lanes: Annotated[int, Param("how many runs at once", lo=1, hi=16)] = 4,
    frames: Annotated[int, Param("each run's frame budget; the project's")] = None,
    again: Annotated[bool, Param("fly it again though this build was swept")] = False,
    display: Annotated[bool, Param("draw each run, as capture.run does")] = False,
) -> dict:
    """Run one script over every combination of arguments, and keep the runs that show
    a pattern (§PW250).

    Each run gets `--<name>=<value>` for its combination after `--`. A hit
    is a run whose output has a line matching `pattern`; the answer lists each hit's
    arguments and its matching lines, and every run's verdict. The sweep is recorded
    under `.polyweave/sweeps/`, keyed by the script, the grid, the pattern and the
    build, so the same sweep of the same build answers from the record.
    """
    import hashlib
    import itertools
    import json
    from concurrent.futures import ThreadPoolExecutor, as_completed

    settings = load(root)
    here = settings.root
    path = Path(script)
    path = path if path.is_absolute() else here / path
    if not path.is_file():
        raise PolyweaveError(
            "engine.no-script",
            f"there is no scene script at {path}",
            "write the path relative to the project root",
        )
    names = sorted(grid)
    if not names or any(not isinstance(grid[n], list) or not grid[n] for n in names):
        raise PolyweaveError(
            "engine.bad-grid",
            "a sweep needs each argument's values as a non-empty list",
            'give grid as {"seed": [1, 2, 3]}, one list per argument',
        )
    wanted = re.compile(pattern, re.MULTILINE)
    combos = [dict(zip(names, one, strict=True)) for one in itertools.product(
        *(grid[n] for n in names))]
    source = path.read_text(encoding="utf-8", errors="replace")
    if not display and _DRAWS.search(source):
        # Refused before fifteen runs fail alike: headless, the root viewport has no
        # texture, so Spinhold's legibility sweep ended every run in save_png on null.
        raise PolyweaveError(
            "engine.headless-picture",
            f"{path.name} saves a picture, and a sweep flies headless, where nothing "
            "is drawn to save",
            "pass display=true, which flies each run through capture.run",
        )
    build = _build(here)
    key = hashlib.sha256(
        json.dumps(
            {
                "script": hashlib.sha256(path.read_bytes()).hexdigest(),
                "grid": {n: grid[n] for n in names},
                "pattern": pattern,
                "args": list(args),
                "build": build,
                # A drawn run is another run than a headless one (§PW655).
                **({"display": True} if display else {}),
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:16]
    kept = here / ".polyweave" / "sweeps" / f"{key}.json"
    if build and kept.is_file() and not again:
        return {**json.loads(kept.read_text(encoding="utf-8-sig")), "cached": True}

    def one_run(combo: dict) -> dict:
        printed: dict[str, str] = {}
        given = ("--", *(_filled(str(a), combo) for a in args),
                 *(f"--{n}={v}" for n, v in combo.items()))
        if display:
            # Drawn as a capture is, with its environment and record (§PW655).
            from . import capture

            found = capture.run(path, expect=wanted, root=here, frames=frames,
                                args=given)
            output = Path(found["log"]).read_text(encoding="utf-8", errors="replace")
        else:
            def launch(command, *, cwd, timeout, **extra):
                output, code = _launch(command, cwd=cwd, timeout=timeout, **extra)
                printed["output"] = output
                return output, code

            found = run(path, expect=wanted, root=here, frames=frames, headless=True,
                        args=given, launch=launch)
            output = printed.get("output", "")
        matched = list(wanted.finditer(output))
        # The whole line each hit printed, where the numbers a run measured are: the
        # matched text alone dropped every one of Cottony's (§PW487).
        lines = [line.strip() for line in output.splitlines() if wanted.search(line)]
        return {
            "args": combo,
            "hit": bool(lines),
            "lines": lines,
            "matched": [m.group(0) for m in matched],
            "verdict": "ok" if lines else found["verdict"],
            "why": "" if lines else found.get("why", ""),
            "seconds": found.get("seconds"),
            # What a drawn run wrote, and what it named and did not (§PW655).
            **({"produced": [_named(one, here) for one in found.get("artefacts", [])],
                **({"missing": found["missing"]} if found.get("missing") else {})}
               if display else {}),
        }

    runs: list[dict] = []
    hits = 0
    # Windows drawn at once are where a guest's driver gave out, so a drawn sweep flies
    # one run at a time.
    with ThreadPoolExecutor(max_workers=1 if display else int(lanes)) as pool:
        pending = {pool.submit(one_run, combo): combo for combo in combos}
        for done in as_completed(pending):
            result = done.result()
            runs.append(result)
            hits += result["hit"]
            if first and hits >= first:
                for other in pending:
                    other.cancel()
                break
    order = {json.dumps(c, sort_keys=True): i for i, c in enumerate(combos)}
    runs.sort(key=lambda r: order[json.dumps(r["args"], sort_keys=True)])
    answer = {
        "script": (
            path.relative_to(here).as_posix()
            if path.is_relative_to(here)
            else str(path)
        ),
        "pattern": pattern,
        "build": build,
        "combinations": len(combos),
        "flown": len(runs),
        "hits": [{"args": r["args"], "lines": r["lines"]} for r in runs if r["hit"]],
        "runs": runs,
        "cached": False,
    }
    if build:
        kept.parent.mkdir(parents=True, exist_ok=True)
        with kept.open("w", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(answer, indent=2) + "\n")
    return answer


@operation("engine.run")
def ran(
    script: Annotated[str, Param("the scene script, as a path under the project")],
    *,
    expect: Annotated[str, Param("the line that means it worked, as a pattern")],
    root: Annotated[str, Param("the project the engine runs")] = ".",
    produces: Annotated[
        list, Param("the named groups of expect that are paths it must have written")
    ] = (),
    frames: Annotated[int, Param("the frame budget; the project's if unset")] = None,
    timeout: Annotated[
        float, Param("the wall clock; the project's if unset", unit="s")
    ] = None,
    headless: Annotated[bool, Param("run with no window")] = False,
    args: Annotated[list, Param("user arguments passed after the script")] = (),
) -> dict:
    """Run one scene script and say what happened: the verdict, not the log."""
    return run(
        script,
        expect=expect,
        root=root,
        produces=tuple(produces),
        frames=frames,
        timeout=timeout,
        headless=headless,
        args=tuple(args),
    )
