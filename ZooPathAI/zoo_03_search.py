"""Uniform-Cost Search, A*, route costs, and formatting helpers."""
import heapq
import math

from zoo_05_map import EDGES, GRAPH, NODES, WALK_SPEED, ekey, length_m

def edge_time(a, b, mult):
    return length_m(a, b) / WALK_SPEED * mult.get(ekey(a, b), 1.0)


def heuristic(n, goal):
    """Straight-line distance / speed (admissible: multiplier >= 1)."""
    return length_m(n, goal) / WALK_SPEED


def a_star(start, goal, mult, use_heuristic=True, ignore_congestion=False):
    """Return (path, cost_seconds, nodes_expanded)."""
    m = {} if ignore_congestion else mult
    h = (lambda n: heuristic(n, goal)) if use_heuristic else (lambda n: 0.0)
    frontier = [(h(start), 0.0, start)]
    g, parent, closed, expanded = {start: 0.0}, {start: None}, set(), 0
    while frontier:
        _, gn, n = heapq.heappop(frontier)
        if n in closed:
            continue
        if n == goal:                       # goal test when popped (Ch.2.4)
            path = []
            while n is not None:
                path.append(n)
                n = parent[n]
            return path[::-1], gn, expanded
        closed.add(n)
        expanded += 1
        for nb in GRAPH[n]:
            ng = gn + edge_time(n, nb, m)
            if nb not in g or ng < g[nb]:
                g[nb] = ng
                parent[nb] = n
                heapq.heappush(frontier, (ng + h(nb), ng, nb))
    return None, math.inf, expanded


def path_time(path, mult):
    return sum(edge_time(a, b, mult) for a, b in zip(path, path[1:]))


NAIVE = {}               # visitors only know shortest-DISTANCE routes
for _s in NODES:
    for _g in NODES:
        if _s != _g:
            NAIVE[(_s, _g)] = a_star(_s, _g, {}, ignore_congestion=True)[0]


def fmt_time(sec):
    sec = int(round(sec))
    return f"{sec // 60}m {sec % 60:02d}s"
