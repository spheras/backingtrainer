"""Pictures of hands for a lesson, on their own or on the instrument, made with the 3D hand of the app: they are not drawn, nor is a drawing deformed.

blender -b -Y --factory-startup -P tools/blender/pose.py -- OUT.webp [what is wanted]

On the instrument of a teacher, whose model.glb knows how it is held and how each finger bends for each part (`grip.py`):

  --teacher FOLDER       where its teacher.json and its model.glb are
  --note A5              the usual position of that note, as it sounds; or --press t,1,2: those parts of the board
  --rest c4,d4,e4,f4,g4  on a keyboard, where the fingers rest, from the thumb ("-": in the air), with --hand left or right
  --view front           as in the drawing (from above, a keyboard); `behind`, from the other side; `mine`, as whoever plays sees it
  --near left            only one of the hands
  --whole                all of the instrument, and not only as far as the hands go
  --bare                 the hands without the instrument

A hand on its own, --hand left or right:

  --shape open           or `flat`, `round` (as if it held a ball), `fist`, `five` (on five keys in a row)
  --spread 1.2           how open: in `five`, the keys that there are from one finger to the next
  --down 1,3             in `five`, the fingers that are down: the others are lifted (--lift, in millimetres)
  --view above           or `side` (from the thumb), `tips` (from the front), `palm`, `mine`

And for all of them:

  --mark                 the fingers that press, and what they press, in the colours of the app: amber the left hand, coral the right one
  --turn OVER ROUND      turned some degrees more
  --width 600 --high 700 --most 60   the most that it may take, in pixels and in KB (a teacher's picture: 1600 pixels and 250 KB)
  --samples 48           with 10 it is quicker, to see whether it is what one wanted

For instance:

  ... pose.py -- lesson-first-note.webp --teacher ../tutti-flute/teacher --note B5 --mark
  ... pose.py -- lesson-left-hand.webp --teacher ../tutti-recorder/teacher --press t,1,2,3 --near left --mark
  ... pose.py -- lesson-middle-c.webp --teacher ../tutti-melodica/teacher --rest c4,d4,e4,f4,g4 --press e4 --mark
  ... pose.py -- lesson-round-hand.webp --hand right --shape round --view side

Look at each picture before using it: is it the right finger on the right key? It takes from a quarter of a minute to one minute.

Its skin is two pictures, app/src/assets/hand/skin-back.webp and skin-palm.webp, painted over this same hand laid open (LAID, MID and ZOOM, below). To
change it, paint other ones over them, without moving the outline, or say where they are: --skin FOLDER; --skin plain, for one colour.

`pose.py -- app/src/assets/hand/key-hand.webp --keys` makes the hand that lies over the drawn keys in the app (ui/KeyHand.vue), with its .json. Run it
again when the skin changes.
"""

import argparse
import functools
import json
import math
import re
import struct
import sys
import tempfile
import zlib
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
APP = HERE.parent.parent / "app/src"
LONG = ("index", "middle", "ring", "little")
FINGERS = ("thumb", *LONG)
D = math.pi / 180


# ── Files ──
class Glb:
    """A binary glTF: its nodes, and its numbers"""

    KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def __init__(self, path):
        b = Path(path).read_bytes()
        n = struct.unpack_from("<I", b, 12)[0]
        self.g, self.data = json.loads(b[20 : 20 + n]), b[28 + n :]
        self.nodes = self.g["nodes"]

    def read(self, i):
        a = self.g["accessors"][i]
        v = self.g["bufferViews"][a["bufferView"]]
        kind, wide = self.KIND[a["componentType"]], self.WIDE[a["type"]]
        step = v.get("byteStride", wide * kind().nbytes) // kind().nbytes
        x = np.frombuffer(self.data, kind, a["count"] * step, v.get("byteOffset", 0)).reshape(-1, step)
        x = x[:, :wide]
        return x / np.iinfo(kind).max if a.get("normalized") else x


def of_quat(q):
    x, y, z, w = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def about(axis, a):
    c, s = math.cos(a), math.sin(a)
    return np.array(
        {
            "x": [[1, 0, 0], [0, c, -s], [0, s, c]],
            "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
            "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]],
        }[axis]
    )


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def soft(x, low, high):
    x = np.clip((x - low) / (high - low), 0, 1)
    return x * x * (3 - 2 * x)


# ── The hand ──
# What each number of a pose turns, as in grip.py: which joint of the finger, and about what
TURNS = dict.fromkeys(LONG, ((0, "z"), (0, "x"), (1, "x"), (2, "x")))
TURNS["thumb"] = ((0, "z"), (0, "y"), (0, "x"), (1, "x"), (2, "x"), (3, "x"))


