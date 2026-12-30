"""Blender 5.3. Gera referências de projeto em escala 1:1."""

from pathlib import Path
import bpy, bmesh, json, math, sys
import numpy as np
from math import cos, sin, pi
from mathutils import Vector

root = Path(__file__).resolve().parent
(root / "models").mkdir(exist_ok=True)
(root / "images").mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
rows = [
    (
        "mj-240",
        "MJ",
        "tampo-P-P-0-0",
        240,
        100,
        76,
        6,
        "Mesa de jantar Arboreal de madeira maciça",
        "Live Edge Dining Table Arboreal",
    ),
    (
        "curva-270",
        "MJ",
        "curva-C-P-0-0",
        270,
        104,
        77,
        7,
        "Mesa Curva Arboreal de madeira maciça",
        "Waterfall Dining Table Arboreal",
    ),
    (
        "mj-220",
        "MJ",
        "tampo-P-S-0-2",
        220,
        90,
        76,
        6,
        "Mesa de jantar reta Arboreal",
        "Straight Edge Dining Table Arboreal",
    ),
    (
        "mc-95",
        "MC",
        "centro-T-P-0-0",
        95,
        86,
        32,
        32,
        "Mesa de centro Arboreal em tora",
        "Tree Trunk Coffee Table Arboreal",
    ),
    (
        "ml-42",
        "ML",
        "lateral-T-P-0-0",
        42,
        42,
        49,
        49,
        "Mesa lateral Arboreal em tora",
        "Tree Trunk Side Table Arboreal",
    ),
    (
        "ap-160",
        "AP",
        "estreito-P-P-0-0",
        160,
        43,
        84,
        5,
        "Aparador Arboreal de madeira maciça",
        "Live Edge Console Arboreal",
    ),
    (
        "ba-180",
        "BA",
        "banco-B-P-0-2",
        180,
        40,
        45,
        14,
        "Banco de madeira maciça Arboreal",
        "Solid Wood Bench Arboreal",
    ),
    (
        "mc-130",
        "MC",
        "centro-B-P-0-0",
        130,
        78,
        34,
        18,
        "Mesa de centro Arboreal em bloco",
        "Slab Coffee Table Arboreal",
    ),
    (
        "mj-300",
        "MJ",
        "tampo-P-P-0-1",
        300,
        110,
        76,
        8,
        "Mesa de jantar orgânica Arboreal",
        "Organic Dining Table Arboreal",
    ),
    (
        "mj-180",
        "MJ",
        "tampo-P-P-0-5",
        180,
        88,
        76,
        5,
        "Mesa de jantar Arboreal com uma borda reta",
        "Single Live Edge Dining Table Arboreal",
    ),
    (
        "ap-200",
        "AP",
        "estreito-P-S-0-2",
        200,
        45,
        85,
        6,
        "Aparador reto Arboreal",
        "Straight Edge Console Arboreal",
    ),
    (
        "curva-320",
        "MJ",
        "curva-C-P-0-1",
        320,
        115,
        77,
        8,
        "Mesa de jantar Curva Arboreal",
        "Waterfall Table Arboreal",
    ),
]
rows.extend(
    [
        (
            "ba-150",
            "BA",
            "banco-B-S-0-2",
            150,
            36,
            45,
            12,
            "Banco reto Arboreal sem brancal",
            "Straight Bench Arboreal",
        ),
        (
            "mc-110",
            "MC",
            "centro-B-P-2-A",
            110,
            73,
            33,
            16,
            "Mesa de centro Arboreal com oco natural",
            "Hollow Slab Coffee Table Arboreal",
        ),
        (
            "mc-145",
            "MC",
            "centro-B-P-4-2",
            145,
            78,
            36,
            19,
            "Mesa de centro Arboreal com fenda e oco",
            "Split and Hollow Coffee Table Arboreal",
        ),
        (
            "mc-120",
            "MC",
            "centro-B-S-0-2",
            120,
            65,
            35,
            17,
            "Mesa de centro reta Arboreal",
            "Straight Slab Coffee Table Arboreal",
        ),
        (
            "mc-140",
            "MC",
            "centro-B-S-2-A",
            140,
            75,
            34,
            16,
            "Mesa de centro Arboreal sem brancal com oco",
            "Hollow Heartwood Coffee Table Arboreal",
        ),
        (
            "mc-85",
            "MC",
            "centro-T-P-2-0",
            85,
            80,
            34,
            34,
            "Mesa de centro em tora oca Arboreal",
            "Hollow Trunk Coffee Table Arboreal",
        ),
        (
            "ap-140",
            "AP",
            "estreito-P-P-0-2",
            140,
            40,
            83,
            5,
            "Aparador reto Arboreal com brancal",
            "Straight Sapwood Console Arboreal",
        ),
        (
            "ap-170",
            "AP",
            "estreito-P-P-0-3",
            170,
            43,
            86,
            5,
            "Aparador orgânico Arboreal",
            "Organic Edge Console Arboreal",
        ),
        (
            "ap-180",
            "AP",
            "estreito-P-P-0-4",
            180,
            45,
            84,
            6,
            "Aparador Arboreal com casca para cima",
            "Upturned Live Edge Console Arboreal",
        ),
        (
            "ap-210",
            "AP",
            "estreito-P-P-0-5",
            210,
            48,
            86,
            6,
            "Aparador Arboreal com casca para baixo",
            "Downturned Live Edge Console Arboreal",
        ),
        (
            "ap-120",
            "AP",
            "estreito-P-P-0-A",
            120,
            39,
            82,
            5,
            "Aparador Clean Arboreal",
            "Soft Edge Console Arboreal",
        ),
        (
            "mj-340",
            "MJ",
            "tampo-E-P-0-0",
            340,
            124,
            77,
            8,
            "Mesa de jantar Arboreal em duas pranchas",
            "Joined Live Edge Dining Table Arboreal",
        ),
        (
            "mj-360",
            "MJ",
            "tampo-E-P-0-A",
            360,
            130,
            77,
            8,
            "Mesa Clean Arboreal em duas pranchas",
            "Joined Soft Edge Dining Table Arboreal",
        ),
        (
            "mj-200",
            "MJ",
            "tampo-P-P-0-2",
            200,
            95,
            76,
            6,
            "Mesa de jantar reta Arboreal com brancal",
            "Straight Sapwood Dining Table Arboreal",
        ),
        (
            "mj-210",
            "MJ",
            "tampo-P-P-0-3",
            210,
            96,
            76,
            6,
            "Mesa Arboreal com borda orgânica e reta",
            "Single Organic Edge Dining Table Arboreal",
        ),
        (
            "mj-230",
            "MJ",
            "tampo-P-P-0-4",
            230,
            98,
            76,
            6,
            "Mesa Arboreal com uma borda de casca para cima",
            "Single Upturned Edge Dining Table Arboreal",
        ),
        (
            "mj-250",
            "MJ",
            "tampo-P-P-0-9",
            250,
            103,
            76,
            7,
            "Mesa de jantar chanfrada Arboreal",
            "Beveled Dining Table Arboreal",
        ),
        (
            "mj-260",
            "MJ",
            "tampo-P-P-0-A",
            260,
            105,
            76,
            6,
            "Mesa Clean Arboreal de madeira maciça",
            "Soft Edge Dining Table Arboreal",
        ),
        (
            "mj-270",
            "MJ",
            "tampo-P-P-1-0",
            270,
            106,
            77,
            7,
            "Mesa de jantar Arboreal com fenda",
            "Split Live Edge Dining Table Arboreal",
        ),
        (
            "mj-280",
            "MJ",
            "tampo-P-P-1-A",
            280,
            106,
            77,
            7,
            "Mesa Clean Arboreal com fenda",
            "Split Soft Edge Dining Table Arboreal",
        ),
        (
            "mj-290",
            "MJ",
            "tampo-P-P-2-0",
            290,
            109,
            76,
            7,
            "Mesa de jantar Arboreal com oco natural",
            "Hollow Live Edge Dining Table Arboreal",
        ),
        (
            "mj-310",
            "MJ",
            "tampo-P-P-4-0",
            310,
            113,
            77,
            8,
            "Mesa de jantar Arboreal com fenda e oco",
            "Split and Hollow Dining Table Arboreal",
        ),
        (
            "mj-320",
            "MJ",
            "tampo-P-S-0-1",
            320,
            114,
            77,
            8,
            "Mesa orgânica Arboreal sem brancal",
            "Heartwood Live Edge Dining Table Arboreal",
        ),
        (
            "mj-190",
            "MJ",
            "tampo-P-S-0-A",
            190,
            93,
            76,
            6,
            "Mesa Clean Arboreal sem brancal",
            "Heartwood Soft Edge Dining Table Arboreal",
        ),
        (
            "mj-245",
            "MJ",
            "tampo-P-S-1-A",
            245,
            101,
            76,
            6,
            "Mesa Clean Arboreal sem brancal com fenda",
            "Split Heartwood Dining Table Arboreal",
        ),
        (
            "mj-275",
            "MJ",
            "tampo-P-S-4-A",
            275,
            105,
            77,
            7,
            "Mesa Clean Arboreal com fenda e oco",
            "Split and Hollow Soft Edge Dining Table Arboreal",
        ),
    ]
)
rows.append((
    "ap-175", "AP", "estreito-P-S-0-7", 175, 41, 85, 6,
    "Aparador Arboreal com aresta boleada", "Bullnose Console Arboreal"
))
groups = {
    "MJ": "mesas-de-jantar",
    "MC": "mesas-de-centro",
    "ML": "mesas-laterais",
    "BA": "bancos",
    "AP": "aparadores",
}


