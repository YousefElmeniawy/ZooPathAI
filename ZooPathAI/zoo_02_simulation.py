"""Live visitor and player simulation."""
import random
from collections import deque

from zoo_05_map import ANIMALS, EDGES, NODES, POPULARITY, WALK_SPEED, ekey, length_m
from zoo_03_search import NAIVE, a_star, edge_time, fmt_time, path_time

class Walker:
    def __init__(self, node, color, speed=WALK_SPEED):
        self.node, self.next, self.s = node, None, 0.0
        self.path, self.pause = [], 0.0
        self.speed, self.color = speed, color
        self.goal, self.plan = None, None            # used by the player only

    def pos(self):
        x1, y1, _ = NODES[self.node]
        if self.next is None:
            return x1, y1
        x2, y2, _ = NODES[self.next]
        f = self.s / max(length_m(self.node, self.next), 1e-9)
        return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f


class Sim:
    NPC_COUNT = 24
    COLORS = ["#e57373", "#ba68c8", "#4db6ac", "#ffb74d", "#7986cb",
              "#f06292", "#81c784", "#a1887f", "#4fc3f7", "#dce775"]

    def __init__(self, seed=None, start="Gate"):
        self.rng = random.Random(seed)
        self.t = 0.0
        self.mult = {}
        self.extra = {}                    # manual jams: ekey -> 0/1/2
        self.event = None                  # [animal, seconds_left]
        self.next_event = 90.0
        self.log = deque(maxlen=6)
        self.last_trip = ""
        self.reroutes = 0
        self.trip_start, self.trip_eta0 = 0.0, 0.0
        nodes = list(NODES)
        self.npcs = []
        for i in range(self.NPC_COUNT):
            w = Walker(self.rng.choice(nodes), self.rng.choice(self.COLORS),
                       WALK_SPEED * self.rng.uniform(0.85, 1.2))
            w.pause = self.rng.uniform(0, 20)
            self.npcs.append(w)
        self.start_node = start
        self.player = Walker(start, "#1565c0")
        for _ in range(1600):              # pre-warm: crowd is already spread out
            self.step(0.5, quiet=True)
        self.log.clear()

    # ---------------- congestion model ----------------
    def update_mult(self):
        counts = {}
        for w in self.npcs + [self.player]:
            if w.next is not None:
                k = ekey(w.node, w.next)
                counts[k] = counts.get(k, 0) + 1
        m = {}
        for a, b in EDGES:
            k = ekey(a, b)
            crowd = counts.get(k, 0) * 100.0 / max(length_m(a, b), 50.0)
            val = 1.0 + 0.35 * max(0.0, crowd - 1.0) + (0, 1.5, 3.0)[self.extra.get(k, 0)]
            m[k] = min(4.5, val)
        self.mult = m

    # ---------------- stepping ----------------
    def step(self, dt, quiet=False):
        self.t += dt
        self.update_events(dt, quiet)
        self.update_mult()
        for w in self.npcs:
            self.step_npc(w, dt)
        self.step_player(dt)

    def update_events(self, dt, quiet):
        if self.event:
            self.event[1] -= dt
            if self.event[1] <= 0:
                self.event = None
                self.next_event = self.t + self.rng.uniform(120, 200)
        elif self.t >= self.next_event:
            animal = self.rng.choice(ANIMALS)
            self.event = [animal, 100.0]
            if not quiet:
                self.log.append(f"[{fmt_time(self.t)}] Feeding time at {animal}!")
            for w in self.npcs:            # crowd at animals heads there now
                if w.next is None and self.rng.random() < 0.6 and w.node != animal:
                    w.pause, w.path = 0.0, list(self.npc_route(w.node, animal)[1:])

    def pick_dest(self, node):
        if self.event and self.event[0] != node and self.rng.random() < 0.7:
            return self.event[0]
        names = [n for n in ANIMALS + ["Gate"] if n != node]
        return self.rng.choices(names, [POPULARITY[n] for n in names])[0]

    def npc_route(self, a, b):
        """Visitors don't see jams: half take the shortest route, half a personal variant."""
        if self.rng.random() < 0.5:
            return NAIVE[(a, b)]
        taste = {ekey(x, y): self.rng.uniform(1.0, 2.2) for x, y in EDGES}
        return a_star(a, b, taste)[0]

    def move(self, w, dt):
        """Advance along the current edge. Returns True on reaching a node."""
        L = length_m(w.node, w.next)
        v = w.speed / self.mult.get(ekey(w.node, w.next), 1.0)   # crowds slow us
        w.s += v * dt
        if w.s >= L:
            w.node, w.next, w.s = w.next, None, 0.0
            return True
        return False

    def step_npc(self, w, dt):
        if w.next is None:
            if w.pause > 0:
                w.pause -= dt
                return
            if not w.path:
                w.path = list(self.npc_route(w.node, self.pick_dest(w.node))[1:])
            w.next = w.path.pop(0)
        if self.move(w, dt) and not w.path:
            w.pause = self.rng.uniform(8, 35)

    # ---------------- player ----------------
    def set_goal(self, name):
        p = self.player
        if p.next is None and p.node == name:
            return
        p.goal, p.plan = name, None
        self.trip_start = self.t
        self.trip_eta0 = self.route_info()["eta"]
        self.log.append(f"[{fmt_time(self.t)}] Going to {name}, ETA {fmt_time(self.trip_eta0)}")

    def set_start(self, name):
        """Teleport the player to ANY node and cancel the current trip."""
        p = self.player
        p.node, p.next, p.s = name, None, 0.0
        p.goal, p.plan = None, None
        self.start_node = name
        self.log.append(f"[{fmt_time(self.t)}] Start point set to {name}")

    def finish_trip(self):
        p = self.player
        took = self.t - self.trip_start
        self.last_trip = (f"Arrived at {p.goal}: took {fmt_time(took)} "
                          f"(first estimate {fmt_time(self.trip_eta0)})")
        self.log.append(f"[{fmt_time(self.t)}] {self.last_trip}")
        p.goal, p.plan = None, None

    def step_player(self, dt):
        p = self.player
        if p.next is None:
            if p.goal is None:
                return
            if p.node == p.goal:
                return self.finish_trip()
            new = a_star(p.node, p.goal, self.mult)[0]
            if p.plan and p.node in p.plan:
                old = p.plan[p.plan.index(p.node):]
                if new != old:
                    self.reroutes += 1
                    self.log.append(f"[{fmt_time(self.t)}] Jam ahead! Rerouted at {p.node}")
            p.plan, p.next, p.s = new, new[1], 0.0
        if self.move(p, dt) and p.node == p.goal:
            self.finish_trip()

    def route_info(self):
        """Best route from where the player will next decide, plus comparisons."""
        p = self.player
        if p.goal is None:
            return None
        if p.next is None:
            sn, base = p.node, 0.0
        else:
            sn = p.next
            base = (length_m(p.node, p.next) - p.s) / WALK_SPEED * \
                self.mult.get(ekey(p.node, p.next), 1.0)
        route, cost, ea = a_star(sn, p.goal, self.mult)
        _, _, eu = a_star(sn, p.goal, self.mult, use_heuristic=False)
        naive = NAIVE[(sn, p.goal)] if sn != p.goal else [sn]
        return {"route": route, "eta": base + cost, "exp_a": ea, "exp_u": eu,
                "naive": naive, "naive_eta": base + path_time(naive, self.mult)}

