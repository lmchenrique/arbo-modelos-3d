"""Renders próprios de simulação. Blender 5.3 com Cycles e CPU."""

import bpy, math, random, json, sys
import os
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

base = Path(__file__).resolve().parent
if os.environ.get("ARBO_COMPLEMENTOS") == "1":
    base = base.parent / "complementos"
elif os.environ.get("ARBO_ORGANICOS") == "1":
    base = base.parent / "organicos"
models = json.loads((base / "manifest.json").read_text())["models"]


def mat(name, rgb, rough=0.65):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs[0].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    return m


def give(m):
    o = bpy.context.object
    o.data.materials.append(m)
    return o


def block(pos, size, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = give(m)
    o.dimensions = size
    return o


def lathe(x, y, z, profile, m):
    n = 48
    v = [
        (x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z + h)
        for r, h in profile
        for i in range(n)
    ]
    f = [
        (i + j * n, (i + 1) % n + n * j, (i + 1) % n + n * (j + 1), i + (j + 1) * n)
        for j in range(len(profile) - 1)
        for i in range(n)
    ]
    d = bpy.data.meshes.new("Ceramica")
    d.from_pydata(v, [], f)
    o = bpy.data.objects.new("Ceramica", d)
    bpy.context.collection.objects.link(o)
    d.materials.append(m)
    for p in d.polygons:
        p.use_smooth = True


def face(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(pos, power, size, color=(1, 0.94, 0.84)):
    bpy.ops.object.light_add(type="AREA", location=pos)
    o = bpy.context.object
    o.data.energy = power
    o.data.shape = "DISK"
    o.data.size = size
    o.data.color = color
    face(o, (0, 0, H * 0.55))


def stem(a, b, r, m):
    d = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8, radius=r, depth=d.length, location=(Vector(b) + Vector(a)) * 0.5
    )
    o = give(m)
    face(o, a)


def scene(m, ambient):
    global H
    bpy.ops.wm.open_mainfile(filepath=str(base / m["files"]["blend"]))
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 6 if ambient else 4
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.render.use_stamp_filename = False
    sc.render.resolution_x = 1000
    sc.render.resolution_y = 750
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 91
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except:
        pass
    sc.view_settings.exposure = -0.69 if ambient else -0.49
    world = bpy.data.worlds.new("Estudio")
    sc.world = world
    world.color = (0.52, 0.56, 0.61) if ambient else (0.83, 0.84, 0.87)
    L, W, H = [v * 0.01 for v in m["dimensions_cm"].values()]
    S = max(L, H * 1.55)
    v = Vector((-0.61, -1, 0.44 if ambient else 0.59)).normalized()
    if m["standard_key"].split("-")[3] != "0":
        v = Vector((-0.5, -1, 0.53 if ambient else 0.85)).normalized()
    if m["type"]=="TP":
        v=Vector((-.48,-1, .78 if ambient else 1.06)).normalized()
        if ambient:
            for o in sc.objects:
                if o.type=="MESH":
                    o.location.z+=.66
    organic=base.name=="organicos"
    if organic and m['type'] in ('GA','CO','MC','BT','ES'):
        v=Vector((-.53,-1,.69 if ambient else .86)).normalized()
    if organic and m['type']=='PO':
        v=Vector((-.56,-1,.23)).normalized()
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    sc.camera = cam
    cam.data.lens = 53 if ambient else 64
    target = Vector((0, 0, H * (0.66 if ambient else 0.55)))
    if ambient and m["type"]=="TP":
        target.z+=.63
    d = (L * 0.91 + W * 0.54) * (1.22 if m["type"]=="PO" else 0.92 if m["type"]=="SO" else 1) * 1.27
    if organic and H>L: d=max(d,1.85*H)
    d = max(d, (H + 0.3 * L + 0.43 * W) * 1.46)
    cam.location = target + v * (d * cam.data.lens / 36) * (1.32 if ambient else 1)
    face(cam, target)
    neutral = mat("Cal", (0.72, 0.676, 0.59))
    white = mat("Branco", (0.86, 0.84, 0.8))
    black = mat("Carvao", (0.042, 0.035, 0.028))
    if ambient:
        if m["type"]=="TP":
            # Cenografia separada, os arquivos de projeto levam apenas o tampo.
            if L>1:
                for side in (-1,1):
                    block((side*.32*L,0,.33),(.06,W*.48,.66),black)
            else:
                lathe(0,0,0,[(.001,0),(.14,0),(.14,.017),(.045,.03),(.045,.655),(.084,.66),(.001,.66)],black)
        rng = random.Random(34)
        block((0, 0, -0.03), (40, 40, 0.055), black)
        floor = [mat("Carvalho", (a, 0.743 * a, a * 0.52)) for a in (0.43, 0.46, 0.48, 0.45, 0.5, 0.53)]
        for k in range(-42, 32):
            block((0, k * 0.215, -0.01), (24, 0.214, 0.02), rng.choice(floor))
        Y = W * 0.62 + 0.62
        X = L * 0.5 + 0.86
        block((0, Y + 0.06, 2.5), (20, 0.12, 5), neutral)
        block((X + 0.06, 0, 2.5), (0.12, 20, 5), neutral)
        block((0, Y - 0.012, 0.051), (20, 0.024, 0.102), white)
        walnut = mat("Nogueira", (0.18, 0.089, 0.042))
        rust = mat("Argila", (0.29, 0.085, 0.035))
        if m["standard_key"].endswith("-A"):
            rust = mat("Musgo", (0.079, 0.145, 0.085))
        if m["standard_key"].endswith("-3") or m["standard_key"].endswith("-4"):
            rust = mat("Petroleo", (0.054, 0.137, 0.159))
        for i in range(32):
            block((0.24 * L + i * 0.045, Y - 0.07, 2), (0.031, 0.066, 4), walnut)
        ax = -L * 0.205
        az = H + 0.66
        block((ax, Y - 0.047, az), (0.92, 0.055, 1.03), walnut)
        block((ax, Y - 0.077, az), (0.891, 0.01, 1.001), white)
        block((ax - 0.115, Y - 0.088, az - 0.09), (0.47, 0.01, 0.53), rust)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=96,
            radius=0.216,
            depth=0.011,
            location=(ax + 0.114, Y - 0.096, az + 0.15),
            rotation=(pi / 2, 0, 0),
        )
        give(black)
        x = L * 0.24 if L > 1.05 else 0.52 * L + 0.25
        y = 0.54 * W + 0.17 if L < 1.05 else W * 0.09
        top = H if L > 1.05 and m["type"] not in ("BA", "SO") else 0
        if organic or m["type"] in ("BA","SO"):
            x = 0.5 * L + 0.26
            y = W * 0.4
        if m["type"]=="TP":
            x,y,top=L*.57+.26,W*.4,0
        lathe(
            x,
            y,
            top,
            [
                (0, 0),
                (0.068, 0),
                (0.106, 0.09),
                (0.11, 0.15),
                (0.104, 0.19),
                (0.061, 0.23),
                (0.042, 0.25),
                (0.042, 0.285),
                (0.035, 0.285),
                (0.035, 0.23),
                (0.086, 0.15),
                (0.04, 0.015),
                (0, 0.015),
            ],
            white,
        )
        leaf = mat("Oliveira", (0.086, 0.124, 0.045))
        for i in range(5):
            p = Vector((x, y, top + 0.255))
            q = Vector(
                (
                    x + rng.uniform(-0.22, 0.22),
                    y + rng.uniform(-0.11, 0.11),
                    top + rng.uniform(0.56, 0.83),
                )
            )
            stem(p, q, 0.0028, walnut)
            for k in range(8):
                a = p.lerp(q, 0.41 + 0.083 * k)
                b = a + Vector(
                    (
                        (-1) ** k * rng.uniform(0.042, 0.093),
                        rng.uniform(-0.069, 0.069),
                        rng.uniform(0.03, 0.074),
                    )
                )
                stem(a, b, 0.0012, walnut)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=7, radius=1, location=b)
                o = give(leaf)
                o.scale = (0.017, 0.004, 0.049)
                face(o, a)
        if m["type"] == "MJ":
            lathe(
                0,
                0.04,
                H + 0.84,
                [
                    (0, 0.004),
                    (0.255, 0.004),
                    (0.257, 0.021),
                    (0.211, 0.095),
                    (0.16, 0.146),
                    (0.068, 0.165),
                    (0.043, 0.168),
                    (0.043, 0.205),
                    (0.004, 0.205),
                    (0.004, 4),
                ],
                black,
            )
        if m["type"] in ["MC", "ML"]:
            block((0, 0, 0.0001), (L * 2.18, W * 1.94, 0.0002), mat("Linho", (0.62, 0.53, 0.424)))
        light((-2.3, -0.72, 3.8), 580, 2.05)
        light((0.8, -3.8, 2.8), 140, 2.45, (0.87, 0.9, 1))
        bpy.ops.object.light_add(type="SUN", location=(-4, -2, 4))
        sun = bpy.context.object
        sun.data.energy = 1.7
        sun.data.angle = 0.095
        sun.data.color = (1, 0.86, 0.72)
        face(sun, (0, 0, 0))
    else:
        block((0, 0, -0.04), (100, 100, 0.08), white)
        light((-1.7, -1, 3.8), 490, 2.6)
        light((2, 2, 3.4), 400, 2, (0.9, 0.95, 1))
    path = m["files"]["ambient" if ambient else "studio"]
    sc.render.filepath = str(base / path)
    bpy.ops.render.render(write_still=True)
    print("DONE", path, flush=True)


args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
for m in models:
    if not args or m["id"] in args:
        scene(m, False)
        scene(m, True)