def material(name, rgb, rough=0.48, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    for k, v in [("Base Color", (*rgb, 1)), ("Roughness", rough), ("Metallic", metal)]:
        p.inputs[k].default_value = v
    return m


def timber(radial, pale):
    m = material("Pequia", (0.43, 0.21, 0.08), 0.4)
    n = 1024
    y, x = np.mgrid[0:n, 0:n].astype("f") / n
    rnd = np.random.default_rng(420)
    if radial:
        y /= 0.735
        z = np.hypot(x - 0.51, y - 0.48) * (
            1 + 0.028 * np.cos(np.arctan2(x - 0.51, y - 0.48) * 5)
        ) + 0.003 * np.sin(40 * x + 22 * y)
        z = np.where(y > 1.01, y + 0.011 * np.sin(6 * x + 28 * y) + 0.004 * np.cos(18 * x + 54 * y), z)
    else:
        z = (
            y
            + 0.012 * np.sin(7 * x + 10 * y)
            + 0.004 * np.sin(13 * x + 40 * y)
            + 0.006 * np.cos(18 * x + 16 * y)
        )
        for a, b in [(0.21, 0.18), (0.72, 0.73), (0.92, 0.33)]:
            z += (
                0.016
                * np.arctan2(y - b, np.abs(x - a) * 0.28 + 0.005)
                * np.exp(-11 * np.hypot((x - a) * 0.45, y - b))
            )
    f = z * 260 + 2 * np.sin(z * 16) + 0.5 * np.sin(z * 68)
    lum = (
        0.91
        + 0.094 * np.sin(f)
        + 0.064 * np.sin(2 * f)
        + 0.042 * np.cos(z * 122)
        + 0.105 * np.sin(13 * z)
        + 0.025 * np.sin(f * 7)
        + 0.04 * rnd.standard_normal(x.shape)
    )
    bright = (
        np.clip((z - 0.41 if radial else np.abs(z - 0.5) - 0.435) * 100, 0, 1)
        if pale
        else np.zeros_like(x)
    )
    rgba = np.ones((n, n, 4), dtype="f")
    for i, v in enumerate([0.29, 0.114, 0.035]):
        rgba[:, :, i] = np.clip(lum**2 * v + bright * [0.133, 0.138, 0.116][i], 0, 1)
    im = bpy.data.images.new("Pequia", width=n, height=n, alpha=False, float_buffer=True)
    im.pixels.foreach_set(rgba.ravel())
    path = (
        root / "models" / ("pequia-" + ("tora" if radial else ("brancal" if pale else "cerne")) + ".jpg")
    )
    im.filepath_raw = str(path)
    im.file_format = "JPEG"
    im.save()
    jpg = bpy.data.images.load(str(path))
    tx = m.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = jpg
    tx.location = (-520, 300)
    tx.extension = "EXTEND"
    m.node_tree.links.new(tx.outputs[0], m.node_tree.nodes.get("Principled BSDF").inputs[0])
    bpy.data.images.remove(im)
    return m


def bevel(o, r):
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new("Raio", "BEVEL")
    mod.width = r
    mod.segments = 3
    mod.limit_method = "ANGLE"
    mod.angle_limit = 0.47
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return o


def box(name, x, y, z, a, b, c, m, r=0.003):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.name = name
    o.dimensions = (a, b, c)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    return bevel(o, min(r, c * 0.16))


def recorte(o, points):
    # O contorno é ilustrativo. Os ocos e as fendas variam em cada peça.
    n = len(points)
    mesh = bpy.data.meshes.new("Gabarito")
    vs = [(x, y, z) for z in (-0.05, H + 0.05) for x, y in points]
    faces = [list(range(n)), list(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    mesh.from_pydata(vs, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    cutter = bpy.data.objects.new("Gabarito", mesh)
    bpy.context.collection.objects.link(cutter)
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new("Oco ou fenda", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    mod.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(mesh)


def surface(name, loops, side=0):
    verts = sum(loops, [])
    n = len(loops[0])
    end = len(verts) - n
    faces = [list(range(n)), list(range(end, end + n))]
    for k in range(0, end, n):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k + i, k + j, k + j + n, k + i + n))
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(d)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(d)
    bm.free()
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    d.materials.append(wood)
    if edge == "7":
        # Aresta boleada de referência. O raio executivo varia na produção.
        bevel(o, 0.0175)
    else:
        bevel(o, 0.016 if edge == "A" else 0.004)
    # A largura final é medida nas bordas externas depois da usinagem de referência.
    for axis, length in enumerate([L, W / 2 if side else W]):
        lo = min(v.co[axis] for v in d.vertices)
        hi = max(v.co[axis] for v in d.vertices)
        for v in d.vertices:
            v.co[axis] = length * ((v.co[axis] - lo) / (hi - lo) - 0.5)
    if side:
        for v in d.vertices:
            v.co.y += side * W * 0.25
    if top in ["2", "4"]:
        outline = []
        for i in range(64):
            a = 2 * pi * i / 64
            r = 1 + 0.092 * sin(4 * a) + 0.051 * cos(9 * a) + 0.033 * sin(15 * a)
            outline.append(
                (
                    (0.022 if ring else 0.066) * L + L * (0.177 if ring else 0.114) * r * cos(a),
                    W * (0.123 * r * sin(a) - 0.02 * cos(2 * a)),
                )
            )
        recorte(o, outline)
    if top in ["1", "4"]:
        centers = [
            (-0.53, 0.094, 0.017),
            (-0.478, 0.097, 0.016),
            (-0.46, 0.101, 0.013),
            (-0.416, 0.104, 0.011),
            (-0.37, 0.089, 0.008),
            (-0.364, 0.095, 0.007),
            (-0.31, 0.08, 0.005),
            (-0.297, 0.087, 0.004),
            (-0.242, 0.073, 0.002),
            (-0.19, 0.076, 0.0005),
        ]
        recorte(
            o,
            [(x * L, (y - w) * W) for x, y, w in centers]
            + [(x * L, (y + w) * W) for x, y, w in reversed(centers)],
        )
    d.update()
    uv = d.uv_layers.new(name="UVMap")
    for face in d.polygons:
        for j in face.loop_indices:
            x, y, z = d.vertices[d.loops[j].vertex_index].co
            if ring and abs(face.normal.z) < 0.5:
                u, v = z / H, 0.755 + 0.235 * (0.5 + math.atan2(y, x) / (2 * pi))
            elif ring:
                u, v = x / L + 0.5, 0.735 * (y / W + 0.5)
            elif curve:
                u, v = (z + x + L / 2) / (L + H), y / W + 0.5
            else:
                u, v = (x + L / 2) / (L + H if curve else L) + (H / (L + H) if curve else 0), y / W + 0.5
            if side > 0:
                u, v = 1 - u, 0.86 * v + 0.14
            uv.data[j].uv = (u, v)
    return o


def build():
    if ring:
        points = []
        for i in range(96):
            a = 2 * pi * i / 96
            r = 1 + 0.047 * sin(4 * a) + 0.029 * cos(9 * a) + 0.01 * sin(16 * a)
            points.append((r * cos(a), r * sin(a)))
        p = np.array(points)
        p = (p - p.min(axis=0)) / np.ptp(p, axis=0) - 0.5
        surface(
            "Tora",
            [
                [(x * L * s, y * W * s, z) for x, y in p]
                for s, z in [(1, 0), (0.978, H * 0.4), (0.965, H)]
            ],
        )
        return
    path = []
    R = 0.205 if curve else 0
    if curve:
        for k in range(17):
            path.append((-L / 2, k * (H - R) / 17, -1, 0))
        for k in range(24):
            a = pi * k / 48
            path.append((-L / 2 + R * (1 - cos(a)), H - R + R * sin(a), -cos(a), sin(a)))
    path += [(-L / 2 + R + (L - R) * i / 96, H, 0, 1) for i in range(97)]
    if edge == "7":
        path = [path[0], path[-1]]
    loops = []
    for k, (x, z, nx, nz) in enumerate(path):
        a = k / len(path)
        y1 = 0.025 * sin(7 * a + 0.2) + 0.016 * sin(17 * a - 0.4) + 0.003 * cos(46 * a)
        y2 = 0.027 * cos(6 * a - 0.1) - 0.014 * sin(23 * a) + 0.005 * sin(55 * a)
        if edge in ["2", "7", "9", "A"]:
            y1 = y2 = 0
        if edge in ["3", "4", "5"]:
            y2 = 0
        skew = 0 if edge in ["2", "3", "7", "A"] else min(0.033, T * 0.42)
        top = skew if edge in ["1", "4"] else 0
        bottom = skew - top
        loops.append(
            [
                (x, -W / 2 + y1 + top, z),
                (x, W / 2 + y2 - (0 if edge in ["3", "4", "5"] else top), z),
                (x - T * nx, W / 2 + y2 - (0 if edge in ["3", "4", "5"] else bottom), z - T * nz),
                (x - T * nx, -W / 2 + y1 + bottom, z - T * nz),
            ]
        )
    lo = min(v[1] for f in loops for v in f)
    hi = max(v[1] for f in loops for v in f)
    if form == "E":
        left = []
        right = []
        for a, b, c, d in loops:
            mid1 = (a[0], 0, a[2])
            mid2 = (d[0], 0, d[2])
            left.append([a, mid1, mid2, d])
            right.append([mid1, b, c, mid2])
        surface("Prancha frontal", left, -1)
        surface("Prancha posterior", right, 1)
    else:
        surface(
            "Curva" if curve else "Prancha",
            [[(x, W * ((y - lo) / (hi - lo) - 0.5), z) for x, y, z in f] for f in loops],
        )
    h = H - T
    if typ == "MC":
        box("Base", 0, 0, h / 2, L * 0.69, W * 0.64, h, steel)
        return
    depth = W * 0.69
    b = 0.045 if W > 0.55 else 0.028
    a = 0.116 if W > 0.55 else 0.076
    for sx in ([1] if curve else [-1, 1]):
        x = sx * 0.318 * L
        box("Apoio", x, 0, b / 2, a, depth, b, steel)
        box("Chapa", x, 0, h - 0.005, a, depth, 0.01, steel)
        for sy in [-1, 1]:
            box("Montante", x, sy * (depth - b) / 2, (h + b - 0.01) / 2, a, b, h - b - 0.01, steel)


models = []
for slug, typ, key, l, w, h, t, pt, en in rows:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    L, W, H, T = [k / 100 for k in (l, w, h, t)]
    family, form, material_code, top, edge = key.split("-")
    ring = form == "T"
    curve = form == "C"
    pale = material_code == "P"
    steel = material("Grafite", (0.037, 0.038, 0.039), 0.38, 0.65)
    wood = timber(ring, pale)
    build()
    files = {ext: "models/" + slug + "." + ext for ext in ["glb", "obj", "mtl", "stl", "blend", "usdz"]}
    files.update(
        texture="models/pequia-" + ("tora" if ring else ("brancal" if pale else "cerne")) + ".jpg",
        studio="images/" + slug + "-studio.jpg",
        ambient="images/" + slug + "-ambient.jpg",
    )

    def dest(ext):
        return str(root / files[ext])

    bpy.ops.export_scene.gltf(filepath=dest("glb"), export_format="GLB", export_yup=True)
    bpy.ops.wm.obj_export(filepath=dest("obj"), export_triangulated_mesh=True, path_mode="RELATIVE")
    bpy.ops.wm.stl_export(filepath=dest("stl"), global_scale=1000)
    bpy.ops.wm.usd_export(
        filepath=dest("usdz"),
        convert_orientation=True,
        export_global_up_selection="Y",
        convert_scene_units="METERS",
        export_textures_mode="NEW",
        relative_paths=True,
        overwrite_textures=True,
    )
    for image in bpy.data.images:
        if image.filepath:
            image.pack()
            image.filepath = "//" + Path(image.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=dest("blend"), compress=False, relative_remap=False)
    path = Path(dest("blend"))
    data = path.read_bytes()
    for private in [str(root / "models").encode(), str(Path.home()).encode()]:
        if len(private) > 3:
            data = data.replace(private, b"_" * len(private))
    for segment in [str(root / "models").encode()[i:] for i in range(1, len(str(root / "models")) - 8)]:
        if segment in data:
            data = data.replace(segment, b"_" * len(segment))
    path.write_bytes(data)
    wood_name = "Pequiá " + ("com" if pale else "sem") + " brancal"
    shape = {
        "7": "laterais retas com aresta boleada de raio pequeno",
        "A": "borda Clean com cantos suavizados",
        "9": "chanfro para baixo",
        "3": "uma borda reta e outra orgânica",
        "4": "uma borda reta e outra natural para cima",
        "0": "casca para baixo",
        "1": "casca para cima",
        "2": "bordas retas",
        "5": "uma borda reta e outra natural para baixo",
    }[edge]
    desc = (
        (
            "Tora com corte transversal"
            if ring
            else (
                "Curva contínua até o piso"
                if curve
                else {"B": "Bloco", "P": "Prancha", "E": "Duas pranchas unidas"}.get(form, "Madeira")
            )
            + ", "
            + shape
            + ", base grafite"
        )
        + {"0": "", "1": ", fenda aberta", "2": ", oco natural aberto", "4": ", fenda e oco abertos"}[
            top
        ]
        + ". Proporções de referência para estudo de ambiente."
    )
    models.append(
        dict(
            id=slug,
            name=pt,
            name_en=en,
            standard_key=key,
            type=typ,
            dimensions_cm=dict(length=l, width=w, height=h),
            thickness_cm=t,
            material=wood_name,
            description=desc,
            files=files,
            source_url="https://www.arboreal.com.br/pecas/" + groups[typ],
            is_reference=True,
            sku=None,
        )
    )
    print("OK:", slug, flush=True)
(root / "manifest.json").write_text(
    json.dumps(dict(version=1, models=models), indent=2, ensure_ascii=False) + "\n"
)
