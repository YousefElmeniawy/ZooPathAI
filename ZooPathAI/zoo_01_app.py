"""Tkinter application and rendering logic."""
import math
import os
import time
from zoo_04_art import draw_background, enclosure_front, enclosure_static
from zoo_05_map import ANIMALS, EDGES, ENC_HALF, H, NODES, W, ekey, enc_center, seg_dist
from zoo_03_search import fmt_time
from zoo_02_simulation import Sim

def main():
    # Keep Tkinter imports inside main, matching the original single-file program.
    import tkinter as tk
    from tkinter import ttk

    class ZooApp:
        def __init__(self, root):
            self.root = root
            root.title("Zoo Navigator - live zoo simulation + A* with congestion")
            root.resizable(False, False)
            self.sim = Sim()
            self.speed = tk.IntVar(value=8)
            self.mode = tk.StringVar(value="go")
            self.paused = False
            self.hover = None
            self.frame = 0
            self.last = time.perf_counter()

            self.canvas = tk.Canvas(root, width=W, height=H, bg="#8fc46b", highlightthickness=0)
            self.canvas.grid(row=0, column=0)
            self.canvas.bind("<Button-1>", self.on_click)
            self.canvas.bind("<Button-3>", self.on_right_click)
            self.canvas.bind("<Button-2>", self.on_right_click)       # macOS
            self.canvas.bind("<Motion>", self.on_motion)
            draw_background(self.canvas)
            for name in ANIMALS:
                enclosure_static(self.canvas, name)

            # optional photos
            self.photos = {}
            folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "animals")
            for name in ANIMALS:
                f = os.path.join(folder, name.lower() + ".png")
                if os.path.exists(f):
                    try:
                        img = tk.PhotoImage(file=f)
                        k = max(1, math.ceil(img.width() / 112), math.ceil(img.height() / 90))
                        self.photos[name] = img.subsample(k) if k > 1 else img
                    except tk.TclError:
                        pass

            side = ttk.Frame(root, padding=10)
            side.grid(row=0, column=1, sticky="n")
            ttk.Label(side, text="When you click on the map:", font=("Arial", 10, "bold")).pack(anchor="w")
            ttk.Radiobutton(side, text="Go to an animal / the Gate", value="go",
                            variable=self.mode).pack(anchor="w")
            ttk.Radiobutton(side, text="Set my START point (any node)", value="start",
                            variable=self.mode).pack(anchor="w")
            ttk.Label(side, text="Tip: right-click any node = set start.\n"
                                 "Click a path = add / remove a jam.",
                      justify="left").pack(anchor="w", pady=(4, 6))
            row = ttk.Frame(side)
            row.pack(anchor="w")
            ttk.Label(row, text="Speed:").pack(side="left")
            for v in (4, 8, 16):
                ttk.Radiobutton(row, text=f"x{v}", value=v, variable=self.speed).pack(side="left")
            row2 = ttk.Frame(side)
            row2.pack(anchor="w", pady=4)
            self.pbtn = ttk.Button(row2, text="Pause", width=8, command=self.toggle)
            self.pbtn.pack(side="left")
            ttk.Button(row2, text="Clear jams", width=10, command=self.clear_jams).pack(side="left", padx=3)
            ttk.Button(row2, text="Restart", width=8, command=self.restart).pack(side="left")
            tk.Label(side, justify="left", anchor="w", font=("Arial", 9),
                     text="Path colour:  green = free,  orange = busy,  red = jammed"
                     ).pack(anchor="w", pady=2)
            self.info = tk.Label(side, text="", justify="left", anchor="nw",
                                 font=("Consolas", 10), width=44, wraplength=330)
            self.info.pack(anchor="w", pady=4)
            self.tick()

        # ---------------- controls ----------------
        def toggle(self):
            self.paused = not self.paused
            self.pbtn.config(text="Resume" if self.paused else "Pause")

        def clear_jams(self):
            self.sim.extra = {}

        def restart(self):
            self.sim = Sim(start=self.sim.start_node)

        @staticmethod
        def node_at(x, y, goals_only):
            for n, (nx, ny, k) in NODES.items():
                if k == "animal":
                    ex, ey = enc_center(n)
                    if abs(x - ex) <= ENC_HALF[0] + 4 and abs(y - ey) <= ENC_HALF[1] + 16:
                        return n
                    if abs(x - nx) <= 30 and abs(y - ny) <= 14:
                        return n
                elif k == "gate":
                    if abs(x - nx) <= 36 and abs(y - ny) <= 22:
                        return n
                elif not goals_only and math.hypot(x - nx, y - ny) <= 20:
                    return n
            return None

        def on_click(self, ev):
            start_mode = self.mode.get() == "start"
            n = self.node_at(ev.x, ev.y, goals_only=not start_mode)
            if n:
                return self.sim.set_start(n) if start_mode else self.sim.set_goal(n)
            for a, b in EDGES:
                if seg_dist(ev.x, ev.y, a, b) <= 9:
                    k = ekey(a, b)
                    self.sim.extra[k] = (self.sim.extra.get(k, 0) + 1) % 3
                    return

        def on_right_click(self, ev):
            n = self.node_at(ev.x, ev.y, goals_only=False)
            if n:
                self.sim.set_start(n)

        def on_motion(self, ev):
            start_mode = self.mode.get() == "start"
            self.hover = self.node_at(ev.x, ev.y, goals_only=not start_mode)
            self.canvas.config(cursor="hand2" if self.hover else "")

        # ---------------- main loop ----------------
        def tick(self):
            now = time.perf_counter()
            dt = min(now - self.last, 0.1)
            self.last = now
            if not self.paused:
                sim_dt = dt * self.speed.get()
                while sim_dt > 0:
                    step = min(sim_dt, 1.0)
                    self.sim.step(step)
                    sim_dt -= step
            self.render()
            self.frame += 1
            self.root.after(33, self.tick)

        def render(self):
            c, sim = self.canvas, self.sim
            c.delete("dyn")
            mult, p = sim.mult, sim.player
            info = sim.route_info()
            # ---- paved paths + live congestion marking
            for a, b in EDGES:
                m = mult.get(ekey(a, b), 1.0)
                col = "#2e9e4f" if m < 1.6 else "#f0a020" if m < 2.6 else "#d83a3a"
                x1, y1, _ = NODES[a]
                x2, y2, _ = NODES[b]
                c.create_line(x1, y1, x2, y2, width=17, fill="#8e887c", capstyle="round", tags="dyn")
                c.create_line(x1, y1, x2, y2, width=13, fill="#d3cec1", capstyle="round", tags="dyn")
                c.create_line(x1, y1, x2, y2, width=3, fill=col, dash=(9, 6), tags="dyn")
                if m >= 1.6:
                    c.create_text((x1 + x2) / 2 + 14, (y1 + y2) / 2 - 12, text=f"x{m:.1f}",
                                  fill=col, font=("Arial", 10, "bold"), tags="dyn")
            for n, (x, y, k) in NODES.items():              # round plazas at junctions
                if k == "junction":
                    c.create_oval(x - 18, y - 18, x + 18, y + 18, fill="#d6d1c4", outline="#8e887c",
                                  width=2, tags="dyn")
                    c.create_oval(x - 10, y - 10, x + 10, y + 10, fill="#c4beaf", outline="", tags="dyn")
                    c.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#555", outline="", tags="dyn")
                    c.create_text(x, y + 28, text=n, font=("Arial", 8, "bold"), fill="#3a3a3a", tags="dyn")
            # ---- planned route
            if info:
                px, py = p.pos()
                if info["naive"] != info["route"]:
                    pts = [px, py] + [v for n in info["naive"] for v in NODES[n][:2]]
                    c.create_line(*pts, fill="#555", width=4, dash=(7, 5), tags="dyn")
                pts = [px, py] + [v for n in info["route"] for v in NODES[n][:2]]
                if len(pts) >= 4:
                    c.create_line(*pts, fill="#1565c0", width=6, capstyle="round",
                                  joinstyle="round", tags="dyn")
            c.tag_raise("enc")                              # enclosures sit above path ends
            t = time.perf_counter()
            # ---- gate
            gx, gy, _ = NODES["Gate"]
            for sx in (-30, 30):
                c.create_rectangle(gx + sx - 7, gy - 16, gx + sx + 7, gy + 16, fill="#9c5b3c",
                                   outline="#5e3320", width=2, tags="dyn")
            c.create_rectangle(gx - 36, gy - 30, gx + 36, gy - 14, fill="#6d4c41", outline="#3e2a21",
                               width=2, tags="dyn")
            c.create_text(gx, gy - 22, text="ZOO ENTRANCE", fill="white", font=("Arial", 8, "bold"), tags="dyn")
            # ---- viewing decks, animals, signs
            for i, name in enumerate(ANIMALS):
                nx, ny, _ = NODES[name]
                ex, ey = enc_center(name)
                c.create_rectangle(nx - 28, ny - 11, nx + 28, ny + 11, fill="#a67c52",
                                   outline="#5e4529", width=2, tags="dyn")
                for x in range(nx - 21, nx + 28, 7):
                    c.create_line(x, ny - 10, x, ny + 10, fill="#8a6a42", tags="dyn")
                if name in self.photos:
                    c.create_image(ex, ey + 4, image=self.photos[name], tags="dyn")
                else:
                    enclosure_front(c, name, t + i)
                sel = p.goal == name
                hot = sim.event and sim.event[0] == name
                if sel or hot:
                    c.create_rectangle(ex - 66, ey - 54, ex + 66, ey + 54, fill="", width=4,
                                       outline="#1e88e5" if sel else "#f57c00", tags="dyn")
                top = ey - ENC_HALF[1]
                c.create_rectangle(ex - 46, top - 22, ex + 46, top - 5, fill="#5d4037",
                                   outline="#2e1c16", width=2, tags="dyn")
                c.create_text(ex, top - 13.5, text=name, fill="white", font=("Arial", 10, "bold"), tags="dyn")
                if hot:
                    c.create_text(ex, top - 34, text="FEEDING TIME!", font=("Arial", 9, "bold"),
                                  fill="#e65100", tags="dyn")
            # ---- start marker + hover ring
            sx, sy, _ = NODES[sim.start_node]
            c.create_oval(sx - 22, sy - 22, sx + 22, sy + 22, outline="#2e7d32", width=3,
                          dash=(4, 3), tags="dyn")
            c.create_line(sx + 16, sy - 6, sx + 16, sy - 34, fill="#444", width=2, tags="dyn")
            c.create_polygon(sx + 16, sy - 34, sx + 34, sy - 28, sx + 16, sy - 22, fill="#2e7d32",
                             outline="", tags="dyn")
            if self.hover and self.mode.get() == "start":
                hx, hy, _ = NODES[self.hover]
                c.create_oval(hx - 26, hy - 26, hx + 26, hy + 26, outline="#00897b", width=3, tags="dyn")
                c.create_text(hx, hy - 38, text=f"Start here? ({self.hover})",
                              font=("Arial", 9, "bold"), fill="#00695c", tags="dyn")
            # ---- visitors
            for w in sim.npcs:
                x, y = w.pos()
                c.create_oval(x - 4, y + 2, x + 4, y + 6, fill="#6f8f55", outline="", tags="dyn")
                c.create_oval(x - 4, y - 5, x + 4, y + 3, fill=w.color, outline="#333", tags="dyn")
                c.create_oval(x - 2.5, y - 10, x + 2.5, y - 5, fill="#f5cba7", outline="#333", tags="dyn")
            # ---- player
            x, y = p.pos()
            c.create_oval(x - 9, y + 3, x + 9, y + 9, fill="#4a6f3a", outline="", tags="dyn")
            c.create_oval(x - 7, y - 7, x + 7, y + 6, fill="#1565c0", outline="white", width=2, tags="dyn")
            c.create_oval(x - 4.5, y - 15, x + 4.5, y - 6, fill="#f5cba7", outline="#0d47a1", width=2, tags="dyn")
            c.create_text(x, y - 24, text="YOU", fill="#0d47a1", font=("Arial", 9, "bold"), tags="dyn")
            # ---- event banner
            if sim.event:
                c.create_rectangle(360, 612, 640, 634, fill="#fff3e0", outline="#f57c00", width=2, tags="dyn")
                c.create_text(500, 623, text=f"Feeding time at {sim.event[0]}!  Expect crowds.",
                              fill="#e65100", font=("Arial", 11, "bold"), tags="dyn")
            if self.frame % 4 == 0:
                self.update_info(info)

        def update_info(self, info):
            sim = self.sim
            lines = [f"Zoo clock: {fmt_time(sim.t)}   (x{self.speed.get()} speed)",
                     f"Start node: {sim.start_node}", ""]
            if info:
                lines += [f"Going to: {sim.player.goal}",
                          f"ETA now : {fmt_time(info['eta'])}",
                          "Route   : " + " > ".join(info["route"]), ""]
                if info["naive"] != info["route"]:
                    lines += ["Dashed grey = shortest distance,",
                              "ignoring jams:",
                              f"  would take {fmt_time(info['naive_eta'])}",
                              f"  detour saves {fmt_time(info['naive_eta'] - info['eta'])}", ""]
                else:
                    lines += ["Shortest route is also fastest.", ""]
                lines.append(f"Nodes expanded: A*={info['exp_a']}  UCS={info['exp_u']}")
            else:
                lines.append("Pick an animal to start a trip.")
                if sim.last_trip:
                    lines += ["", sim.last_trip]
            lines += ["", "Log:"] + list(sim.log)[-5:]
            self.info.config(text="\n".join(lines))

    root = tk.Tk()
    ZooApp(root)
    root.mainloop()
