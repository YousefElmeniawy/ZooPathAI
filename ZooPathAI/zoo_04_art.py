"""Canvas drawing helpers and animal/enclosure artwork."""
import math
import random

from zoo_05_map import BUILDINGS, EDGES, ENC_HALF, ENC_OFFSET, H, LAKE, NODES, W, enc_center, seg_dist

class Pen:
    """Draw shapes in local coordinates (origin x,y, scale s)."""
    def __init__(self, c, x, y, s=1.0, tag="dyn"):
        self.c, self.x, self.y, self.s, self.tag = c, x, y, s, tag

    def _p(self, dx, dy):
        return self.x + dx * self.s, self.y + dy * self.s

    def rect(self, x1, y1, x2, y2, fill, outline="", w=1):
        a, b = self._p(x1, y1)
        c_, d = self._p(x2, y2)
        self.c.create_rectangle(a, b, c_, d, fill=fill, outline=outline, width=w, tags=self.tag)

    def oval(self, dx, dy, rx, ry, fill, outline="", w=1):
        x1, y1 = self._p(dx - rx, dy - ry)
        x2, y2 = self._p(dx + rx, dy + ry)
        self.c.create_oval(x1, y1, x2, y2, fill=fill, outline=outline, width=w, tags=self.tag)

    def circ(self, dx, dy, r, fill, outline="", w=1):
        self.oval(dx, dy, r, r, fill, outline, w)

    def poly(self, pts, fill, outline="", w=1):
        flat = [v for p in pts for v in self._p(*p)]
        self.c.create_polygon(*flat, fill=fill, outline=outline, width=w, tags=self.tag)

    def line(self, pts, fill, w, smooth=False, dash=None):
        flat = [v for p in pts for v in self._p(*p)]
        self.c.create_line(*flat, fill=fill, width=max(1, w * self.s), smooth=smooth,
                           capstyle="round", joinstyle="round", dash=dash, tags=self.tag)

    def arc(self, dx, dy, rx, ry, start, extent, color, w):
        x1, y1 = self._p(dx - rx, dy - ry)
        x2, y2 = self._p(dx + rx, dy + ry)
        self.c.create_arc(x1, y1, x2, y2, start=start, extent=extent, style="arc",
                          outline=color, width=max(1, w * self.s), tags=self.tag)


# ---------------- animals (side view, facing right, feet at y = 0) ----------------
def animal_lion(p):
    p.oval(0, 2, 38, 5, "#b39a62")
    p.line([(-32, -26), (-45, -30), (-43, -46)], "#d9a441", 3.5, smooth=True)
    p.circ(-43, -48, 5, "#5e3410")
    for dx in (-22, -12):
        p.line([(dx, -16), (dx - 1, -3)], "#c58f2c", 9)
        p.oval(dx - 1, -1, 6, 3, "#b27c1c")
    p.oval(0, -27, 34, 16, "#d9a441", "#a87420", 1)
    p.oval(2, -18, 29, 6, "#c58f2c")
    for dx in (14, 25):
        p.line([(dx, -18), (dx, -3)], "#d9a441", 9)
        p.oval(dx + 1, -1, 6, 3, "#c58f2c")
    for k in range(13):                                    # mane
        a = math.radians(100 + k * 18)
        p.circ(36 + math.cos(a) * 14, -38 + math.sin(a) * 14, 9,
               "#6f4118" if k % 2 else "#85521e")
    p.circ(36, -38, 13, "#7a4a1a")
    p.circ(38, -37, 12, "#e2ad4c", "#a87420", 1)
    p.oval(47, -33, 7.5, 5.5, "#f3d28f")
    p.poly([(50, -37), (56, -36), (52, -32)], "#7a3b3b")
    p.line([(52, -32), (52, -29), (48, -27)], "#5b2d2d", 1.5)
    p.circ(41, -42, 2.2, "#2b1a0a")
    p.circ(41.7, -42.7, 0.8, "white")
    p.circ(33, -50, 4.5, "#e2ad4c", "#a87420", 1)


