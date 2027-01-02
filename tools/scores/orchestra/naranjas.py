"""Oranges and Lemons: the bells of Saint Clement's talk about fruit. Those of Saint Martin's remember that somebody owes them five farthings. They go
on, from tower to tower, all over London, and the only one that does not know when it will be paid is the great bell of Bow.

Who plays, and why. Bells: the great one. Harp: those of Saint Clement's, and those of Saint Martin's. Harpsichord: the accounts. Plucked
strings: barrows with fruit. Clarinet: whoever owes the money. Violins and cellos: the river, that carries it all. Piano, horn and plucked basses: all
the towers."""

from bt.small import Small

HALL = 2
LOUDNESS = -20
ROUND = (52, 4)
WHY = "The bells of London have been asking each other for that money for three hundred years. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("harp", level=0.4)
    k.p("bells", "p g4:3", 0, level=0.12)
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.level(4, 12, 1.12)
    k.duo("harpsichord", "harpsichord", 12, 20, 0.4)
    k.pad("cellos", 12, 20)
    k.p("clarinet", "r:3 | r:3 | r:3 | pp < (a4:1 f#4 > d4:.6) r:.4", 12, level=0.24)
    k.level(12, 20, 1.05)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 28, 0.42)
    k.pad("violins", 20, 28)
    k.level(20, 28, 0.95)
    k.duo("cellos_pizz basses_pizz", "harp", 28, 36, 0.42)
    k.pad("violins cellos", 28, 36)
    k.level(28, 36, 0.9)
    k.duo("harpsichord basses_pizz", "harpsichord", 36, 44, 0.4)
    k.pad("violins violas cellos", 36, 44)
    k.level(36, 44, 0.86)
    k.tutti(44, 52, 0.64)
    k.pad("horn", 44, 52, "pp", "p")
    k.p("bells", "p g4:3 | r:3 | d4:3 | g4:3", 44, level=0.13)
    k.close("harp", 52, "C G D7 G", 0.38)
    k.p("bells", "r:3 | r:3 | r:3 | pp g4:3", 52, level=0.09)
    k.done()
