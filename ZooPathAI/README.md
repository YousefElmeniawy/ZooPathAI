# Zoo Navigator

A real-time zoo simulation and route-planning application built with Python and Tkinter.

Zoo Navigator represents a zoo as a weighted graph and helps the player reach any animal using a minimum-time route. The route cost changes dynamically because visitors create congestion on the paths. The player uses A* search with a live congestion model, while the project also compares the result with Uniform-Cost Search and a shortest-distance route that ignores traffic.

## Project idea

The application opens a virtual zoo containing five animals, a gate, junctions, paths, buildings, trees, a lake, visitors, and a player avatar. Visitors move around the zoo automatically. Their positions create natural traffic on the paths, and random feeding-time events attract visitors to a selected animal.

The player can:

- Click an animal or the gate to start a trip.
- Set the starting point at the gate, an animal deck, or any junction.
- Right-click a node to set it as the starting point.
- Click a path to add, increase, or remove a manual jam.
- Pause and resume the simulation.
- Change the simulation speed.
- Restart the simulation or clear manual jams.
- Watch the route change when congestion makes another path faster.

## Main features

### Dynamic congestion

Congestion is calculated from the number of visitors currently walking on each edge. A crowded path increases its congestion multiplier, which reduces the effective walking speed of everyone using it, including the player.

The travel-time model is:

```text
edge time = edge length / walking speed × congestion multiplier
```

### A* route planning

The player uses A* with:

```text
f(n) = g(n) + h(n)
```

- `g(n)` is the actual travel time from the start node to the current node.
- `h(n)` is the straight-line travel-time estimate to the goal.
- `f(n)` is the priority used by the search.

The heuristic uses straight-line distance divided by walking speed. It does not assume extra congestion, so it does not overestimate the remaining cost.

### UCS comparison

The project runs the same search without a heuristic. When `h(n) = 0`, A* behaves as Uniform-Cost Search. The interface displays the number of nodes expanded by both A* and UCS.

### Naive shortest-distance comparison

Visitors use precomputed routes that ignore congestion. The player interface displays this route as a dashed gray line when it differs from the live fastest route.

### Graph-based map

The zoo is stored as a graph:

- Nodes represent the gate, junctions, and animal locations.
- Edges represent walkable paths.
- Edge weights depend on physical length, walking speed, and congestion.

## Project structure

```text
zoo_navigator_ordered/
├── README.md
├── zoo_01_app.py
├── zoo_02_simulation.py
├── zoo_03_search.py
├── zoo_04_art.py
├── zoo_05_map.py
└── zoo_06_navigator.py
```

The numbering reflects the recommended difficulty order, from hardest to easiest. It does not represent the import order.

## File descriptions

| File | Responsibility | Difficulty |
|---|---|---:|
| `zoo_01_app.py` | Tkinter window, controls, mouse events, rendering loop, information panel, and application integration | Very hard |
| `zoo_02_simulation.py` | Visitor movement, player movement, events, congestion, trips, and live re-planning | Hard |
| `zoo_03_search.py` | A*, UCS mode, edge costs, heuristics, route timing, and naive routes | Medium to hard |
| `zoo_04_art.py` | Canvas drawing helpers, animal drawings, enclosures, background, trees, lake, and buildings | Medium in size; easier in logic |
| `zoo_05_map.py` | Nodes, edges, graph construction, map constants, dimensions, and geometry helpers | Easy |
| `zoo_06_navigator.py` | Program entry point that imports and calls `main` | Easiest |

## Module dependency flow

```text
zoo_06_navigator.py
        │
        ▼
zoo_01_app.py ───────────────┐
        │                      │
        ▼                      ▼
zoo_02_simulation.py     zoo_04_art.py
        │                      │
        ▼                      ▼
zoo_03_search.py ───────► zoo_05_map.py
```

### How the modules work together

1. `zoo_06_navigator.py` imports `main` from `zoo_01_app.py`.
2. `zoo_01_app.py` creates the Tkinter window and connects all components.
3. `zoo_02_simulation.py` updates visitors, the player, events, and congestion.
4. `zoo_03_search.py` calculates routes using A* or UCS-style search.
5. `zoo_04_art.py` draws the visual scene on the Canvas.
6. `zoo_05_map.py` provides shared nodes, edges, dimensions, and geometry functions.

## Requirements

- Python 3.10 or newer is recommended.
- Tkinter must be available in the selected Python installation.
- No third-party Python packages are required.

### Checking Tkinter

Run:

```bash
python -c "import tkinter; print('Tkinter is available')"
```

On Ubuntu or Debian, install Tkinter if necessary:

```bash
sudo apt update
sudo apt install python3-tk
```

The original project uses Tkinter, so it must be run in an environment with a graphical desktop session.

## Installation and running

Clone the repository or download the project files:

```bash
git clone https://github.com/YousefElmeniawy/ZooPathAI.git
cd zoo_navigator_ordered
```

Run the entry point:

```bash
python zoo_06_navigator.py
```

On systems where Python 3 is invoked with `python3`:

```bash
python3 zoo_06_navigator.py
```

Keep all six Python files in the same directory. Only `zoo_06_navigator.py` should be executed directly. The other files are imported modules.

## Optional animal images

The program works without image files because all animals are drawn with Canvas shapes. To use optional images, create an `animals` directory beside the Python files and add PNG files with these names:

