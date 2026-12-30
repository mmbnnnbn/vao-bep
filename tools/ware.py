# Cookware, table tiles, small dishes and tools, seen from above.   python ware.py out_folder [name ...]
import sys, os, math, random
from kit import *
T = math.tau; W = {}
def ware(name, px=900, span=2.3):
    def d(f): W[name] = (f, px, span); return f
    return d
steel = lambda r=.28: mat(rough=r, metal=1, bump=.05, bscale=50, var=.05)
def brushed(c1, c2): return lambda r, z, a, i: mix(c1, c2, .5 + .5 * n3((r * 60, z * 60, 0), 1, 1))
def handle(x0, x1, w, c, m, y=0, z=.3, a=0): return blob((x1 - x0) / 2, w, .06, c, m, e=5, amp=.02, loc=((x0 + x1) / 2 * math.cos(a) - y * math.sin(a), (x0 + x1) / 2 * math.sin(a), z), rot=(0, 0, a))
@ware('pot', span=2.7)
def pot():
    m = steel(); lathe(curve([(0, 0), (.6, 0), (.88, .02), (.95, .1), (.965, .5), (.97, .8), (1, .86), (1.05, .86), (1.06, .82), (1.0, .5)], 8), brushed('c9cbcc', 'a9abad'), m)
    for s in (-1, 1): tube([(1.03 * s, -.2, .7), (1.2 * s, -.17, .72), (1.23 * s, 0, .73), (1.2 * s, .17, .72), (1.03 * s, .2, .7)], .038, 'b9bbbd', m, steps=8, seg=14)
@ware('wok', span=2.9)
def wok():
    m = mat(rough=.36, metal=.75, bump=.15, bscale=14, var=.2, vscale=3); lathe(curve([(0, 0), (.35, .03), (.7, .17), (.93, .38), (1.02, .5), (1.05, .5), (1.05, .46)], 10), lambda r, z, a, i: mix('3a3836', '6b625a', .5 + n3((r * 3 * math.cos(a), r * 3 * math.sin(a), 0), 1, 2) + .3 * smooth(.8, 1, r)), m)
    handle(1.02, 1.42, .075, lambda p: mix('8a5630', '5e3518', .5 + n3((p[0] * 2, p[1] * 20, 0), 1, 1)), mat(rough=.45, coat=.2), z=.5, a=-.6)
@ware('pan', span=2.9)
def pan():
    lathe(curve([(0, 0), (.6, 0), (.88, .01), (.98, .1), (1.02, .22), (1.05, .23), (1.05, .18)], 8), lambda r, z, a, i: mix('302f30', '454344', .5 + .5 * math.sin(r * 70)) if r < .95 else lin('4b4949'), mat(rough=.4, metal=.35, bump=.12, bscale=40, var=.1)); handle(1.0, 1.44, .085, '1c1a1a', mat(rough=.45, coat=.1), z=.24, a=-.6)
@ware('clay pot', span=2.7)
def clay():
    m = mat(rough=.7, bump=.4, bscale=14, var=.2, vscale=4); lathe(curve([(0, 0), (.55, 0), (.85, .08), (.97, .3), (.95, .5), (.99, .6), (1.09, .6), (1.1, .55), (1.05, .4)], 9), lambda r, z, a, i: mix(mix('6e3a22', '4c2413', .5 + n3((math.cos(a) * 3, math.sin(a) * 3, z * 9), 1, 3)), 'b56a3e', smooth(.5, .59, z)), m, wob=.012)
    for s in (-1, 1): blob(.13, .12, .07, 'a65f38', m, loc=(1.13 * s, 0, .5), e=3)
@ware('bowl')
def bowl():
    lathe(curve([(0, 0), (.4, 0), (.75, .12), (.95, .42), (1, .6), (1.04, .62), (1.05, .58), (1, .4)], 9), brushed('d3d5d6', 'b4b6b8'), steel(.24))
def porcelain(rmax, inner, h):  # hand-painted blue rim in the Bat Trang manner
    def f(r, z, a, i):
        c = lin('f6f3ea'); q = r / rmax
        if .955 < q < .985: return mix('f6f3ea', '24479a', .9)
        if inner < q < .94:
            t = (q - inner) / (.94 - inner); k = a * 14 / T; u = abs(k % 1 - .5) * 2; petal = smooth(.0, .16, .62 * math.sin(math.pi * t) - abs(u - .2)); vine = 1 - smooth(.0, .12, abs(t - .5 - .3 * math.sin(a * 14)))
            return mix(c, '2f57ad', max(.82 * petal * (.6 + .4 * math.sin(a * 84)), .8 * vine))
        if abs(q - inner + .03) < .008: return mix(c, '24479a', .8)
        return c
    return f
