"""Zoo map data, constants, graph construction, and geometry helpers."""
import math

PX_TO_M = 0.5            # 1 pixel = 0.5 m
WALK_SPEED = 1.2         # m/s

NODES = {                # name: (x, y, kind)   (animal nodes = viewing decks)
    "Gate":     (70, 560, "gate"),
    "J1":       (250, 480, "junction"),
    "J2":       (470, 530, "junction"),
    "J3":       (700, 470, "junction"),
    "J4":       (330, 320, "junction"),
    "J5":       (560, 320, "junction"),
    "Lion":     (140, 340, "animal"),
    "Monkey":   (230, 170, "animal"),
    "Giraffe":  (480, 150, "animal"),
    "Elephant": (790, 345, "animal"),
    "Penguin":  (740, 560, "animal"),
}
EDGES = [
    ("Gate", "J1"), ("Gate", "Lion"), ("Lion", "J4"), ("J1", "J4"),
    ("J1", "J2"), ("J2", "J3"), ("J2", "Penguin"), ("J3", "Penguin"),
    ("J3", "J5"), ("J3", "Elephant"), ("J5", "Elephant"), ("J4", "J5"),
    ("J4", "Monkey"), ("J4", "Giraffe"), ("J5", "Giraffe"), ("Monkey", "Giraffe"),
]
ANIMALS = [n for n, v in NODES.items() if v[2] == "animal"]
POPULARITY = {"Lion": 1.3, "Elephant": 1.3, "Giraffe": 1.0, "Monkey": 1.0,
              "Penguin": 1.1, "Gate": 0.3}


def ekey(a, b):
    return frozenset((a, b))


def length_m(a, b):
    (x1, y1, _), (x2, y2, _) = NODES[a], NODES[b]
    return math.hypot(x1 - x2, y1 - y2) * PX_TO_M


GRAPH = {n: [] for n in NODES}
for _a, _b in EDGES:
    GRAPH[_a].append(_b)
    GRAPH[_b].append(_a)
# Drawing/layout constants
W, H = 900, 640
ENC_HALF = (62, 50)
ENC_OFFSET = {"Lion": (0, -64), "Monkey": (0, -64), "Giraffe": (0, -64),
              "Elephant": (0, -64), "Penguin": (76, 0)}
BUILDINGS = [
    ("Restrooms", 25, 48, 95, 92, "#8d9aa6"),
    ("Cafe", 635, 80, 745, 140, "#c0504d"),
    ("Gift Shop", 300, 570, 400, 610, "#3f6fb5"),
]
LAKE = (430, 410, 75, 40)


def enc_center(name):
    x, y, _ = NODES[name]
    ox, oy = ENC_OFFSET[name]
    return x + ox, y + oy


def seg_dist(px, py, a, b):
    x1, y1, _ = NODES[a]
    x2, y2, _ = NODES[b]
    dx, dy = x2 - x1, y2 - y1
    t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