def animal_elephant(p):
    p.oval(0, 2, 46, 6, "#a8a290")
    for dx in (-18, 22):                                   # far legs
        p.line([(dx, -26), (dx, -3)], "#7b858d", 16)
    p.oval(-18, -1, 8, 3, "#d9d2c0")
    p.oval(22, -1, 8, 3, "#d9d2c0")
    p.line([(-40, -50), (-47, -38), (-45, -24)], "#7b858d", 3, smooth=True)
    p.circ(-45, -22, 3.5, "#4f565c")
    p.oval(0, -43, 43, 27, "#9ca6af", "#6a737b", 1)
    for dx in (-31, 11):                                   # near legs
        p.line([(dx, -26), (dx, -3)], "#8f99a2", 16)
        p.oval(dx, -1, 8, 3, "#e6dfcf")
    p.circ(41, -48, 18, "#9ca6af", "#6a737b", 1)
    p.oval(30, -48, 13, 20, "#8d979f", "#5f686f", 1)
    p.oval(30, -46, 8, 14, "#bd9aa0")
    p.line([(53, -42), (61, -28), (59, -12), (66, -6)], "#6a737b", 13, smooth=True)
    p.line([(53, -42), (61, -28), (59, -12), (66, -6)], "#9ca6af", 10, smooth=True)
    p.line([(51, -33), (62, -29), (66, -37)], "#fbf6e8", 3.5, smooth=True)
    p.circ(48, -54, 2.4, "#1b1b1b")
    p.circ(48.7, -54.7, 0.8, "white")


def animal_giraffe(p):
    p.oval(0, 2, 36, 5, "#a8b57a")
    body, edge = "#e8b84a", "#a8741a"
    for dx in (-20, -12):
        p.line([(dx, -42), (dx, -3)], body, 6)
        p.oval(dx, -1, 4.5, 2.5, "#4a3a1a")
    p.line([(-30, -54), (-37, -38)], "#8a5a12", 2.5)
    p.circ(-37, -36, 3, "#4a3a1a")
    p.oval(0, -50, 31, 14, body, edge, 1)
    for dx in (16, 25):
        p.line([(dx, -42), (dx, -3)], body, 6)
        p.oval(dx, -1, 4.5, 2.5, "#4a3a1a")
    p.poly([(14, -58), (27, -60), (42, -114), (33, -116)], body, edge)
    p.line([(14, -60), (30, -118)], "#8a5a12", 2)
    p.oval(40, -121, 12, 6.5, body, edge, 1)
    p.oval(50, -118, 6.5, 5, "#f4dba0")
    p.line([(36, -126), (35, -134)], "#8a5a12", 2)
    p.line([(42, -127), (43, -134)], "#8a5a12", 2)
    p.circ(35, -135, 2.6, "#5b3a12")
    p.circ(43, -135, 2.6, "#5b3a12")
    p.oval(31, -124, 5.5, 2.6, body, edge, 1)
    p.circ(44, -124, 2.1, "#1b1b1b")
    for x, y, rx, ry in [(-15, -52, 6, 5), (3, -56, 5.5, 5), (15, -47, 5, 4), (-5, -44, 4, 3.5),
                         (24, -80, 3.5, 3), (31, -97, 3, 2.6), (-20, -26, 2.6, 5), (21, -24, 2.6, 5),
                         (-12, -24, 2.4, 5)]:
        p.oval(x, y, rx, ry, "#a8641a")


def animal_monkey(p):
    brown, light = "#8d5a2b", "#e0b98a"
    p.line([(-10, -14), (-27, -10), (-32, -30), (-25, -42)], "#6f4620", 4.5, smooth=True)
    p.oval(0, -20, 12, 16, brown, "#5b3a17", 1)
    p.oval(3, -18, 7.5, 11, light)
    p.line([(2, -28), (15, -16)], brown, 6)
    p.line([(-6, -28), (-14, -14)], brown, 6)
    p.oval(9, -3, 8, 4, brown, "#5b3a17", 1)
    p.oval(-6, -3, 8, 4, brown, "#5b3a17", 1)
    p.circ(-4, -45, 5, brown, "#5b3a17", 1)
    p.circ(-4, -45, 2.8, light)
    p.circ(5, -44, 12, brown, "#5b3a17", 1)
    p.oval(9, -41, 8, 8, light)
    p.circ(11, -47, 1.9, "#1b1b1b")
    p.circ(5, -47, 1.9, "#1b1b1b")
    p.oval(12, -41, 2, 1.4, "#5b3a17")
    p.arc(10, -38, 4.5, 3, 200, 140, "#5b3a17", 1.5)


def animal_penguin(p):
    p.oval(0, 1, 12, 3, "#9fc4d6")
    p.poly([(-8, -31), (-14, -17), (-10, -13), (-7, -26)], "#1b1b1b")
    p.oval(0, -20, 9.5, 20, "#232323")
    p.oval(2, -17, 6.3, 15.5, "#f6f6f6")
    p.circ(1, -42, 7.5, "#232323")
    p.poly([(7, -43), (14, -40.5), (7, -38.5)], "#f59e0b", "#b45309")
    p.circ(4, -44, 2, "white")
    p.circ(4.6, -44, 1, "#111")
    p.oval(-3, 0, 4.5, 2, "#f59e0b")
    p.oval(5, 0, 4.5, 2, "#f59e0b")


