"""The theatre of the rain of notes (app/src/ui/rain): blender -b -P theatre.py -- out.glb [samples]

One bay of its walls, that is repeated on both sides, a chandelier, and the stage at the end. Everything is made here, from nothing.
No pictures: the light is worked out once, with Cycles, and kept in the corners of the mesh, a channel for each lamp:
red, what comes from everywhere; green, the lamps on the walls and in the boxes; blue, the chandeliers. The app mixes them, and so the lamps can be
turned up and down without a single light in the scene. Metres; in the app the bay runs along x, y is up and the hall is towards z.
"""

import math
import sys

import bmesh
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "theatre.glb"
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 64
L, SIDE = 7.0, 5.7  # length of a bay, and from its wall to the middle of the hall
TAU = math.tau


def at(u, y, d=0.0):
    "along the wall, up, and out of it"
    return Vector((u, -d, y))


class Made:
    "a mesh in the making, with a material for each face"

    def __init__(self, name):
        self.name, self.bm, self.kinds = name, bmesh.new(), []

    def kind(self, k):
        if k not in self.kinds:
            self.kinds.append(k)
        return self.kinds.index(k)

    def grid(self, f, nu, nv, k, smooth=True, close=False):
        "a net of points: f(i / nu, j / nv)"
        m, bm = self.kind(k), self.bm
        p = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu if close else nu + 1)]
        for i in range(nu):
            a, b = p[i], p[(i + 1) % len(p)]
            for j in range(nv):
                try:
                    q = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
                except ValueError:
                    continue
                q.material_index, q.smooth = m, smooth
        return p

    def lathe(self, prof, c, k, n=16, flutes=0, deep=0.0, half=False, smooth=True):
        "a profile [(radius, height)] turned about a point"
        turn = math.pi if half else TAU
        nv = len(prof) - 1

        def f(s, t):
            r, y = prof[round(t * nv)]
            a = s * turn + (math.pi if half else 0)
            if flutes and deep:
                r -= deep * abs(math.sin(a * flutes / 2)) ** 0.7 if r > 0.05 else 0
            return Vector((c.x + r * math.cos(a), c.y + r * math.sin(a) * (1 if half else 1), c.z + y))

        self.grid(f, n, nv, k, smooth, close=not half)

    def run(self, prof, k, u0=-L / 2, u1=L / 2, n=14, path=None, smooth=False):
        "a profile [(out, up)] along the wall, or along a path u -> (u, out)"
        nv = len(prof) - 1

        def f(s, t):
            u = u0 + (u1 - u0) * s
            d, y = prof[round(t * nv)]
            if not path:
                return at(u, y, d)
            pu, pd = path(s)
            e = 1e-3
            a, b = path(max(0, s - e)), path(min(1, s + e))
            n_ = Vector((-(b[1] - a[1]), b[0] - a[0]))
            n_.normalize()
            return at(pu + n_.x * d, y, pd + n_.y * d)

        self.grid(f, n, nv, k, smooth)

    def ball(self, c, r, k, n=8, m=5, stretch=(1, 1, 1), turn=None):
        def f(s, t):
            a, b = s * TAU, (t - 0.5) * math.pi
            v = Vector(
                (
                    math.cos(a) * math.cos(b) * stretch[0],
                    math.sin(a) * math.cos(b) * stretch[1],
                    math.sin(b) * stretch[2],
                )
            )
            if turn:
                v = turn @ v
            return c + v * r

        self.grid(f, n, m, k, True, close=True)

    def tube(self, pts, r, k, n=6):
        "a rod through some points; `r` may change along it: r(0..1)"
        many = len(pts) - 1

        def f(s, t):
            i = round(s * many)
            a, b = pts[max(0, i - 1)], pts[min(many, i + 1)]
            z = (b - a).normalized()
            x = z.cross(Vector((0.31, 0.2, 0.93))).normalized()
            y = z.cross(x)
            q = t * TAU
            return pts[i] + (x * math.cos(q) + y * math.sin(q)) * (r(s) if callable(r) else r)

        self.grid(f, many, n, k, True)

    def leaves(self, pts, size, k, face):
        "a garland of laurel: a pair of leaves at each point"
        for i in range(1, len(pts) - 1):
            z = (pts[i + 1] - pts[i - 1]).normalized()
            s = size * (0.65 + 0.6 * math.sin(math.pi * i / (len(pts) - 1)))
            for side in (-1, 1):
                w = z.cross(face).normalized() * side
                tip = (z * 0.8 + w * 0.75 + face * 0.25).normalized()
                self.leaf(pts[i], tip, face, s, k)

    def leaf(self, c, tip, face, s, k):
        across = tip.cross(face).normalized()
        m = self.kind(k)
        ridge = c + tip * s * 0.45 + face * s * 0.3
        p = [
            self.bm.verts.new(x)
            for x in (
                c,
                c + tip * s * 0.45 + across * s * 0.3,
                c + tip * s,
                c + tip * s * 0.45 - across * s * 0.3,
                ridge,
            )
        ]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            q = self.bm.faces.new((p[a], p[b], p[4]))
            q.material_index, q.smooth = m, True

    def done(self):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        for k in self.kinds:
            me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(o)
        return o


