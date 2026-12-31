"""Notes, chords and piece definitions. Times are in quarter notes (q) from the first bar."""

from dataclasses import dataclass, field

N = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def pitch(s: str) -> int:
    """'F#5' or 'Bb4' -> MIDI number"""
    acc = s[1:-1]
    return N[s[0]] + acc.count("#") - acc.count("b") + 12 * (int(s[-1]) + 1)


def line(text: str, t0: float = 0.0):
    """'C5:1 D5:.5 R:.5 | ...' -> [[q, dur, midi], ...], end. A bare name repeats the last duration."""
    out, t, d = [], t0, 1.0
    for tok in text.replace("|", " ").split():
        name, _, dur = tok.partition(":")
        d = float(dur) if dur else d
        if name != "R":
            out.append([t, d, pitch(name)])
        t += d
    return out, t


QUAL = {
    "": (0, 4, 7),
    "m": (0, 3, 7),
    "7": (0, 4, 7, 10),
    "m7": (0, 3, 7, 10),
    "maj7": (0, 4, 7, 11),
    "dim": (0, 3, 6),
    "dim7": (0, 3, 6, 9),
    "sus4": (0, 5, 7),
    "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
    "aug": (0, 4, 8),
}


def chord(sym: str):
    """'F#m7/C#' -> (pitch classes, root first), bass pitch class"""
    main, _, bass = sym.partition("/")
    i = 2 if len(main) > 1 and main[1] in "#b" else 1
    root = pitch(main[:i] + "4") % 12
    pcs = [(root + k) % 12 for k in QUAL[main[i:]]]
    return pcs, (pitch(bass + "4") % 12 if bass else root)


@dataclass
class Section:
    bars: int
    level: int  # 0 intro .. 4 climax: drives dynamics and how many instruments play
    style: str = ""  # overrides the piece's style


@dataclass
class Piece:
    id: str
    title: str
    composer: str
    collection: str
    bpm: float  # quarter notes per minute
    meter: tuple
    key: str  # music21 key: 'G', 'e', 'B-'
    melody: str
    chords: str  # bars split by |, chords inside a bar share it equally
    sections: list
    style: str
    beat: float = 1.0  # what the metronome and the count-in tick, in q
    shift: int = 0  # semitones applied to melody and chords...
    wkey: str = ""  # ...when they are written in this other key
    kids: bool = False
    subtitle: str = ""
    about: str = ""
    palette: tuple = ("#12343b", "#2c7a7b", "#ffb454")
    ambience: str = "fireflies"
    fire: tuple = ()  # bars (0-based) where fireworks belong
    rubato: float = 0  # phrases that give way: always 0, a piece is studied with a metronome (docs/design/orchestrations.md)
    ritard: float = 2.0  # bars of final slowing
    accel: float = 0.0  # share of extra speed reached at the end
    swing: bool = False
    level: int = 0  # 0 = computed
    rights: str = "Public domain. Our own arrangement, GPL-3.0."
    band: dict = field(
        default_factory=dict
    )  # instrument -> [[q, dur, midi]]: the accompaniment the composer wrote, instead of an arrangement
    pedal: tuple = ()  # (q, dur) of every time the piano pedal goes down
    extra: dict = field(default_factory=dict)  # hand-written lines: instrument -> text

    @property
    def bar(self):
        return self.meter[0] * 4 / self.meter[1]

    @property
    def bars(self):
        return sum(s.bars for s in self.sections)

    @property
    def end(self):
        return self.bars * self.bar

    def notes(self):
        n, end = line(self.melody)
        assert abs(end - self.end) < 1e-6, (
            f"{self.id}: melody lasts {end / self.bar} bars, sections {self.bars}"
        )
        return [[q, d, m + self.shift] for q, d, m in n]

    def spans(self):
        """[q, dur, pcs, bass, section index]"""
        bars = [b.split() for b in self.chords.split("|")]
        assert len(bars) == self.bars, f"{self.id}: chords for {len(bars)} bars, sections {self.bars}"
        out, sec = [], [i for i, s in enumerate(self.sections) for _ in range(s.bars)]
        for i, b in enumerate(bars):
            d = self.bar / len(b)
            for k, sym in enumerate(b):
                pcs, bass = chord(sym)
                out.append(
                    [
                        i * self.bar + k * d,
                        d,
                        [(x + self.shift) % 12 for x in pcs],
                        (bass + self.shift) % 12,
                        sec[i],
                    ]
                )
        return out
