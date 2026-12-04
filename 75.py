
# EMERALD QUEST 3D
# Install: pip install panda3d
# Run: python 75.py

import math
import random

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
from direct.task import Task

from panda3d.core import (
    Vec3, Geom, GeomNode, GeomTriangles,
    GeomVertexData, GeomVertexFormat,
    GeomVertexWriter, AmbientLight,
    DirectionalLight, PointLight, Fog,
    AntialiasAttrib, TextNode, WindowProperties
)


# ---------- PROCEDURAL 3D SHAPES ----------

def make_mesh(triangles):
    data = GeomVertexData(
        "mesh", GeomVertexFormat.getV3n3(),
        Geom.UHStatic
    )

    verts = GeomVertexWriter(data, "vertex")
    normals = GeomVertexWriter(data, "normal")
    primitive = GeomTriangles(Geom.UHStatic)

    index = 0

    for a, b, c in triangles:
        a, b, c = Vec3(*a), Vec3(*b), Vec3(*c)

        normal = (b - a).cross(c - a)

        if normal.length() > 0:
            normal.normalize()
        else:
            normal = Vec3(0, 0, 1)

        for p in (a, b, c):
            verts.addData3f(p)
            normals.addData3f(normal)

        primitive.addVertices(index, index + 1, index + 2)
        index += 3

    geom = Geom(data)
    geom.addPrimitive(primitive)

    node = GeomNode("procedural_shape")
    node.addGeom(geom)

    return node


def cube_mesh():
    faces = [
        [(-1,-1,-1), (1,-1,-1), (1,-1,1), (-1,-1,1)],
        [(1,1,-1), (-1,1,-1), (-1,1,1), (1,1,1)],
        [(-1,1,-1), (-1,-1,-1), (-1,-1,1), (-1,1,1)],
        [(1,-1,-1), (1,1,-1), (1,1,1), (1,-1,1)],
        [(-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1)],
        [(-1,1,-1), (1,1,-1), (1,-1,-1), (-1,-1,-1)]
    ]

    triangles = []

    for a, b, c, d in faces:
        triangles.extend([(a,b,c), (a,c,d)])

    return make_mesh(triangles)


def sphere_mesh():
    triangles = []
    rows, columns = 10, 16

    def point(i, j):
        theta = math.pi * i / rows
        phi = 2 * math.pi * j / columns

        return (
            math.sin(theta) * math.cos(phi),
            math.sin(theta) * math.sin(phi),
            math.cos(theta)
        )

    for i in range(rows):
        for j in range(columns):
            a = point(i, j)
            b = point(i + 1, j)
            c = point(i + 1, j + 1)
            d = point(i, j + 1)

            triangles.extend([(a,b,c), (a,c,d)])

    return make_mesh(triangles)


def cone_mesh(sides=9):
    triangles = []
    top = (0, 0, 1)
    bottom = (0, 0, -1)

    for i in range(sides):
        a = 2 * math.pi * i / sides
        b = 2 * math.pi * (i + 1) / sides

        p1 = (math.cos(a), math.sin(a), -1)
        p2 = (math.cos(b), math.sin(b), -1)

        triangles.append((p1, p2, top))
        triangles.append((bottom, p2, p1))

    return make_mesh(triangles)


# ---------- MAIN GAME ----------