def ease(x):
    return x * x * (3 - 2 * x)


# ── A bay ──
TIERS = [  # opening of each box: its floor, where its arch springs, and half its width
    (1.05, 2.35, 1.75),
    (4.62, 5.95, 2.05),
]
DEEP = 1.7


def opening(y0, spring, half):
    "the edge of an opening, from its lower left corner, over the arch, to the lower right one"
    rise, n = half * 0.42, 14
    return (
        [(-half, y0 + (spring - y0) * i / 4) for i in range(4)]
        + [
            (-half * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n))
            for i in range(n + 1)
        ]
        + [(half, y0 + (spring - y0) * i / 4) for i in range(3, -1, -1)]
    )


def wall(m, y0, y1, o, k):
    "the wall around an opening: from its edge to the frame of the bay"
    e = opening(*o)
    n = len(e) - 1
    w = L / 2 - 0.3

    def rim(i):
        "the point of the frame that looks at this one"
        u, y = e[i]
        if i <= 4:
            return (-w, y0 + (y1 - y0) * (i / 4) * 0.55)
        if i >= n - 4:
            return (w, y0 + (y1 - y0) * ((n - i) / 4) * 0.55)
        t = (i - 4) / (n - 8)
        if t < 0.18:
            return (-w, y0 + (y1 - y0) * (0.55 + 0.45 * t / 0.18))
        if t > 0.82:
            return (w, y0 + (y1 - y0) * (0.55 + 0.45 * (1 - t) / 0.18))
        return (-w + 2 * w * (t - 0.18) / 0.64, y1)

    m.grid(
        lambda s, t: at(*[a + (b - a) * t for a, b in zip(e[round(s * n)], rim(round(s * n)))], 0),
        n,
        5,
        k,
        False,
    )
    # The thickness of the wall, and the box behind it
    m.grid(lambda s, t: at(*e[round(s * n)], -0.35 * t), n, 2, "ivory", False)
    for prof, kind in (
        ([(0.02, 0), (0.1, 0.03), (0.13, 0.08), (0.1, 0.13), (0.04, 0.16), (0.0, 0.17)], "gold"),
        ([(0.0, 0.3), (0.05, 0.31), (0.05, 0.35), (0.0, 0.36)], "gold"),
    ):
        c = Vector((0, o[1]))

        def f(s, t, prof=prof):
            i = round(s * n)
            a, b = Vector(e[max(0, i - 1)]), Vector(e[min(n, i + 1)])
            z = (b - a).normalized()
            out, off = prof[round(t * (len(prof) - 1))]
            p = Vector(e[i]) + Vector((-z.y, z.x)) * off
            return at(p.x, p.y, out)

        m.grid(f, n, len(prof) - 1, kind)
        del c
    # Leaves on the arch, and a shell on its key
    a = [at(u * 1.0, y, 0.12) for u, y in e[5:-5]]
    a = [p + Vector((p.x * 0.045, 0, 0.09)) for p in a]
    fine = [a[i // 2] if i % 2 == 0 else (a[i // 2] + a[i // 2 + 1]) / 2 for i in range(2 * len(a) - 1)]
    m.leaves(fine[: len(fine) // 2], 0.15, "gold", Vector((0, -1, 0)))
    m.leaves(fine[: len(fine) // 2 - 1 : -1], 0.15, "gold", Vector((0, -1, 0)))
    top = at(0, o[1] + o[2] * 0.42 + 0.12, 0.12)
    shell(m, top, 0.34)


def shell(m, c, r):
    "a fan of petals with a pearl"
    for i in range(9):
        a = math.pi * (i / 8 * 1.24 - 0.12)
        tip = Vector((math.cos(a), -0.35, math.sin(a))).normalized()
        m.leaf(c, tip, Vector((0, -1, 0)), r, "gold")
    m.ball(c + Vector((0, -0.06, 0)), r * 0.24, "gold", 8, 5)


def box(m, o):
    "the inside of a box: papered, dark at the back"
    y0, spring, half = o
    top, w = spring + half * 0.42 + 0.15, half + 0.35
    ring = [
        (-w, 0.35),
        (-w, 0.9),
        (-w, DEEP),
        (-w / 2, DEEP),
        (0, DEEP),
        (w / 2, DEEP),
        (w, DEEP),
        (w, 0.9),
        (w, 0.35),
    ]
    m.grid(
        lambda s, t: at(ring[round(s * 8)][0], y0 - 0.1 + (top - y0 + 0.1) * t, -ring[round(s * 8)][1]),
        8,
        8,
        "paper",
        False,
    )
    m.grid(lambda s, t: at(-w + 2 * w * s, top, -0.35 - (DEEP - 0.35) * t), 8, 4, "ivory", False)
    m.grid(lambda s, t: at(-w + 2 * w * s, y0 - 0.1, -DEEP + (DEEP - 0.35) * t), 8, 4, "velvet", False)
    # A lamp at the back
    m.ball(at(0, top - 0.32, -DEEP + 0.3), 0.1, "lamp", 8, 6)


def drapes(m, o):
    "the curtains of a box, tied at the sides, and the swag above them"
    y0, spring, half = o
    top = spring + half * 0.42 - 0.05
    tie = y0 + (top - y0) * 0.36

    for side in (-1, 1):

        def f(s, t, side=side):
            y = y0 - 0.05 + (top - y0) * t
            if y > tie:
                k = ((y - tie) / (top - tie)) ** 1.35
                w = 0.17 + (half * 0.86 - 0.17) * k
            else:
                w = 0.17 + 0.2 * ((tie - y) / (tie - y0)) ** 0.7
            u = -half - 0.02 + w * s
            # Under the arch
            edge = (
                half * math.cos(math.asin(min(1, max(0, (y - spring) / (half * 0.42)))))
                if y > spring
                else half
            )
            u = max(u, -edge)
            fold = 0.055 * math.sin(s * 34 + 1.5 * t) * (0.5 + 0.5 * s)
            return at(side * -u if side > 0 else u, y, -0.2 + fold)

        m.grid(f, 26, 12, "velvet")
        m.tube(
            [
                at(
                    side * (half + 0.04 - 0.24 * i / 5),
                    tie + 0.05 - 0.09 * math.sin(math.pi * i / 5),
                    -0.2 + 0.13 * math.sin(math.pi * i / 5),
                )
                for i in range(6)
            ],
            0.028,
            "gold",
            5,
        )
        m.ball(at(side * (half - 0.2), tie - 0.18, -0.08), 0.06, "gold", 7, 6, (1, 1, 2.1))

    # Three swags
    for i in range(3):
        a, b = -half * 0.94 + half * 0.627 * i, -half * 0.94 + half * 0.627 * (i + 1)

        def g(s, t, a=a, b=b):
            u = a + (b - a) * s
            arc = spring + half * 0.42 * math.sqrt(max(0, 1 - (u / half) ** 2)) - 0.0
            drop = (0.12 + 0.44 * math.sin(math.pi * s) ** 0.8) * t
            return at(u, arc - drop, -0.06 + 0.05 * math.sin(t * 15) * math.sin(math.pi * s) + 0.03 * t)

        m.grid(g, 9, 9, "velvet")
        m.tube([g(j / 9, 1.0) + Vector((0, -0.02, 0)) for j in range(10)], 0.022, "gold", 4)


def bulge(s, out):
    "the front of a balcony, seen from above"
    u = -L / 2 + 0.42 + (L - 0.84) * s
    k = abs(2 * s - 1)
    return (u, out * (1 - ease(max(0, (k - 0.35) / 0.65))) + 0.1)


def front(m, y, out, tall):
    "the front of a balcony: its belly, its rails, and its garlands"

    def path(s):
        return bulge(s, out)

    def belly(t):
        return 0.2 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 1.2 - 0.05 * t

    n = 10
    m.run(
        [(belly(i / n), y + 0.16 + (tall - 0.32) * i / n) for i in range(n + 1)],
        "ivory",
        n=34,
        path=path,
        smooth=True,
    )
    for p, k in (
        ([(-0.1, 0), (0.1, 0), (0.17, 0.05), (0.17, 0.1), (0.08, 0.16), (0.03, 0.18)], "gold"),
        (
            [
                (0.02, tall - 0.18),
                (0.08, tall - 0.15),
                (0.12, tall - 0.08),
                (0.12, tall - 0.03),
                (0.05, tall),
            ],
            "gold",
        ),
        (
            [
                (0.1, tall - 0.01),
                (0.13, tall + 0.05),
                (0.07, tall + 0.12),
                (-0.1, tall + 0.12),
                (-0.16, tall + 0.05),
                (-0.16, tall - 0.05),
            ],
            "velvet",
        ),
    ):
        m.run([(d, y + q) for d, q in p], k, n=34, path=path, smooth=True)
    # From below it is seen too
    m.grid(lambda s, t: at(bulge(s, out)[0], y, bulge(s, out)[1] * (1 - t)), 20, 3, "ivory", False)

    def on(s, t, more=0.0):
        "a point on the belly, and what looks out of it"
        a, b = path(max(0, s - 1e-3)), path(min(1, s + 1e-3))
        nn = Vector((-(b[1] - a[1]), b[0] - a[0])).normalized()
        u, d = path(s)
        q = belly(t) + more
        return at(u + nn.x * q, y + 0.16 + (tall - 0.32) * t, d + nn.y * q), at(nn.x, 0, nn.y).normalized()

    for i in range(4):
        a, b = 0.1 + 0.2 * i, 0.3 + 0.2 * i
        pts = [on(a + (b - a) * j / 12, 0.82 - 0.52 * math.sin(math.pi * j / 12), 0.03) for j in range(13)]
        half = len(pts) // 2
        for part in (pts[: half + 2], pts[: half - 2 : -1]):
            for j in range(1, len(part) - 1):
                z = (part[j + 1][0] - part[j - 1][0]).normalized()
                face = part[j][1]
                s = 0.13 + 0.05 * j / half
                for side in (-1, 1):
                    w = z.cross(face).normalized() * side
                    m.leaf(part[j][0], (z * 0.75 + w * 0.8 + face * 0.3).normalized(), face, s, "gold")
        m.ball(pts[half][0], 0.05, "gold", 7, 5)
    for i in range(5):
        c, face = on(0.1 + 0.2 * i, 0.8, 0.03)
        r = 0.17 if i == 2 else 0.12
        for j in range(8):
            up = Vector((0, 0, 1))
            side = face.cross(up)
            m.leaf(
                c,
                (side * math.cos(j * TAU / 8) + up * math.sin(j * TAU / 8) + face * 0.3).normalized(),
                face,
                r,
                "gold",
            )
        m.ball(c + face * 0.02, r * 0.34, "gold", 7, 5)
        if i in (1, 3):
            continue
    # The lyre of the house
    c, face = on(0.5, 0.36, 0.06)
    for side in (-1, 1):
        m.tube(
            [
                c + at(side * (0.05 + 0.15 * math.sin(2.6 * t) + 0.05 * t * t), -0.16 + 0.36 * t, 0.0)
                for t in [i / 9 for i in range(10)]
            ],
            lambda s: 0.026 - 0.008 * s,
            "gold",
            6,
        )
        m.ball(c + at(side * 0.17, 0.2), 0.035, "gold", 6, 5)
    m.tube([c + at(-0.15, 0.13), c + at(0.15, 0.13)], 0.016, "gold", 5)
    for i in range(4):
        m.tube(
            [c + at(-0.06 + 0.04 * i, -0.14, 0.01), c + at(-0.06 + 0.04 * i, 0.13, 0.01)], 0.006, "gold", 3
        )
    m.ball(c + at(0, -0.17), 0.07, "gold", 8, 5, (1.4, 0.6, 0.7))


def column(m, u):
    c = at(u, 0, 0.12)
    m.lathe(
        [(0.0, 0), (0.62, 0), (0.62, 0.14), (0.55, 0.2), (0.55, 0.95), (0.6, 1.0), (0.62, 1.1), (0.0, 1.1)],
        c,
        "marble",
        4 * 5,
    )
    m.lathe([(0.52, 1.1), (0.54, 1.16), (0.5, 1.24), (0.44, 1.27), (0.47, 1.33), (0.43, 1.38)], c, "gold", 24)
    shaft = [(0.41 - 0.05 * (i / 14) ** 1.6, 1.38 + 5.0 * i / 14) for i in range(15)]
    m.lathe(shaft[3:], c, "ivory", 64, 16, 0.045)
    m.lathe([(r + 0.012, y) for r, y in shaft[:4]], c, "marble", 24)
    # The lower part, with a garland around it
    for q in range(2):
        pts = [
            c + Vector(((0.45) * math.cos(a), 0.45 * math.sin(a), 1.62 + 0.62 * (a / TAU)))
            for a in [math.pi * (0.95 + q) + TAU * 0.5 * i / 11 for i in range(12)]
        ]
        for j in range(1, 11):
            z = (pts[j + 1] - pts[j - 1]).normalized()
            face = Vector((pts[j].x - c.x, pts[j].y - c.y, 0)).normalized()
            for side in (-1, 1):
                w = z.cross(face).normalized() * side
                m.leaf(
                    pts[j] - Vector((0, 0, 0.62 * q * 0.5)),
                    (z * 0.75 + w * 0.8 + face * 0.2).normalized(),
                    face,
                    0.14,
                    "gold",
                )
    m.lathe([(0.41, 0), (0.46, 0.04), (0.46, 0.09), (0.4, 0.13)], c + Vector((0, 0, 2.42)), "gold", 24)
    # The capital: two crowns of leaves, and the scrolls
    y = 6.38
    m.lathe(
        [(0.36, y), (0.41, y + 0.03), (0.36, y + 0.07), (0.34, y + 0.1), (0.36, y + 0.55), (0.5, y + 0.74)],
        c,
        "gold",
        20,
    )
    for r, h, n, s, off in ((0.36, 0.08, 10, 0.34, 0), (0.37, 0.28, 10, 0.4, 0.5)):
        for i in range(n):
            a = (i + off) * TAU / n
            out = Vector((math.cos(a), math.sin(a), 0))
            base = c + out * r + Vector((0, 0, y + h))
            m.leaf(base, (Vector((0, 0, 1)) + out * 0.35).normalized(), out, s, "gold")
            m.ball(base + Vector((0, 0, s * 0.95)) + out * s * 0.42, 0.04, "gold", 6, 4)
    for i in range(4):
        a = (i + 0.5) * TAU / 4
        m.ball(c + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), y + 0.68)), 0.1, "gold", 9, 6)
    m.lathe(
        [(0.0, y + 0.76), (0.62, y + 0.76), (0.66, y + 0.82), (0.66, y + 0.9), (0.0, y + 0.9)], c, "gold", 20
    )


def sconce(m, u, y):
    "three globes on a golden arm"
    c = at(u, y, 0.5)
    m.ball(c, 0.12, "gold", 10, 6, (1, 0.6, 1.5))
    lamps = []
    for i in (-1, 0, 1):
        end = c + Vector((i * 0.36, -0.3 - 0.14 * (i == 0), 0.16 + 0.16 * (i == 0)))
        pts = [
            c.lerp(end, t) + Vector((0, 0, -0.16 * math.sin(math.pi * t))) for t in [j / 7 for j in range(8)]
        ]
        m.tube(pts, 0.02, "gold", 5)
        m.lathe([(0.0, 0), (0.05, 0.01), (0.075, 0.05), (0.06, 0.07)], end, "gold", 9)
        g = end + Vector((0, 0, 0.17))
        m.ball(g, 0.115, "lamp", 12, 8)
        lamps.append(g)
    m.ball(c + Vector((0, 0, -0.24)), 0.05, "gold", 7, 6, (1, 1, 2))
    return lamps


def bay():
    m = Made("bay")
    column(m, -L / 2)
    # Below, a balustrade; above, a balcony
    wall(m, 0.0, 3.3, TIERS[0], "wall")
    wall(m, 4.3, 7.3, TIERS[1], "wall")
    for o in TIERS:
        box(m, o)
        drapes(m, o)
    half = TIERS[0][2]
    m.run([(0.1, 0.0), (0.16, 0.0), (0.16, 0.14), (0.1, 0.18), (0.0, 0.18)], "marble", n=16)
    m.run([(0.0, 0.92), (0.16, 0.92), (0.18, 0.98), (0.18, 1.05), (-0.3, 1.05)], "marble", n=16)
    for i in range(-5, 6):
        if abs(i * 0.32) < half + 0.1:
            m.lathe(
                [
                    (0.07, 0),
                    (0.05, 0.05),
                    (0.045, 0.1),
                    (0.085, 0.24),
                    (0.08, 0.34),
                    (0.035, 0.52),
                    (0.04, 0.6),
                    (0.06, 0.66),
                    (0.07, 0.74),
                ],
                at(i * 0.32, 0.18, 0.03),
                "gold",
                9,
            )
    for side in (-1, 1):
        m.grid(
            lambda s, t, side=side: at(
                side * (half + 0.02 + (L / 2 - 0.3 - half) * s), 0.18 + 0.76 * t, 0.05
            ),
            3,
            3,
            "marble",
            False,
        )
    m.grid(lambda s, t: at(-L / 2 + L * s, 3.3 + 1.0 * t, 0), 14, 3, "wall", False)
    front(m, 3.3, 0.75, 1.32)
    # What the hall ends in
    y = 7.28
    m.run([(0.0, y - 0.02), (0.1, y), (0.14, y + 0.08), (0.1, y + 0.14)], "gold", n=20)
    m.run([(0.08, y + 0.14), (0.08, y + 0.62)], "wall", n=20)
    m.run(
        [
            (0.1, y + 0.62),
            (0.2, y + 0.66),
            (0.22, y + 0.74),
            (0.45, y + 0.86),
            (0.5, y + 0.98),
            (0.56, y + 1.04),
            (0.56, y + 1.12),
            (0.3, y + 1.16),
        ],
        "gold",
        n=20,
    )
    for i in range(16):
        u = -L / 2 + (i + 0.5) * L / 16
        m.leaf(at(u, y + 0.2, 0.1), Vector((0, -0.15, 1)), Vector((0, -1, 0)), 0.36, "gold")
        for s in (-1, 1):
            m.leaf(at(u, y + 0.2, 0.1), Vector((0.7 * s, -0.15, 0.7)), Vector((0, -1, 0)), 0.26, "gold")
    m.grid(
        lambda s, t: at(
            -L / 2 + L * s,
            y + 1.14 + 2.6 * math.sin(t * math.pi / 2),
            0.3 + (SIDE + 0.02 - 0.3) * (1 - math.cos(t * math.pi / 2)),
        ),
        14,
        10,
        "ceiling",
    )
    # Ribs over the columns
    m.grid(
        lambda s, t: at(
            -L / 2 + 0.3 * math.cos(math.pi * s),
            y + 1.14 + 2.6 * math.sin(t * math.pi / 2) - 0.16 * math.sin(math.pi * s),
            0.3 + (SIDE + 0.02 - 0.3) * (1 - math.cos(t * math.pi / 2)),
        ),
        5,
        10,
        "gold",
    )
    lamps = sconce(m, -L / 2, 3.95)
    return m.done(), lamps


def chandelier():
    m = Made("chandelier")
    m.lathe(
        [
            (0, -0.55),
            (0.05, -0.5),
            (0.12, -0.36),
            (0.06, -0.24),
            (0.14, -0.1),
            (0.2, 0.05),
            (0.08, 0.2),
            (0.05, 0.6),
            (0.12, 0.72),
            (0.05, 0.85),
            (0.02, 0.9),
            (0.02, 3.2),
        ],
        Vector(),
        "gold",
        12,
    )
    for r, y, n in ((1.05, 0.0, 10), (0.6, 0.5, 6)):
        for i in range(n):
            a = i * TAU / n
            o = Vector((math.cos(a), math.sin(a), 0))
            m.tube(
                [
                    o * (0.08 + (r - 0.08) * t)
                    + Vector((0, 0, y - 0.05 - 0.28 * math.sin(math.pi * t * 1.05)))
                    for t in [j / 7 for j in range(8)]
                ],
                0.022,
                "gold",
                5,
            )
            p = o * r + Vector((0, 0, y))
            m.lathe([(0, -0.02), (0.09, 0), (0.07, 0.04), (0.03, 0.05), (0.03, 0.17)], p, "gold", 7)
            m.ball(p + Vector((0, 0, 0.26)), 0.085, "lamp", 8, 6, (1, 1, 1.25))
            # Crystals from one arm to the next
            b = (i + 1) * TAU / n
            q = Vector((math.cos(b), math.sin(b), 0)) * r + Vector((0, 0, y))
            for j in range(1, 6):
                t = j / 6
                m.ball(p.lerp(q, t) + Vector((0, 0, -0.24 * math.sin(math.pi * t))), 0.032, "glass", 5, 3)
            m.ball(p + Vector((0, 0, -0.1)), 0.04, "glass", 5, 4, (1, 1, 1.9))
    return m.done()


def stage():
    "the end of the hall. It looks towards z, as the bay does, and its floor is at the height of the road"
    m = Made("stage")
    half, spring, rise = 4.1, 5.0, 2.5
    n = 32
    e = (
        [(-half, spring * i / 6) for i in range(6)]
        + [
            (-half * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n))
            for i in range(n + 1)
        ]
        + [(half, spring * i / 6) for i in range(5, -1, -1)]
    )
    k = len(e) - 1

    def ring(prof, kind, smooth=True):
        def f(s, t):
            i = round(s * k)
            a, b = Vector(e[max(0, i - 1)]), Vector(e[min(k, i + 1)])
            z = (b - a).normalized()
            out, off = prof[round(t * (len(prof) - 1))]
            p = Vector(e[i]) + Vector((-z.y, z.x)) * off
            return at(p.x, p.y, out)

        m.grid(f, k, len(prof) - 1, kind, smooth)

    ring([(-0.6, 0), (0.05, 0), (0.18, 0.06), (0.2, 0.16), (0.1, 0.24)], "gold")
    ring([(0.1, 0.24), (0.02, 0.4), (0.02, 0.85), (0.1, 1.0)], "ivory")
    ring([(0.1, 1.0), (0.28, 1.05), (0.34, 1.16), (0.26, 1.3), (0.05, 1.36), (0.0, 1.4)], "gold")
    ring([(0.0, 1.4), (0.0, 2.4), (0.0, 3.6), (0.0, 7)], "wall")
    a = [at(u, y, 0.05) for u, y in e]
    c = Vector((0, 0, spring))
    a = [
        p + ((p - c).normalized() * 0.62 if p.z > spring else Vector((math.copysign(0.62, p.x), 0, 0)))
        for p in a
    ]
    mid = len(a) // 2
    m.leaves(a[: mid + 1], 0.42, "gold", Vector((0, -1, 0)))
    m.leaves(a[: mid - 1 : -1], 0.42, "gold", Vector((0, -1, 0)))
    shell(m, at(0, spring + rise + 0.75, 0.3), 1.25)
    for s in (-1, 1):
        shell(m, at(s * half * 0.78, spring + rise * 0.62 + 0.5, 0.2), 0.7)
        # The curtain, drawn to the sides

        def f(u, t, s=s):
            y = 7.4 * t
            tie = 2.3
            w = 0.62 + (2.7 * ((y - tie) / 5.1) ** 1.5 if y > tie else 0.35 * ((tie - y) / tie) ** 0.7)
            x = half + 0.3 - w * u
            return at(s * x, y, -0.75 + 0.12 * math.sin(u * 44 + 2 * t) * (0.4 + 0.6 * u))

        m.grid(f, 52, 22, "velvet")
        m.tube(
            [
                at(
                    s * (half + 0.3 - 0.75 * i / 7),
                    2.4 - 0.25 * math.sin(math.pi * i / 7),
                    -0.75 + 0.3 * math.sin(math.pi * i / 7),
                )
                for i in range(8)
            ],
            0.07,
            "gold",
            6,
        )
        m.ball(at(s * (half - 0.36), 1.95, -0.5), 0.15, "gold", 8, 7, (1, 1, 2.2))
    for i in range(5):
        u0, u1 = -half + 2 * half * i / 5, -half + 2 * half * (i + 1) / 5

        def g(s, t, u0=u0, u1=u1):
            u = u0 + (u1 - u0) * s
            arc = spring + rise * math.sqrt(max(0, 1 - (u / half) ** 2)) + 0.05
            return at(
                u,
                arc - (0.35 + 0.8 * math.sin(math.pi * s) ** 0.8) * t,
                -0.4 + 0.09 * math.sin(t * 17) * math.sin(math.pi * s) + 0.08 * t,
            )

        m.grid(g, 12, 12, "velvet")
        m.tube([g(j / 12, 1.0) + Vector((0, -0.03, 0)) for j in range(13)], 0.05, "gold", 5)
    # Its boards, and the steps up to them
    m.grid(lambda s, t: at(-half + 2 * half * s, 0.0, -4 + 4.3 * t), 16, 10, "boards", False)
    return m.done()


# ── The light ──
def lamp(kind, where, power, size=0.1, **more):
    d = bpy.data.lights.new("l", kind)
    d.energy = power
    if kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new("l", d)
    o.location = where
    if more.get("to") is not None:
        o.rotation_euler = (more["to"] - where).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    return o


def bake(objects, passes):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = SAMPLES
    s.cycles.max_bounces = 5
    s.world = s.world or bpy.data.worlds.new("w")
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes["Background"]
    TONE = {
        "gold": 0.6,
        "ivory": 0.75,
        "marble": 0.6,
        "wall": 0.45,
        "paper": 0.4,
        "velvet": 0.25,
        "lamp": 0.9,
        "glass": 0.8,
        "boards": 0.4,
        "ceiling": 0.6,
    }
    for m in bpy.data.materials:
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        v = TONE.get(m.name, 0.5)
        b.inputs["Base Color"].default_value = (v, v * 0.92, v * 0.8, 1)
        b.inputs["Roughness"].default_value = 0.8
        m.use_backface_culling = False
    got = {o.name: [] for o in objects}
    for ambient, lights in passes:
        sky.inputs[0].default_value = (1, 1, 1, 1)
        sky.inputs[1].default_value = ambient
        made = [lamp(*a, **k) for a, k in lights]
        for o in objects:
            me = o.data
            if "bake" not in me.color_attributes:
                me.color_attributes.new("bake", "FLOAT_COLOR", "POINT")
            me.color_attributes.active_color = me.color_attributes["bake"]
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
            v = [0.0] * (4 * len(me.vertices))
            me.color_attributes["bake"].data.foreach_get("color", v)
            got[o.name].append([(v[i] + v[i + 1] + v[i + 2]) / 3 for i in range(0, len(v), 4)])
        for x in made:
            bpy.data.objects.remove(x)
    for o in objects:
        me = o.data
        me.color_attributes.remove(me.color_attributes["bake"])
        a = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        out = []
        for i in range(len(me.vertices)):
            # As it is seen: more steps for what is dark
            out += [min(1, max(0, c[i])) ** 0.5 for c in got[o.name]] + [1.0]
        a.data.foreach_set("color", out)
        me.color_attributes.active_color_index = me.color_attributes.render_color_index = 0
        for n, c in zip("house walls chandeliers".split(), got[o.name]):
            l = sorted(c)
            print(o.name, n, "middle", round(l[len(l) // 2], 3), "95%", round(l[int(len(l) * 0.95)], 3))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b, lamps = bay()
    hall = []
    for i in (-1, 1):  # its neighbours, that make shade and give light
        o = b.copy()
        o.location.x = i * L
        bpy.context.collection.objects.link(o)
        hall.append(o)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -8, 0))
    floor = bpy.context.object
    floor.data.materials.append(bpy.data.materials.new("floor"))
    every = [g + Vector((i * L, 0, 0)) for g in lamps for i in (-1, 0, 1, 2)]
    inner = [at(i * L, o[1] + o[2] * 0.42 - 0.45, -DEEP + 0.55) for o in TIERS for i in (-1, 0, 1)]
    for m in [x for x in bpy.data.materials if x.name in ("lamp",)]:
        m.use_nodes = True
    bake(
        [b],
        [
            (0.55, []),
            (
                0.0,
                [(("POINT", g + Vector((0, -0.16, 0.05)), 26, 0.1), {}) for g in every]
                + [(("POINT", g, 22, 0.1), {}) for g in inner],
            ),
            (
                0.0,
                [(("POINT", at(i * L, 6.1, 2.6), 420, 0.5), {}) for i in (-2, -1, 0, 1, 2)]
                + [(("POINT", at(i * L, 6.1, 8.4), 420, 0.5), {}) for i in (-2, -1, 0, 1, 2)],
            ),
        ],
    )
    for o in (b, *hall):
        o.hide_render = True
    c = chandelier()
    c.location = (0, 0, 20)
    bake(
        [c],
        [
            (0.6, []),
            (0.0, []),
            (
                0.3,
                [
                    (("POINT", Vector((0, 0, 20.3)), 14, 0.3), {}),
                    (("POINT", Vector((0, 0, 19)), 30, 0.3), {}),
                ],
            ),
        ],
    )
    c.hide_render = True
    c.location = (0, 0, 0)
    s = stage()
    bake(
        [s],
        [
            (0.55, []),
            (
                0.0,
                [(("POINT", at(x, 0.35, 1.2), 90, 0.1), {}) for x in (-3.4, -1.7, 0, 1.7, 3.4)]
                + [(("POINT", at(x, 5.5, -1.6), 160, 0.4), {}) for x in (-2, 2)],
            ),
            (0.0, [(("POINT", at(x, 6.5, 4.5), 700, 0.5), {}) for x in (-2.9, 2.9)]),
        ],
    )
    for o in (*hall, floor):
        bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="SELECT")
    for o in (b, c, s):
        print(
            o.name,
            len(o.data.vertices),
            "corners",
            sum(len(p.vertices) - 2 for p in o.data.polygons),
            "triangles",
        )
    bpy.ops.export_scene.gltf(
        filepath=OUT,
        export_format="GLB",
        export_texcoords=False,
        export_normals=True,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_materials="EXPORT",
        export_yup=True,
        export_animations=False,
    )


main()
