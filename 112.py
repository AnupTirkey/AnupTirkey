
import tkinter as tk
import math
import random
import time

# =========================================
# GAME SETTINGS
# =========================================

W = 1000
H = 680

CX = 500
CY = 345
R = 235


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def polar(angle, radius):
    return (
        CX + radius * math.cos(angle),
        CY + radius * math.sin(angle)
    )


class Game:

    def __init__(self, root):
        self.root = root
        root.title("Lake Archer - Two Chapters")

        self.c = tk.Canvas(
            root,
            width=W,
            height=H,
            bg="#718b49",
            highlightthickness=0
        )

        self.c.pack()

        self.keys = set()
        self.mouse = (750, 340)

        root.bind("<KeyPress>", self.press)
        root.bind("<KeyRelease>", self.release)
        root.bind("<FocusOut>", self.clear_keys)

        self.c.bind("<Motion>", self.mouse_move)
        self.c.bind("<Button-1>", self.mouse_shoot)

        self.c.focus_set()

        self.reset()
        self.last = time.monotonic()
        self.loop()

    # =====================================
    # RESET GAME
    # =====================================

    def reset(self):
        self.stage = 1
        self.angle = math.pi
        self.pos = polar(self.angle, R + 42)
        self.heading = -math.pi / 2

        self.enemies = [
            polar(a, R + 42)
            for a in [-1.2, -0.65, 0, 0.65, 1.2]
        ]

        self.arrows = []
        self.birds = []
        self.fish = []

        self.caught = 0
        self.hits = 0
        self.lastshot = -10
        self.netflash = 0
        self.done = False

        self.keys.clear()

    # =====================================
    # KEYBOARD AND MOUSE CONTROLS
    # =====================================

    def release(self, event):
        self.keys.discard(event.keysym.lower())

    def clear_keys(self, event):
        self.keys.clear()

    def mouse_move(self, event):
        self.mouse = (event.x, event.y)

    def mouse_shoot(self, event):
        self.mouse = (event.x, event.y)
        self.shoot(self.mouse)

    def press(self, event):
        k = event.keysym.lower()
        self.keys.add(k)

        if k == "r":
            self.reset()

        if k == "space":
            self.shoot(self.mouse)

        # Enter boat after defeating enemies

        if k == "e" and self.stage == 1:
            dock = polar(math.pi, R + 42)

            if not self.enemies:
                if dist(self.pos, dock) < 65:
                    self.start_boat()

        # Cast fishing net

        if k == "f" and self.stage == 2:
            if not self.done:
                self.cast_net()

    # =====================================
    # PART 2: START BOAT
    # =====================================

    def start_boat(self):
        self.stage = 2
        self.pos = (CX - R + 25, CY)
        self.heading = 0
        self.arrows = []
        self.birds = []
        self.fish = []

        for i in range(5):
            x = CX + random.uniform(-140, 140)
            y = CY + random.uniform(-130, 100)

            speed = (
                random.choice([-1, 1])
                * random.uniform(45, 90)
            )

            self.birds.append([x, y, speed])

        for i in range(8):
            angle = i * math.tau / 8
            radius = random.uniform(50, 175)

            self.fish.append(
                list(polar(angle, radius))
            )

    # =====================================
    # FISHING SYSTEM
    # =====================================

    def cast_net(self):
        self.netflash = 0.35

        if self.fish:
            fish = min(
                self.fish,
                key=lambda f: dist(f, self.pos)
            )

            if dist(fish, self.pos) <= 48:
                self.fish.remove(fish)
                self.caught += 1

    # =====================================
    # ARCHERY SYSTEM
    # =====================================

    def shoot(self, target):
        now = time.monotonic()

        if self.done:
            return

        if now - self.lastshot < 0.25:
            return

        dx = target[0] - self.pos[0]
        dy = target[1] - self.pos[1]

        d = math.hypot(dx, dy)

        if d < 1:
            return

        self.lastshot = now

        self.arrows.append([
            self.pos[0],
            self.pos[1],
            dx / d * 760,
            dy / d * 760
        ])

    # =====================================
    # UPDATE GAME
    # =====================================

    def update(self, dt):
        if self.done:
            return

        k = self.keys

        # PART 1: Horse riding

        if self.stage == 1:
            direction = (
                int(bool(k & {"right", "d"}))
                - int(bool(k & {"left", "a"}))
            )

            speed = 1.35

            if "shift_l" in k or "shift_r" in k:
                speed = 2.15

            self.angle += direction * speed * dt

            self.pos = polar(
                self.angle,
                R + 42
            )

            if direction:
                self.heading = (
                    self.angle
                    + direction * math.pi / 2
                )

        # PART 2: Boat riding

        else:
            dx = (
                int(bool(k & {"right", "d"}))
                - int(bool(k & {"left", "a"}))
            )

            dy = (
                int(bool(k & {"down", "s"}))
                - int(bool(k & {"up", "w"}))
            )

            if dx or dy:
                n = math.hypot(dx, dy)

                px = self.pos[0] + dx / n * 175 * dt
                py = self.pos[1] + dy / n * 175 * dt

                radius = dist((px, py), (CX, CY))

                # Keep boat inside circular lake

                if radius > R - 17:
                    scale = (R - 17) / radius

                    px = CX + (px - CX) * scale
                    py = CY + (py - CY) * scale

                self.pos = (px, py)

                self.heading = math.atan2(dy, dx)

            # Flying bird movement

            for bird in self.birds:
                bird[0] += bird[2] * dt

                limit = min(
                    180,
                    math.sqrt(
                        (R - 20) ** 2
                        - (bird[1] - CY) ** 2
                    )
                )

                if abs(bird[0] - CX) > limit:
                    bird[0] = CX + math.copysign(
                        limit,
                        bird[0] - CX
                    )

                    bird[2] *= -1

            self.netflash = max(
                0,
                self.netflash - dt
            )

        # Arrow movement and collision

        for arrow in self.arrows[:]:
            old = arrow[:2]

            arrow[0] += arrow[2] * dt
            arrow[1] += arrow[3] * dt

            if self.stage == 1:
                targets = self.enemies
            else:
                targets = self.birds

            hit = None
            closest = 2.0

            for target in targets:
                vx = arrow[0] - old[0]
                vy = arrow[1] - old[1]

                den = vx * vx + vy * vy

                if den:
                    u = (
                        (target[0] - old[0]) * vx
                        + (target[1] - old[1]) * vy
                    ) / den

                    u = max(0, min(1, u))

                else:
                    u = 0

                point = (
                    old[0] + u * vx,
                    old[1] + u * vy
                )

                if dist(target, point) < 23:
                    if u < closest:
                        hit = target
                        closest = u

            if hit is not None:
                targets.remove(hit)
                self.arrows.remove(arrow)

                if self.stage == 2:
                    self.hits += 1

            elif not (
                0 < arrow[0] < W
                and 0 < arrow[1] < H
            ):
                self.arrows.remove(arrow)

        # Winning condition

        if self.stage == 2:
            if self.hits >= 5 and self.caught >= 3:
                self.done = True

    # =====================================
    # GRAPHICS HELPER FUNCTIONS
    # =====================================

    def oval(self, x, y, rx, ry, **kw):
        self.c.create_oval(
            x - rx,
            y - ry,
            x + rx,
            y + ry,
            **kw
        )

    def line(self, *args, **kw):
        coords = []

        for value in args:
            if isinstance(value, (tuple, list)):
                coords.extend(value)
            else:
                coords.append(value)

        self.c.create_line(*coords, **kw)

    # CORRECTED SHAPE FUNCTION

    def shape(self, points, fill, outline=""):
        coords = []

        for point in points:
            coords.extend(point)

        self.c.create_polygon(
            *coords,
            fill=fill,
            outline=outline
        )

    def local(self, x, y, pts):
        co = math.cos(self.heading)
        si = math.sin(self.heading)

        return [
            (
                x + a * co - b * si,
                y + a * si + b * co
            )
            for a, b in pts
        ]

    # =====================================
    # DRAW GAME
    # =====================================

    def draw(self):
        c = self.c
        c.delete("all")

        # Ground

        c.create_rectangle(
            0, 0, W, H,
            fill="#788e4f",
            outline=""
        )

        # Horse riding track

        self.oval(
            CX, CY,
            R + 70, R + 70,
            fill="#bca875",
            outline="#657b41",
            width=4
        )

        # Lake shore

        self.oval(
            CX, CY,
            R + 24, R + 24,
            fill="#d6c38d",
            outline=""
        )

        # Circular lake

        self.oval(
            CX, CY,
            R, R,
            fill="#378b9d",
            outline="#e3d9a4",
            width=4
        )

        # Water waves

        for i in range(9):
            yy = CY - 160 + i * 40
            xx = CX + math.sin(i * 2) * 90

            self.line(
                xx - 22, yy,
                xx + 22, yy,
                fill="#71b6bc",
                width=2
            )

        # Trees

        for i in range(18):
            x, y = polar(
                i * math.tau / 18,
                R + 88
            )

            if 20 < x < W - 20 and 90 < y < H - 20:
                self.oval(
                    x, y,
                    17, 19,
                    fill="#365c39",
                    outline=""
                )

                self.oval(
                    x - 5, y - 6,
                    11, 12,
                    fill="#4b7441",
                    outline=""
                )

        # Wooden dock

        c.create_rectangle(
            CX - R - 42,
            CY - 13,
            CX - R + 15,
            CY + 13,
            fill="#805b3d",
            outline="#513c29"
        )

        for x in range(
            CX - R - 42,
            CX - R + 15,
            10
        ):
            self.line(
                x, CY - 13,
                x, CY + 13,
                fill="#ad8960"
            )

        # =================================
        # PART 1: DRAW ENEMIES
        # =================================

        if self.stage == 1:
            for x, y in self.enemies:
                self.oval(
                    x, y,
                    15, 15,
                    fill="#953d37",
                    outline="#f4d9a1",
                    width=2
                )

                self.oval(
                    x, y,
                    6, 6,
                    fill="#f0c674",
                    outline=""
                )

            c.create_text(
                CX - R - 45,
                CY + 30,
                text="DOCK [E]",
                fill="#fff4d2",
                font=("Arial", 11, "bold")
            )

        # =================================
        # PART 2: DRAW FISH AND BIRDS
        # =================================

        else:
            for x, y in self.fish:
                self.oval(
                    x, y,
                    10, 5,
                    fill="#d5dbae",
                    outline=""
                )

                self.shape(
                    [
                        (x - 8, y),
                        (x - 16, y - 6),
                        (x - 16, y + 6)
                    ],
                    "#d5dbae"
                )

            for x, y, speed in self.birds:
                self.line(
                    x - 14, y - 6,
                    x - 7, y - 10,
                    x, y,
                    x + 7, y - 10,
                    x + 14, y - 6,
                    fill="#fff2d4",
                    width=3,
                    smooth=True
                )

        x, y = self.pos

        # =================================
        # DRAW HORSE
        # =================================

        if self.stage == 1:
            horse = [
                (-24, -9),
                (8, -12),
                (23, -7),
                (29, 0),
                (22, 8),
                (6, 12),
                (-24, 9)
            ]

            self.shape(
                self.local(x, y, horse),
                "#75462d",
                "#402b22"
            )

            # Horse legs

            for side in [-1, 1]:
                for off in [-15, 12]:
                    self.line(
                        *self.local(
                            x, y,
                            [
                                (off, side * 8),
                                (off - 5, side * 19)
                            ]
                        ),
                        fill="#4c3026",
                        width=5
                    )

            # Horse tail

            self.line(
                *self.local(
                    x, y,
                    [
                        (-21, 0),
                        (-36, 5)
                    ]
                ),
                fill="#3c2a22",
                width=4
            )

        # =================================
        # DRAW BOAT
        # =================================

        else:
            boat = [
                (-26, 0),
                (-13, -13),
                (15, -11),
                (29, 0),
                (15, 11),
                (-13, 13)
            ]

            self.shape(
                self.local(x, y, boat),
                "#9d633b",
                "#f2ce87"
            )

            # Fishing net

            if self.netflash > 0:
                self.oval(
                    x, y,
                    48, 48,
                    outline="#f7e5a6",
                    width=2,
                    dash=(4, 3)
                )

        # =================================
        # DRAW PLAYER
        # =================================

        self.oval(
            x, y,
            9, 9,
            fill="#263b4c",
            outline="#e0b789"
        )

        self.oval(
            x, y - 7,
            5, 5,
            fill="#e8b88b",
            outline=""
        )

        # =================================
        # DRAW BOW IN LEFT HAND
        # =================================

        aim = math.atan2(
            self.mouse[1] - y,
            self.mouse[0] - x
        )

        bx = (
            x + 12 * math.cos(aim)
            + 9 * math.sin(aim)
        )

        by = (
            y + 12 * math.sin(aim)
            - 9 * math.cos(aim)
        )

        pts = [
            (
                bx + 12 * math.cos(aim + t),
                by + 12 * math.sin(aim + t)
            )
            for t in [-1.2, -0.6, 0, 0.6, 1.2]
        ]

        self.line(
            *pts,
            fill="#f4ca76",
            width=3,
            smooth=True
        )

        # Bow string

        self.line(
            *pts[0],
            *pts[-1],
            fill="#fff4d2"
        )

        # =================================
        # DRAW FLYING ARROWS
        # =================================

        for ax, ay, vx, vy in self.arrows:
            self.line(
                ax - vx * 0.027,
                ay - vy * 0.027,
                ax, ay,
                fill="#fff1c5",
                width=2,
                arrow=tk.LAST
            )

        # =================================
        # GAME TITLE AND SCORE
        # =================================

        c.create_rectangle(
            0, 0, W, 65,
            fill="#213b35",
            outline=""
        )

        if self.stage == 1:
            title = "PART 1 - HORSEBACK ARCHERY"

            status = (
                f"Enemy targets remaining: "
                f"{len(self.enemies)} / 5"
            )

            hint = (
                "A/D: Ride | Shift: Gallop | "
                "Mouse/Space: Shoot | R: Restart"
            )

            if not self.enemies:
                hint = (
                    "Return to the left dock "
                    "and press E to board the boat."
                )

        else:
            title = "PART 2 - LAKE EXPEDITION"

            status = (
                f"Bird targets: {self.hits}/5    "
                f"Fish caught: {self.caught}/3"
            )

            hint = (
                "WASD: Row | Mouse/Space: Shoot | "
                "F: Cast net | R: Restart"
            )

        c.create_text(
            22, 20,
            anchor="w",
            text=title,
            fill="#fff1cf",
            font=("Arial", 19, "bold")
        )

        c.create_text(
            24, 48,
            anchor="w",
            text=status,
            fill="#e4edcf",
            font=("Arial", 12)
        )

        # Bottom instructions

        c.create_rectangle(
            0, H - 35,
            W, H,
            fill="#213b35",
            outline=""
        )

        c.create_text(
            W / 2,
            H - 17,
            text=hint,
            fill="white",
            font=("Arial", 12)
        )

        # =================================
        # WINNING SCREEN
        # =================================

        if self.done:
            c.create_rectangle(
                250, 260,
                750, 410,
                fill="#213b35",
                outline="#f4ca76",
                width=3
            )

            c.create_text(
                500, 307,
                text="EXPEDITION COMPLETE",
                fill="#f4ca76",
                font=("Arial", 25, "bold")
            )

            c.create_text(
                500, 359,
                text="Both parts completed! Press R to restart.",
                fill="white",
                font=("Arial", 13)
            )

    # =====================================
    # MAIN GAME LOOP
    # =====================================

    def loop(self):
        now = time.monotonic()

        dt = min(
            0.05,
            now - self.last
        )

        self.last = now

        self.update(dt)
        self.draw()

        self.root.after(16, self.loop)


# =========================================
# START THE GAME
# =========================================

if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)

    game = Game(root)

    root.title("Lake Archer | Created by Anup Tirkey")

    root.mainloop()