glaze = mat(rough=.12, coat=.7, bump=.02, bscale=12, var=.025)
@ware('soup bowl')
def soup(): lathe(curve([(0, 0), (.4, 0), (.72, .14), (.93, .42), (1, .62), (1.03, .64), (1.05, .6), (.98, .4)], 14), porcelain(1.05, .8, .6), glaze, seg=420)
@ware('plate')
def plate(): lathe(curve([(0, 0), (.6, 0), (.74, .02), (.82, .08), (1.03, .14), (1.05, .13), (1.04, .1)], 18), porcelain(1.05, .8, .1), glaze, seg=420)
@ware('board', span=2.4)
def board():
    def c(r, a, z):
        if r > .95: return mix('6d4222', '4d2c14', .5 + n3((a * 8, 0, 0), 2, 1))
        q = r * 1 + .025 * n3((r * 2 * math.cos(a), r * 2 * math.sin(a), 0), 2, 4); return mix(mix('d9a869', 'bd8547', .5 + .5 * math.sin(q * 62)), '8d5a2c', .5 * smooth(.8, 1, abs(math.sin(q * 19))) + .25 * (n3((a * 14, r, 0), 1, 2) > .38))
    slab(1.05, .16, c, mat(rough=.55, coat=.08, bump=.25, bscale=30, var=.08), rings=150, seg=360, wob=.02)
@ware('grill', span=2.5)
def grill():
    R = random.Random(4); lathe(curve([(0, 0), (.6, 0), (.92, .05), (.95, .4), (1, .5), (1.12, .5), (1.13, .4)], 8), lambda r, z, a, i: mix('b8754a', '8a4c2b', .5 + n3((math.cos(a) * 4, math.sin(a) * 4, z * 6), 1, 3)) if r > .93 else lin('1c1512'), mat(rough=.85, bump=.5, bscale=14))
    for i in range(150):
        a, q = R.random() * T, .86 * math.sqrt(R.random()); hot = R.random() < .5
        blob(.13, .09, .08, (lambda p, s=i: mix('ff4a08', '2a1410', smooth(-.12, .2, n3(p, 9, s)))) if hot else (lambda p, s=i: mix('26211f', '8c857e', smooth(.05, .5, n3(p, 7, s)))), mat(rough=.9, bump=.6, glow=1.6 if hot else 0), e=3, amp=.4, sub=3, seed=i, loc=(q * math.cos(a), q * math.sin(a), .1 + .08 * R.random()), rot=(0, 0, R.random() * T))
    m = steel(.35)
    for i in range(-8, 9):
        x = i * .115; y = math.sqrt(max(0, 1.05 - x * x)); tube([(x, -y, .5), (x, y, .5)], .011, 'c5c2bc', m, seg=8); 
        if i % 2 == 0: tube([(-y, x, .515), (y, x, .515)], .011, 'c5c2bc', m, seg=8)
    lathe([(1.02 + .025 * math.cos(k * T / 12), .5 + .025 * math.sin(k * T / 12)) for k in range(13)], 'c5c2bc', m)
@ware('steamer')
def steamer():
    m = mat(rough=.5, coat=.15, bump=.3, bscale=12, var=.12)
    for r in (.9, .97, 1.04): lathe([(r - .03, 0), (r - .03, .4), (r + .025, .4), (r + .025, 0)], lambda q, z, a, i, r=r: mix('dcb271', 'b98644', .5 + n3((a * 9, z * 14, r), 2, 1)), m, seg=300)
    for i in range(-11, 12):
        x = i * .08; y = math.sqrt(max(0, .88 ** 2 - x * x)); blob(.033, y, .02, lambda p, s=i: mix('e3bd80', 'c69350', .5 + n3((p[0] * 40, p[1] * 2, 0), 1, s)), m, e=5, amp=.02, loc=(x, 0, .04), sub=5)
    for a in (.6, 2.7, 4.8): blob(.075, .02, .1, 'a87738', m, e=6, loc=(1.005 * math.cos(a), 1.005 * math.sin(a), .38), rot=(0, 0, a))
@ware('glass', span=2.7)
def glassw(): lathe(curve([(0, 0), (.7, 0), (.86, .06), (.9, .5), (.95, 1.3), (1, 1.34), (1.05, 1.3), (1.0, .5)], 8), 'e6f1f3', mat(rough=.04, trans=.5, ior=1.3, bump=0, var=.02, coat=1, alpha=.8))
@ware('blender', span=2.7)
def blender():
    lathe(curve([(0, 0), (.6, 0), (.84, .1), (.92, .6), (1.0, 1.2), (1.05, 1.22), (1.08, 1.15)], 8), lambda r, z, a, i: mix('b9c6cc', 'e8f1f4', smooth(.7, 1, r)), mat(rough=.08, trans=.25, ior=1.3, bump=0, var=.02, coat=1)); m = steel(.2)
    blob(.14, .14, .1, 'c9ccce', m, loc=(0, 0, .1))
    for k in range(4): blob(.24, .055, .012, 'dfe2e4', m, e=3, loc=(.26 * math.cos(k * T / 4), .26 * math.sin(k * T / 4), .14), rot=(.3, 0, k * T / 4))
    blob(.09, .3, .1, 'b8242a', mat(rough=.3, coat=.5), e=5, loc=(1.2, 0, 1))