```text
animals/
├── lion.png
├── elephant.png
├── giraffe.png
├── monkey.png
└── penguin.png
```

The application automatically loads a valid image when available. If an image is missing or invalid, it uses the built-in drawing instead.

## Controls

| Action | Result |
|---|---|
| Left-click an animal or the gate | Set it as the destination in Go mode |
| Select Start mode, then click a node | Move the player's start point |
| Right-click a node | Set that node as the start point immediately |
| Click a path | Cycle through manual congestion levels |
| Pause | Stop or resume simulation updates |
| Clear jams | Remove manually added jams |
| Restart | Create a new simulation |
| Speed `x4`, `x8`, `x16` | Change simulation time speed |

## Important classes and functions

### `zoo_01_app.py`

- `main()` starts the Tkinter application.
- `ZooApp.__init__()` creates the window, controls, Canvas, and simulation.
- `node_at()` detects the node under the mouse.
- `on_click()` handles destinations, start points, and manual jams.
- `tick()` advances the simulation and schedules the next frame.
- `render()` draws the current state.
- `update_info()` updates the side information panel.

### `zoo_02_simulation.py`

- `Walker` stores the state and position of a moving person.
- `Sim` owns the complete simulation state.
- `update_mult()` calculates congestion multipliers.
- `step()` performs one simulation update.
- `npc_route()` creates visitor routes.
- `step_player()` performs live A* re-planning.
- `route_info()` prepares route comparison data for the UI.

### `zoo_03_search.py`

- `edge_time()` calculates the time cost of an edge.
- `heuristic()` calculates the admissible straight-line estimate.
- `a_star()` performs A* and can operate as UCS when the heuristic is disabled.
- `path_time()` calculates the time of an entire route.
- `NAIVE` stores shortest-distance routes that ignore congestion.
- `fmt_time()` formats seconds for display.

### `zoo_04_art.py`

- `Pen` provides local-coordinate drawing helpers.
- `animal_lion()`, `animal_elephant()`, `animal_giraffe()`, `animal_monkey()`, and `animal_penguin()` draw animals.
- `enclosure_static()` draws fixed enclosure scenery.
- `enclosure_front()` draws animated animals and barriers.
- `draw_background()` draws the zoo environment.

### `zoo_05_map.py`

- `NODES` stores map locations and types.
- `EDGES` stores walkable connections.
- `GRAPH` stores neighbor lists for search.
- `ekey()` creates direction-independent edge keys.
- `length_m()` converts pixel distance into meters.
- `enc_center()` calculates enclosure centers.
- `seg_dist()` measures distance from a point to a path segment.

### `zoo_06_navigator.py`

- Imports `main`.
- Uses the standard `if __name__ == "__main__"` guard.
- Starts the application.

## Design decisions

### Why separate the project into modules?

The original program contains several independent responsibilities. Separating them makes the project easier to understand, test, present, and maintain:

- Map data can change without editing the UI.
- Search logic can be tested without drawing.
- Simulation rules can change without rewriting animal artwork.
- The UI remains responsible for interaction and presentation.

### Why use a fixed random generator for the background?

The background uses a fixed seed so trees, flowers, and textures stay in the same positions between runs. The visitor simulation uses its own random generator so its behavior remains independent from the scenery.

### Why re-plan only the player route?

The project models visitors as agents with limited route knowledge. They follow naive or personal routes. The player represents the intelligent navigator and reacts to live congestion using A*.

## Suggested team distribution

- **Python expert 1:** `zoo_01_app.py`
- **Python expert 2:** `zoo_02_simulation.py`
- **Beginner with guidance:** `zoo_03_search.py`
- **Beginner:** `zoo_04_art.py`
- **Beginner:** `zoo_05_map.py`
- **Beginner:** `zoo_06_navigator.py`

The two experts should review the search and art modules with the other team members before the project discussion.

## Discussion points

1. Why is the zoo represented as a graph?
2. What is the difference between A* and UCS?
3. Why is the straight-line heuristic admissible?
4. How does the number of visitors change travel time?
5. Why is `frozenset` used for edge keys?
6. Why does the player re-plan at junctions?
7. Why are static and dynamic Canvas objects drawn separately?
8. Why is `root.after()` used instead of a blocking loop?
9. Why do visitors use naive routes while the player uses live A*?
10. What happens if `root.mainloop()` is removed?

## Arabic summary / ملخص عربي

`Zoo Navigator` هو برنامج يحاكي حديقة حيوان ويحسب أسرع مسار زمنيًا من أي نقطة إلى أي حيوان. الازدحام يتغير حسب عدد الزوار الموجودين على الطرق، واللاعب يستخدم A* لإعادة تخطيط المسار عند تغير الظروف.

الملفات الستة مرتبة من الأصعب إلى الأسهل:

1. `zoo_01_app.py`: الواجهة والتفاعل والرسم الدوري.
2. `zoo_02_simulation.py`: حركة الزوار واللاعب والازدحام والأحداث.
3. `zoo_03_search.py`: A* وUCS وحساب تكلفة الطرق.
4. `zoo_04_art.py`: رسم الحيوانات والأقفاص والخلفية.
5. `zoo_05_map.py`: بيانات الخريطة والعقد والمسارات.
6. `zoo_06_navigator.py`: ملف التشغيل الرئيسي.

لتشغيل المشروع، ضع الملفات الستة في مجلد واحد ثم نفذ:

```bash
python zoo_06_navigator.py
```

