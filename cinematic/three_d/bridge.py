"""The bridge scene in low-poly 3D, as a test of the look.

    tools\\blender\\blender.exe -b -P three_d\\bridge.py -- --out out\\bridge3d [--height 720] [--frames 1,60,150]

The brothers use the same body poses as the silhouette film (engine/poses.py), with depth added.
One unit is one metre. The right cliff edge is x = 0 and the ground is z = 0.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import poses  # noqa: E402

FPS, SECONDS = 24, 20.0
BREAK, CUT_1, CUT_2 = 6.2, 5.3, 9.0      # when the bridge breaks, and when the camera changes
SPAN = 17.0
DARO, IMRI = 1.78, 1.62                  # heights
random.seed(4)
rnd = random.uniform
D = bpy.data


# --- materials -----------------------------------------------------------------
FOG = (0.050, 0.022, 0.026)


def material(name, colour, rough=.85, glow=0.0, fog=1.0, alpha=1.0, metal=0.0):
    m = D.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = .25
    b.inputs["Alpha"].default_value = alpha
    if glow:
        b.inputs["Emission Color"].default_value = (*colour, 1)
        b.inputs["Emission Strength"].default_value = glow
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        m.use_transparent_shadow = True
    if fog and alpha == 1:                 # things far away sink into the smoke
        cam, ramp, mix, em = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeEmission")
        ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 12, 85
        ramp.inputs["To Max"].default_value = .86 * fog
        em.inputs["Color"].default_value = (*FOG, 1)
        l.new(cam.outputs["View Distance"], ramp.inputs["Value"])
        l.new(ramp.outputs["Result"], mix.inputs[0])
        l.new(b.outputs[0], mix.inputs[1])
        l.new(em.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], n["Material Output"].inputs[0])
    return m


def link(mesh_or_bm, name, mat=None):
    if isinstance(mesh_or_bm, bmesh.types.BMesh):
        me = D.meshes.new(name)
        mesh_or_bm.to_mesh(me)
        mesh_or_bm.free()
    else:
        me = mesh_or_bm
    ob = D.objects.new(name, me)
    if mat and not me.materials:
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def loft(rings, name, mat, sides=7, cap=True):
    """A tube through rings of (height, half-width along x, half-width along y, x shift)."""
    bm = bmesh.new()
    rows = []
    for z, rx, ry, dx in rings:
        rows.append([bm.verts.new((dx + rx * math.cos(2 * math.pi * k / sides + .3), ry * math.sin(2 * math.pi * k / sides + .3), z)) for k in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    if cap:
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(bm, name, mat)


def blob(name, mat, scale, detail=2, jitter=0.0, keep=None, at=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    if keep:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context="VERTS")
    for v in bm.verts:
        v.co = Vector([c * s * (1 + rnd(-jitter, jitter)) + o for c, s, o in zip(v.co, scale, at)])
    return link(bm, name, mat)


def box(name, mat, size, at=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector([c * s + o for c, s, o in zip(v.co, size, at)])
    return link(bm, name, mat)


# --- people --------------------------------------------------------------------
class Person:
    """Built from simple faceted parts that follow the joints of a pose."""

    def __init__(self, name, s, coat, trousers, hair, scarf, long_coat):
        self.s = s
        skin = material(name + "_skin", (.60, .33, .21), .65)
        coat, trousers, hair = material(name + "_coat", coat), material(name + "_trousers", trousers), material(name + "_hair", hair)
        scarf, boot = material(name + "_scarf", scarf), material(name + "_boot", (.045, .028, .020))
        eye, white = material(name + "_eye", (.012, .008, .006), .2), material(name + "_white", (.75, .70, .64), .4)
        P = poses
        self.part = {}
        t = P.TORSO * s
        self.part["torso"] = [loft([(-.02 * s, .068 * s, .085 * s, 0), (.35 * t, .066 * s, .088 * s, 0), (.72 * t, .078 * s, .115 * s, .004 * s),
                                    (.93 * t, .060 * s, .118 * s, 0), (1.02 * t, .034 * s, .045 * s, 0)], name + "_torso", coat, 8),
                              loft([(.90 * t, .066 * s, .074 * s, .004 * s), (1.02 * t, .062 * s, .066 * s, .010 * s), (1.10 * t, .046 * s, .050 * s, .010 * s)], name + "_scarf", scarf, 8),
                              box(name + "_belt", boot, (.150 * s, .186 * s, .026 * s), (0, 0, .06 * s))]
        hem = .30 if long_coat else .19
        self.part["skirt"] = [loft([(-.03 * s, .070 * s, .088 * s, 0), (.5 * hem * s, .088 * s, .105 * s, 0), (hem * s, .112 * s, .125 * s, 0)], name + "_skirt", coat, 8, cap=False)]
        for side in "12":
            u, f = P.UPPER * s, P.FORE * s
            self.part["upper" + side] = [loft([(-.02 * s, .036 * s, .036 * s, 0), (.3 * u, .037 * s, .037 * s, 0), (u, .030 * s, .030 * s, 0)], name + "_upper", coat, 6)]
            self.part["fore" + side] = [loft([(-.01 * s, .031 * s, .031 * s, 0), (.80 * f, .029 * s, .030 * s, 0)], name + "_fore", coat, 6),
                                        loft([(.80 * f, .017 * s, .020 * s, 0), (.98 * f, .017 * s, .026 * s, 0), (1.18 * f, .014 * s, .024 * s, 0), (1.32 * f, .008 * s, .016 * s, 0)], name + "_hand", skin, 6),
                                        box(name + "_thumb", skin, (.014 * s, .014 * s, .040 * s), (.020 * s, 0, 1.02 * f))]
            th, sh = P.THIGH * s, P.SHIN * s
            self.part["thigh" + side] = [loft([(-.02 * s, .050 * s, .046 * s, 0), (.4 * th, .049 * s, .046 * s, 0), (th, .036 * s, .036 * s, 0)], name + "_thigh", trousers, 7)]
            self.part["shin" + side] = [loft([(-.01 * s, .037 * s, .036 * s, 0), (.45 * sh, .036 * s, .035 * s, -.004 * s)], name + "_shin", trousers, 7),
                                        loft([(.40 * sh, .041 * s, .040 * s, -.004 * s), (.92 * sh, .030 * s, .030 * s, 0)], name + "_boot", boot, 7)]
            self.part["foot" + side] = [loft([(-.035 * s, .030 * s, .028 * s, .006 * s), (.035 * s, .028 * s, .032 * s, .006 * s), (.090 * s, .014 * s, .022 * s, .012 * s)], name + "_foot", boot, 7)]
        # the head looks along +x, with its centre at the head joint
        h = [loft([(-.115 * s, .030 * s, .030 * s, -.012 * s), (-.05 * s, .031 * s, .031 * s, -.010 * s)], name + "_neck", skin, 7),
             loft([(-.074 * s, .026 * s, .024 * s, .026 * s), (-.052 * s, .046 * s, .042 * s, .014 * s), (-.015 * s, .060 * s, .054 * s, .004 * s),
                   (.030 * s, .064 * s, .057 * s, 0), (.062 * s, .050 * s, .046 * s, -.004 * s), (.080 * s, .022 * s, .022 * s, -.006 * s)], name + "_head", skin, 9),
             loft([(-.022 * s, .013 * s, .010 * s, .068 * s), (.012 * s, .006 * s, .005 * s, .062 * s)], name + "_nose", skin, 4),
             blob(name + "_hair", hair, (.078 * s, .070 * s, .078 * s), 2, .07, lambda c: c.z > .28 - .0 * c.x or (c.x < -.10 and c.z > -.62), (-.008 * s, 0, .018 * s)),
             box(name + "_mouth", eye, (.006 * s, .022 * s, .005 * s), (.057 * s, 0, -.044 * s))]
        for k in range(9):                 # loose locks of hair
            a = rnd(-1.4, 1.4)
            lock = loft([(0, .020 * s, .017 * s, 0), (.050 * s, .003 * s, .003 * s, 0)], name + "_lock", hair, 4)
            d = Vector((-.35 + .75 * (k % 3 == 0), math.sin(a), rnd(.25, .9))).normalized()
            m = Matrix.Translation(Vector((d.x * .060, d.y * .055, .022 + d.z * .062)) * s) @ Vector((0, 0, 1)).rotation_difference(d + Vector((-.5, 0, -.1))).to_matrix().to_4x4()
            lock.data.transform(m)
            h.append(lock)
        for y in (-1, 1):
            h += [blob(name + "_white", white, (.007 * s, .0125 * s, .0085 * s), 1, 0, None, (.056 * s, y * .024 * s, .004 * s)),
                  blob(name + "_eye", eye, (.005 * s, .0068 * s, .0075 * s), 1, 0, None, (.0615 * s, y * .023 * s, .004 * s)),
                  blob(name + "_ear", skin, (.013 * s, .008 * s, .018 * s), 1, 0, None, (-.004 * s, y * .058 * s, -.004 * s))]
            brow = box(name + "_brow", hair, (.010 * s, .026 * s, .006 * s))
            brow.data.transform(Matrix.Translation((.060 * s, y * .024 * s, .023 * s)) @ Matrix.Rotation(y * -.28, 4, "X"))     # raised in the middle: worry
            h.append(brow)
        self.part["head"] = h
        self.tail = loft([(0, .010 * s, .030 * s, 0), (.12 * s, .009 * s, .034 * s, 0), (.24 * s, .007 * s, .026 * s, 0)], name + "_tail", scarf, 4)
        self.all = [o for v in self.part.values() for o in v] + [self.tail]
        for o in self.all:
            o.rotation_mode = "QUATERNION"

    def key(self, frame, J, face, t, look=None, grip=None):
        """Moves every part to the pose J. grip is the depth of each hand: 0 is the middle of the body."""
        s = self.s
        grip = grip or (1, 1)
        P = lambda i, y=0.0: Vector((J[i][0], y * s, J[i][1]))
        fwd = Vector((face, 0, 0))

        def put(objs, a, b, front=fwd):
            z = (b - a).normalized()
            x = (front - z * front.dot(z))
            x = x.normalized() if x.length > .05 else Vector((0, 0, 1)) - z * z.z
            x.normalize()
            q = Matrix((x, z.cross(x), z)).transposed().to_quaternion()
            for o in objs:
                o.location, o.rotation_quaternion = a, q
                o.keyframe_insert("location", frame=frame)
                o.keyframe_insert("rotation_quaternion", frame=frame)

        up = (P(1) - P(2)).normalized()
        chest = Vector((up.z, 0, -up.x)) * face
        put(self.part["torso"], P(2), P(1), chest)
        put(self.part["skirt"], P(2), P(11), chest)
        sh = P(1) * .9 + P(2) * .1
        for k, side in enumerate((-1, 1)):
            S = sh + Vector((0, side * .112 * s, 0))
            E = P(3 + 2 * k, side * (.075 + .065 * grip[k]))
            H = P(4 + 2 * k, side * .125 * grip[k])
            put(self.part[f"upper{k + 1}"], S, E)
            put(self.part[f"fore{k + 1}"], E, H)
            K, F = P(7 + 2 * k, side * .055), P(8 + 2 * k, side * .058)
            put(self.part[f"thigh{k + 1}"], P(2, side * .048), K)
            put(self.part[f"shin{k + 1}"], K, F)
            put(self.part[f"foot{k + 1}"], F, P(12 + k, side * .064), Vector((0, 0, 1)))
        # head: tilt with the neck, then turn towards what the person looks at
        c = P(0)
        x = (look - c).normalized() if look is not None else (chest * .9 + Vector((0, -.10, 0))).normalized()
        top = (P(0) - P(1)).normalized()
        y = top.cross(x).normalized()
        q = Matrix((x, y, x.cross(y))).transposed().to_quaternion()
        for o in self.part["head"]:
            o.location, o.rotation_quaternion = c, q
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_quaternion", frame=frame)
        n = P(1) - chest * .055 * s
        put([self.tail], n, n + Vector((-1.0, .25 * math.sin(t * 7), -.55 + .35 * math.sin(t * 9))) * .2, Vector((0, 0, 1)))


# --- the world -----------------------------------------------------------------
def cliff(name, x0, x1, mat, edge):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=15, use_grid_fill=True)
    w = x1 - x0
    for v in bm.verts:
        top = v.co.z > .49
        p = Vector(((v.co.x + .5) * w + x0, v.co.y * 60, (v.co.z - .5) * 26))
        n = noise.noise_vector(p * .33) * 1.5 + noise.noise_vector(p * 1.1) * .45
        path = min(max((abs(p.y) - 1.4) / 4, 0), 1)
        if top:
            p.z += (n.z * .55 + .35) * path + noise.noise(p * 1.7) * .04
            p.y += n.y * .4
            if abs(p.x - edge) < .01:
                p.x += n.x * .7 * path
        else:
            p += n
            if abs(v.co.x * 2 - (-1 if edge == x0 else 1)) < .01:      # lean the wall back under the edge
                back = .10 + .16 * min(-p.z, 5)
                p.x = max(p.x, edge + back) if edge == x0 else min(p.x, edge - back)
        v.co = p
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return link(bm, name, mat)


def deck(x):
    """Height of the bridge deck."""
    if x > 0 or x < -SPAN:
        return 0.0
    k = 2 * x / SPAN + 1
    return -1.15 * (1 - k * k)


def rope(name, points, mat, r=.022):
    cu = D.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 0
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for q, p in zip(sp.points, points):
        q.co = (*p, 1)
    cu.materials.append(mat)
    ob = D.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def visible(ob, start, end):
    """Shows an object only between two times."""
    for t, hide in ((-1, True), (start, False), (end, True)):
        ob.hide_render = hide
        ob.keyframe_insert("hide_render", frame=int(t * FPS) + 1)


def light(kind, name, at, power, colour, size=1.0, aim=None):
    d = D.lights.new(name, kind)
    d.energy, d.color = power, colour
    if kind == "AREA":
        d.size = size
    elif kind == "POINT":
        d.shadow_soft_size = size
    ob = D.objects.new(name, d)
    ob.location = at
    if aim:
        ob.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def world(frames):
    rock, grass = material("rock", (.095, .080, .085)), material("grass", (.040, .052, .034))
    wood, dark = material("wood", (.150, .080, .042)), material("dark_wood", (.060, .034, .022))
    for name, a, b, e in (("right", 0, 34, 0), ("left", -SPAN - 46, -SPAN, -SPAN)):
        ob = cliff(name, a, b, rock, e)
        ob.data.materials.append(grass)
        for f in ob.data.polygons:
            if f.normal.z > .75 and f.center.z > -.6:
                f.material_index = 1
    # river
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=44, y_segments=110, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * 16 - SPAN / 2, v.co.y * 70, -15 + noise.noise(Vector((v.co.x * 9, v.co.y * 34, 0))) * .55))
    link(bm, "river", material("river", (.020, .040, .065), .16, metal=.3))
    # sky and far hills
    w = bpy.context.scene.world = D.worlds.new("sky")
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    co, sep, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(co.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], ramp.inputs[0])
    l.new(ramp.outputs[0], n["Background"].inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (.105, .036, .026, 1)
    e[1].position, e[1].color = .55, (.007, .010, .024, 1)
    mid = e.new(.16)
    mid.color = (.042, .021, .032, 1)
    hill = material("hill", (.030, .026, .036), fog=.9)
    for k in range(26):
        a = 2 * math.pi * k / 26
        o = blob(f"hill{k}", hill, (rnd(16, 28), rnd(16, 28), rnd(9, 22)), 2, .10)
        o.location = (math.cos(a) * 105 - 10, math.sin(a) * 105, -8)
    # the burning town
    wall, roof = material("wall", (.075, .040, .028)), material("roof", (.030, .018, .016))
    window = material("window", (1.0, .42, .10), glow=7, fog=.3)
    flame = [material("flame_out", (1.0, .20, .025), glow=7, fog=.25), material("flame_in", (1.0, .55, .13), glow=13, fog=.2)]
    fires = []
    for k in range(17):
        x, y = -SPAN - 7 - (k % 6) * 5.6 + rnd(-1, 1), -17 + (k // 6) * 13 + (k % 6) * 1.6 + rnd(-2, 2)
        if abs(y) < 3.4:
            y += 7
        b, h = rnd(3.2, 4.6), rnd(2.6, 3.9)
        turn = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rnd(-.4, .4), 4, "Z")
        box("house", wall, (b, b * .85, h + 1), (0, 0, h / 2 - .5)).matrix_world = turn
        bm = bmesh.new()
        q = [bm.verts.new(p) for p in ((-b * .58, -b * .52, h), (b * .58, -b * .52, h), (b * .58, b * .52, h), (-b * .58, b * .52, h), (-b * .58, 0, h * 1.75), (b * .58, 0, h * 1.75))]
        for f in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)):
            bm.faces.new([q[i] for i in f])
        link(bm, "roof", roof).matrix_world = turn
        for wy in (-.2, .2):
            box("window", window, (.08, .55, .75), (b / 2 + .02, wy * b, h * .52)).matrix_world = turn
            box("window", window, (.55, .08, .75), (wy * b, -b * .425 - .02, h * .52)).matrix_world = turn
        for j in range(5):
            size = rnd(.7, 1.35)
            for m, scale in ((0, 1), (1, .55)):
                o = loft([(0, .30, .30, 0), (.35, .62, .58, .03), (.9, .50, .46, -.06), (1.7, .22, .22, .08), (2.4, .02, .02, .02)], "flame", flame[m], 6)
                o.location = turn @ Vector((rnd(-.5, .5) * b, rnd(-.35, .35) * b * (0 if m else 1), h * rnd(1.1, 1.55)))
                fires.append((o, size * scale, rnd(0, 99)))
    for f in range(1, frames + 1, 2):
        for o, size, seed in fires:
            t = f / FPS
            o.scale = (size, size, size * (1.05 + .55 * noise.noise(Vector((seed, t * 2.6, 0)))))
            o.rotation_euler = (.22 * noise.noise(Vector((seed, t * 1.9, 5))), .18 + .25 * noise.noise(Vector((seed, t * 2.1, 9))), seed + t)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    # posts, planks and ropes
    for x in (.25, -SPAN - .25):
        for y in (-.75, .75):
            box("post", dark, (.17, .17, 1.9), (x, y, .55))
        box("rail", dark, (.12, 1.7, .12), (x, 0, 1.36))
    count = 58
    for k in range(count):
        x = -SPAN * (k + .5) / count
        o = box("plank", wood if k % 3 else dark, (SPAN / count * .80, 1.45 + rnd(-.08, .08), .05))
        slope = math.atan((deck(x + .05) - deck(x - .05)) / .1)
        o.location, o.rotation_euler = (x, rnd(-.02, .02), deck(x) - .025), (0, -slope, rnd(-.03, .03))
        late = BREAK + abs(x + 3.5) * .055
        spin = (rnd(-4, 4), rnd(-5, 5), rnd(-2, 2))
        base, turn = Vector(o.location), Vector(o.rotation_euler)
        drift = rnd(-.6, .6)
        o.keyframe_insert("location", frame=1)
        o.keyframe_insert("rotation_euler", frame=1)
        for f in range(int(BREAK * FPS), int((BREAK + 3.2) * FPS) + 1, 2):
            e_ = max(f / FPS - late, 0)
            o.location = base + Vector((drift * e_, drift * .7 * e_, -4.9 * e_ * e_))
            o.rotation_euler = turn + Vector(spin) * e_
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    cord = material("cord", (.20, .125, .070))
    xs = [-SPAN * k / 30 for k in range(31)]
    for y in (-.75, .75):
        visible(rope("hand_rope", [(x, y, deck(x) * .92 + 1.05 + .25 * (2 * x / SPAN + 1) ** 2) for x in xs], cord), 0, BREAK)
        visible(rope("deck_rope", [(x, y * .92, deck(x) - .06) for x in xs], cord), 0, BREAK)
        for x in xs[1:-1]:
            visible(rope("tie", [(x, y, deck(x) * .92 + 1.05 + .25 * (2 * x / SPAN + 1) ** 2), (x, y * .92, deck(x) - .06)], cord, .010), 0, BREAK)
    # after the break: one rope still tied to the post, its end cut straight across
    visible(rope("cut_rope", [(.25, -.75, 1.05), (.10, -.78, .55), (-.06, -.82, .02), (-.16, -.84, -.55), (-.19, -.84, -1.05)], cord, .030), BREAK, SECONDS + 1)
    # pines and stones on the right side
    pine, trunk = material("pine", (.022, .045, .034)), dark
    for k in range(34):
        x, y = rnd(3, 26), rnd(-24, 26)
        if abs(y) < 2.6:
            continue
        s = rnd(.8, 1.7)
        turn = Matrix.Translation((x, y, .1)) @ Matrix.Rotation(rnd(0, 6), 4, "Z")
        box("trunk", trunk, (.22 * s, .22 * s, 1.6 * s), (0, 0, .6 * s)).matrix_world = turn
        for j in range(4):
            loft([((.9 + j * .85) * s, (1.25 - j * .27) * s, (1.25 - j * .27) * s, 0), ((2.3 + j * .85) * s, .05, .05, 0)], "pine", pine, 7).matrix_world = turn
    for k in range(26):
        x = rnd(.3, 8)
        y = rnd(1.1, 6) * random.choice((-1, 1))
        blob("stone", rock, (rnd(.08, .34),) * 3, 1, .22).location = (x, y, .06)
    # rain: thin streaks that fall in a loop, and sparks from the town
    bm = bmesh.new()
    for _ in range(2600):
        p = Vector((rnd(-26, 12), rnd(-10, 16), rnd(0, 24)))
        tilt = Vector((.09, 0, .62))
        side = Vector((.0042, .0026, 0))
        bm.faces.new([bm.verts.new(q) for q in (p - side, p + side, p + tilt)])
    drops = bm
    streak = material("rain", (.55, .62, .80), glow=.55, alpha=.26)
    r = link(drops, "rain", streak)
    r.visible_shadow = False
    for level in (0, 24):
        o = r if level == 0 else D.objects.new("rain2", r.data)
        if level:
            bpy.context.scene.collection.objects.link(o)
            o.visible_shadow = False
        period = 24 / 17
        for k in range(int(SECONDS / period) + 2):
            f0 = 1 + k * period * FPS
            for f, z in ((f0, level - 16), (f0 + period * FPS - .01, level - 40)):
                o.location = (-(z - level + 16) * -.145, 0, z)
                o.keyframe_insert("location", frame=f)
    spark = material("spark", (1.0, .40, .08), glow=16, fog=0)
    for k in range(90):
        o = blob("spark", spark, (rnd(.012, .030),) * 3, 1)
        x, y, z, sp, ph = rnd(-24, 2), rnd(-7, 9), rnd(-4, 7), rnd(.5, 1.3), rnd(0, 9)
        for f in range(1, frames + 13, 12):
            t = f / FPS
            o.location = (x + .9 * t + .5 * math.sin(t * 1.3 + ph), y + .4 * math.sin(t + ph * 2), -4 + (z + 4 + sp * t) % 11)
            o.keyframe_insert("location", frame=f)
    # lights
    fire = (1.0, .36, .10)
    key = light("AREA", "town_fire", (-24, -7, 7), 5200, fire, 12, (0, 0, 0))
    light("AREA", "town_fire_low", (-19.5, 6, 3), 1500, fire, 8, (-4, 0, 0))
    light("AREA", "moon", (9, -12, 14), 900, (.36, .50, 1.0), 9, (-2, 0, 0))
    face = light("AREA", "face_fill", (-3.0, -1.4, .5), 0, (1.0, .50, .22), 1.6, (0, 0, -.2))
    back = light("AREA", "rim_blue", (3.5, 5, 3.2), 260, (.38, .52, 1.0), 3, (0, 0, 0))
    for f in range(1, frames + 1, 3):
        t = f / FPS
        key.data.energy = 5200 * (1 + .30 * noise.noise(Vector((t * 4, 1, 0))))
        key.data.keyframe_insert("energy", frame=f)
        face.data.energy = (46 if t >= CUT_2 else 0) * (1 + .35 * noise.noise(Vector((t * 5, 2, 0))))
        face.data.keyframe_insert("energy", frame=f)


# --- the performance -----------------------------------------------------------
def smooth(a, b, x):
    k = min(max((x - a) / (b - a), 0), 1)
    return k * k * (3 - 2 * k)


def act(t):
    """Poses for both brothers at time t: (pose, facing, grip depths, look target) for each."""
    xa, xb = -18.4 + 3.45 * t, -20.6 + 3.22 * t
    grip = np.array([-.23, -.10 - .02 * smooth(12, 20, t)])
    ground = lambda x: deck(x) if -SPAN < x < 0 else .02
    a = poses.run(xa, ground(xa), DARO, 1, t * 9.3, .95)
    b = poses.run(xb, ground(xb), IMRI, 1, t * 9.1 + 1, .95)
    ga, gb, la, lb, fa = (1, 1), (1, 1), None, None, 1
    if t > 2.8 and t < BREAK - .3:         # Daro looks back at his brother
        k = smooth(2.8, 3.2, t) * (1 - smooth(4.4, 4.8, t))
        if k > .05:
            here = Vector((a[0][0], 0, a[0][1]))
            la = here + Vector((1 - 1.5 * k, -1.0 * k - .05, 0))
    e = t - BREAK
    if e > 0:
        x0 = -20.6 + 3.22 * BREAK
        hang = poses.hanging(grip, IMRI, t)
        k = min(e / .75, 1)
        hip = np.array([x0 + (hang[2][0] - x0) * k, deck(x0) + .80 + 1.5 * e - 4.4 * e * e])
        leap = poses.pose(hip, IMRI, 1, lean=.45, legs=((.9, .1), (-.6, -1.1)), arms=((1.9, 2.2), (2.2, 2.5)), coat=-1.0)
        b = poses.mix(leap, hang, (e - .42) / .30)
        turn = poses.pose((1.5, 0), DARO, -1, lean=.55, ground=.02, legs=((.8, .2), (-.5, -1.1)), arms=((1.2, 1.6), (1.0, 1.4)))
        flat = poses.prone((.79, .165), grip, DARO, .02 * math.sin(t * 2.1))
        ahead = poses.run(min(xa, 2.2), .02, DARO, 1, BREAK * 9.3 + e * 4, .5)
        a = poses.mix(poses.mix(ahead, turn, e / .30), flat, (e - .25) / .40)
        fa = 1 if e < .15 else -1
        held = smooth(.45, .75, e)
        ga, gb = (1 - held, 1 - .4 * held), (1 - held, 1)
        if e > .5:
            hb, ha = b[0], a[0]
            la = Vector((hb[0], -.10, hb[1]))
            down = smooth(12.2, 12.6, t) * (1 - smooth(13.4, 13.8, t))       # Imri looks at the river, then back up
            lb = Vector((ha[0] - .25, -.45, ha[1])) * (1 - down) + Vector((-.9, -.5, -4)) * down
    return (a, fa, ga, la), (b, 1, gb, lb)


def camera(frames):
    c = D.cameras.new("camera")
    cam = D.objects.new("camera", c)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.rotation_mode = "QUATERNION"
    c.dof.use_dof = True
    for f in range(1, frames + 1):
        t = f / FPS
        if t < CUT_1:
            x = -18.4 + 3.45 * t
            at, to, lens, stop = Vector((x + 4.6 - .22 * t, -4.6, 1.35 + deck(x) * .8)), Vector((x - 1.3, 0, .75 + deck(x) * .9)), 32, 2.8
            shake = .035
        elif t < CUT_2:
            at, to, lens, stop = Vector((-3.4 + .15 * (t - CUT_1), -7.8, .9)), Vector((-1.1, 0, -.15)), 34, 4.0
            shake = .012 + .10 * math.exp(-max(t - BREAK, 0) * 2.2) * (t > BREAK)
        else:
            k = smooth(CUT_2, SECONDS + 2, t)
            at, to, lens, stop = Vector((-2.35 + .55 * k, -2.55 + .65 * k, .10 - .05 * k)), Vector((-.16, 0, -.20 + .03 * k)), 42, 3.2
            shake = .010
        n = noise.noise_vector(Vector((t * 1.7, 3, 7)))
        cam.location = at + Vector(n) * shake * 2
        cam.rotation_quaternion = (to + Vector(noise.noise_vector(Vector((t * 2.3, 9, 1)))) * shake - cam.location).to_track_quat("-Z", "Y")
        c.lens, c.dof.focus_distance, c.dof.aperture_fstop = lens, (to - at).length, stop
        for path in ("location", "rotation_quaternion"):
            cam.keyframe_insert(path, frame=f)
        for path in ("lens", "dof.focus_distance", "dof.aperture_fstop"):
            c.keyframe_insert(path, frame=f)


def finish(scene, height, samples):
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = samples
    scene.render.resolution_x, scene.render.resolution_y = height * 16 // 9, height
    scene.render.fps = FPS
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .55
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.use_nodes = True                 # a soft glow around the fire
    n, l = scene.node_tree.nodes, scene.node_tree.links
    glare = n.new("CompositorNodeGlare")
    glare.glare_type = "BLOOM"
    for key, value in (("Threshold", 1.0), ("Strength", .35), ("Size", .55)):
        if key in glare.inputs:
            glare.inputs[key].default_value = value
    src, out = n["Render Layers"], n["Composite"]
    l.new(src.outputs["Image"], glare.inputs["Image"])
    l.new(glare.outputs["Image"], out.inputs["Image"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--frames", help="only these frames, such as 1,60,150 or 1-240")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    frames = int(SECONDS * FPS)
    scene.frame_start, scene.frame_end = 1, frames
    finish(scene, a.height, a.samples)
    world(frames)
    daro = Person("daro", DARO, (.200, .062, .030), (.050, .040, .040), (.035, .018, .010), (.33, .20, .075), True)
    imri = Person("imri", IMRI, (.060, .125, .150), (.085, .060, .042), (.110, .048, .018), (.55, .36, .16), False)
    for f in range(1, frames + 1):
        for person, (J, face, grip, look) in zip((daro, imri), act(f / FPS)):
            person.key(f, J, face, f / FPS, look, grip)
    for person in (daro, imri):            # the stiff scarf tail only looks right while they run
        visible(person.tail, 0, BREAK)
    camera(frames)
    for act_ in D.actions:                 # steady movement between keys
        for curve in act_.fcurves:
            for k in curve.keyframe_points:
                k.interpolation = "CONSTANT" if curve.data_path == "hide_render" else "LINEAR"
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if a.frames and "-" in a.frames:
        lo, hi = map(int, a.frames.split("-"))
        todo = range(lo, hi + 1)
    else:
        todo = [int(x) for x in a.frames.split(",")] if a.frames else range(1, frames + 1)
    for f in todo:
        path = out / f"{f:04d}.jpg"
        if path.exists() and not a.frames:   # a stopped render continues where it left off
            continue
        scene.frame_set(f)
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


main()