@ware('phin', 420, 2.6)
def phin():
    m = steel(.25); lathe(curve([(0, .1), (.8, .1), (.84, .15), (.86, .6), (.9, .62), (.9, .5)], 6), brushed('d5d6d7', 'b9babc'), m); lathe([(.86, .12), (1.18, .1), (1.2, .12), (1.18, .06)], brushed('d5d6d7', 'b9babc'), m)
    for s in (-1, 1): blob(.09, .13, .03, '1b1a1a', mat(rough=.4), e=4, loc=(1.02 * s, 0, .5))
@ware('small bowl', 420)
def small(): lathe(curve([(0, 0), (.4, 0), (.75, .14), (.95, .44), (1, .58), (1.05, .59), (1.06, .54)], 10), lambda r, z, a, i: mix('f6f3ea', '24479a', .9) if .985 < r < 1.02 else mix('f6f3ea', '2f57ad', .75 * (.8 < r < .95) * smooth(.3, .6, math.sin(a * 18) * math.sin((r - .8) / .15 * math.pi))), glaze, seg=260)
@ware('dish', 420)
def dish(): lathe(curve([(0, .02), (.5, .02), (.8, .06), (.94, .2), (1, .24), (1.05, .24), (1.05, .18)], 10), lambda r, z, a, i: lin('7a4a2c') if r > .97 else mix('efe6d0', 'e0d2b2', .5 + n3((r * 4 * math.cos(a), r * 4 * math.sin(a), 0), 1, 1)), glaze)
@ware('tray', 420, 2.2)
def tray(): blob(1.05, 1.05, .12, '6d4426', mat(rough=.5, coat=.15), e=9, amp=0, loc=(0, 0, 0)); [blob(.055, .99, .02, lambda p, s=i: mix('c89558', 'a87238', .5 + n3((p[0] * 30, p[1] * 2, 0), 1, s)), mat(rough=.5, coat=.12), e=6, amp=.01, loc=(-.93 + i * .116, 0, .125)) for i in range(17)]
@ware('ladle', 700, 3)
def ladle(): m = steel(.22); lathe(curve([(0, 0), (.25, .03), (.42, .2), (.45, .32), (.47, .32), (.45, .2)], 8), brushed('d3d5d6', 'b4b6b8'), m, loc=(-.95, -.95, 0)); tube([(-.65, -.65, .32), (0, 0, .5), (1, 1, .5)], .05, 'c9cbcc', m, steps=6, flat=.5); blob(.32, .075, .05, '6b3c1e', mat(rough=.4, coat=.3), e=4, loc=(1.05, 1.05, .5), rot=(0, 0, T / 8))
@ware('chopsticks', 700, 3)
def sticks_():
    for s in (-1, 1): tube([(-1.35 + .02 * s, -1.35 - .05 * s, .1), (1.2 + .16 * s, 1.2 - .16 * s, .1)], lambda t: .026 + .026 * t, lambda t, a: mix('3a1a10', '8a4a26', .5 + .4 * math.sin(t * 40)) if t < .78 else (lin('c7a24a') if t < .8 else lin('9c1f22')), mat(rough=.3, coat=.6), steps=None or 30)
@ware('knife', 700, 3)
def knife(): blob(.85, .34, .02, lambda p: mix('8f9498', 'eef1f2', smooth(-.22, -.33, p[1]) if p[1] < -.2 else .35), steel(.25), e=9, amp=0, loc=(-.45, 0, .1)); blob(.42, .085, .07, lambda p: mix('7a4526', '4f2a14', .5 + n3((p[0] * 2, p[1] * 24, 0), 1, 1)), mat(rough=.4, coat=.3), e=4, amp=.03, loc=(.85, .2, .1))
@ware('tongs', 700, 3)
def tongs():
    m = steel(.25)
    for s in (-1, 1): tube([(1.3, 1.3, .1), (.2 + .16 * s, .2 - .16 * s, .1), (-1.0 + .16 * s, -1.0 - .16 * s, .1), (-1.25 + .03 * s, -1.25 - .03 * s, .1)], .062, 'c9cbcc', m, steps=8, flat=.4)
