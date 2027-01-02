"""Hickory Dickory Dock: the mouse goes up the clock because there is a crumb on top of it. It has chosen one minute to one. The clock has nothing
against the mouse, but it does not like to be late.

Who plays, and why. Claves: tick tock. Plucked violas and cellos: the mouse. Vibraphone: the clock, that strikes one. Clarinet, with short notes: the
cat, who has seen everything. Violins and cellos: the dark house. Piano, horn and plucked basses: the mouse, down the clock, across the carpet and
into the wall."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (28, 4)
WHY = "It will strike two, and the mouse has not learnt. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("violas_pizz")
    k.drum(0, 4, claves="x..o..")
    k.duo("cellos_pizz", "violas_pizz", 4, 12)
    k.drum(4, 12, claves="x..o..")
    k.p("vibraphone", "p a4:3", 8, level=0.18)
    k.level(4, 12, 1.15)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 12, 20, 0.42)
    k.pad("violins cellos", 12, 20)
    k.p("vibraphone", "p a4:3", 16, level=0.18)
    k.p("clarinet_short", "r:1.5 p a4:.5. f#4. r", 15, level=0.24)
    k.drum(12, 20, claves="x..o..")
    k.level(12, 20, 0.96)
    k.tutti(20, 28)
    k.drum(20, 27, claves="x..o..", tambourine="..o..o")
    k.close("violas_pizz", 28, "G D A7 D", 0.36, roll=False)
    k.p("vibraphone", "r:3 | r:3 | r:3 | pp d5:2.5 r:.5", 28, level=0.14)
    k.drum(28, 31, claves="x..o..")
    k.done()
