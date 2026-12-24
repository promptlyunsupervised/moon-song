"""listen.py - hear any Python program.

    python listen.py program.py [its arguments]   -> program.wav (stereo)
                                                     program-mono.wav
    python listen.py --asleep program.py          -> read top to bottom, not run
    python listen.py --out name.wav program.py ...

This player contains no melody, no chords, no key and no scale. It runs the
program you give it, watches which line is executing, and applies six rules:

  1. LENGTH IS PITCH.     A line n characters long plays the nth key of a
                          piano. One character, one key. 40 is middle C.
  2. DEPTH IS SPEED.      An unindented line lasts 2 beats, and every level of
                          indentation halves that.
  3. WAITING IS HARMONY.  A line that calls a function in the same file holds
                          its note until the function returns.
  4. THREADS ARE VOICES.  Things done at once are heard at once. Starting a
                          thread takes no time; joining one waits for it.
  5. BUSY IS LOUD.        The faster lines are going by, the stronger it plays.
  6. EVERY THREAD HAS A SEAT AND AN INSTRUMENT. The main one sits in the
                          middle, the next to the left, the next to the
                          right, the next at the back.

Give it an ordinary program and you get ordinary noise. Needs numpy.

CAREFUL: this really runs the program you give it, with everything that program
is able to do. Only use it on programs you trust. (--asleep never runs anything.)
"""
import ast
import sys
import threading
import wave

import numpy as np

RATE = 32000
BEAT = 60 / 112          # seconds per beat


# ------------------------------------------------------- watching the program

