
import tkinter as tk
import random
import math
import time


WIDTH = 900
HEIGHT = 650
HORIZON = 180


class TempleRunner:

    def __init__(self, root):
        self.root = root
        self.root.title("Temple Runner - Lost Kingdom")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg="#142d23",
            highlightthickness=0
        )
        self.canvas.pack()

        self.high_score = 0

        self.root.bind("<KeyPress>", self.controls)

        self.reset()
        self.game_loop()

    def reset(self):
        self.lane = 0
        self.player_x = 0
        self.score = 0
        self.coins = 0
        self.speed = 0.32
        self.objects = []
        self.spawn_timer = 0
        self.distance = 0

        self.jump_timer = 0
        self.slide_timer = 0

        self.game_over = False
        self.paused = False
        self.last_time = time.perf_counter()

    # ---------------- CONTROLS ----------------

    def controls(self, event):
        key = event.keysym.lower()

        if key == "r":
            self.reset()
            return

        if key == "p" and not self.game_over:
            self.paused = not self.paused
            return

        if self.game_over or self.paused:
            return

        if key in ("left", "a"):
            self.lane = max(-1, self.lane - 1)

        elif key in ("right", "d"):
            self.lane = min(1, self.lane + 1)

        elif key in ("up", "w", "space"):
            if self.jump_timer <= 0 and self.slide_timer <= 0:
                self.jump_timer = 0.85

        elif key in ("down", "s"):
            if self.jump_timer <= 0:
                self.slide_timer = 0.75

    # ---------------- PERSPECTIVE ----------------

    def project(self, lane, z):
        depth = max(0, 1 - z)
        perspective = depth ** 1.65

        x = WIDTH / 2 + lane * (30 + 155 * perspective)
        y = HORIZON + perspective * 420

        scale = 0.12 + perspective * 0.88

        return x, y, scale

    # ---------------- BACKGROUND ----------------

    def draw_background(self):
        c = self.canvas

        c.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill="#172f27", outline=""
        )

        # Sunset sky
        for i in range(18):
            r = 35 + i * 5
            g = 65 + i * 3
            b = 55 + i

            color = f"#{r:02x}{g:02x}{b:02x}"

            c.create_rectangle(
                0, i * 11, WIDTH, (i + 1) * 11,
                fill=color, outline=""
            )

        # Sun
        c.create_oval(
            405, 35, 495, 125,
            fill="#e9b963", outline=""
        )

        # Distant mountains
        c.create_polygon(
            0, 190, 120, 65, 250, 190,
            360, 95, 490, 190,
            680, 50, 900, 190,
            fill="#243e32", outline=""
        )

        # Forest silhouettes
        for i in range(12):
            x = i * 83

            c.create_polygon(
                x - 55, 230,
                x, 95 + (i % 3) * 22,
                x + 55, 230,
                fill="#10271d", outline=""
            )

        # Ancient temple entrance
        c.create_rectangle(
            397, 105, 503, 194,
            fill="#695e43", outline="#938365", width=3
        )

        c.create_polygon(
            382, 108, 450, 70, 518, 108,
            fill="#897554", outline="#ad966c"
        )

        c.create_rectangle(
            431, 133, 469, 194,
            fill="#101d17", outline=""
        )

    # ---------------- RUNNING TRACK ----------------

    def draw_track(self):
        c = self.canvas

        # Main road
        c.create_polygon(
            405, HORIZON,
            495, HORIZON,
            755, HEIGHT,
            145, HEIGHT,
            fill="#827052",
            outline="#b6a17b",
            width=3
        )

        # Moving stone tiles
        offset = self.distance % 1

        depths = sorted(
            [(i / 14 + offset) % 1 for i in range(14)],
            reverse=True
        )

        for z in depths:
            left, y, scale = self.project(-1.5, z)
            right, _, _ = self.project(1.5, z)

            c.create_line(
                left, y, right, y,
                fill="#514735",
                width=max(1, int(scale * 4))
            )

        # Lane separators
        for lane in (-0.5, 0.5):
            x1, y1, _ = self.project(lane, 1)
            x2, y2, _ = self.project(lane, 0)

            c.create_line(
                x1, y1, x2, HEIGHT,
                fill="#c1a77b",
                width=2
            )

        # Moving temple pillars
        pillar_depths = sorted(
            [(i / 7 + offset) % 1 for i in range(7)],
            reverse=True
        )

        for z in pillar_depths:
            for side in (-1, 1):
                x, y, s = self.project(side * 1.85, z)
                w = 32 * s
                h = 180 * s

                c.create_rectangle(
                    x - w, y - h,
                    x + w, y,
                    fill="#76694e",
                    outline="#a3926d",
                    width=max(1, int(3 * s))
                )

                c.create_rectangle(
                    x - w * 1.25, y - h,
                    x + w * 1.25, y - h + 20 * s,
                    fill="#a18c63", outline=""
                )

                c.create_rectangle(
                    x - w * 1.25, y - 15 * s,
                    x + w * 1.25, y,
                    fill="#99825d", outline=""
                )

                # Glowing torch
                c.create_oval(
                    x - 7 * s, y - h - 20 * s,
                    x + 7 * s, y - h + 5 * s,
                    fill="#ff9d28", outline=""
                )

    # ---------------- GAME OBJECTS ----------------

    def spawn_object(self):
        lane = random.choice([-1, 0, 1])

        kind = random.choices(
            ["rock", "barrier", "arch", "coin"],
            weights=[25, 20, 20, 35]
        )[0]

        if kind == "coin":
            for i in range(5):
                self.objects.append({
                    "lane": lane,
                    "z": 1 + i * 0.10,
                    "kind": "coin",
                    "checked": False
                })
        else:
            self.objects.append({
                "lane": lane,
                "z": 1,
                "kind": kind,
                "checked": False
            })

    def draw_objects(self):
        c = self.canvas

        objects = sorted(
            self.objects,
            key=lambda obj: obj["z"],
            reverse=True
        )

        for obj in objects:

            if obj["z"] > 1:
                continue

            x, y, s = self.project(obj["lane"], obj["z"])
            kind = obj["kind"]

            if kind == "coin":
                r = 17 * s

                c.create_oval(
                    x - r, y - 65 * s - r,
                    x + r, y - 65 * s + r,
                    fill="#ffc928",
                    outline="#fff3a0",
                    width=max(1, int(3 * s))
                )

                c.create_line(
                    x, y - 75 * s,
                    x, y - 55 * s,
                    fill="#a87500",
                    width=max(1, int(4 * s))
                )

            elif kind == "rock":
                c.create_polygon(
                    x - 43 * s, y,
                    x - 36 * s, y - 62 * s,
                    x - 5 * s, y - 82 * s,
                    x + 37 * s, y - 55 * s,
                    x + 43 * s, y,
                    fill="#555b57",
                    outline="#303933",
                    width=2
                )

                c.create_line(
                    x - 5 * s, y - 82 * s,
                    x + 8 * s, y - 26 * s,
                    x - 15 * s, y,
                    fill="#868c82", width=2
                )

            elif kind == "barrier":
                c.create_rectangle(
                    x - 55 * s, y - 42 * s,
                    x + 55 * s, y,
                    fill="#814625",
                    outline="#c78b46",
                    width=3
                )

                for i in (-1, 0, 1):
                    c.create_line(
                        x + i * 30 * s, y,
                        x + i * 30 * s, y - 42 * s,
                        fill="#e0ac59", width=2
                    )

            elif kind == "arch":
                for side in (-1, 1):
                    px = x + side * 48 * s

                    c.create_rectangle(
                        px - 10 * s, y - 125 * s,
                        px + 10 * s, y,
                        fill="#655641",
                        outline="#aa9670"
                    )

                c.create_rectangle(
                    x - 60 * s, y - 130 * s,
                    x + 60 * s, y - 55 * s,
                    fill="#897452",
                    outline="#b8a17c",
                    width=2
                )

    # ---------------- PLAYER ----------------

    def jump_height(self):
        if self.jump_timer <= 0:
            return 0

        progress = 1 - self.jump_timer / 0.85

        return math.sin(progress * math.pi) * 150

    def draw_player(self):
        c = self.canvas

        x, ground, _ = self.project(self.player_x, 0)
        y = ground - self.jump_height()

        # Shadow
        c.create_oval(
            x - 30, ground - 9,
            x + 30, ground + 9,
            fill="#39362c", outline=""
        )

        # Sliding animation
        if self.slide_timer > 0:

            c.create_line(
                x - 34, y - 14,
                x + 20, y - 25,
                fill="#344b39",
                width=20,
                capstyle=tk.ROUND
            )

            c.create_oval(
                x + 13, y - 40,
                x + 38, y - 15,
                fill="#d6a16f", outline=""
            )

            c.create_line(
                x - 20, y - 10,
                x - 45, y,
                fill="#493827", width=12
            )

            return

        # Running animation
        swing = math.sin(self.distance * 38) * 18

        # Legs
        c.create_line(
            x - 10, y - 45,
            x - 14 + swing, y - 4,
            fill="#493827",
            width=13,
            capstyle=tk.ROUND
        )

        c.create_line(
            x + 10, y - 45,
            x + 14 - swing, y - 4,
            fill="#493827",
            width=13,
            capstyle=tk.ROUND
        )

        # Arms
        for side in (-1, 1):
            c.create_line(
                x + side * 18, y - 95,
                x + side * 32, y - 65 + side * swing,
                fill="#d6a16f",
                width=11,
                capstyle=tk.ROUND
            )

        # Body
        c.create_polygon(
            x - 22, y - 102,
            x + 22, y - 102,
            x + 15, y - 45,
            x - 15, y - 45,
            fill="#54734a",
            outline="#263c2a",
            width=2
        )

        # Backpack
        c.create_rectangle(
            x - 15, y - 94,
            x + 15, y - 58,
            fill="#956038",
            outline="#503621",
            width=3
        )

        # Head
        c.create_oval(
            x - 15, y - 133,
            x + 15, y - 103,
            fill="#c99260",
            outline=""
        )

        # Explorer hat
        c.create_rectangle(
            x - 15, y - 138,
            x + 15, y - 123,
            fill="#785333", outline=""
        )

        c.create_oval(
            x - 25, y - 128,
            x + 25, y - 119,
            fill="#a58049", outline=""
        )

    # ---------------- COLLISION ----------------

    def check_collision(self, obj):

        if abs(obj["lane"] - self.player_x) > 0.55:
            return

        kind = obj["kind"]

        if kind == "coin":
            self.coins += 1
            self.score += 25

        elif kind == "rock":
            self.end_game()

        elif kind == "barrier":
            if self.jump_height() < 55:
                self.end_game()

        elif kind == "arch":
            if self.slide_timer <= 0:
                self.end_game()

    def end_game(self):
        self.game_over = True
        self.high_score = max(
            self.high_score,
            int(self.score)
        )

    # ---------------- UPDATE GAME ----------------

    def update(self, dt):

        self.speed = min(0.85, self.speed + dt * 0.004)

        self.distance += self.speed * dt
        self.score += dt * self.speed * 100

        # Smooth lane changing
        self.player_x += (
            self.lane - self.player_x
        ) * min(1, dt * 15)

        self.jump_timer = max(0, self.jump_timer - dt)
        self.slide_timer = max(0, self.slide_timer - dt)

        self.spawn_timer += dt

        interval = max(0.65, 1.35 - self.speed * 0.65)

        if self.spawn_timer >= interval:
            self.spawn_timer = 0
            self.spawn_object()

        for obj in self.objects:
            old_z = obj["z"]

            obj["z"] -= self.speed * dt

            if old_z > 0.025 >= obj["z"]:
                if not obj["checked"]:
                    obj["checked"] = True
                    self.check_collision(obj)

            if self.game_over:
                break

        self.objects = [
            obj for obj in self.objects
            if obj["z"] > -0.08
            and not (
                obj["checked"] and obj["kind"] == "coin"
            )
        ]

    # ---------------- USER INTERFACE ----------------

    def draw_hud(self):
        c = self.canvas

        c.create_rectangle(
            15, 15, 235, 120,
            fill="#15241c",
            outline="#ae935d",
            width=2
        )

        c.create_text(
            30, 35, anchor="w",
            text=f"SCORE  {int(self.score):06d}",
            fill="white",
            font=("Arial", 18, "bold")
        )

        c.create_text(
            30, 68, anchor="w",
            text=f"COINS  {self.coins}",
            fill="#ffd54a",
            font=("Arial", 15, "bold")
        )

        c.create_text(
            30, 98, anchor="w",
            text=f"BEST  {max(self.high_score, int(self.score))}",
            fill="#cccccc",
            font=("Arial", 13)
        )

        c.create_text(
            WIDTH - 20, 30,
            anchor="e",
            text=f"SPEED  {self.speed / 0.32:.1f}x",
            fill="white",
            font=("Arial", 15, "bold")
        )

        c.create_text(
            WIDTH / 2, HEIGHT - 17,
            text="ARROWS: Move / Jump / Slide    |    P: Pause    |    R: Restart",
            fill="white",
            font=("Arial", 11, "bold")
        )

    def draw_overlay(self, title, message):
        c = self.canvas

        c.create_rectangle(
            200, 175, 700, 445,
            fill="#101d16",
            outline="#c9a25c",
            width=4
        )

        c.create_text(
            WIDTH / 2, 225,
            text=title,
            fill="#efc36b",
            font=("Arial", 36, "bold")
        )

        c.create_text(
            WIDTH / 2, 305,
            text=message,
            fill="white",
            justify="center",
            font=("Arial", 17)
        )

        c.create_text(
            WIDTH / 2, 400,
            text="TEMPLE RUNNER - LOST KINGDOM",
            fill="#bba77e",
            font=("Arial", 11, "bold")
        )

    # ---------------- MAIN GAME LOOP ----------------

    def game_loop(self):

        current_time = time.perf_counter()
        dt = min(current_time - self.last_time, 0.05)
        self.last_time = current_time

        if not self.game_over and not self.paused:
            self.update(dt)

        self.canvas.delete("all")

        self.draw_background()
        self.draw_track()
        self.draw_objects()
        self.draw_player()
        self.draw_hud()

        if self.game_over:
            self.draw_overlay(
                "GAME OVER",
                f"Score: {int(self.score)}\n"
                f"Coins collected: {self.coins}\n\n"
                "Press R to play again"
            )

        elif self.paused:
            self.draw_overlay(
                "PAUSED",
                "Press P to cpython Continue"
            )

        self.root.after(16, self.game_loop)


# ---------------- START GAME ----------------

if __name__ == "__main__":
    root = tk.Tk()
    game = TempleRunner(root)
    root.mainloop()
