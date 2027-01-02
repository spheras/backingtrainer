"""The Giant of the Pine: he is four metres tall, made of cardboard, and underneath there is a baker. He dances along the street with the giantess, who
is a postman. The small ones run before him and scream, and then they ask for it again.

Who plays, and why. Short tuba and cellos: his steps. Oboe: the shawm that always walks before the giants. Frame drum: the little drum that goes with
it. Plucked violas: those who run. Violins: paper streamers. Piano, horn and plucked basses: the whole square goes round."""

from bt.small import Small

HALL = 1.7
LOUDNESS = -20
ROUND = (53, 4)
WHY = "Somebody else gets under the skirt, and the giant goes on dancing. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, piece):
    k = Small(s, piece)
    k.start("violas_pizz")
    k.drum(0, 4, frame_drum_small="x.oo")
    k.duo("tuba_short", "violas_pizz", 4, 20, 0.42)
    k.drum(4, 20, frame_drum_small="x.oo")
    k.p("oboe", "r:1 p (d5:.5 > g4:.4) r:.1 | r:2 | r:2 | r:2 | r:1 (b4:.5 > g4:.4) r:.1", 11, level=0.22)
    k.level(4, 20, 1.08)
    k.duo("cellos_pizz basses_pizz", "violas_pizz", 20, 36, 0.42)
    k.pad("violins", 20, 36)
    k.pad("cellos", 28, 36)
    k.drum(20, 36, frame_drum_small="x.oo")
    k.level(20, 36, 0.95)
    k.tutti(36, 53, 0.64, last=2)
    k.drum(36, 51, frame_drum_small="x.oo", tambourine="..o.")
    k.close("violas_pizz", 53, "C G D7 G", 0.36, roll=False, bass=False)
    k.p("tuba_short", "p c3:1. r | g2:1. r | > d3:1. r | pp g2:1. r", 53, level=0.32)
    k.drum(53, 56, frame_drum_small="x.oo")
    k.done()
