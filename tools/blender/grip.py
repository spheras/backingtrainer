"""Where each finger goes: the hands that hold an instrument in three dimensions, worked out from the places they touch.

python tools/blender/grip.py PLAN.json MODEL.glb [--obj DIR]

In PLAN.json (that of `solid.py`), `grip` says for each hand what every finger presses, and where. A place is [x, y, z] on the instrument and, after them,
where the surface looks. The first one of a finger is where it waits. The hand, the arm and all the joints are looked for together, so that every
fingertip is on its place, lying on it, without any joint doing what it cannot do and without going into the tube. What is found goes to
PLAN.hands.json, which `solid.py` puts inside of the model: the app only has to turn each joint.

The left hand is the reflection of the right one: everything of it is written in the mirror (x is the other way round).
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R

HERE = Path(__file__).parent
HAND = HERE.parent.parent / "app/src/solid/hand.glb"
FINGERS = ("index", "middle", "ring", "little")
D = np.pi / 180


def glb(path):
    b = Path(path).read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    g, data = json.loads(b[20 : 20 + n]), b[28 + n :]

    def read(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        kind = {
            5120: np.int8,
            5121: np.uint8,
            5122: np.int16,
            5123: np.uint16,
            5125: np.uint32,
            5126: np.float32,
        }[a["componentType"]]
        wide = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        step = v.get("byteStride", wide * kind().nbytes) // kind().nbytes
        x = np.frombuffer(data, kind, a["count"] * step, v.get("byteOffset", 0)).reshape(-1, step)[:, :wide]
        return x / np.iinfo(kind).max if a.get("normalized") else x

    return g, read


G, READ = glb(HAND)
NODE = {n["name"]: n for n in G["nodes"]}
UP = {G["nodes"][k]["name"]: n["name"] for n in G["nodes"] for k in n.get("children", ())}
REST = {
    k: (R.from_quat(n["rotation"]).as_matrix(), np.array(n["translation"]))
    for k, n in NODE.items()
    if "rotation" in n
}
ORDER = [n["name"] for n in G["nodes"] if n["name"] in REST]

# Each angle of a hand, in degrees: the joint, about what, what is comfortable, how much of a change is felt, and between what it can be
ANGLES = []
for f in FINGERS:
    wide = {"index": 14, "middle": 8, "ring": 9, "little": 18}[f]
    ANGLES += [
        (f, 0, "z", 0, 8, -wide, wide),
        (f, 0, "x", 25, 30, -20, 80),
        (f, 1, "x", 42, 26, 4, 100),
        (f, 2, "x", 24, 14, 0, 60),
    ]
ANGLES += [
    ("thumb", 0, "z", 0, 14, -28, 28),
    ("thumb", 0, "y", 0, 14, -35, 35),
    ("thumb", 0, "x", 5, 16, -25, 40),
    ("thumb", 1, "x", 5, 12, -10, 30),
    ("thumb", 2, "x", 12, 18, -8, 50),
    ("thumb", 3, "x", 14, 18, -18, 60),
]
MANY = len(ANGLES)
REACH = {f: [i for i, a in enumerate(ANGLES) if a[0] == f] for f in (*FINGERS, "thumb")}


def turned(axis, a):
    c, s = np.cos(a), np.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def stand(place, turn, angles, size):
    """Where each joint is: its axes and its place on the instrument"""
    own = {}
    for (f, i, axis, *_), a in zip(ANGLES, angles, strict=True):
        own[f"{f}{i}"] = own.get(f"{f}{i}", np.eye(3)) @ turned(axis, a * D)
    base = R.from_rotvec(turn).as_matrix()
    at = {"palm": (base, place)}
    for name in ORDER[1:]:
        r, t = REST[name]
        ur, ut = at[UP[name]]
        at[name] = (ur @ r @ own.get(name, np.eye(3)), ut + ur @ t * size)
    return at


def last(f):
    return "thumb3" if f == "thumb" else f + "2"


def tip(at, f, size):
    r, t = at[last(f)]
    return t + r @ np.array(NODE[last(f)]["extras"]["pad"]) * size, r[:, 2]


TUBES = [(0, 0, 18), (-2, 13, 17)]  # what there is all along a flute: the tube, and its keys on it


def inside(at, size, tubes, fingers):
    """How far into the instrument each thing goes"""
    out = []
    for f in fingers:
        n = 4 if f == "thumb" else 3
        for i in range(n):
            r, t = at[f"{f}{i}"]
            e = NODE[f"{f}{i}"]["extras"]
            # The fingertip is what touches: it is let off
            for part in (0.1, 0.5, 0.9) if i < n - 1 else (0.0, 0.25):
                p = t + r[:, 1] * e["long"] * size * part
                for y, z, wide in tubes:
                    out.append(max(0, wide + e["thick"] * size * 0.92 - np.hypot(p[1] - y, p[2] - z)))
    r, t = at["palm"]
    for p in ((60, -120, 0), (0, -120, 0), (-60, -110, 0), (50, -60, -20), (0, -50, -10), (-40, -40, -10)):
        q = t + r @ np.array(p) * size
        out += [max(0, wide + 45 * size - np.hypot(q[1] - y, q[2] - z)) for y, z, wide in tubes]
    return out


def strain(angles, which=range(MANY)):
    out = []
    for i in which:
        _, _, _, mid, soft, low, high = ANGLES[i]
        a = angles[i]
        out += [0.9 * (a - mid) / soft, 0.6 * max(0, a - high, low - a)]
    # The last two joints of a finger close together
    for f in FINGERS:
        if REACH[f][0] in which:
            out.append(0.12 * (angles[REACH[f][3]] - 0.55 * angles[REACH[f][2]]))
    return out


def reached(at, f, place, look, size, lying=5.0, near=1.0):
    p, out = tip(at, f, size)
    return [*((p - place) * near), *(np.cross(out, -look) * lying), max(0, 0.6 - out @ -look) * lying * 2]


def solve(hand, size, tubes):
    first = {f: (np.array(w[0][:3], float), unit(w[0][3:])) for f, w in hand["fingers"].items()}
    lean = [(np.array(p, float), np.array(q, float), w) for p, q, w in hand.get("leans", ())]
    arm = unit(hand["arm"])

    def cost(x):
        place, turn, angles = x[:3] * 100, x[3:6], x[6:]
        at = stand(place, turn, angles, size)
        out = strain(angles) + [1.2 * v for v in inside(at, size, tubes, first)]
        for f, (p, look) in first.items():
            out += reached(at, f, p, look, size)
        r, t = at["palm"]
        out += list(4.0 * (r[:, 1] - arm))  # where the arm goes
        for p, q, w in lean:  # a point of the hand on a point of the instrument
            out += list(w * (at["index0"][1] + at["index0"][0] @ p * size - q))
        return np.array(out)

    best = None
    for tilt in hand.get("tries", [0, 25, -25, 50]):
        side = np.array([hand["thumbs"], 0, 0], float)
        y = arm - side * (arm @ side)
        y = unit(y)
        z = np.cross(side, y)
        base = R.from_rotvec(side * tilt * D).as_matrix() @ np.column_stack([side, y, z])
        mid = np.mean([p for f, (p, _) in first.items() if f != "thumb"], 0)
        place = mid + base @ np.array([0, 380, 60]) * size
        x = np.concatenate([place / 100, R.from_matrix(base).as_rotvec(), [a[3] for a in ANGLES]])
        r = least_squares(cost, x, method="trf", max_nfev=120, x_scale="jac")
        print("   try", tilt, round(r.cost, 2))
        if best is None or r.cost < best.cost:
            best = r
    x = best.x
    place, turn, angles = x[:3] * 100, x[3:6], x[6:]
    say = {}
    out = {"at": place, "turn": turn, "angles": angles}
    at = stand(place, turn, angles, size)
    for f, (p, _) in first.items():
        say[f] = round(float(np.linalg.norm(tip(at, f, size)[0] - p)), 1)
    print("  away from its place:", say, "into the tube:", round(max(inside(at, size, tubes, first)), 1))
    print("  angles:", {f: [round(angles[i]) for i in REACH[f]] for f in REACH})
    # Each finger by itself, on everything it presses, and up in the air
    poses = {}
    for f, places in hand["fingers"].items():
        which, poses[f] = REACH[f], {}
        free = 0 if f == "thumb" and hand.get("holds") else hand.get("lift", 13)
        todo = {
            name: (np.array(p[:3], float), unit(p[3:]))
            for name, p in zip(places_names(hand, f), places, strict=True)
        }
        p, look = first[f]
        todo["up"] = (p + look * free, look)
        for name, (p, look) in todo.items():

            def one(a, p=p, look=look, which=which, f=f, name=name):
                every = angles.copy()
                every[which] = a
                at = stand(place, turn, every, size)
                near = [0.12 * (u - v) for u, v in zip(a, angles[which], strict=True)] if name == "up" else []
                return np.array(
                    [0.35 * v for v in strain(every, which)]
                    + reached(at, f, p, look, size, 2.0 if name == "up" else 4.0)
                    + near
                )

            r = least_squares(one, angles[which], max_nfev=200)
            every = angles.copy()
            every[which] = r.x
            d = np.linalg.norm(tip(stand(place, turn, every, size), f, size)[0] - p)
            poses[f][name] = [round(float(v), 1) for v in r.x]
            print(f"    {f:7}{name:5} {d:5.1f} away", poses[f][name])
    out["poses"] = poses
    return out


def places_names(hand, f):
    return hand["names"][f]


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def skinned(place, turn, angles, size):
    """The points of the hand in that position, to look at it"""
    at = stand(place, turn, angles, size)
    a = G["meshes"][0]["primitives"][0]
    p, j, w = (READ(a["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
    bind = READ(G["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    p = np.column_stack([p[:, :3], np.ones(len(p))])
    out = np.zeros((len(p), 3))
    for k, name in enumerate(ORDER):
        r, t = at[name]
        q = (p @ bind[k].T)[:, :3] * size @ r.T + t
        out += q * (w * (j == k)).sum(1)[:, None]
    return out, READ(a["indices"]).reshape(-1, 3)


def main(plan, _model, *more):
    path = Path(plan)
    plan = json.loads(path.read_text("utf-8"))
    grip = plan["grip"]
    size, tubes = grip["size"], grip.get("tubes", TUBES)
    found = {"size": size}
    for side in ("left", "right"):
        if side not in grip:
            continue
        print(side)
        h = json.loads(json.dumps(grip[side]))
        h["names"] = {f: list(w) for f, w in h["fingers"].items()}
        h["fingers"] = {f: list(w.values()) for f, w in h["fingers"].items()}
        h["thumbs"] = 1 if side == "left" else -1
        if side == "left":  # in the mirror
            for w in h["fingers"].values():
                for p in w:
                    p[0], p[3] = -p[0], -p[3]
            h["arm"][0] *= -1
            for x in h.get("leans", ()):
                x[1][0] *= -1
        r = solve(h, size, tubes)
        q = R.from_rotvec(r["turn"]).as_quat()
        found[side] = {
            "at": [round(float(v), 2) for v in r["at"]],
            "turn": [round(float(v), 5) for v in q],
            "fingers": r["poses"],
        }
        if more:
            for name, choose in (("on", 0), ("up", -1)):
                every = r["angles"].copy()
                for f, poses in r["poses"].items():
                    every[REACH[f]] = poses[list(poses)[choose]]
                p, t = skinned(r["at"], r["turn"], every, size)
                if side == "left":
                    p, t = p * [-1, 1, 1], t[:, ::-1]
                lines = [f"v {a:.2f} {b:.2f} {c:.2f}" for a, b, c in p] + [
                    f"f {a} {b} {c}" for a, b, c in t + 1
                ]
                (Path(more[1]) / f"{side}-{name}.obj").write_text("\n".join(lines))
    path.with_suffix(".hands.json").write_text(
        json.dumps(found, separators=(", ", ": ")) + "\n", "utf-8", newline="\n"
    )


main(*sys.argv[1:])
