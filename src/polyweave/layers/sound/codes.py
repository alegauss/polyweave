"""The sound layer's error codes, declared beside the code that raises them (§PW507).

The kernel reads them through `Layer.codes`, so a code here is one `explain`
answers and `PolyweaveError` accepts.
"""

from __future__ import annotations

from polyweave.kernel.codes import Code

#: What each of this layer's areas is about.
AREAS: dict[str, str] = {
    "sound": "the audio a game declares it needs, and where each file lands",
    "music": "a score written as a source, compiled to notes and checked",
}

CODES: dict[str, Code] = {
    "sound.no-speech-engine": Code(
        means="a line was asked to be drafted and no local speech engine is installed",
        when="sound.speak rung=draft with neither piper (and a model) nor espeak-ng "
        "on PATH (§PW324); it is refused rather than moved to the paid rung",
        doors=("install espeak-ng, or piper with a model in [voice] draft_model",),
    ),
    # -- sound: the audio a game declares it needs -----------------------------
    "sound.bad-script": Code(
        means="a lines file voice.lines was given is not one it can speak (§PW665)",
        when="no voice, no out with {key}, a line with no key, locale or text, or a "
        "file that is not JSON or TOML",
        doors=("fix the field the message names",),
    ),
    "sound.setting-ignored": Code(
        means="a delivery setting was asked of a model that never applies it",
        when="sound.speak or voice.lines asked speed of eleven_v3, which speaks at its "
        "own pace whatever the request says (§PW717)",
        doors=("drop the setting", "stretch the take after it is bought",
               "speak it on a model that applies the setting"),
    ),
    "sound.opening-late": Code(
        means="a script's first proof comes later than its [opening] allows (§PW706)",
        when="the words before the declared proof, at the locale's pace, run past "
        "max_seconds, or the proof, its word or its pace is missing in a locale",
        doors=("cut or reorder what comes before the proof",
               "declare the proof's key, word and pace for every locale"),
    ),
    "sound.opening-preamble": Code(
        means="a script opens on a phrase its [opening] preamble refuses (§PW706)",
        when="a declared preamble phrase is said before the first proof",
        doors=("cut the phrase and open on the proof",),
    ),
    "sound.family-unnamed": Code(
        means="the project declares several sound families and the call named none",
        when="a read of the declared audio with [sound.<family>] tables and no family",
        doors=("pass the family", "leave family out to read every one"),
    ),
    "sound.unknown-family": Code(
        means="no sound family of that name is declared",
        when="a misspelled family, or one whose [sound.<family>] was never written",
        doors=("name a declared family", "declare [sound.<family>]"),
    ),
    "sound.cue-twice": Code(
        means="two cues land on one file, so making one would overwrite the other",
        when="one cue name in two families that share a folder and a format",
        doors=("rename one cue", "give one family its own folder"),
    ),
    "sound.no-ffmpeg": Code(
        means="cutting a loop needs ffmpeg to decode the track and encode the loop",
        when="sound.loop on a machine with no ffmpeg on PATH",
        doors=("put ffmpeg on PATH, with libvorbis for an Ogg loop",),
    ),
    "sound.no-loop-point": Code(
        means="no bar in the track's second half comes back to its opening's level",
        when="sound.loop on a track cut short, or one that never returns to its intro",
        doors=("give the whole track, intro to outro",),
    ),
    "sound.loop-gap": Code(
        means="the loop came back from its encoder a different length than it was cut",
        when="an encoder that pads or trims, which is a gap or an overlap at the seam",
        doors=("write the loop as .wav", "use an encoder that keeps the length"),
    ),
    "sound.start-past-loop": Code(
        means="a loop was asked to open on a bar past its own length",
        when="sound.loop start at or beyond the bars the cut found (§PW561)",
        doors=("pass a start below the loop's bars",),
    ),
    "sound.no-separator": Code(
        means="splitting a track into stems needs Demucs and torch, and one is missing",
        when="sound.stems on a machine without the stems extra installed (§PW558)",
        doors=("pip install polyweave-gamekit[stems]",),
    ),
    "sound.unknown-cue": Code(
        means="no [sound] family declares a cue of that name",
        when="a sound bought for a cue that was never added to a family's cues",
        doors=("add the cue to a family", "pass out, a path, instead"),
    ),
    "sound.no-source": Code(
        means="the effects file is missing, not TOML, or holds no [effect.<name>]",
        when="a path to no file, or a *.sfx.toml with a stray table",
        doors=("name a *.sfx.toml under the project", "write [effect.<name>] tables"),
    ),
    "sound.bad-effect": Code(
        means="an effect names a key, generator or value sfxr does not have",
        when="generator = \"coin\" for pickup, base_freq = 2, or a misspelled key",
        doors=("use the name the remedy offers", "keep a parameter within its range"),
    ),
    "sound.no-draw": Code(
        means="no seed within the tries gave a length inside the effect's bounds",
        when="a min_duration longer than the generator ever draws",
        doors=("widen the bounds", "pin env_sustain and env_decay"),
    ),
    "sound.unknown-format": Code(
        means="a take or cue is named with an audio suffix polyweave has no ffmpeg "
        "shape for, so the service's answer cannot be written as it",
        when="a VoiceStudio take answered as WAV whose out names .aiff (§PW738)",
        doors=("name the take .mp3, .wav, .ogg, .flac or .opus",),
    ),
    "sound.no-encoder": Code(
        means="the effect's cue is declared in a format that needs ffmpeg, and there "
        "is none",
        when="an effect for a cue whose family declares ogg, on a machine without "
        "ffmpeg",
        doors=("put ffmpeg on PATH", "declare the family's format as wav"),
    ),
    # -- music: a score as a source, compiled and checked ----------------------
    "music.unreadable": Code(
        means="the score is missing or is not TOML",
        when="a path to no file, or a source with a syntax error on the line named",
        doors=("name a *.music.toml under the project", "fix the syntax on that line"),
    ),
    "music.no-reference": Code(
        means="a score names a reference track that is not a file under the project",
        when="[music] reference points at a path with nothing there",
        doors=("name a file under the project",
               "bring another project's in with provenance.borrow first"),
    ),
    "music.invalid": Code(
        means="the score has problems, so it compiles to nothing a render may play",
        when="music.to_midi on a source music.validate would not pass",
        doors=("call music.validate and fix every problem it names",),
    ),
    "music.not-midi": Code(
        means="the file is not a Standard MIDI File a score can be drafted from",
        when="music.from_midi on an SMPTE-timed file, a truncated one, or one with no "
        "notes (§PW559)",
        doors=("export the MIDI as format 0 or 1 with ticks a quarter",),
    ),
    "music.nothing-heard": Code(
        means="no note or drum hit was heard in the recording, so there is nothing to "
        "draft",
        when="music.from_audio on silence, noise, or a track quieter than its floor "
        "(§PW559)",
        doors=("pass the recording itself, not a stem that came back silent",),
    ),
    "music.draft-exists": Code(
        means="a score is already where the draft would be written",
        when="music.from_midi or music.from_audio run twice, or onto a hand-made score",
        doors=("pass out, another path", "pass replace = true"),
    ),
    "music.bad-format": Code(
        means="a render asked for a format it does not write",
        when="formats naming mp3 or flac, or an empty list",
        doors=("ask for wav, ogg or both",),
    ),
    "music.unknown-key": Code(
        means="a table or key the score format does not have",
        when="a misspelled key such as tempo for bpm, or a stray table",
        doors=("use the key the remedy names",),
    ),
    "music.missing": Code(
        means="a key the score must state is absent",
        when="a score with no title, bpm or form, or a track with no instrument",
        doors=("write the key the problem names",),
    ),
    "music.bad-value": Code(
        means="a value of the wrong type or outside its range",
        when="bpm as a string, a meter of [4, 3], a velocity of 200, a track name "
        "used twice",
        doors=("write the value the remedy describes",),
    ),
    "music.unknown-section": Code(
        means="the form, loop_from or a track's play names a section never declared",
        when="form = [\"A\", \"B\"] with only [section.A], or a typo in play",
        doors=("declare [section.<name>] with its bars", "name a declared section"),
    ),
    "music.unknown-pattern": Code(
        means="a track plays a pattern [pattern] does not hold",
        when="play = { A = \"lead_a\" } with no lead_a under [pattern]",
        doors=("add the pattern", "name one [pattern] holds"),
    ),
    "music.bad-pattern": Code(
        means="a pattern does not parse as mini-notation, or plays drums on a pitched "
        "track",
        when="an unclosed bracket, a note with no octave such as c instead of c4, or "
        "bd in a lead's pattern",
        doors=("fix the step at the character named", "set drums = true on the track"),
    ),
    "music.unknown-instrument": Code(
        means="a track names an instrument no engine plays, or a patch never declared",
        when="piano instead of gm:0, surge:lead with no [patch.lead], or a drum kit "
        "on a track that is not drums",
        doors=("write surge:<patch>, gm:<program> or drums:<kit>",
               "declare [patch.<name>]"),
    ),
    "music.engine-unreadable": Code(
        means="Surge XT opened, and Pedalboard could not decode one of its parameter "
        "labels, every time it was tried",
        when="a label in the system's code page rather than UTF-8, seen once on a "
        "pt-BR Windows machine under load (§PW573)",
        doors=("render again", "read the byte the message names"),
    ),
    "music.no-engine": Code(
        means="an engine or library the score renders through is not here",
        when="Pedalboard not installed, no FluidSynth on PATH, [paths] soundfont "
        "unset, or Surge XT not in its usual plug-in folder",
        doors=("install the engine the message names",
               "set its [paths] entry to where it is"),
    ),
    "music.bad-kit": Code(
        means="a chip kit's file is missing or unreadable, or lacks a hit it is played",
        when="[kit.chip] naming a file that is not there, or a pattern playing oh "
        "where the kit has only bd, sd and hh",
        doors=("write the kit's *.sfx.toml", "add the missing [effect.<drum>]"),
    ),
    "music.licence-undeclared": Code(
        means="the render plays through a library the project declared no licence for",
        when="a SoundFont in [paths] soundfont with no [licence.\"<its file name>\"]",
        doors=('declare [licence."<file>"] with its terms and any credit it requires',),
    ),
    "music.unknown-parameter": Code(
        means="a patch sets a parameter Surge XT does not have",
        when="a misspelled name, or one that exists only under another oscillator type "
        "than the patch set first",
        doors=("use the name the remedy offers", "set the _type it depends on first"),
    ),
    "music.out-of-range": Code(
        means="a note falls outside MIDI's 0 to 127",
        when="a pattern written an octave or two too high or low",
        doors=("move the note into range",),
    ),
    "music.overlap": Code(
        means="one track strikes the same pitch twice at one tick",
        when="a stack such as [c4, c4], which MIDI cannot hold as two notes",
        doors=("remove the duplicate from the stack",),
    ),
}
