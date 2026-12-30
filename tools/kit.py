# Shape and material kit for the food art. Everything is generated: no outside pictures or models.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise
def lin(h):
    if not isinstance(h, str): return tuple(h)
    v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in v)
def mix(a, b, t): t = max(0, min(1, t)); a, b = lin(a), lin(b); return tuple(x + (y - x) * t for x, y in zip(a, b))
def smooth(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def n3(p, f=1, s=0): return noise.noise(Vector((p[0] * f + s * 7.3, p[1] * f - s * 3.1, p[2] * f + s)))
_m = {}
def mat(rough=.45, sss=0, bump=.15, bscale=30, coat=0, trans=0, metal=0, var=.12, vscale=6, ior=1.45, glow=0, alpha=1):
    k = (rough, sss, bump, bscale, coat, trans, metal, var, vscale, ior, glow, alpha)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); L = t.links.new
    at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = vscale; no.inputs['Detail'].default_value = 6; L(co.outputs['Object'], no.inputs['Vector'])
    hs = t.nodes.new('ShaderNodeHueSaturation'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = 1 - var * 1.6; mr.inputs['To Max'].default_value = 1 + var
    L(no.outputs[0], mr.inputs['Value']); L(mr.outputs[0], hs.inputs['Value']); L(at.outputs['Color'], hs.inputs['Color']); L(hs.outputs[0], b.inputs['Base Color'])
    if bump:
        bn = t.nodes.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = bscale; bn.inputs['Detail'].default_value = 5; L(co.outputs['Object'], bn.inputs['Vector'])
        bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .03; L(bn.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    I = b.inputs; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .12; I['Transmission Weight'].default_value = trans; I['Alpha'].default_value = alpha
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Scale'].default_value = .06; I['Subsurface Radius'].default_value = (1, .5, .3)
    if glow: L(hs.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = glow
    _m[k] = m; return m
def obj(verts, faces, cols, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new('o'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array([(*c, 1) for c in cols], dtype=np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m)
    o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def cf(c): return c if callable(c) else (lambda p, _c=lin(c): _c)
_ico = {}
def ico(sub):
    if sub not in _ico:
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); _ico[sub] = ([v.co.normalized() for v in b.verts], [[v.index for v in f.verts] for f in b.faces]); b.free()
    return _ico[sub]
def blob(sx, sy, sz, col, m, e=2, amp=.08, freq=1.6, seed=0, sub=5, loc=(0, 0, 0), rot=(0, 0, 0), shape=None):
    vs, fs = ico(sub); out = []
    for p in vs:
        k = (abs(p.x) ** e + abs(p.y) ** e + abs(p.z) ** e) ** (-1 / e); q = p * k
        d = 1 + amp * (n3(p, freq, seed) + .5 * n3(p, freq * 2.3, seed + 5))
        q = Vector((q.x * sx * d, q.y * sy * d, q.z * sz * d))
        if shape: q = Vector(shape(q))
        out.append(q)
    f = cf(col); return obj(out, fs, [f(v) for v in out], m, loc, rot)
def tube(pts, rad, col, m, seg=10, loc=(0, 0, 0), rot=(0, 0, 0), flat=1, steps=None):
    P = [Vector(p) for p in pts]
    if steps:  # smooth the line
        Q = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for s in range(steps): t = s / steps; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        P = Q + [P[-1]]
    n = len(P); R = rad if callable(rad) else (lambda t: rad); f = col if callable(col) else (lambda t, a, _c=lin(col): _c); vs, cs, fs = [], [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); u = s.cross(d); t = i / (n - 1)
        for k in range(seg): a = 2 * math.pi * k / seg; r = R(t); vs.append(p + s * math.cos(a) * r + u * math.sin(a) * r * flat); cs.append(f(t, a))
    for i in range(n - 1):
        for k in range(seg): j = (k + 1) % seg; fs.append([i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k])
    for e, i in ((P[0], 0), (P[-1], n - 1)):
        vs.append(e); cs.append(f(0 if i == 0 else 1, 0)); c = len(vs) - 1; fs += [[c, i * seg + (k + 1) % seg, i * seg + k][::1 if i == 0 else -1] for k in range(seg)]
    return obj(vs, fs, cs, m, loc, rot)
def lathe(prof, col, m, seg=128, loc=(0, 0, 0), wob=0, seed=0, rot=(0, 0, 0)):  # prof: [(radius, height)], col(r, z, angle, index)
    vs, cs, fs = [], [], []; f = col if callable(col) else (lambda r, z, a, i, _c=lin(col): _c); n = len(prof)
    for i, (r, z) in enumerate(prof):
        for k in range(seg): a = 2 * math.pi * k / seg; w = 1 + wob * n3((math.cos(a), math.sin(a), z), 1.3, seed); vs.append((r * w * math.cos(a), r * w * math.sin(a), z)); cs.append(f(r, z, a, i))
    for i in range(n - 1):
        for k in range(seg): j = (k + 1) % seg; fs.append([i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k])
    return obj(vs, fs, cs, m, loc, rot)
def curve(prof, k=8):  # rounds off a profile
    P = [Vector((*p, 0)) for p in prof]; Q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for s in range(k): t = s / k; q = .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); Q.append((max(0, q.x), q.y))
    return Q + [tuple(prof[-1])]
def slab(R, h, col, m, rings=44, seg=110, seed=0, wob=.03, loc=(0, 0, 0), rot=(0, 0, 0), arc=(0, 2 * math.pi), dome=0):  # a cut slice; col(r 0..1, angle, height)
    full = arc[1] - arc[0] > 6.28; vs, cs, fs = [], [], []; W = seg if full else seg + 1
    rr = [(i / rings, h / 2) for i in range(rings + 1)] + [(1.012, h * .25), (1.012, -h * .25), (1, -h / 2)]
    for r, z in rr:
        for k in range(W): a = arc[0] + (arc[1] - arc[0]) * k / seg; w = R * (1 + wob * n3((math.cos(a), math.sin(a), 0), 1.6, seed)); vs.append((r * w * math.cos(a), r * w * math.sin(a), z + dome * (1 - r * r) * (z > 0) + (h * .05 * n3((r * math.cos(a), r * math.sin(a), 0), 7, seed) if z > 0 and r < 1 else 0))); cs.append(col(min(r, 1.02), a, z))
    for i in range(len(rr) - 1):
        for k in range(seg): j = (k + 1) % W; fs.append([i * W + k, (i + 1) * W + k, (i + 1) * W + j, i * W + j])
    return obj(vs, fs, cs, m, loc, rot)
def leaf(L, W, c1, c2, m, seed=0, loc=(0, 0, 0), rot=0, bend=.12, wave=.03, jag=0, prof=None, veins=7, nx=46, ny=18, tilt=0):
    vs, cs, fs = [], [], []; pr = prof or (lambda t: math.sin(math.pi * min(1, t ** .75)) ** .8)
    for i in range(nx + 1):
        t = i / nx; w = W * pr(t) * (1 + jag * abs(math.sin(t * nx * 1.05)))
        for j in range(ny + 1):
            s = 2 * j / ny - 1; x = (t - .5) * L; y = s * w
            z = -bend * (2 * t - 1) ** 2 * L * .6 + .1 * W * abs(s) + wave * (n3((x * 6, y * 6, 0), 1, seed) + .6 * math.sin(t * 22 + seed) * abs(s) ** 2)
            v = max(1 - smooth(0, .07, abs(s)), .75 * (1 - smooth(0, .16, abs((t * veins - abs(s) * 1.1) % 1 - .5) * 2 - 0)) * (abs(s) < .92)); z -= .012 * v
            vs.append((x, y, z)); cs.append(mix(c1, c2, .75 * v + .15 * n3((x * 5, y * 5, 1), 1, seed)))
    for i in range(nx):
        for j in range(ny): a = i * (ny + 1) + j; fs.append([a, a + 1, a + ny + 2, a + ny + 1])
    o = obj(vs, fs, cs, m, loc, (tilt, 0, rot)); return o
def scene(w, h, cell, samples):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 7; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
    s.render.film_transparent = True; s.render.resolution_x = int(w * cell); s.render.resolution_y = int(h * cell); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.render.use_persistent_data = True
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = (0, 0, 10); s.camera = o
    W = s.world or bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .96, .9, 1); bg.inputs[1].default_value = .42
    for loc, e, size, col in (((-5, 5, 7), 430, 2.6, (1, .95, .86)), ((5, -3, 6), 50, 5, (.85, .92, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; q = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def render(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