class Hand:
    """The right hand of the app (hand.py): its joints, its points, and what it looks like in a pose"""

    def __init__(self):
        self.file = f = Glb(APP / "solid/hand.glb")
        self.joints = [f.nodes[i] for i in f.g["skins"][0]["joints"]]
        self.names = [j["name"] for j in self.joints]
        self.up = {}
        for j in self.joints:
            for k in j.get("children", ()):
                self.up[f.nodes[k].get("name")] = j["name"]
        a = f.g["meshes"][0]["primitives"][0]
        put = {k: f.read(v) for k, v in a["attributes"].items()}
        self.bind = f.read(f.g["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        scale = np.linalg.norm(self.bind[0][:3, 0])
        self.points = put["POSITION"][:, :3] * scale
        self.normals = put["NORMAL"][:, :3]
        self.shade = put["COLOR_0"][:, 0]
        self.faces = f.read(a["indices"]).reshape(-1, 3).astype(int)
        self.weight = np.zeros((len(self.points), len(self.names)))
        for k in range(4):
            np.add.at(
                self.weight, (np.arange(len(self.points)), put["JOINTS_0"][:, k]), put["WEIGHTS_0"][:, k]
            )
        self.bind = self.bind @ np.diag([1 / scale] * 3 + [1])
        self.rest = self.stand({})

    def stand(self, pose, place=(0, 0, 0), turn=None, size=1.0):
        """Where each joint is: {name: (axes, place)}. `pose`: finger -> its angles, in degrees"""
        at = {"palm": (np.eye(3) if turn is None else turn, np.asarray(place, float))}
        for j in self.joints[1:]:
            name = j["name"]
            r, t = at[self.up[name]]
            m = r @ of_quat(j["rotation"])
            f, i = name[:-1], int(name[-1])
            for (k, axis), a in zip(TURNS[f], pose.get(f, ()), strict=False):
                if k == i:
                    m = m @ about(axis, a * D)
            at[name] = (m, t + r @ np.array(j["translation"]) * size)
        return at

    def extra(self, name):
        return self.joints[self.names.index(name)]["extras"]

    def tip(self, at, f):
        """The pad of a finger, and where it looks"""
        name = "thumb3" if f == "thumb" else f + "2"
        r, t = at[name]
        size = np.linalg.norm(at["index1"][1] - at["index0"][1]) / self.extra("index0")["long"]
        return t + r @ np.array(self.extra(name)["pad"]) * size, r[:, 2]

    def skinned(self, at, size=1.0):
        """Its points in that pose"""
        p = np.column_stack([self.points, np.ones(len(self.points))])
        out = np.zeros((len(p), 3))
        for k, name in enumerate(self.names):
            r, t = at[name]
            out += ((p @ self.bind[k].T)[:, :3] * size @ r.T + t) * self.weight[:, k][:, None]
        return out


HAND = Hand()


# ── Its skin: two pictures of the hand laid open, its back seen from above and its palm from below ──
# They are painted over a guide, which is this same hand in this pose and in this frame, so that each point of the hand finds its own in them: whoever
# paints other ones has to keep the outline, the fingers and the frame of these. In the pixels of the guide, whatever the size of the file
SKIN = APP / "assets/hand"  # skin-back.webp and skin-palm.webp
PAGE = (1536, 2048)
MID, ZOOM = (-34.0, 283.0), 2.24  # what is in the middle of it, and pixels for each unit of the hand
LAID = {
    "thumb": (10, 36, -22, -2, 2, 4),
    "index": (-8, 0, 6, 4),
    "middle": (-1, 0, 6, 4),
    "ring": (9, 0, 6, 4),
    "little": (18, 1, 6, 4),
}
FLAT = np.diag([-1.0, -1.0, 1.0])  # the hand of the file, with its fingers up the page
NAIL = {
    "thumb": 50,
    "index": 58,
    "middle": 57,
    "ring": 55,
    "little": 43,
}  # how long it is, in the units of the hand


def loaded(path):
    """A picture as numbers, from the top: height, width, 4"""
    i = bpy.data.images.load(str(path))
    i.colorspace_settings.name = "Non-Color"  # as it is written, without touching it
    a = np.empty(len(i.pixels), np.float32)
    i.pixels.foreach_get(a)
    a = a.reshape(i.size[1], i.size[0], 4)[::-1].copy()
    bpy.data.images.remove(i)
    return a


def blurred(a, n):
    """Softened, over some n pixels"""
    many = a.reshape(*a.shape[:2], -1)
    high, wide = a.shape[:2]
    y, x = np.fft.fftfreq(high)[:, None], np.fft.rfftfreq(wide)[None]
    w = np.exp(-2 * (math.pi * n / 2) ** 2 * (x * x + y * y))
    out = [np.fft.irfft2(np.fft.rfft2(many[..., i]) * w, (high, wide)) for i in range(many.shape[2])]
    return np.stack(out, 2).reshape(a.shape)


def whole(path):
    """A picture without its outline nor its paper: the colour that is beside them goes on beyond. It takes a while, so it is kept"""
    kept = (
        Path(tempfile.gettempdir())
        / "tutti-pose"
        / f"{Path(path).stem}-{zlib.crc32(Path(path).read_bytes() + repr(LAID).encode())}.npy"
    )
    if not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        np.save(kept, np.round(cleaned(path) * 255).astype(np.uint8))
    return np.load(kept) / np.float32(255)


def cleaned(path):
    a = loaded(path)
    rgb = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]
    n = max(2, round(a.shape[1] / 1536 * 12))
    p = laid()
    # What is inside of the hand is known: it is where it was in the guide
    zoom = a.shape[1] / PAGE[0]
    mask = np.zeros(a.shape[:2], bool)
    side = 1 if "back" in Path(path).name else -1
    x, y = (
        (PAGE[0] / 2 + side * (p[:, 0] - MID[0]) * ZOOM) * zoom,
        (PAGE[1] / 2 - (p[:, 1] - MID[1]) * ZOOM) * zoom,
    )
    for t in HAND.faces:
        X, Y = x[t], y[t]
        x0, x1, y0, y1 = int(X.min()), int(X.max()) + 2, int(Y.min()), int(Y.max()) + 2
        gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        d = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
        if abs(d) < 1e-9:
            continue
        u = ((gx - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (gy - Y[0])) / d
        v = ((X[1] - X[0]) * (gy - Y[0]) - (gx - X[0]) * (Y[1] - Y[0])) / d
        ok = (u > -0.1) & (v > -0.1) & (u + v < 1.1)
        ok &= (gx >= 0) & (gx < mask.shape[1]) & (gy >= 0) & (gy < mask.shape[0])
        mask[gy[ok], gx[ok]] = True
    sure = (blurred(mask.astype(np.float32), n) > 0.985).astype(np.float32)
    out, left = rgb * sure[..., None], sure < 0.5
    known = out.copy()
    for k in (n, 3 * n, 8 * n):
        w = blurred(sure, k)
        now = left & (w > 0.03)
        out[now] = (blurred(known, k) / np.maximum(w, 1e-6)[..., None])[now]
        left &= ~now
    out[left] = rgb[sure > 0.5].mean(0)
    return np.clip(out, 0, 1)


def laid():
    return HAND.skinned(HAND.stand(LAID, turn=FLAT))


@functools.lru_cache
def painted(folder):
    """Both pictures, and for each point of the hand, where it is in each of them, and how much it looks up"""
    p = laid()
    n = np.zeros_like(p)
    f = HAND.faces
    c = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], c)
    # The same point of the hand may be there twice, with two normals
    _, one = np.unique(np.round(p, 2), axis=0, return_inverse=True)
    m = np.zeros((one.max() + 1, 3))
    np.add.at(m, one.ravel(), n)
    n = m[one.ravel()]
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    # The edge of a drawing is its outline: what is there takes its colour from a little further in
    q = p[:, :2] - n[:, :2] * (7 * (1 - np.abs(n[:, 2])) ** 2)[:, None]
    out = []
    for name, side in (("back", 1), ("palm", -1)):
        found = [x for x in (Path(folder) / f"skin-{name}{e}" for e in (".webp", ".png")) if x.exists()]
        if not found:
            sys.exit(f"there is no skin-{name}.webp in {folder}")
        uv = np.column_stack(
            [
                0.5 + side * (q[:, 0] - MID[0]) * ZOOM / PAGE[0],
                0.5 + (q[:, 1] - MID[1]) * ZOOM / PAGE[1],
                q[:, 0] * 0,
            ]
        )
        out.append((whole(found[0]), uv))
    return out, n[:, 2]