class EmeraldQuest(ShowBase):

    def __init__(self):
        super().__init__()

        random.seed(12)

        self.disableMouse()
        self.render.setShaderAuto()
        self.render.setAntialias(AntialiasAttrib.MAuto)
        self.render.setTwoSided(True)

        props = WindowProperties()
        props.setTitle("Emerald Quest 3D")
        props.setSize(1280, 720)
        self.win.requestProperties(props)

        self.setBackgroundColor(0.48, 0.73, 0.92, 1)

        self.cube = cube_mesh()
        self.sphere = sphere_mesh()
        self.cone = cone_mesh()

        self.setup_lighting()
        self.create_world()
        self.create_player()

        self.score = 0
        self.health = 5
        self.time_left = 120
        self.game_over = False
        self.invincible = 0

        self.keys = {
            "w": False, "a": False,
            "s": False, "d": False
        }

        for key in self.keys:
            self.accept(key, self.set_key, [key, True])
            self.accept(key + "-up", self.set_key,
                        [key, False])

        arrows = {
            "arrow_up": "w",
            "arrow_down": "s",
            "arrow_left": "a",
            "arrow_right": "d"
        }

        for arrow, key in arrows.items():
            self.accept(arrow, self.set_key, [key, True])
            self.accept(arrow + "-up",
                        self.set_key, [key, False])

        self.accept("r", self.restart)
        self.accept("escape", self.userExit)

        self.create_crystals()
        self.create_enemies()
        self.create_ui()

        self.camera.setPos(0, -22, 15)
        self.camera.lookAt(self.player)

        self.taskMgr.add(self.update, "update")

    def shape(self, mesh, parent, pos, scale, color):
        node = parent.attachNewNode(mesh)
        node.setPos(*pos)
        node.setScale(*scale)
        node.setColor(*color)
        return node

    # ---------- LIGHTING ----------

    def setup_lighting(self):
        ambient = AmbientLight("ambient")
        ambient.setColor((0.48, 0.56, 0.68, 1))

        self.render.setLight(
            self.render.attachNewNode(ambient)
        )

        sun = DirectionalLight("sun")
        sun.setColor((1.0, 0.91, 0.74, 1))

        sun_node = self.render.attachNewNode(sun)
        sun_node.setHpr(-35, -55, 0)
        self.render.setLight(sun_node)

        fog = Fog("distance_fog")
        fog.setColor(0.48, 0.73, 0.92)
        fog.setLinearRange(35, 85)
        self.render.setFog(fog)

    # ---------- WORLD ----------

    def create_world(self):
        self.shape(
            self.cube, self.render,
            (0, 0, -1),
            (45, 45, 1),
            (0.19, 0.48, 0.25, 1)
        )

        # Main meadow
        self.shape(
            self.cube, self.render,
            (0, 0, 0.02),
            (17, 17, 0.08),
            (0.32, 0.65, 0.31, 1)
        )

        # Stone pathway
        for y in range(-15, 16, 3):
            self.shape(
                self.cube, self.render,
                (0, y, 0.12),
                (1.8, 1.25, 0.08),
                (0.57, 0.55, 0.45, 1)
            )

        # Mountains
        for i in range(22):
            angle = i * 2 * math.pi / 22
            x = math.cos(angle) * 34
            y = math.sin(angle) * 34

            height = random.uniform(8, 17)

            self.shape(
                self.cone, self.render,
                (x, y, height * 0.45),
                (7, 7, height * 0.65),
                (0.27, 0.43, 0.43, 1)
            )

        # Trees
        for i in range(80):
            x = random.uniform(-31, 31)
            y = random.uniform(-31, 31)

            if abs(x) < 5 and abs(y) < 16:
                continue

            self.make_tree(x, y)

        # Rocks
        for i in range(45):
            x = random.uniform(-25, 25)
            y = random.uniform(-25, 25)

            rock = self.shape(
                self.sphere, self.render,
                (x, y, 0.3),
                (
                    random.uniform(0.3, 0.9),
                    random.uniform(0.3, 0.8),
                    random.uniform(0.25, 0.6)
                ),
                (0.46, 0.49, 0.47, 1)
            )

            rock.setH(random.uniform(0, 180))

        # Flowers
        for i in range(130):
            x = random.uniform(-17, 17)
            y = random.uniform(-17, 17)

            color = random.choice([
                (1, 0.4, 0.3, 1),
                (1, 0.85, 0.15, 1),
                (0.76, 0.4, 0.9, 1),
                (1, 0.75, 0.8, 1)
            ])

            self.shape(
                self.sphere, self.render,
                (x, y, 0.23),
                (0.12, 0.12, 0.12),
                color
            )

    def make_tree(self, x, y):
        height = random.uniform(2.2, 4.5)

        self.shape(
            self.cube, self.render,
            (x, y, height * 0.3),
            (0.23, 0.23, height * 0.3),
            (0.36, 0.22, 0.12, 1)
        )

        for i in range(3):
            z = height * 0.6 + i * 0.7

            self.shape(
                self.cone, self.render,
                (x, y, z),
                (1.5 - i * 0.25,
                 1.5 - i * 0.25,
                 1.2),
                (0.08 + i * 0.025,
                 0.35 + i * 0.055,
                 0.19 + i * 0.02, 1)
            )

    # ---------- PLAYER ----------

    def create_player(self):
        self.player = self.render.attachNewNode("Hero")
        self.player.setPos(0, -8, 0)

        # Body
        self.shape(
            self.sphere, self.player,
            (0, 0, 1.1),
            (0.5, 0.38, 0.7),
            (0.14, 0.43, 0.95, 1)
        )

        # Head
        self.shape(
            self.sphere, self.player,
            (0, 0, 2.0),
            (0.48, 0.45, 0.48),
            (1.0, 0.75, 0.52, 1)
        )

        # Hair
        self.shape(
            self.sphere, self.player,
            (0, 0.05, 2.34),
            (0.48, 0.45, 0.21),
            (0.18, 0.12, 0.08, 1)
        )

        # Eyes on front (+Y)
        for x in [-0.17, 0.17]:
            self.shape(
                self.sphere, self.player,
                (x, 0.41, 2.07),
                (0.075, 0.055, 0.09),
                (0.05, 0.06, 0.08, 1)
            )

        # Arms
        for x in [-0.58, 0.58]:
            self.shape(
                self.sphere, self.player,
                (x, 0, 1.08),
                (0.19, 0.2, 0.47),
                (0.13, 0.35, 0.8, 1)
            )

        # Boots
        for x in [-0.25, 0.25]:
            self.shape(
                self.cube, self.player,
                (x, 0.12, 0.28),
                (0.2, 0.32, 0.28),
                (0.18, 0.15, 0.18, 1)
            )

    # ---------- CRYSTALS ----------

    def create_crystals(self):
        self.crystals = []

        positions = [
            (-8,-8), (8,-8), (-12,4),
            (12,5), (-6,12), (6,12),
            (0,15), (-14,-12), (14,-12),
            (-9,0), (9,0), (0,5)
        ]

        for x, y in positions:
            root = self.render.attachNewNode("Emerald")
            root.setPos(x, y, 1.2)

            crystal = self.shape(
                self.cone, root,
                (0, 0, 0),
                (0.4, 0.4, 0.65),
                (0.05, 1.0, 0.65, 1)
            )

            crystal.setP(180)

            self.shape(
                self.cone, root,
                (0, 0, 0.55),
                (0.4, 0.4, 0.65),
                (0.25, 1, 0.8, 1)
            )

            glow = PointLight("crystal_glow")
            glow.setColor((0.05, 0.65, 0.35, 1))
            glow.setAttenuation((1, 0, 0.25))

            light_node = root.attachNewNode(glow)
            root.setLight(light_node)

            self.crystals.append(root)

    # ---------- ENEMIES ----------

    def create_enemies(self):
        self.enemies = []

        positions = [
            (-10, -4), (10, 8),
            (-6, 10), (5, -11)
        ]

        for x, y in positions:
            root = self.render.attachNewNode("Enemy")
            root.setPos(x, y, 0)

            self.shape(
                self.sphere, root,
                (0, 0, 0.7),
                (0.7, 0.7, 0.65),
                (0.86, 0.13, 0.19, 1)
            )

            for eye_x in [-0.25, 0.25]:
                self.shape(
                    self.sphere, root,
                    (eye_x, 0.59, 0.9),
                    (0.13, 0.09, 0.13),
                    (1, 1, 0.85, 1)
                )

            self.enemies.append({
                "node": root,
                "home": Vec3(x, y, 0),
                "phase": random.uniform(0, 6.28)
            })

    # ---------- USER INTERFACE ----------

    def create_ui(self):
        self.hud = OnscreenText(
            text="",
            pos=(-1.28, 0.88),
            scale=0.058,
            align=TextNode.ALeft,
            fg=(1, 1, 1, 1),
            shadow=(0, 0, 0, 0.85),
            mayChange=True
        )

        self.title = OnscreenText(
            text="EMERALD QUEST 3D",
            pos=(0, 0.89),
            scale=0.07,
            fg=(1, 0.95, 0.5, 1),
            shadow=(0, 0, 0, 1)
        )

        self.instructions = OnscreenText(
            text="WASD / ARROWS: MOVE     R: RESTART     ESC: EXIT",
            pos=(0, -0.94),
            scale=0.044,
            fg=(1, 1, 1, 1),
            shadow=(0, 0, 0, 1)
        )

        self.message = OnscreenText(
            text="",
            pos=(0, 0.15),
            scale=0.1,
            fg=(1, 0.95, 0.3, 1),
            shadow=(0, 0, 0, 1),
            mayChange=True
        )

        self.update_hud()

    def update_hud(self):
        self.hud.setText(
            f"EMERALDS: {self.score}/12\n"
            f"HEALTH: {self.health}\n"
            f"TIME: {int(max(0, self.time_left))}"
        )

    # ---------- GAME LOGIC ----------

    def set_key(self, key, value):
        self.keys[key] = value

    def restart(self):
        self.player.setPos(0, -8, 0)

        self.score = 0
        self.health = 5
        self.time_left = 120
        self.invincible = 0
        self.game_over = False

        self.message.setText("")

        for crystal in self.crystals:
            crystal.show()

        self.update_hud()

    def finish(self, message):
        self.game_over = True
        self.message.setText(
            message + "\nPRESS R TO RESTART"
        )

    def update(self, task):
        dt = min(globalClock.getDt(), 0.05)
        t = globalClock.getFrameTime()

        if self.game_over:
            return Task.cont

        self.time_left -= dt
        self.invincible = max(0, self.invincible - dt)

        if self.time_left <= 0:
            self.time_left = 0
            self.finish("TIME UP!")
            self.update_hud()
            return Task.cont

        # Player movement
        direction = Vec3(0, 0, 0)

        if self.keys["w"]:
            direction.y += 1
        if self.keys["s"]:
            direction.y -= 1
        if self.keys["a"]:
            direction.x -= 1
        if self.keys["d"]:
            direction.x += 1

        moving = direction.length() > 0

        if moving:
            direction.normalize()

            new_pos = (
                self.player.getPos()
                + direction * 8 * dt
            )

            new_pos.x = max(-16, min(16, new_pos.x))
            new_pos.y = max(-16, min(16, new_pos.y))

            self.player.setPos(new_pos)

            heading = math.degrees(
                math.atan2(-direction.x, direction.y)
            )
            self.player.setH(heading)

        # Smooth movement animation
        if moving:
            self.player.setZ(
                abs(math.sin(t * 11)) * 0.12
            )
        else:
            self.player.setZ(0)

        # Follow camera
        target = self.player.getPos() + Vec3(0, -18, 12)

        self.camera.setPos(
            self.camera.getPos()
            + (target - self.camera.getPos())
            * min(1, dt * 3)
        )

        self.camera.lookAt(
            self.player.getPos() + Vec3(0, 0, 1)
        )

        # Crystal animation and collecting
        for crystal in self.crystals:
            if crystal.isHidden():
                continue

            crystal.setH(crystal.getH() + dt * 100)
            crystal.setZ(
                1.25 + math.sin(t * 3
                                + crystal.getX()) * 0.2
            )

            delta = (
                self.player.getPos()
                - crystal.getPos()
            )
            delta.z = 0

            if delta.length() < 1.25:
                crystal.hide()
                self.score += 1

                if self.score == 12:
                    self.finish("YOU WIN!")
                    self.update_hud()
                    return Task.cont

        # Enemy patrol and collision
        for enemy in self.enemies:
            node = enemy["node"]
            phase = enemy["phase"]
            home = enemy["home"]

            node.setPos(
                home.x + math.sin(t + phase) * 3,
                home.y + math.cos(t * 0.8 + phase) * 3,
                0
            )

            node.setH(t * 45)

            delta = self.player.getPos() - node.getPos()
            delta.z = 0

            if delta.length() < 1.25 and self.invincible <= 0:
                self.health -= 1
                self.invincible = 1.5

                if self.health <= 0:
                    self.finish("GAME OVER!")
                    break

        # Flash hero when damaged
        if self.invincible > 0:
            self.player.setColorScale(
                1, 0.45, 0.45, 1
            )
        else:
            self.player.clearColorScale()

        self.update_hud()

        return Task.cont


# ---------- START THE GAME ----------

if __name__ == "__main__":
    game = EmeraldQuest()
    game.run()