# ---------------- enclosures ----------------
def enclosure_static(c, name):
    """Terrain and scenery of the enclosure (drawn once, tag 'enc')."""
    cx, cy = enc_center(name)
    p = Pen(c, cx, cy, 1.0, "enc")
    if name == "Lion":                        # African savanna, rocky wall
        p.rect(-62, -50, 62, -12, "#b6a081")
        p.poly([(-62, -50), (-28, -50), (-34, -30), (-62, -22)], "#a38c6c")
        p.poly([(10, -50), (40, -50), (34, -28), (14, -26)], "#c4b08e")
        p.poly([(40, -50), (62, -50), (62, -20), (48, -22)], "#9c8666")
        p.rect(-62, -12, 62, 50, "#dcc48e")
        for x, y in [(-48, 12), (-30, 38), (20, 32), (46, 14), (-8, 22), (30, 4)]:
            p.line([(x, y), (x - 3, y - 7)], "#b09248", 1.5)
            p.line([(x, y), (x + 3, y - 6)], "#b09248", 1.5)
        p.oval(46, 34, 13, 9, "#8f8a80", "#6c675e", 1)
        p.oval(44, 31, 7, 4, "#a8a398")
        p.line([(-50, 28), (-50, -18)], "#6b4a2a", 5)
        p.line([(-50, -4), (-40, -14)], "#6b4a2a", 3)
        p.line([(-50, 6), (-58, -4)], "#6b4a2a", 3)
    elif name == "Elephant":                  # trees, dirt, mud, moat
        p.rect(-62, -50, 62, -14, "#bfe0ee")
        for x in (-48, -22, 6, 32, 56):
            p.circ(x, -30, 17, "#4f8f45")
            p.circ(x + 6, -38, 13, "#5da552")
        p.rect(-62, -14, 62, 36, "#c9b48a")
        p.oval(-34, 22, 17, 6, "#8c7a5a")
        p.oval(48, 14, 9, 7, "#968f84", "#6c675e", 1)
        p.rect(-62, 36, 62, 50, "#6fb1d0")
        for x in (-44, -8, 28, 50):
            p.line([(x, 41), (x + 10, 41)], "#a9d8ec", 2)
        p.rect(-62, 34, 62, 38, "#9b9486")
    elif name == "Giraffe":                   # acacia tree + grass
        p.rect(-62, -50, 62, -8, "#cde8f5")
        p.rect(-62, -8, 62, 50, "#b9cf8a")
        p.line([(40, 30), (40, -22)], "#6b4a2a", 6)
        p.oval(40, -26, 30, 9, "#5f9a3e", "#477a2e", 1)
        p.oval(30, -32, 18, 6, "#6cae48")
        for x, y in [(-50, 30), (-20, 40), (10, 36), (-40, 8)]:
            p.line([(x, y), (x - 2, y - 6)], "#8fae5e", 1.5)
            p.line([(x, y), (x + 3, y - 5)], "#8fae5e", 1.5)
        p.rect(-60, 22, -38, 34, "#8a6a42", "#5e4529", 1)       # hay feeder
        p.oval(-49, 22, 11, 3, "#d6c26a")
    elif name == "Monkey":                    # jungle gym
        p.rect(-62, -50, 62, 50, "#3f8a45")
        for x, y, r in [(-50, -38, 16), (-20, -44, 15), (14, -42, 17), (46, -40, 16), (-56, -10, 12), (58, -8, 12)]:
            p.circ(x, y, r, "#2f7a3a")
            p.circ(x + 4, y - 4, r * 0.6, "#4b9c50")
        p.rect(-62, 30, 62, 50, "#8a6b45")
        for x in (-50, -20, 20, 48):
            p.line([(x, 34), (x - 2, 28)], "#5f9a3e", 2)
        p.line([(-48, 30), (-48, -34)], "#6b4a2a", 6)
        p.line([(48, 30), (48, -34)], "#6b4a2a", 6)
        p.line([(-52, -28), (52, -28)], "#6b4a2a", 5)
        p.line([(-20, -28), (-20, -4)], "#d9c28a", 2, dash=(3, 2))   # rope
        p.rect(-24, 20, 26, 26, "#a67c52", "#6d4c2a", 1)           # platform
        p.rect(-20, 26, -16, 50, "#6b4a2a")
        p.rect(18, 26, 22, 50, "#6b4a2a")
    elif name == "Penguin":                   # ice + pool
        p.rect(-62, -50, 62, -6, "#d3eaf7")
        p.poly([(-62, -50), (-20, -50), (-34, -24), (-62, -10)], "#eaf6fd")
        p.poly([(20, -50), (62, -50), (62, -22), (40, -18)], "#c1dff0")
        p.rect(-62, -6, 62, 14, "#f7fcff")
        p.rect(-62, 14, 62, 50, "#4fa8d6")
        for x, y in [(-40, 24), (-5, 32), (30, 26), (48, 40), (-20, 44)]:
            p.line([(x, y), (x + 14, y)], "#9bd2ea", 2)
        p.oval(-48, 12, 12, 6, "#a7aeb4", "#7b838a", 1)
        p.oval(50, 10, 10, 5, "#b3b9be", "#7b838a", 1)
    p.rect(-62, -50, 62, 50, "", "#5a4a3a", 2)