# ── The picture ──
S = bpy.context.scene


def linear(c):
    if isinstance(c, str):
        c = [int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.asarray(c, float)
    return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


INK = "#4a2c1a"
AMBER, CORAL = "#ffb02e", "#ff7a59"
PLAIN = "#eebd9b"  # the skin where the drawing does not reach


class Nodes:
    """A material, written as a sum"""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()

    def __call__(self, kind, *ins, out=0, **props):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for i, v in enumerate(ins):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[out]

    def math(self, op, *ins):
        return self("Math", *ins, operation=op)

    def color(self, c):
        return self("RGB") if c is None else self._rgb(c)

    def _rgb(self, c):
        o = self("RGB")
        o.default_value = (*linear(c), 1)
        return o

    def mix(self, fac, a, b, how="MIX"):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", how
        for i, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[2]

    def ramp(self, x, low, high):
        return self("MapRange", x, low, high, 0.0, 1.0, interpolation_type="SMOOTHSTEP")

    def attribute(self, name, out=2):
        return self("Attribute", attribute_name=name, out=out)

    def end(self, shader):
        o = self.t.nodes.new("ShaderNodeOutputMaterial")
        self.t.links.new(shader, o.inputs[0])
        return self.m


def lit(n, base, dark, light, near):
    """A colour with soft shadows, as painted: `light`, from where it comes; `near`, how far what shades it may be"""
    normal = n("NewGeometry", out=1)
    dot = n("VectorMath", normal, tuple(light), operation="DOT_PRODUCT", out=1)
    base = n.mix(1.0, base, n.mix(n.ramp(dot, -0.55, 0.62), (*dark, 1), (1, 1, 1, 1)), "MULTIPLY")
    shut = n("AmbientOcclusion", None, near, out=1, samples=6, only_local=True)
    base = n.mix(1.0, base, n.mix(n.ramp(shut, 0.12, 0.9), (0.5, 0.29, 0.21, 1), (1, 1, 1, 1)), "MULTIPLY")
    return n.mix(n.math("MULTIPLY", n.ramp(dot, 0.72, 1.0), 0.13), base, (1, 1, 1, 1))


def flat(n, color):
    """What is seen is that colour and no other; what is only reflected or lit by it, as a plain thing"""
    ray = n("LightPath", out=0)
    seen = n("Emission", color, 1.0)
    other = n("BsdfDiffuse", color)
    return n.end(n("MixShader", ray, other, seen))


def skin(light, near, pictures, tint):
    n = Nodes("skin")
    if pictures:
        a, b = (
            n("TexImage", n.attribute(k, 1), image=i, extension="EXTEND", interpolation="Cubic")
            for k, i in zip(("above", "below"), pictures, strict=True)
        )
        base = n.mix(n.ramp(n.attribute("back"), -0.22, 0.12), b, a)
    else:
        base = n.mix(n.attribute("back"), (*linear(PLAIN), 1), (*linear(PLAIN), 1))
    base = n.mix(n.math("MULTIPLY", n.attribute("glow"), 0.86), base, (*linear(tint), 1))
    return flat(n, lit(n, base, (0.66, 0.4, 0.3), light, near))


def cloth(light, near, color):
    n = Nodes("cloth")
    return flat(n, lit(n, (*linear(color), 1), (0.62, 0.42, 0.38), light, near))


def ink():
    """Only the far side of a shell round the thing: what is seen of it is its outline"""
    n = Nodes("ink")
    back = n("NewGeometry", out=6)
    s = n("MixShader", n("LightPath", out=0), n("BsdfTransparent"), n("Emission", (*linear(INK), 1), 1.0))
    return n.end(n("MixShader", back, s, n("BsdfTransparent")))


def shown():
    """How much is seen of each point, as a grey: for what is only a piece of a hand"""
    n = Nodes("shown")
    s = n("Emission", n.attribute("solid", 0), 1.0)
    return n.end(n("MixShader", n("NewGeometry", out=6), s, n("BsdfTransparent")))


def mesh(name, points, faces, material, **more):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(points).tolist(), [], np.asarray(faces).tolist())
    m.shade_smooth()
    for k, v in more.items():
        v = np.asarray(v, np.float32)
        a = m.attributes.new(k, "FLOAT" if v.ndim == 1 else "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("value" if v.ndim == 1 else "vector", v.ravel())
    m.materials.append(material)
    o = bpy.data.objects.new(name, m)
    S.collection.objects.link(o)
    return o


def shell(name, points, faces, wide, material, solid=None):
    """The outline of a thing"""
    points, faces = np.asarray(points, float), np.asarray(faces)
    # Points in the same place are one, or the shell would open there
    _, one, back = np.unique(np.round(points, 3), axis=0, return_index=True, return_inverse=True)
    f = back.ravel()[faces]
    normal = np.zeros((len(one), 3))
    p = points[one]
    n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(normal, f[:, k], n)
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    # A hand does not draw a line always of the same width
    way = 1 + 0.28 * np.sin(p[:, 0] / wide / 13) * np.sin(p[:, 1] / wide / 17 + 1)
    solid = np.ones(len(one)) if solid is None else np.asarray(solid)[one]
    return mesh(name, p + normal * (wide * way)[:, None], f[:, ::-1], material, solid=solid)


# ── Where the joints go ──
# What is comfortable for each number, and how much of a change is felt
EASY = dict.fromkeys(LONG, ((0, 9), (22, 18), (32, 20), (16, 8)))
EASY["thumb"] = ((0, 30), (0, 30), (0, 30), (0, 10), (0, 10), (2, 10))
LEAST = dict.fromkeys(LONG, (-20, -25, 2, 0)) | {"thumb": (-45, -45, -30, -10, -10, -15)}
MOST = dict.fromkeys(LONG, (20, 80, 100, 60)) | {"thumb": (45, 45, 45, 40, 50, 60)}


def least(cost, x, rounds=40):
    """The numbers that cost least (Levenberg and Marquardt)"""
    r, soft_ = cost(x), 1e-2
    for _ in range(rounds):
        J = np.empty((len(r), len(x)))
        for i in range(len(x)):
            y = x.copy()
            y[i] += 1e-4
            J[:, i] = (cost(y) - r) / 1e-4
        A, g = J.T @ J, J.T @ r
        for _ in range(8):
            step = np.linalg.solve(A + soft_ * np.diag(np.diag(A) + 1e-6), -g)
            now = cost(x + step)
            if now @ now < r @ r:
                break
            soft_ *= 4
        else:
            return x
        done = r @ r - now @ now < 1e-6 * (r @ r)
        x, r, soft_ = x + step, now, soft_ / 5
        if done:
            break
    return x


def of_turn(v):
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    x, y, z = v / a
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def split(x):
    out, i = {}, 0
    for f in FINGERS:
        out[f] = x[i : i + len(EASY[f])] * 60
        i += len(EASY[f])
    return out


def strain(pose):
    return [
        v
        for f in FINGERS
        for a, (mid, much), lo, hi in zip(pose[f], EASY[f], LEAST[f], MOST[f], strict=True)
        for v in ((a - mid) / much, 0.6 * max(0, a - hi, lo - a))
    ]


def reach(tips, size, up=None, flat=8.0, lean=0.0):
    """A right hand on a table or on keys that lie in the plane of x and y, with the player down the page: `tips`, finger -> [x, y, z]. `up`, how much each
    finger is lifted. -> (its pose, where its palm is, how it is turned)"""
    tips = {f: np.array(p, float) for f, p in tips.items() if p is not None}
    base = np.diag([-1.0, -1.0, 1.0])  # the fingers go up the page
    base = of_turn(np.array([-flat * D, 0, 0])) @ of_turn(np.array([0, 0, lean * D])) @ base
    mid = np.mean([p for f, p in tips.items() if f != "thumb"] or list(tips.values()), 0)

    def of(x):
        return split(x[6:]), x[:3] * 100, of_turn(x[3:6]) @ base

    def cost(x, goal=tips):
        pose, place, turn = of(x)
        at = HAND.stand(pose, place, turn, size)
        out = [v * 0.8 for v in strain(pose)]
        out += list(x[3:6] * (9, 9, 7))
        for f, p in goal.items():
            q, look = HAND.tip(at, f)
            out += list((q - p) / size * 0.35)
            want = unit((0.75, 0.1, -0.65)) if f == "thumb" else unit((0, -0.55, -0.83))
            out += list((look - want) * (1.0 if f == "thumb" else 3.0))
        return np.array(out)

    first = np.concatenate(
        [
            (mid + np.array([0, -590, 110]) * size) / 100,
            [0, 0, 0],
            *([a[0] / 60 for a in EASY[f]] for f in FINGERS),
        ]
    )
    x = least(cost, first)
    if up:
        # Only that finger moves: the hand stays
        goal = {f: p + np.array([0, 0, up.get(f, 0)]) for f, p in tips.items()}
        i = 6
        for f in FINGERS:
            n = len(EASY[f])
            if f in goal and up.get(f):

                def one(y, i=i, n=n, f=f):
                    z = x.copy()
                    z[i : i + n] = y
                    return np.concatenate([cost(z, {f: goal[f]}), (y - x[i : i + n]) * 3])

                x[i : i + n] = least(one, x[i : i + n])
            i += n
    pose, place, turn = of(x)
    at = HAND.stand(pose, place, turn, size)
    for f, p in tips.items():
        far = np.linalg.norm(HAND.tip(at, f)[0] - p - [0, 0, (up or {}).get(f, 0)]) / size
        if far > 12:
            print(f"  {f}: it does not quite reach, {far * 0.26:.0f} mm away")
    return pose, place, turn


SHAPES = {
    # finger -> its angles
    "open": {
        "thumb": (-14, 10, -14, -4, -4, -4),
        "index": (-9, -4, 3, 2),
        "middle": (0, -4, 3, 2),
        "ring": (8, -4, 3, 2),
        "little": (17, -4, 3, 2),
    },
    "flat": {"thumb": (10, 0, 8, 0, 0, 0)} | dict.fromkeys(LONG, (0, 0, 2, 0)),
    "round": {
        "thumb": (0, 4, 8, 6, 12, 18),
        "index": (-3, 24, 40, 24),
        "middle": (0, 27, 42, 24),
        "ring": (3, 28, 41, 24),
        "little": (8, 26, 36, 22),
    },
    "fist": {"thumb": (10, 10, 38, 22, 28, 30)} | dict.fromkeys(LONG, (0, 78, 98, 58)),
}


# ── What is seen ──
class Scene:
    def __init__(self, a):
        for o in list(S.objects):
            bpy.data.objects.remove(o)
        self.a, self.focus, self.every = a, [], []
        self.later, self.deep = [], False  # `deep`: seen from above, over keys

    def hand(self, side, points, size, on=(), only=None):
        """A hand by its points, those of the right one or its reflection. `on`: the fingers that are marked. `only`: what is seen of it, point by point"""
        self.later.append(("hand", side, points, size, on, only))
        self.focus.append(points)
        self.every.append(points)

    def cuff(self, side, points, faces, size):
        self.later.append(("cuff", side, points, faces, size))
        self.focus.append(points)
        self.every.append(points)

    def camera(self, back, up, eye=None, whole=False):
        """From where: `back`, towards the eye; `up`, what is up in the picture; `eye`, the place of the eye, if it is somewhere"""
        a = self.a
        back = unit(back)
        right = unit(np.cross(up, back))
        R = np.column_stack([right, np.cross(back, right), back])
        roll, yaw = a.turn
        R = R @ about("y", -yaw * D) @ about("x", roll * D)
        p = np.vstack(self.every if whole else self.focus)
        mid = (p.min(0) + p.max(0)) / 2
        far = np.linalg.norm(p.max(0) - p.min(0)) * (
            9 if self.deep else 2.6
        )  # from near, a hand hides its fingers
        if eye is None:
            eye = mid + R[:, 2] * far
        q = (p - eye) @ R
        q = q[q[:, 2] < -1]
        q = q[:, :2] / -q[:, 2:]
        low, high = q.min(0), q.max(0)
        rim = (high - low).max() * 0.02
        wide, tall = high - low + 2 * rim
        mid = (low + high) / 2
        r = S.render
        z = min(a.width / wide, a.high / tall)
        r.resolution_x, r.resolution_y = max(16, round(wide * z)), max(16, round(tall * z))
        c = bpy.data.cameras.new("eye")
        c.sensor_fit, c.sensor_width = "HORIZONTAL", 36
        c.lens = 36 / wide
        c.shift_x, c.shift_y = mid / wide
        c.clip_start, c.clip_end = 1, 1e5
        o = bpy.data.objects.new("eye", c)
        S.collection.objects.link(o)
        S.camera = o
        o.matrix_world = Matrix([[*R[i], eye[i]] for i in range(3)] + [[0, 0, 0, 1]])
        self.R, self.eye = R, eye
        self.light = R @ unit((-0.5, 0.55, 0.72))

    def build(self):
        """The hands, now that it is known from where the light comes"""
        a, light = self.a, self.light
        two, back = [], np.ones(len(HAND.points))
        where = {"above": np.zeros((len(back), 3)), "below": np.zeros((len(back), 3))}
        if a.skin != "plain":
            both, back = painted(str(a.skin or SKIN))
            for name, (rgb, uv) in zip(where, both, strict=True):
                i = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0])
                px = np.ones((*rgb.shape[:2], 4), np.float32)
                px[..., :3] = rgb
                i.pixels.foreach_set(px[::-1].ravel())
                i.pack()
                where[name] = uv
                two.append(i)
        line = ink()
        for kind, side, points, *more in self.later:
            tint = AMBER if side == "left" else CORAL
            if kind == "hand":
                size, on, only = more
                faces = HAND.faces if side == "right" else HAND.faces[:, ::-1]
                glow = np.zeros(len(points))
                for f in on:
                    k = HAND.names.index("thumb3" if f == "thumb" else f + "2")
                    glow = np.maximum(glow, soft(HAND.weight[:, k], 0.45, 1))
                    if self.deep:  # its tip is under it: the colour begins sooner
                        glow = np.maximum(glow, soft(HAND.weight[:, k - 1 : k + 1].sum(1), 0.3, 0.95))
                seen = np.ones(len(points)) if only is None else only
                faces = faces[seen[faces].max(1) > 0]
                m = skin(light, 45 * size, two, tint)
                mesh("hand", points, faces, m, **where, back=back, glow=glow, solid=seen)
                shell("ink", points, faces, 4.2 * size, line, seen)
            else:
                faces, size = more
                mesh("cuff", points, faces, cloth(light, 45 * size, tint))
                shell("ink", points, faces, 4.2 * size, line)

    def render(self, out, samples=None, view="Standard"):
        a, r = self.a, S.render
        r.engine = "CYCLES"
        S.cycles.samples = samples or a.samples
        S.cycles.use_denoising = True
        S.cycles.transparent_max_bounces = 64
        S.cycles.max_bounces = 4
        r.film_transparent = True
        S.view_settings.view_transform = view
        bpy.ops.render.render()
        save(out, a.most)