def beats_of(text):
    text = text.expandtabs(4)
    return 2 / 2 ** ((len(text) - len(text.lstrip())) // 4)


class Voice:
    """One thread's place in the music: its own clock and its own call stack."""
    def __init__(self, now, seat):
        self.now, self.seat, self.stack = now, seat, []


def run_and_watch(path, args):
    source = open(path, encoding="utf-8").read()
    lines = source.splitlines()
    notes, seats = [], [0]
    voices = {}
    main_thread = threading.current_thread()
    voices[main_thread] = Voice(0.0, 0)

    def settle(voice, frame):
        """The frame has moved on, so its last line's length is now known."""
        note = frame["note"]
        if note is None:
            return
        if note["kind"] == "held":
            note["beats"] = voice.now - note["start"]
        else:
            note["beats"] = beats_of(lines[note["line"] - 1])
            if note["kind"] == "struck":
                voice.now += note["beats"]
        frame["note"] = None

    def watch(frame, event, arg):
        if frame.f_code.co_filename != path:
            return None
        voice = voices[threading.current_thread()]
        stack = voice.stack
        if event == "call":
            if stack and stack[-1]["note"]:
                stack[-1]["note"]["kind"] = "held"
            stack.append({"note": None})
        elif event == "line":
            settle(voice, stack[-1])
            note = {"line": frame.f_lineno, "start": voice.now, "seat": voice.seat,
                    "kind": "struck", "depth": len(stack) - 1}
            notes.append(note)
            stack[-1]["note"] = note
        elif event == "return":
            settle(voice, stack[-1])
            stack.pop()
        return watch

    real_start, real_join = threading.Thread.start, threading.Thread.join

    def start(thread):
        parent = voices.get(threading.current_thread())
        if parent and parent.stack:
            seats[0] += 1
            voices[thread] = Voice(parent.now, seats[0])
            parent.stack[-1]["note"]["kind"] = "instant"
        real_start(thread)

    def join(thread, timeout=None):
        real_join(thread, timeout)
        parent = voices.get(threading.current_thread())
        if parent and parent.stack and thread in voices:
            parent.stack[-1]["note"]["kind"] = "held"
            parent.now = max(parent.now, voices[thread].now)

    code = compile(source, path, "exec")
    old_argv, sys.argv = sys.argv, [path, *args]
    threading.Thread.start, threading.Thread.join = start, join
    threading.settrace(watch)
    sys.settrace(watch)
    try:
        exec(code, {"__name__": "__main__", "__file__": path})
    except SystemExit:
        pass
    finally:
        sys.settrace(None)
        threading.settrace(None)
        threading.Thread.start, threading.Thread.join = real_start, real_join
        sys.argv = old_argv
    return finish(notes, lines)


def read_asleep(path):
    """Run nothing; play each statement once, in the order it was written."""
    source = open(path, encoding="utf-8").read()
    lines = source.splitlines()
    silent = (ast.Global, ast.Nonlocal)
    numbers = sorted({n.lineno for n in ast.walk(ast.parse(source))
                      if isinstance(n, ast.stmt) and not isinstance(n, silent)})
    notes, now = [], 0.0
    for number in numbers:
        beats = beats_of(lines[number - 1])
        notes.append({"line": number, "start": now, "beats": beats, "seat": 0,
                      "kind": "struck", "depth": 0})
        now += beats
    return finish(notes, lines)


def finish(notes, lines):
    for note in notes:
        note["key"] = min(len(lines[note["line"] - 1].rstrip()), 88)
    notes = [n for n in notes if n["key"] and n["beats"] > 0]
    return sorted(notes, key=lambda n: n["start"])


# ------------------------------------------------------------ the performance

def clock(notes):
    """Beats to seconds. Steady, except that every ending slows down."""
    last = max(n["start"] + n["beats"] for n in notes)
    grid = np.linspace(0, last + 1, int((last + 1) * 16) + 1)
    pace = 1 + .55 * np.clip((grid - (last - 7)) / 7, 0, 1) ** 1.3
    seconds = np.concatenate([[0], np.cumsum(np.diff(grid) * pace[1:])]) * BEAT
    return lambda beat: float(np.interp(beat, grid, seconds))


def perform(notes):
    """Add the time in seconds at which each note begins and lets go."""
    at = clock(notes)
    for n in notes:
        n["t"], n["end"] = at(n["start"]), at(n["start"] + n["beats"])
    starts = np.array([n["start"] for n in notes])
    for n in notes:         # lines per beat nearby, fading out over a few beats
        busy = np.exp(-((starts - n["start"]) / 2.5) ** 2).sum() / 4.43
        n["loud"] = .27 + .046 * busy ** 1.6
    return notes


# ------------------------------------------------------------- the instruments

def frequency(key):
    return 440.0 * 2 ** ((key - 49) / 12)


def partials(f, t, amps, stretch=0.0, damp=None):
    out = np.zeros_like(t)
    for h, amp in enumerate(amps, 1):
        fh = f * h * (1 + stretch * h * h) ** .5
        if fh < RATE * .45:
            wave_ = amp * np.sin(2 * np.pi * fh * t)
            out += wave_ * np.exp(-t * h ** .75 / damp) if damp else wave_
    return out


def piano(key, seconds):
    f = frequency(key)
    ring = seconds + 2.6
    t = np.arange(int(ring * RATE)) / RATE
    body = partials(f, t, (1, .46, .24, .13, .07, .04, .02), 3e-4,
                    3.4 * (220 / f) ** .5)
    twin = partials(f * 1.0007, t, (.5, .2, .1), 3e-4, 4.2 * (220 / f) ** .5)
    return (body + twin) * np.minimum(1, t / .005) * np.clip((ring - t) / 2.2, 0, 1) ** 1.6


def flute(key, seconds):
    f = frequency(key)
    let_go = .28
    t = np.arange(int((seconds + let_go) * RATE)) / RATE
    sway = .0035 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .18) / .35, 0, 1)
    phase = 2 * np.pi * f * (t + np.cumsum(sway) / RATE)
    out = sum(a * np.sin(h * phase) for h, a in
              enumerate((1, .34, .16, .05, .025), 1) if f * h < RATE * .45)
    breath = np.random.default_rng(key).standard_normal(len(t))
    breath = np.convolve(breath, np.ones(5) / 5, "same") * .02
    shape = np.minimum(1, t / .055) * (.82 + .18 * np.exp(-t / .5))
    return (out + breath) * shape * np.clip((seconds + let_go - t) / let_go, 0, 1) ** 1.3


def harp(key, seconds):
    f = frequency(key)
    ring = seconds + 1.7
    t = np.arange(int(ring * RATE)) / RATE
    out = partials(f, t, (1, .30, .34, .08, .10), 1e-4, 1.15 * (330 / f) ** .5)
    return out * np.minimum(1, t / .003) * np.clip((ring - t) / 1.2, 0, 1) ** 1.5