def enclosure_front(c, name, t):
    """Animals + the barrier in front of them (cage bars / moat / fence / glass)."""
    cx, cy = enc_center(name)
    if name == "Lion":
        animal_lion(Pen(c, cx - 8, cy + 36 + math.sin(t * 1.6) * 0.8, 0.8))
        p = Pen(c, cx, cy, 1.0)
        for x in range(-60, 62, 9):
            p.line([(x, -50), (x, 50)], "#454a50", 2)
        p.line([(-62, -48), (62, -48)], "#2f3338", 4)
        p.line([(-62, 48), (62, 48)], "#2f3338", 4)
        p.line([(-62, 0), (62, 0)], "#454a50", 1.5)
    elif name == "Elephant":
        animal_elephant(Pen(c, cx - 14, cy + 30 + math.sin(t * 1.3) * 0.8, 0.78))
        p = Pen(c, cx, cy, 1.0)
        for x in range(-60, 63, 30):
            p.line([(x, 20), (x, 50)], "#5a6168", 4)
        for y in (24, 31):
            p.line([(-62, y), (62, y)], "#6c747b", 1.5)
    elif name == "Giraffe":
        animal_giraffe(Pen(c, cx - 8, cy + 40 + math.sin(t * 1.4) * 0.6, 0.57))
        p = Pen(c, cx, cy, 1.0)
        for x in range(-58, 62, 20):
            p.rect(x - 2, 18, x + 2, 50, "#8a6a42", "#5e4529", 1)
        for y in (26, 40):
            p.rect(-62, y - 2, 62, y + 2, "#9b7a4e", "#5e4529", 1)
    elif name == "Monkey":
        animal_monkey(Pen(c, cx + 2, cy + 20 + math.sin(t * 2.4) * 1.0, 1.0))
        p = Pen(c, cx, cy, 1.0)
        for x in range(-60, 62, 10):
            p.line([(x, -50), (x, 50)], "#6f777d", 1)
        for y in range(-48, 50, 10):
            p.line([(-62, y), (62, y)], "#6f777d", 1)
        p.rect(-62, -50, 62, 50, "", "#4a5056", 3)
    elif name == "Penguin":
        for dx, s, ph in ((-30, 0.8, 0.0), (0, 1.0, 1.7), (30, 0.72, 3.1)):
            animal_penguin(Pen(c, cx + dx, cy + 10 + math.sin(t * 2 + ph) * 1.2, s))
        p = Pen(c, cx, cy, 1.0)
        p.line([(-50, -48), (-24, 48)], "#ffffff", 3)
        p.line([(-38, -48), (-20, 0)], "#e8f6ff", 2)
        p.line([(30, -48), (50, 20)], "#ffffff", 3)
        p.rect(-62, -50, 62, 50, "", "#8fb8cc", 4)