@ware('whisk', 700, 3)
def whisk():
    m = steel(.2)
    for k in range(6): q = -.42 + k * .168; tube([(-.1, -.1, .1), (-.6 + q * .7, -.6 - q * .7, .2), (-1.05 + q * .75, -1.05 - q * .75, .15), (-1.25, -1.25, .1)], .013, 'd9dbdc', m, steps=8)
    blob(.7, .085, .08, '6b3c1e', mat(rough=.4, coat=.3), e=3, loc=(.4, .4, .1), rot=(0, 0, T / 8))
@ware('mortar', 900, 2.5)
def mortar():
    st = mat(rough=.75, bump=.6, bscale=26, var=.3, vscale=18)
    lathe(curve([(.86, -.3), (1.0, .0), (1.06, .3), (1.04, .42), (.96, .46), (.87, .42), (.8, .25), (.66, .0), (.4, -.16), (.0, -.2)], 8), lambda r, z, a, i: mix('8d8a84', '5f5d59', .5 + .9 * n3((r * math.cos(a), r * math.sin(a), z), 9, 2)), st, wob=.015)
@ware('pestle', 700, 3)
def pestle():
    tube([(-1.0, -1.0, .25), (-.85, -.85, .27), (-.5, -.5, .32), (.1, .1, .42), (.55, .55, .5), (.72, .72, .52)], lambda t: .2 - .09 * smooth(.12, .5, t) + .03 * smooth(.8, 1, t), lambda t, a: mix('8f8c86', '625f5b', .5 + .9 * n3((t * 8, math.cos(a), math.sin(a)), 3, 4)), mat(rough=.7, bump=.5, bscale=26, var=.25, vscale=16), seg=32, steps=8)
@ware('strainer', 700, 3)
def strainer():
    m = steel(.25); X, Y = -.85, -.85; w = mat(rough=.35, metal=1, bump=0)
    tube([(X + .48 * math.cos(k * T / 40), Y + .48 * math.sin(k * T / 40), .3) for k in range(41)], .03, 'cfa75a', m, seg=10)
    for i in range(-6, 7):
        d = i * .075; h = math.sqrt(max(0, .48 ** 2 - d * d))
        for f in ((lambda q: (X + d, Y + q)), (lambda q: (X + q, Y + d))): tube([(*f(h * (k / 8 - 1)), .3 - .22 * (1 - (d / .48) ** 2) * (1 - (k / 8 - 1) ** 2)) for k in range(17)], .009, 'd8b46a', w, seg=6)
    tube([(-.51, -.51, .3), (.2, .2, .4)], .04, 'cfa75a', m); blob(.75, .06, .05, lambda p: mix('d9b070', 'a87a3c', .5 + n3((p[0] * 2, p[1] * 24, 0), 1, 1)), mat(rough=.45, coat=.2), e=3, amp=.02, loc=(.72, .72, .4), rot=(0, 0, T / 8))
@ware('tile', 768, 2)
def tile():  # patterned cement tile, 2 x 2 of them; repeats
    N = 400; vs, cs, fs = [], [], []; cream, teal, deep, ochre = 'e9dcc0', '5f9a92', '2f6b69', 'c98f4b'
    def pat(x, y):
        x, y = abs((x % 1) - .5) * 2, abs((y % 1) - .5) * 2; g = max(x, y)
        if g > .985: return lin('a99c84')
        a = math.atan2(y, x); r = math.hypot(x, y); q = math.hypot(1 - x, 1 - y); pet = .3 + .34 * abs(math.cos(2 * a)) ** 1.4
        if r < .11: return lin(ochre)
        if r < pet: return lin(teal) if r < pet - .055 else lin(deep)
        if q < .36: return lin(ochre) if q < .13 else (lin(cream) if q < .19 else (lin(teal) if q < .3 else lin(deep)))
        if abs(x + y - 1.12) < .035 and q > .4: return lin(deep)
        return lin(cream)
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = 2 * i / N - 1, 2 * j / N - 1; c = pat(x, y); w = .1 * n3((math.sin(x * math.pi) * 2, math.cos(x * math.pi) * 2 + math.sin(y * math.pi) * 2, math.cos(y * math.pi) * 2), 1.6, 2); vs.append((x, y, 0)); cs.append(tuple(max(0, v * (1 + w)) for v in c))
    for i in range(N):
        for j in range(N): a = i * (N + 1) + j; fs.append([a, a + N + 1, a + N + 2, a + 1])
    obj(vs, fs, cs, mat(rough=.55, bump=0, var=0))
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); scene(1, 1, 900, 64)
    for nm in sys.argv[2:] or list(W):
        f, px, span = W[nm]
        for o in [o for o in bpy.data.objects if o.type == 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
        f(); s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = px; s.camera.data.ortho_scale = span
        if nm == 'tile':
            for l in [o for o in bpy.data.objects if o.type == 'LIGHT']: l.hide_render = True
            next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = .8
        render(f'{out}/{nm.replace(" ", "_")}.png')
    print('done')