def strings(key, seconds):
    f = frequency(key)
    let_go = .75
    t = np.arange(int((seconds + let_go) * RATE)) / RATE
    out = np.zeros_like(t)
    for detune, speed in ((.9988, 4.3), (1.0, 4.9), (1.0013, 5.4)):
        sway = .0022 * np.sin(2 * np.pi * speed * t + speed) * np.minimum(1, t / .9)
        phase = 2 * np.pi * f * detune * (t + np.cumsum(sway) / RATE)
        for h, a in enumerate((1, .5, .32, .2, .11, .07, .04), 1):
            if f * h < min(RATE * .45, 4200):
                out += a / 3 * np.sin(h * phase + h * speed)
    swell = np.minimum(1, t / .22) * (.78 + .22 * np.sin(np.pi * np.clip(t / seconds, 0, 1)))
    return out * swell * np.clip((seconds + let_go - t) / let_go, 0, 1) ** 1.5


def bell(key, seconds):
    f = frequency(key)
    ring = seconds + 2.4
    t = np.arange(int(ring * RATE)) / RATE
    out = np.zeros_like(t)
    for ratio, amp, fade in ((1, 1, 1.5), (2, .35, .8), (2.76, .22, .45), (5.4, .10, .18)):
        if f * ratio < RATE * .45:
            out += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / fade)
    return out * np.minimum(1, t / .002) * np.clip((ring - t) / 1.8, 0, 1) ** 1.5


SEATS = [(0.0, piano, .34), (-.62, flute, .36), (.62, harp, .24), (.15, bell, .20)]
LEVEL = .94              # one fixed volume, so a quiet program stays quiet


def render(notes):
    """Return stereo sound, shape (samples, 2)."""
    size = int((max(n["end"] for n in notes) + 6) * RATE)
    dry = np.zeros((size, 2))
    cache = {}
    for n in notes:
        pan, instrument, loud = SEATS[n["seat"] % len(SEATS)]
        seconds = max(n["end"] - n["t"], .05)
        if n["kind"] == "held":
            instrument, loud, pan = strings, .15, pan * .7
        elif n["beats"] < .5:
            loud *= .8
        elif n["beats"] >= 2:
            loud *= 1.12
        loud *= (440 / max(frequency(n["key"]), 300)) ** .28
        loud *= n["loud"]
        tag = instrument, n["key"], round(seconds, 3)
        if tag not in cache:
            cache[tag] = instrument(n["key"], seconds)
        sound = cache[tag]
        i = int(n["t"] * RATE)
        sound = sound[:size - i] * loud
        angle = (pan + 1) * np.pi / 4
        dry[i:i + len(sound), 0] += sound * np.cos(angle)
        dry[i:i + len(sound), 1] += sound * np.sin(angle)

    # a hall: a different soft, dark echo for each side
    t = np.arange(int(2.8 * RATE)) / RATE
    n_fft = 1 << (size + len(t)).bit_length()
    out = dry.copy()
    for side in (0, 1):
        echo = np.random.default_rng(side + 1).standard_normal(len(t))
        echo = np.convolve(echo, np.hanning(13) / 6, "same")
        echo *= np.exp(-t / .62) * np.minimum(1, t / .03)
        echo /= np.sqrt((echo ** 2).sum())
        source = .75 * dry[:, side] + .25 * dry[:, 1 - side]
        out[:, side] += .26 * np.fft.irfft(np.fft.rfft(source, n_fft)
                                           * np.fft.rfft(echo, n_fft), n_fft)[:size]
    out *= LEVEL
    out = np.where(np.abs(out) < .6, out,         # round off only the very top
                   np.sign(out) * (.6 + .33 * np.tanh((np.abs(out) - .6) / .33)))
    out[-3 * RATE:] *= np.linspace(1, 0, 3 * RATE)[:, None] ** 1.5
    return out


def save(path, sound):
    sound = np.atleast_2d(sound.T).T
    with wave.open(path, "wb") as f:
        f.setnchannels(sound.shape[1])
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((sound * 32767).astype("<i2").tobytes())


def main():
    args = sys.argv[1:]
    asleep = "--asleep" in args
    if asleep:
        args.remove("--asleep")
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    program, *rest = args
    notes = read_asleep(program) if asleep else run_and_watch(program, rest)
    if not notes:
        sys.exit("That program made no sound.")
    out = out or program.rsplit(".", 1)[0] + ".wav"
    sound = render(perform(notes))
    save(out, sound)
    save(out.rsplit(".", 1)[0] + "-mono.wav", sound.mean(axis=1))
    print(f"\n{len(notes)} notes, {len(sound) / RATE:.0f} seconds -> {out}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