def save(out, most):
    """As WebP, as good as it can be within that weight"""
    i = S.render.image_settings
    i.file_format, i.color_mode = "PNG" if str(out).endswith(".png") else "WEBP", "RGBA"
    out = Path(out).resolve()
    for q in (90, 84, 78, 70, 62, 54, 46, 38):
        i.quality = q
        bpy.data.images["Render Result"].save_render(str(out))
        if out.stat().st_size <= most * 1000:
            break
    r = S.render
    print(f"written {out}: {r.resolution_x} x {r.resolution_y}, {out.stat().st_size / 1000:.0f} KB")


def cuff_of(at, size):
    """The end of the sleeve, where that hand is"""
    f = HAND.file
    n = next(n for n in f.nodes if n.get("name") == "cuff")
    a = f.g["meshes"][n["mesh"]]["primitives"][0]
    p = f.read(a["attributes"]["POSITION"])[:, :3] * n["scale"][0]
    r, t = at["palm"]
    return p * size @ r.T + t, f.read(a["indices"]).reshape(-1, 3).astype(int)


def put(scene, side, pose, place, turn, size, on=(), sleeve=True):
    """A hand in the scene; what is said of the left one is in the mirror"""
    at = HAND.stand(pose, place, turn, size)
    mirror = np.array([-1, 1, 1]) if side == "left" else np.ones(3)
    scene.hand(side, HAND.skinned(at, size) * mirror, size, on)
    if sleeve:
        p, f = cuff_of(at, size)
        scene.cuff(side, p * mirror, f if side == "right" else f[:, ::-1], size)


