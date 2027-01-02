"""The Grand Old Duke of York: he had ten thousand men and a hill. He marched them up, looked at the view, and marched them down. When they were up they
were up, and when they were down they were down; and half way, says the song with great precision, neither one nor the other.

Who plays, and why. Snare drum, with its edge: ten thousand men. Short tuba: the Duke's horse. Short trumpet: the Duke. Plucked strings: those at the
back, who have already guessed. Bassoon: the sergeant. Violins and cellos: the view. Piano, horn, timpani and plucked basses: up!"""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (44, 4)
WHY = "They are at the bottom again, so he marches them up. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("cellos_pizz", off="violas_pizz")
    k.drum(0, 4, snare_tap="x.xxx.x.")
    k.duo("tuba_short", "violas_pizz", 4, 12, 0.42)
    k.drum(4, 12, snare_tap="x.xxx.x.")
    k.level(4, 12, 1.08)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.p("trumpet_short", "r:2 mp g4:.5. g4. c5:1.", 15, level=0.16)
    k.drum(12, 20, snare_tap="x.xxx.x.")
    k.level(12, 20, 0.96)
    k.duo("cellos_pizz", "violas_pizz", 20, 28, 0.42)
    k.pad("bassoon", 20, 28, level=0.26)
    k.pad("violas", 24, 28)
    k.level(20, 28, 1.05)
    k.duo("guitar basses_pizz", "guitar", 28, 36, 0.42)
    k.pad("violins violas cellos", 28, 36)
    k.drum(28, 36, snare_tap="x.xxx.x.")
    k.level(28, 36, 0.86)
    k.tutti(36, 44, 0.6)
    k.pad("horn", 36, 44, "pp", "p")
    k.p("timpani", "mp c3:1. r g2:1. r | c3:1. r g2:1. r | g2:1. r d3:1. r | g2:1. r:3", 36, level=0.28)
    k.drum(36, 43, snare_tap="x.xxx.xx", tambourine="..o...o.")
    k.close("violas_pizz", 44, "F C G7 C", 0.36, roll=False, bass=False)
    k.p(
        "tuba_short", "p f2:1. r c3:1. r | c3:1. r g2:1. r | > g2:1. r d3:1. r | pp c3:1. r:3", 44, level=0.32
    )
    k.drum(44, 47, snare_tap="x...x...")
    k.done()