# ---------------- map scenery (static) ----------------
def draw_background(c):
    rng = random.Random(11)
    c.create_rectangle(0, 0, W, H, fill="#8fc46b", outline="", tags="bg")
    for _ in range(60):
        x, y = rng.randint(0, W), rng.randint(0, H)
        col = rng.choice(["#98cc73", "#86bb62", "#9ed07a"])
        c.create_oval(x - 55, y - 28, x + 55, y + 28, fill=col, outline="", tags="bg")
    # lake
    lx, ly, rx, ry = LAKE
    c.create_oval(lx - rx - 8, ly - ry - 8, lx + rx + 8, ly + ry + 8, fill="#d8cfa6", outline="", tags="bg")
    c.create_oval(lx - rx, ly - ry, lx + rx, ly + ry, fill="#5fb0d6", outline="#3f8fb5", width=2, tags="bg")
    c.create_oval(lx - rx + 14, ly - ry + 8, lx + 10, ly - 4, fill="#7cc4e6", outline="", tags="bg")
    for x, y in [(lx + 30, ly + 12), (lx - 40, ly + 18), (lx + 8, ly - 18)]:
        c.create_oval(x - 7, y - 4, x + 7, y + 4, fill="#4f9a4a", outline="", tags="bg")
    # buildings
    for name, x1, y1, x2, y2, roof in BUILDINGS:
        c.create_rectangle(x1 + 4, y1 + 5, x2 + 4, y2 + 5, fill="#6f8f55", outline="", tags="bg")
        c.create_rectangle(x1, y1, x2, y2, fill=roof, outline="#333", width=2, tags="bg")
        c.create_text((x1 + x2) / 2, (y1 + y2) / 2 + 1, text=name, fill="white",
                      font=("Arial", 9, "bold"), tags="bg")
    # picnic tables
    for x, y in [(560, 590), (600, 595), (640, 590)]:
        c.create_rectangle(x - 16, y - 8, x + 16, y + 8, fill="#a67c52", outline="#5e4529", tags="bg")
        c.create_rectangle(x - 16, y - 14, x + 16, y - 10, fill="#8a6a42", outline="", tags="bg")
        c.create_rectangle(x - 16, y + 10, x + 16, y + 14, fill="#8a6a42", outline="", tags="bg")
    # info kiosk
    c.create_oval(112, 502, 148, 538, fill="#e8e1d0", outline="#5e4529", width=2, tags="bg")
    c.create_oval(118, 508, 142, 532, fill="#c0504d", outline="", tags="bg")
    c.create_text(130, 548, text="Info", font=("Arial", 8, "bold"), fill="#333", tags="bg")
    # flower beds near the gate
    for bx, by in [(30, 480), (110, 590)]:
        for _ in range(18):
            fx, fy = bx + rng.randint(-18, 18), by + rng.randint(-10, 10)
            c.create_oval(fx - 3, fy - 3, fx + 3, fy + 3,
                          fill=rng.choice(["#f06292", "#ffd54f", "#fff", "#ba68c8"]), outline="", tags="bg")
    # trees (kept away from paths, enclosures, buildings and the lake)
    def free(x, y):
        if not (22 < x < W - 22 and 22 < y < H - 22):
            return False
        if any(seg_dist(x, y, a, b) < 32 for a, b in EDGES):
            return False
        for n, (nx, ny, k) in NODES.items():
            if math.hypot(x - nx, y - ny) < 45:
                return False
            if k == "animal":
                ex, ey = enc_center(n)
                if abs(x - ex) < ENC_HALF[0] + 30 and abs(y - ey) < ENC_HALF[1] + 34:
                    return False
        for _, x1, y1, x2, y2, _ in BUILDINGS:
            if x1 - 28 < x < x2 + 28 and y1 - 28 < y < y2 + 28:
                return False
        if ((x - lx) / (rx + 28)) ** 2 + ((y - ly) / (ry + 28)) ** 2 < 1:
            return False
        if 530 < x < 670 and 560 < y < 620:
            return False
        if 100 < x < 160 and 490 < y < 560:
            return False
        return True
    trees = []
    for _ in range(900):
        x, y = rng.randint(0, W), rng.randint(0, H)
        if free(x, y) and all(math.hypot(x - tx, y - ty) > 38 for tx, ty in trees):
            trees.append((x, y))
        if len(trees) >= 50:
            break
    for x, y in trees:
        r = rng.randint(15, 21)
        c.create_oval(x - r + 5, y - r + 8, x + r + 5, y + r + 8, fill="#6e9c52", outline="", tags="bg")
        c.create_oval(x - r, y - r, x + r, y + r, fill="#2f7d37", outline="#256a2d", tags="bg")
        c.create_oval(x - r + 4, y - r + 3, x + r - 6, y + r - 7, fill="#3e9446", outline="", tags="bg")
        c.create_oval(x - r + 7, y - r + 5, x - 2, y - 3, fill="#58ad5c", outline="", tags="bg")
    # perimeter hedge
    c.create_rectangle(4, 4, W - 4, H - 4, fill="", outline="#3b7a33", width=8, tags="bg")