# ── The instrument ──
class Instrument:
    def __init__(self, folder):
        self.file = f = Glb(Path(folder) / "model.glb")
        self.card = json.loads((Path(folder) / "teacher.json").read_text("utf-8"))["instrument"]
        top = f.g["scenes"][0]
        self.more = top.get("extras", {})
        self.tops = {f.nodes[i]["name"]: f.nodes[i] for i in top["nodes"]}
        self.look = {p["id"]: p for p in self.card["board"]["parts"]}
        self.keys = any(p["look"] == "white" for p in self.look.values())

    def pressed(self, note):
        """The parts that are pressed in a note: its usual position"""
        m = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d)", note)
        midi = (
            int(note)
            if note.isdigit()
            else m
            and (
                {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[m[1].upper()]
                + {"#": 1, "b": -1, "": 0}[m[2]]
                + 12 * (int(m[3]) + 1)
            )
        )
        for p in self.card["positions"]:
            if midi in p["notes"]:
                return [*p["press"], *p.get("half", ())]
        sys.exit(f"no position for {note}: these are the notes that sound, as in positions of teacher.json")

    def turned(self, name, press):
        """Where a part is, with those pressed"""
        n = self.tops[name]
        r = of_quat(n.get("rotation", (0, 0, 0, 1)))
        e = n.get("extras", {})
        if e.get("turn") and (name in press or any(x in press for x in e.get("with", ()))):
            r = r @ about("x", e["turn"] * D)
        return r, np.array(n.get("translation", (0, 0, 0)), float)

    def pieces(self, press):
        """name, points, triangles, shadows, material"""
        f = self.file

        def walk(n, r, t):
            if "mesh" in n:
                for a in f.g["meshes"][n["mesh"]]["primitives"]:
                    p = f.read(a["attributes"]["POSITION"])[:, :3] * n.get("scale", (1, 1, 1))
                    c = (
                        f.read(a["attributes"]["COLOR_0"])[:, 0]
                        if "COLOR_0" in a["attributes"]
                        else np.ones(len(p))
                    )
                    N = f.read(a["attributes"]["NORMAL"])[:, :3]
                    i = f.read(a["indices"]).reshape(-1, 3).astype(int)
                    yield p @ r.T + t, i, c, N @ r.T, f.g["materials"][a["material"]]
            for k in n.get("children", ()):
                m = f.nodes[k]
                q = of_quat(m.get("rotation", (0, 0, 0, 1)))
                yield from walk(m, r @ q, t + r @ np.array(m.get("translation", (0, 0, 0)), float))

        for name, n in self.tops.items():
            for x in walk(n, *self.turned(name, press)):
                yield name, *x

    def show(self, scene, press, mark):
        """Puts it there. The hands are drawn; it is a thing with light on it, and with the same outline"""
        line, seen = ink(), []
        for name, p, i, c, N, m in self.pieces(press):
            n = self.tops[name]
            on = name in press
            if n.get("extras", {}).get("cover") and not (on and mark):
                continue
            k = Nodes(name)
            pbr = m["pbrMetallicRoughness"]
            base = np.array(pbr["baseColorFactor"][:3])
            metal, rough = pbr["metallicFactor"], pbr["roughnessFactor"]
            if on and mark:
                right = self.look[name].get("hand", scene.side) == "right"
                base, metal = linear(CORAL if right else AMBER), metal * 0.4
            tint = k.mix(1.0, (*base, 1), k.attribute("shade", 0), "MULTIPLY")
            b = k.t.nodes.new("ShaderNodeBsdfPrincipled")
            k.t.links.new(tint, b.inputs["Base Color"])
            b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, max(rough, 0.18)
            o = mesh(name, p, i, k.end(b.outputs[0]), shade=np.column_stack([c, c, c]))
            o.data.normals_split_custom_set_from_vertices(N.tolist())
            shell("ink", p, i, 1.0, line)
            seen.append(p)
        scene.every += seen
        scene.parts = {name: p for name, p, *_ in self.pieces(press)}

    def spot(self, part, thumb, press):
        """Where a finger touches a key: near its end, on it"""
        p = np.vstack([x for name, x, *_ in self.pieces([]) if name == part])
        low, high = p.min(0), p.max(0)
        black = self.look[part]["look"] == "black"
        x = (low[0] + high[0]) / 2
        y = low[1] + (high[1] - low[1]) * (0.26 if black else 0.12 if thumb else 0.35)
        every = [(q, i) for name, q, i, *_ in self.pieces(press) if name == part]
        z = max(
            h[0].z
            for q, i in every
            if (
                h := BVHTree.FromPolygons([Vector(v) for v in q], i.tolist()).ray_cast(
                    Vector((x, y, 999)), Vector((0, 0, -1))
                )
            )[0]
        )
        return np.array([x, y, z + 1.0])


def daylight(R):
    """What a bright thing reflects: a warm room, with a window behind whoever looks, high and at the left"""
    w = S.world or bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    n = Nodes.__new__(Nodes)
    n.t = w.node_tree
    n.t.nodes.clear()
    way = n("TexCoord", out=0)

    def to(v):
        return n("VectorMath", way, tuple(R @ unit(v)), operation="DOT_PRODUCT", out=1)

    c = n.mix(n.ramp(to((0, 1, 0.25)), -0.7, 0.6), (0.33, 0.27, 0.22, 1), (0.98, 0.94, 0.88, 1))
    c = n.mix(n.ramp(to((-0.45, 0.6, 0.65)), 0.72, 0.86), c, (3.2, 3.0, 2.8, 1))
    c = n.mix(n.ramp(to((0.7, -0.1, 0.7)), 0.9, 0.96), c, (1.5, 1.42, 1.32, 1))
    b = n("Background", c, 0.85)
    o = n.t.nodes.new("ShaderNodeOutputWorld")
    n.t.links.new(b, o.inputs[0])


def listed(text):
    return [x for x in re.split(r"[ ,]+", text or "") if x]


def with_instrument(a):
    it, scene = Instrument(a.teacher), Scene(a)
    press = it.pressed(a.note) if a.note else listed(a.press)
    if odd := [x for x in press if x not in it.look]:
        sys.exit(f"there is no part called {odd[0]}: {' '.join(p for p in it.look)}")
    scene.side = a.hand
    if it.keys:
        scene.deep = True
        rest = listed(a.rest)
        if not rest:
            sys.exit("on a keyboard, say where the fingers rest, from the thumb: --rest c4,d4,e4,f4,g4")
        rest = dict(zip(FINGERS, rest, strict=False))
        if odd := [x for x in rest.values() if x not in it.look and x != "-"]:
            sys.exit(f"there is no part called {odd[0]}")
        size, wide = a.size or 0.58, {}
        side = -1 if a.hand == "left" else 1
        for f, part in rest.items():
            if part in it.look:
                wide[f] = it.spot(part, f == "thumb", press) * (side, 1, 1)
        up = {f: 0 if rest[f] in press else 9 / 0.26 * size for f in wide}
        pose, place, turn = reach(wide, size, up)
        on = [f for f in wide if rest[f] in press] if a.mark else ()
        put(scene, a.hand, pose, place, turn, size, on)
        # The keys that are round them are seen whole
        near = np.vstack([p for name, p, *_ in it.pieces([]) if name in rest.values()])
        low, high = near.min(0), near.max(0)
        key = (high[0] - low[0]) / 5
        scene.focus.append(
            np.array([[low[0] - key * 1.5, low[1], high[2]], [high[0] + key * 1.5, high[1], high[2]]])
        )
    elif "hands" not in it.more:
        sys.exit("that model does not say how it is held: tools/blender/grip.py")
    else:
        h = it.more["hands"]
        for side in ("left", "right"):
            if side not in h or a.near not in (None, side):
                continue
            pose, on = {}, []
            for f, poses in h[side]["fingers"].items():
                part = next((p for p in press if p in poses), None)
                pose[f] = poses[part or ("hold" if "hold" in poses else "up")]
                if part and a.mark:
                    on.append(f)
            put(scene, side, pose, h[side]["at"], of_quat(h[side]["turn"]), h["size"], on)
    if not a.bare:
        it.show(scene, press, a.mark)
    view = it.more.get("view", {})
    under = view.get("under", 100) * D
    eye = None
    if a.view == "behind":
        # It turns about itself: the eye goes round it the other way
        back, up = about("x", under) @ [0, 0, 1], about("x", under) @ [0, 1, 0]
    elif a.view == "mine":
        x = min(
            p[:, 0].min()
            for n, p in getattr(scene, "parts", {"": np.array([[-300, 0, 0]])}).items()
            if n in it.look
        )
        eye, to = (np.array(v, float) for v in view.get("mine", [[x - 236, -230, 330], [x + 104, 0, 0]]))
        back, up = eye - to, [0, 1, 0] if "mine" in view else [0.5, 1, 0]
    else:
        back, up = [0, 0, 1], [0, 1, 0]
    scene.camera(back, up, eye, a.whole)
    scene.build()
    daylight(scene.R)
    scene.render(a.out)


def alone(a):
    scene = Scene(a)
    turn = np.diag([-1.0, -1.0, 1.0])
    down = [("thumb", *LONG)[int(x) - 1] if x.isdigit() else x for x in listed(a.down)]
    scene.deep = a.view in ("front", "above", "mine")
    if a.shape == "five":
        w = 22 / 0.26 * a.spread  # a key of a piano is some 22 mm wide, and a unit of the hand 0.26
        tips = {
            "thumb": (-2 * w, -95, 0),
            "index": (-w, 0, 0),
            "middle": (0, 12, 0),
            "ring": (w, 5, 0),
            "little": (2 * w, -26, 0),
        }
        up = {f: 0 if f in down else a.lift / 0.26 for f in FINGERS} if down else None
        pose, place, turn = reach(tips, 1.0, up)
    else:
        pose, place = {f: list(v) for f, v in SHAPES[a.shape].items()}, (0, 0, 0)
        for f in LONG:
            pose[f][0] *= a.spread
    put(scene, a.hand, pose, place, turn, 1.0, down if a.mark else ())
    x = 1 if a.hand == "right" else -1
    ways = {
        "above": ((0, 0, 1), (0, 1, 0)),
        "mine": ((0, -0.4, 0.92), (0, 1, 0.3)),
        "side": ((-x, 0.12, 0.22), (0, 0, 1)),
        "tips": ((0, 1, 0.3), (0, 0, 1)),
        "palm": ((0, 0, -1), (0, 1, 0)),
    }
    scene.camera(*ways[a.view if a.view in ways else "above"])
    scene.build()
    scene.render(a.out)


# ── The hand that lies over the drawn keys of the app (ui/KeyHand.vue) ──
KEY = 44  # how wide a white key is there; everything else is in the same units, from the middle of the key of the middle finger and from the top of the keys
SCALE = 0.56  # of the hand on them
TALL = {
    "thumb": 157,
    "index": 118,
    "middle": 114,
    "ring": 117,
    "little": 126,
}  # how far down each finger rests on a white key of 170
DARK = 88  # and on a black one, of 104
PIXELS = 2.4  # for each unit


def over_keys(a):
    """One picture with the pieces of a right hand: its back with the thumb, more and less open; and each finger on a white key and on a black one. Each piece can be turned about where
    it is born; what is told beside them is where each thing is"""

    def tips(**other):
        t = {f: ((i - 2) * KEY, -TALL[f], 0) for i, f in enumerate(FINGERS)}
        t["thumb"] = (
            -2 * KEY + 10,
            -TALL["thumb"],
            0,
        )  # it lies on its side: what is seen of it is beside what touches
        return t | other

    white = reach(tips(), SCALE)
    _, place, turn = white
    x = HAND.skinned(HAND.stand(*white, SCALE), SCALE)
    poses = {}
    # The palm stays where it was, and only the fingers look for other keys
    for f in LONG:
        poses[f] = white[0]
        poses[f + "-in"] = alter(white, f, (tips()[f][0], -DARK, 12), SCALE)
    # The thumb is not one finger more: it comes from the wrist, opens, and goes back towards the others, in an arch. On the next key, on some of a
    # key more, and on one and a half: of one piece with the back, for between them there would be a seam
    for n, more in enumerate((0, 0.6, 1.3)):
        poses[f"open-{n}"] = alter(white, "thumb", (-(2 + more) * KEY + 6, -TALL["thumb"] - 4, 0), SCALE, 18)
    rest = HAND.rest
    whose = {f: HAND.weight[:, [i for i, n in enumerate(HAND.names) if n[:-1] == f]].sum(1) for f in FINGERS}
    along = {f: (HAND.points - rest[f + "0"][1]) @ rest[f + "0"][0][:, 1] for f in LONG}
    seen = {f: soft(whose[f], 0.05, 0.5) * soft(along[f], -45, 5) for f in LONG}
    back = np.ones(len(x))
    for f in LONG:
        back = np.minimum(back, 1 - soft(whose[f], 0.3, 0.7) * soft(along[f], 8, 50))
    seen["open"] = back
    told, tiles = {}, []
    S.render.film_transparent = True
    for name, pose in poses.items():
        f = name.split("-")[0]
        scene = Scene(a)
        at = HAND.stand(pose, place, turn, SCALE)
        p = HAND.skinned(at, SCALE)
        only = seen[f]
        q = p[only > 0.02]
        low, high = q.min(0)[:2] - 3, q.max(0)[:2] + 3
        if f == "open":
            low[1] = -a.low
        scene.hand("right", p, SCALE, (), only)
        scene.light = unit((-0.5, 0.55, 0.72))
        scene.build()
        wide, tall = high - low
        c = bpy.data.cameras.new("eye")
        c.type, c.sensor_fit, c.ortho_scale, c.clip_end = "ORTHO", "HORIZONTAL", wide, 5000
        o = bpy.data.objects.new("eye", c)
        S.collection.objects.link(o)
        S.camera = o
        o.matrix_world = Matrix.Translation((*(low + high) / 2, 2000))
        S.render.resolution_x, S.render.resolution_y = round(wide * PIXELS), round(tall * PIXELS)
        file = Path(bpy.app.tempdir) / f"{name}.png"
        a.most = 1e9
        scene.render(file)
        i = loaded(file)
        S.view_layers[0].material_override = shown()
        scene.render(file, 4, "Raw")
        S.view_layers[0].material_override = None
        i[..., 3] *= loaded(file)[..., 0]
        tiles.append((name, i))
        told[name] = {"at": [round(float(v), 1) for v in (low[0], -high[1], wide, tall)]}
        f = "thumb" if f == "open" else f
        born = at["thumb1" if f == "thumb" else f + "0"][1]
        tip = HAND.tip(at, f)[0]
        if f == "thumb":  # the middle of what is seen
            m, t = at["thumb3"]
            tip = t + m[:, 1] * HAND.extra("thumb3")["long"] * 0.62 * SCALE
        told[name] |= {
            k: [round(float(v[0]), 1), round(float(-v[1]), 1)] for k, v in (("born", born), ("tip", tip))
        }
    # All of them on one sheet, in rows
    tiles.sort(key=lambda t: -t[1].shape[0])
    wide, x, y, row, spots = 1240, 0, 0, 0, {}
    for name, i in tiles:
        h, w = i.shape[:2]
        if x + w > wide:
            x, y, row = 0, y + row + 2, 0
        spots[name] = (x, y)
        x, row = x + w + 2, max(row, h)
    sheet = np.zeros((y + row, wide, 4), np.float32)
    for name, i in tiles:
        (x, y), (h, w) = spots[name], i.shape[:2]
        sheet[y : y + h, x : x + w] = i
        told[name]["cut"] = [x, y, w, h]
    # Few steps of transparency: its noise would weigh three times more than the hand
    sheet[..., 3] = np.round(np.clip((sheet[..., 3] - 0.02) / 0.95, 0, 1) * 24) / 24
    sheet[sheet[..., 3] == 0] = 0
    out = Path(a.out)
    b = bpy.data.images.new("sheet", wide, len(sheet), alpha=True)
    b.pixels.foreach_set(sheet[::-1].ravel())
    b.file_format = "WEBP"
    b.save(filepath=str(out.resolve()), quality=80)
    told = {"size": [wide, len(sheet)], "key": KEY, "low": a.low, "pieces": told}
    out.with_suffix(".json").write_text(json.dumps(told, indent=1) + "\n", "utf-8", newline="\n")
    print(f"written {out}: {wide} x {len(sheet)}")


def alter(hand, f, tip, size, arch=0):
    """The same hand with one finger somewhere else. `arch`: of a thumb, how far out its knuckles go from its tip"""
    pose, place, turn = hand
    tip = np.array(tip, float)

    def cost(y):
        at = HAND.stand(pose | {f: y * 60}, place, turn, size)
        q, look = HAND.tip(at, f)
        out = [(v * 60 - m) / s * 0.3 for v, (m, s) in zip(y, EASY[f], strict=True)]
        out += [
            0.5 * max(0, v * 60 - hi, lo - v * 60) for v, lo, hi in zip(y, LEAST[f], MOST[f], strict=True)
        ]
        if arch:
            for joint, much in (("2", 1), ("3", 0.8)):
                out.append((at[f + joint][1][0] - (tip[0] - arch * much)) / size * 0.12)
            # Its last joint bends towards the hand, and never outwards
            out.append(0.25 * max(0, 18 - y[5] * 60))
        return np.array([*out, *(q - tip) / size * 0.35, 0.8 * (1 + look[2])])

    y = least(cost, np.array(pose[f], float) / 60)
    at = HAND.stand(pose | {f: y * 60}, place, turn, size)
    print(f"  {f}: {np.linalg.norm(HAND.tip(at, f)[0] - tip) / size * 0.26:.0f} mm away", np.round(y * 60))
    return pose | {f: y * 60}


def main(words):
    p = argparse.ArgumentParser(
        "pose.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("out")
    p.add_argument("--teacher")
    p.add_argument("--press")
    p.add_argument("--note")
    p.add_argument("--rest")
    p.add_argument("--near", choices=("left", "right"))
    p.add_argument("--whole", action="store_true")
    p.add_argument("--bare", action="store_true")
    p.add_argument("--hand", choices=("left", "right"), default="right")
    p.add_argument("--shape", choices=("five", *SHAPES), default="open")
    p.add_argument("--spread", type=float, default=1.0)
    p.add_argument("--down")
    p.add_argument("--lift", type=float, default=12)
    p.add_argument(
        "--view", choices=("front", "behind", "mine", "above", "side", "tips", "palm"), default="front"
    )
    p.add_argument("--turn", type=float, nargs=2, default=(0, 0), metavar=("OVER", "ROUND"))
    p.add_argument("--mark", action="store_true")
    p.add_argument("--skin")
    p.add_argument("--size", type=float)
    p.add_argument("--width", type=int, default=600)
    p.add_argument("--high", type=int, default=700)
    p.add_argument("--most", type=float, default=60)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--keys", action="store_true")
    p.add_argument("--low", type=int, default=338)
    a = p.parse_args(words)
    (over_keys if a.keys else with_instrument if a.teacher else alone)(a)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["--help"])
