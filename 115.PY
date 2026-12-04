
import tkinter as tk
import random
import math
import time

W, H = 960, 640


class RacingGame:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("NFS - Night Shift")
        self.root.resizable(False, False)

        self.c = tk.Canvas(
            self.root,
            width=W,
            height=H,
            bg="#10152b",
            highlightthickness=0
        )
        self.c.pack()

        self.keys = set()
        self.best = 0
        self.state = "menu"

        self.root.bind("<KeyPress>", self.down)
        self.root.bind(
            "<KeyRelease>",
            lambda e: self.keys.discard(e.keysym.lower())
        )
        self.root.bind(
            "<FocusOut>",
            lambda e: self.keys.clear()
        )

        self.reset()
        self.state = "menu"
        self.last = time.perf_counter()

        self.tick()
        self.root.mainloop()

    # =====================================
    # RESET GAME
    # =====================================

    def reset(self):
        self.speed = 0.0
        self.x = 0.0
        self.nitro = 100.0
        self.health = 100.0
        self.distance = 0.0
        self.score = 0
        self.traffic = []
        self.spawn = 0.0
        self.hit = 0.0
        self.elapsed = 0.0
        self.keys.clear()
        self.state = "race"

    # =====================================
    # KEYBOARD CONTROLS
    # =====================================

    def down(self, e):
        k = e.keysym.lower()
        fresh = k not in self.keys

        if fresh and k in ("return", "r"):
            if self.state in ("menu", "over", "win"):
                self.reset()

        elif fresh and k == "p":
            if self.state == "race":
                self.state = "pause"
            elif self.state == "pause":
                self.state = "race"

        elif k == "escape":
            self.state = "menu"
            self.keys.clear()

        self.keys.add(k)

    # =====================================
    # GAME PHYSICS
    # =====================================

    def update(self, dt):

        self.elapsed += dt
        self.hit = max(0, self.hit - dt)

        accelerating = bool(
            self.keys & {"up", "w"}
        )

        boost = (
            "space" in self.keys
            and self.nitro > 0
            and self.speed > 25
            and accelerating
        )

        # Acceleration

        if accelerating:
            self.speed += dt * (100 if boost else 63)
        else:
            self.speed -= dt * 19

        # Braking

        if self.keys & {"down", "s"}:
            self.speed -= dt * 145

        # Maximum speed

        limit = 340 if boost else max(
            260, self.speed - dt * 70
        )

        self.speed = max(
            0, min(limit, self.speed)
        )

        # Nitro consumption and recharge

        if boost:
            self.nitro = max(
                0, self.nitro - dt * 27
            )
        else:
            self.nitro = min(
                100, self.nitro + dt * 6
            )

        # Steering

        steer = int(
            bool(self.keys & {"right", "d"})
        ) - int(
            bool(self.keys & {"left", "a"})
        )

        self.x += steer * dt * (
            0.65 + self.speed / 210
        )

        self.x = max(-1.13, min(1.13, self.x))

        # Off-road damage

        if abs(self.x) > 1:
            self.speed = max(
                0, self.speed - dt * 85
            )
            self.health -= dt * 4

        # Distance travelled

        self.distance += self.speed * dt / 3600

        # Traffic generation

        self.spawn -= dt

        if self.spawn <= 0 and self.speed > 35:

            lane = random.choice(
                [-0.67, 0, 0.67]
            )

            color = random.choice([
                "#f34c66",
                "#ffc44e",
                "#a993ff",
                "#e5edf7",
                "#42e0a4"
            ])

            self.traffic.append([
                lane,
                0.015,
                random.uniform(65, 115),
                color,
                False
            ])

            self.spawn = random.uniform(
                0.65, 1.35
            )

        # Traffic movement and collisions

        for t in self.traffic:

            old = t[1]

            t[1] += dt * (
                self.speed - t[2]
            ) / 235

            if old < 0.91 <= t[1] and not t[4]:

                t[4] = True

                if abs(t[0] - self.x) < 0.29:

                    self.health -= 24
                    self.speed *= 0.47
                    self.hit = 0.45

                else:
                    self.score += 100

        self.traffic = [
            t for t in self.traffic
            if -0.3 < t[1] < 1.24
        ]

        # Game over or race complete

        if self.health <= 0:
            self.state = "over"

        elif self.distance >= 5:
            self.state = "win"

        self.best = max(
            self.best, self.score
        )

    # =====================================
    # PSEUDO 3D ROAD
    # =====================================

    def center(self, p):

        return (
            W / 2
            + math.sin(self.distance * 3.5)
            * 105
            * (1 - p) ** 2
        )

    def roadpoint(self, p, lane):

        x = self.center(p) + lane * (
            32 + 365 * p
        )

        y = 215 + 365 * p

        return x, y

    # =====================================
    # CAR GRAPHICS
    # =====================================

    def car(self, x, y, s, color, player=False):

        c = self.c

        a = 34 * s
        b = 55 * s

        # Car shadow

        c.create_oval(
            x - a * 1.2,
            y - b * 0.7,
            x + a * 1.2,
            y + b * 0.9,
            fill="#10111a",
            outline=""
        )

        # Wheels

        for dx in (-1, 1):
            for dy in (-1, 1):

                c.create_rectangle(
                    x + dx * a * 0.83 - 6 * s,
                    y + dy * b * 0.58 - 12 * s,
                    x + dx * a * 0.83 + 6 * s,
                    y + dy * b * 0.58 + 12 * s,
                    fill="#080910",
                    outline=""
                )

        # Car body

        c.create_polygon(
            x - a * 0.68, y - b,
            x + a * 0.68, y - b,
            x + a, y - b * 0.35,
            x + a, y + b * 0.73,
            x + a * 0.72, y + b,
            x - a * 0.72, y + b,
            x - a, y + b * 0.73,
            x - a, y - b * 0.35,
            fill=color,
            outline="#101827",
            width=max(1, int(2 * s))
        )

        # Front windshield

        c.create_polygon(
            x - a * 0.65, y - b * 0.39,
            x + a * 0.65, y - b * 0.39,
            x + a * 0.46, y + b * 0.04,
            x - a * 0.46, y + b * 0.04,
            fill="#243e58",
            outline=""
        )

        # Rear windshield

        c.create_polygon(
            x - a * 0.48, y + b * 0.32,
            x + a * 0.48, y + b * 0.32,
            x + a * 0.67, y + b * 0.65,
            x - a * 0.67, y + b * 0.65,
            fill="#15283a",
            outline=""
        )

        # Headlights and tail lights

        for d in (-1, 1):

            c.create_rectangle(
                x + d * a * 0.62 - 7 * s,
                y + b * 0.76,
                x + d * a * 0.62 + 7 * s,
                y + b * 0.91,
                fill="#ff234f",
                outline=""
            )

            c.create_rectangle(
                x + d * a * 0.55 - 6 * s,
                y - b * 0.96,
                x + d * a * 0.55 + 6 * s,
                y - b * 0.83,
                fill="#e1ffff",
                outline=""
            )

        # Player car spoiler

        if player:

            c.create_rectangle(
                x - a * 0.85,
                y + b * 0.48,
                x + a * 0.85,
                y + b * 0.57,
                fill="#111827",
                outline=""
            )

            # Nitro flames

            if (
                "space" in self.keys
                and self.nitro > 0
                and self.speed > 25
                and self.keys & {"up", "w"}
            ):

                for d in (-1, 1):

                    c.create_polygon(
                        x + d * 16 * s - 5,
                        y + b,
                        x + d * 16 * s + 5,
                        y + b,
                        x + d * 16 * s,
                        y + b + 24 * s,
                        fill="#36dfff",
                        outline=""
                    )

    # =====================================
    # TEXT RENDERING
    # =====================================

    def text(
        self, x, y, text,
        size=14,
        color="#ffffff",
        anchor="center",
        bold=False
    ):

        self.c.create_text(
            x,
            y,
            text=text,
            fill=color,
            font=(
                "Arial",
                size,
                "bold" if bold else "normal"
            ),
            anchor=anchor
        )

    # =====================================
    # GAME ENVIRONMENT
    # =====================================

    def draw(self):

        c = self.c
        c.delete("all")

        # Night sky gradient

        for i in range(25):

            q = i / 24

            col = "#%02x%02x%02x" % (
                int(10 + 44 * q),
                int(15 + 12 * q),
                int(37 + 37 * q)
            )

            c.create_rectangle(
                0, i * 9,
                W, (i + 1) * 9,
                fill=col,
                outline=""
            )

        # Moon

        c.create_oval(
            725, 40, 800, 115,
            fill="#e6e4ff",
            outline=""
        )

        # Stars

        rng = random.Random(12)

        for i in range(45):

            x = rng.randrange(W)
            y = rng.randrange(5, 145)

            c.create_oval(
                x, y, x + 2, y + 2,
                fill="#d7dcff",
                outline=""
            )

        # City buildings

        for i in range(28):

            x = i * 36
            h = rng.randrange(24, 104)

            c.create_rectangle(
                x, 215 - h,
                x + 30, 215,
                fill="#15192d",
                outline=""
            )

            # Building windows

            for j in range(
                215 - h + 9, 211, 14
            ):

                for k in (x + 7, x + 18):

                    if rng.random() < 0.45:

                        c.create_rectangle(
                            k, j,
                            k + 4, j + 5,
                            fill="#bb8190",
                            outline=""
                        )

        # Ground

        c.create_rectangle(
            0, 215, W, H,
            fill="#151d2a",
            outline=""
        )

        # Road segments

        for i in range(44):

            p = i / 44
            q = (i + 1) / 44

            z = int(
                p * 26 - self.distance * 90
            ) % 2

            def strip(l, r, fill):

                c.create_polygon(
                    *self.roadpoint(p, l),
                    *self.roadpoint(p, r),
                    *self.roadpoint(q, r),
                    *self.roadpoint(q, l),
                    fill=fill,
                    outline=""
                )

            # Road boundaries

            strip(
                -1.09, 1.09,
                "#ec486c" if z else "#e5e9ee"
            )

            # Asphalt

            strip(
                -1, 1,
                "#303643" if z else "#353b48"
            )

            # Road lane markings

            if z:

                for lane in (-1 / 3, 1 / 3):

                    strip(
                        lane - 0.012,
                        lane + 0.012,
                        "#bac2cf"
                    )

        # Render traffic cars

        for t in sorted(
            self.traffic,
            key=lambda a: a[1]
        ):

            if t[1] > 0:

                x, y = self.roadpoint(
                    t[1], t[0]
                )

                self.car(
                    x, y,
                    0.12 + 0.78 * t[1],
                    t[3]
                )

        # Render player car

        x, y = self.roadpoint(
            0.91, self.x
        )

        if (
            self.hit <= 0
            or int(self.hit * 20) % 2
        ):

            self.car(
                x, y, 1.03,
                "#19bce8",
                True
            )

        self.draw_hud()
        self.draw_menu()

    # =====================================
    # HEADS UP DISPLAY
    # =====================================

    def draw_hud(self):

        c = self.c

        # Top dashboard

        c.create_rectangle(
            0, 0, W, 70,
            fill="#101625",
            outline=""
        )

        self.text(
            20, 20,
            "NFS - NIGHT SHIFT",
            18, "#53e5ff", "w", True
        )

        self.text(
            20, 49,
            "STREET RACING / 5 KM",
            10, "#a8b6cc", "w"
        )

        self.text(
            480, 19,
            f"{self.distance:.2f} / 5.00 KM",
            15, bold=True
        )

        # Race progress bar

        c.create_rectangle(
            355, 40, 605, 47,
            fill="#354154",
            outline=""
        )

        c.create_rectangle(
            355, 40,
            355 + 250 * min(
                1, self.distance / 5
            ),
            47,
            fill="#43d5fa",
            outline=""
        )

        # Score

        self.text(
            940, 20,
            f"SCORE {self.score:05d}",
            16, anchor="e", bold=True
        )

        self.text(
            940, 48,
            f"BEST {self.best:05d}",
            11, "#a8b6cc", "e"
        )

        # Speedometer panel

        c.create_rectangle(
            17, 478, 207, 625,
            fill="#101625",
            outline="#33465d"
        )

        self.text(
            112, 520,
            f"{int(self.speed):03d}",
            42, "#ffffff",
            bold=True
        )

        self.text(
            112, 553,
            "KM/H", 11, "#94a6bf"
        )

        # Speed indicator bars

        for i in range(16):

            color = (
                "#42dbff"
                if i < self.speed / 340 * 16
                else "#354154"
            )

            c.create_rectangle(
                30 + i * 10,
                580,
                37 + i * 10,
                594,
                fill=color,
                outline=""
            )

        # Nitro and health panel

        c.create_rectangle(
            752, 506, 943, 625,
            fill="#101625",
            outline="#33465d"
        )

        indicators = [
            (
                524,
                "NITRO",
                self.nitro,
                "#39d8ff"
            ),
            (
                573,
                "CAR HEALTH",
                self.health,
                "#5be29d"
            )
        ]

        for yy, name, val, col in indicators:

            self.text(
                765, yy,
                name, 11,
                col, "w", True
            )

            self.text(
                929, yy,
                f"{max(0, int(val))}%",
                11, col, "e"
            )

            c.create_rectangle(
                765, yy + 12,
                930, yy + 22,
                fill="#354154",
                outline=""
            )

            c.create_rectangle(
                765, yy + 12,
                765 + 165 * max(0, val) / 100,
                yy + 22,
                fill=col,
                outline=""
            )

    # =====================================
    # MAIN MENU AND GAME OVER
    # =====================================

    def draw_menu(self):

        if self.state == "race":
            return

        c = self.c

        c.create_rectangle(
            235, 154, 725, 445,
            fill="#101625",
            outline="#41d5f6",
            width=2
        )

        titles = {
            "menu": "NIGHT SHIFT",
            "pause": "PAUSED",
            "over": "CAR WRECKED",
            "win": "RACE COMPLETE"
        }

        self.text(
            480, 204,
            titles[self.state],
            33, "#53e5ff",
            bold=True
        )

        if self.state == "menu":

            self.text(
                480, 260,
                "Night Highway | 5 KM Sprint",
                15
            )

            self.text(
                480, 303,
                "Arrow Keys / WASD : Drive",
                13
            )

            self.text(
                480, 333,
                "SPACE : Nitro | P : Pause",
                13
            )

            self.text(
                480, 393,
                "PRESS ENTER TO RACE",
                18, "#53e5ff",
                bold=True
            )

        elif self.state == "pause":

            self.text(
                480, 310,
                "Press P to Resume",
                19
            )

        else:

            self.text(
                480, 277,
                f"Score: {self.score} | "
                f"Distance: {self.distance:.2f} km",
                15
            )

            self.text(
                480, 320,
                f"Time: {self.elapsed:.1f} seconds",
                15
            )

            self.text(
                480, 393,
                "PRESS R TO RESTART",
                18, "#53e5ff",
                bold=True
            )

    # =====================================
    # MAIN GAME LOOP
    # =====================================

    def tick(self):

        now = time.perf_counter()

        dt = min(
            0.05, now - self.last
        )

        self.last = now

        if self.state == "race":
            self.update(dt)

        self.draw()

        self.root.after(
            25, self.tick
        )


# =========================================
# START GAME
# =========================================

if __name__ == "__main__":
    RacingGame()
