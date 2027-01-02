"""San Serenín: he is the saint of a hill that nobody has found, and he has an answer for everybody. This is what the cobblers do, and everybody hammers.
This is what the gentlemen do, and everybody takes off a hat that they are not wearing.

Who plays, and why. Guitar: the village. Claves and cajon: cobblers and carpenters. Plucked cellos and violas: knees that bend. Short trumpet: the
gentlemen with their hats. Violins: the ladies with their fans. Piano, horn and plucked basses: the deep bow."""

from bt.small import Small

HALL = 1.6
LOUDNESS = -20
ROUND = (28, 4)
WHY = "There are more trades to imitate: the carpenters, the cobblers, and those who do nothing. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("guitar")
    k.duo("guitar", "guitar", 4, 12)
    k.level(4, 12, 1.12)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 12, 20, 0.42)
    k.pad("violins", 12, 20)
    k.drum(12, 20, claves="x..x..x.", cajon="x...x...")
    k.p("trumpet_short", "r:4 | r:2 mp g4:.5. g4. c5:1.", 12, level=0.16)
    k.level(12, 20, 0.96)
    k.tutti(20, 28)
    k.drum(20, 27, claves="x..x..x.", cajon="x..xx...", tambourine="..o...o.")
    k.close("guitar", 28, "F C G7 C", roll=False)
    k.done()
