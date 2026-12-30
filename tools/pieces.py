# Every ingredient, four variants each.   python pieces.py out_folder [name ...]
import sys, os, math, random
from kit import *
T = math.tau; PI = math.pi
wet = dict(rough=.22, coat=.5); fresh = dict(rough=.35, coat=.25, sss=.15); meat = dict(rough=.3, coat=.4, sss=.2, bump=.35, bscale=22); dry = dict(rough=.75, bump=.4)
def flatten(o, z=0): o.location.z += z; return o
def fibre(p, a, b, f=9, s=0): return mix(a, b, .5 + .9 * n3((p[0] * 1.2, p[1] * f, p[2] * f), 1, s))
def layered(cols):  # meat in bands across y: [(up to, colour)]
    def f(p, H):
        y = (p[1] / H + 1) / 2 + .05 * n3(p, 4, 2)
        for t, c in cols:
            if y < t: return mix(c, 'ffffff', .12 * n3(p, 14, 1) + .02)
        return lin(cols[-1][1])
    return f
def strips(n, make): 
    for i in range(n): make(i)
def nest(v, R, col, r, n, flat=1, spread=.36, m=None, turns=2.2):
    m = m or mat(rough=.28, coat=.35, sss=.25, bump=.05, var=.05)
    for i in range(n):
        a0 = R.random() * T; rad = spread * R.uniform(.25, 1); cx, cy = R.uniform(-.07, .07), R.uniform(-.07, .07); sq = R.uniform(.72, 1); tl = R.random() * T; z = R.uniform(0, .16) * (1.15 - rad / spread * .75); N = 16; k = R.uniform(turns * .3, turns * .6); P = []
        for j in range(N):
            t = j / (N - 1); a = a0 + k * T * t; rr = rad * (1 + .22 * math.sin(3 * t * T / 2 + a0)); x, y = math.cos(a) * rr, math.sin(a) * rr * sq
            P.append((cx + x * math.cos(tl) - y * math.sin(tl), cy + x * math.sin(tl) + y * math.cos(tl), z + .03 * math.sin(a * 2 + i)))
        c = mix(col, 'ffffff', R.uniform(-.1, .25)); tube(P, r * R.uniform(.9, 1.1), c, m, seg=8, flat=flat, steps=4)
def heap(R, n, make, spread=.33, h=.16):
    for i in range(n):
        a, q = R.random() * T, math.sqrt(R.random()); make(i, (math.cos(a) * q * spread, math.sin(a) * q * spread, h * (1 - q * q) * R.uniform(.6, 1.05)))
def powder(R, c1, c2, rough=.95, amp=.12, f=1.8, bs=60): blob(.42, .4, .2, lambda p: mix(c1, c2, .5 + n3(p, 9, 1)), mat(rough=rough, bump=.8, bscale=bs, var=.1, sss=.05), amp=amp, freq=f, seed=R.randint(0, 99), sub=6)
def citrus(pulp, rind, pith, n=9):
    def f(r, a, z):
        if r > .97: return lin(rind)
        if r > .88: return mix(pith, rind, smooth(.94, .98, r))
        d = abs((a / T * n) % 1 - .5) * 2
        return mix(pith, mix(pulp, 'ffffff', .22 * n3((a * 7, r * 3, 0), 2, 3) + .08), smooth(0, .1, (1 - d) * r) * smooth(.04, .12, r))
    return f
def sprig(R, leafc, vein, L, W, n, stem='5d7a35', jag=.12, m=None):
    m = m or mat(rough=.42, coat=.15, sss=.1, bump=.12, var=.1); a = R.random() * T; d = (math.cos(a), math.sin(a)); tube([(-d[0] * .4, -d[1] * .4, 0), (0, 0, .03), (d[0] * .22, d[1] * .22, .04)], .012, stem, m, seg=6, steps=5)
    for i in range(n):
        t = i / max(1, n - 1); s = 1 if i % 2 else -1; b = a + s * (1.05 - t * .5) if i < n - 1 else a; q = -.24 + t * .42; l = L * (1.05 - .35 * t) * R.uniform(.9, 1.1); cx = d[0] * q + math.cos(b) * l * .5; cy = d[1] * q + math.sin(b) * l * .5
        leaf(l, W * R.uniform(.85, 1.1), leafc, vein, m, seed=R.randint(0, 99), loc=(cx, cy, .03 + .03 * i), rot=b, jag=jag, tilt=R.uniform(-.25, .25), nx=34, ny=12)
def grains(R, n, L, r, c1, c2, spread=.36, h=.17, m=None):
    m = m or mat(rough=.35, coat=.2, sss=.3, bump=.05, var=.06)
    heap(R, n, lambda i, p: blob(L, r, r, mix(c1, c2, R.random()), m, amp=.1, seed=i, sub=2, loc=p, rot=(R.uniform(-.6, .6), R.uniform(-.6, .6), R.random() * T)), spread, h)
def prawn(R, body, stripe, tail):
    m = mat(**wet, sss=.35, bump=.12, bscale=25, var=.06); f = R.choice([-1, 1]); N = 10; P = [(.29 * math.cos(-.5 + 3.9 * i / N) * f, .27 * math.sin(-.5 + 3.9 * i / N), .02) for i in range(N + 1)]
    tube(P, lambda t: .118 * (1 - .55 * t) * (.55 + .45 * smooth(0, .12, t)) * (1 + .06 * math.cos(t * T * 6)), lambda t, a: mix(body, stripe, .85 * smooth(.55, 1, .5 + .5 * math.cos(t * T * 6 + PI)) * (.35 + .65 * abs(math.sin(a)))), m, seg=18, steps=6)
    e = P[-1]; b = -.5 + 3.9 + PI / 2
    for s in (-.4, 0, .4): leaf(.17, .04, tail, stripe, m, loc=(e[0] + math.cos(b + s) * .07 * f, e[1] + math.sin(b + s) * .07, .03), rot=(b + s) if f > 0 else PI - b - s, nx=12, ny=6)
def slices(R, H, col, h=.07, L=.42, e=3.5, m=None): return blob(L, H, h, lambda p: col(p, H), m or mat(**meat), e=e, amp=.1, freq=1.3, seed=R.randint(0, 99), rot=(R.uniform(-.1, .1), R.uniform(-.1, .1), 0), shape=lambda q: (q.x, q.y + .05 * math.sin(q.x * 6 + R.random() * 0), q.z + .03 * math.sin(q.x * 9)))
belly = layered([(.13, 'c98f63'), (.3, 'f3ddcb'), (.47, 'c4584c'), (.6, 'f4dfd0'), (.8, 'b94c45'), (.9, 'f0d5c6'), (1, 'c25a4e')])
P = {}
def piece(name, size=1, n=4):
    def d(f): P[name] = (f, n); return f
    return d
def add(name, f, n=4): P[name] = (f, n)
# --- bulbs and roots
add('garlic', lambda v, R: blob(.4, .21, .19, lambda p: mix('f6ead0', 'd9b98c', smooth(.2, .42, p[0]) + .15 * n3(p, 6)), mat(**fresh, var=.05), amp=.12, seed=v, shape=lambda q: (q.x, q.y * (1 - .55 * smooth(-.1, .42, q.x)) + .12 * q.x * q.x * 3 - .05, q.z)))
add('shallot', lambda v, R: blob(.4, .27, .24, lambda p: mix(mix('a3506c', 'c4768e', .5 + .45 * math.sin(math.atan2(p[2], p[1]) * 9 + v) + .5 * n3(p, 7, v)), 'c9a27a', smooth(.24, .4, abs(p[0]))), mat(rough=.28, coat=.4, bump=.08, var=.08), amp=.05, seed=v, shape=lambda q: (q.x, q.y * (1 - .75 * smooth(.12, .42, abs(q.x))), q.z)))
add('onion', lambda v, R: slab(.43, .2, lambda r, a, z: mix('f7f0dc', 'b9a878', .55 * smooth(.55, .95, abs(math.sin(r * 13)))) if r < .95 else lin('c98a45'), mat(**fresh, var=.05), seed=v, dome=.03))
def onionslice(v, R):
    m = mat(**fresh, var=.04)
    for i in range(3): r = .4 - i * .085; a = R.random() * T; tube([(r * math.cos(a + k * .34), r * .92 * math.sin(a + k * .34), .02 * i + .03 * math.sin(k)) for k in range(13)], .026, mix('fbf6ea', 'd9c9dc', R.random()), m, seg=8, flat=1.5, steps=4)
add('onion slices', onionslice)
def ginger(c1, c2, ring):
    def f(v, R):
        m = mat(rough=.6, bump=.3, bscale=18, var=.1); g = lambda p: mix(mix(c1, c2, .5 + n3(p, 5, v)), ring, .7 * smooth(.8, 1, math.sin(p[0] * 38)))
        blob(.34, .15, .13, g, m, amp=.2, seed=v, rot=(0, 0, R.uniform(-.4, .4)))
        for i in range(3): blob(.17, .1, .1, g, m, amp=.2, seed=v + i, loc=(-.2 + .2 * i, (.14 if i % 2 else -.14), .01), rot=(0, 0, R.uniform(.8, 2.1)))
    return f
add('ginger', ginger('d3ae72', 'b98d54', '8d6a3c')); add('galangal', ginger('e6cba6', 'd59b86', 'a4584c'))
def stalk(v, R): 
    a = R.uniform(-.1, .1); tube([(-.46, 0, 0), (0, a, 0), (.46, 0, 0)], lambda t: .085 * (1.15 - .75 * t) * (.8 + .2 * smooth(0, .1, t)), lambda t, an: mix(mix('e9e3bf', 'c98fa0', .5 * smooth(.02, .2, t) * (1 - smooth(.2, .5, t))), '9db35f', smooth(.35, .95, t) + .25 * math.sin(an * 6)), mat(rough=.45, bump=.15, bscale=12, var=.08), seg=20, steps=8)
add('lemongrass', stalk)
# --- chilli, onions, citrus
def chilli(v, R): s = R.choice([-1, 1]); tube([(-.36, 0, .02), (-.1, .09 * s, .02), (.2, .06 * s, .02), (.45, -.05 * s, .02)], lambda t: .068 * (1 - t ** 2.2) ** .7 * (.75 + .25 * smooth(0, .1, t)) + .003, lambda t, a: mix('d3120f', '8f0808', .3 + .5 * t), mat(rough=.14, coat=.8, bump=.04, var=.05), seg=18, steps=8); tube([(-.36, 0, .02), (-.42, -.01, .04), (-.48, .03 * s, .06)], lambda t: .04 * (1 - .65 * t), '4f7a25', mat(rough=.5), seg=10, steps=4)
add('chilli', chilli)
def ringcol(o, i): return lambda r, a, z: mix(i, o, smooth(.55, .95, r))
def rings(c1, c2, seed=None):
    def f(v, R):
        m = mat(rough=.25, coat=.4, sss=.2, var=.06, bump=.05)
        for i in range(5):
            a = R.random() * T; q = R.uniform(.1, .34); r = R.uniform(.085, .125); tl = R.uniform(-.5, .5); c = mix(c1, c2, R.random()); tube([(r * math.cos(k * T / 14), r * math.sin(k * T / 14), 0) for k in range(15)], .025, c, m, seg=8, flat=2.0, loc=(math.cos(a) * q, math.sin(a) * q, .04 + .02 * i), rot=(tl, tl * .5, 0))
            if seed: blob(.03, .02, .012, seed, m, sub=2, loc=(math.cos(a) * q, math.sin(a) * q, .04 + .02 * i))
    return f
add('spring onion', rings('3f8a24', 'c4dd8e')); add('chilli slices', rings('d8170f', 'b30d0a', 'f2d48a'))
add('lime', lambda v, R: slab(.42, .2, citrus('b9d24a', '3f7d1c', 'eef0c8'), mat(rough=.18, coat=.6, sss=.3, bump=.1, var=.05), seed=v))
add('lime wedge', lambda v, R: slab(.48, .24, citrus('b9d24a', '3f7d1c', 'eef0c8', 8), mat(rough=.18, coat=.6, sss=.3, bump=.1, var=.05), seed=v, arc=(-.5, .75), loc=(-.24, -.03, 0)))
add('lime leaf', lambda v, R: leaf(.9, .23, '2f6b1f', '86ad52', mat(rough=.22, coat=.5, bump=.1), seed=v, bend=.08))
# --- vegetables
def sticks(c1, c2, r=.022, n=9, L=.36):
    def f(v, R):
        m = mat(**fresh, var=.05)
        for i in range(n): a = R.uniform(-.7, .7); x, y = R.uniform(-.1, .1), R.uniform(-.24, .24); l = L * R.uniform(.7, 1.05); b = R.uniform(-.06, .06); tube([(x - l * math.cos(a), y - l * math.sin(a), .02 + i * .012), (x, y + b, .04 + i * .012), (x + l * math.cos(a), y + l * math.sin(a), .02 + i * .012)], r, mix(c1, c2, R.random()), m, seg=4, steps=5)
    return f
add('carrot', sticks('ee7a1c', 'f79a3a')); add('daikon', sticks('f8f6ea', 'e6e8d6')); add('papaya shreds', sticks('d9e6a0', 'eef2cf', .015, 22, .42)); add('mung shavings', sticks('f3d262', 'f7e08c', .03, 12, .2))
def wholepapaya(v, R): blob(.47, .28, .26, lambda p: mix('5f9a35', '2f6d22', .5 + 1.1 * n3(p, 2.4, v)), mat(rough=.3, coat=.3, bump=.08), amp=.06, seed=v, shape=lambda q: (q.x, q.y * (1 - .3 * smooth(-.1, .47, q.x)), q.z)); blob(.04, .035, .035, '6b5a2c', mat(**dry), loc=(.46, 0, 0), sub=3)
add('green papaya', wholepapaya)
add('cucumber', lambda v, R: slab(.42, .09, lambda r, a, z: lin('2f6a22') if r > .97 else mix(mix('eaf2c4', 'c3dd92', smooth(.5, .95, r)), 'f6f4d6', .9 * smooth(.6, 1, math.cos(a * 9 + r * 3)) * smooth(.25, .4, r) * (1 - smooth(.55, .66, r))), mat(**wet, sss=.3, var=.04), seed=v, rot=(R.uniform(-.15, .15), 0, 0)))
def tomato(r, a, z):
    if r > .95: return lin('c4160d')
    k = abs((a / T * 5) % 1 - .5) * 2; g = smooth(.25, .5, k) * smooth(.28, .4, r) * (1 - smooth(.74, .84, r)); s = smooth(.55, .8, math.sin(a * 23) * math.sin(r * 34)); return mix(mix('e8503a', 'd32216', smooth(.5, .95, r)), mix('c93a14', 'f4cf74', s), g)
add('tomato', lambda v, R: slab(.44, .14, tomato, mat(rough=.12, coat=.8, sss=.3, bump=.08, var=.05), seed=v))
add('okra', lambda v, R: [slab(.19, .1, lambda r, a, z: lin('4d8a2a') if r > .9 else mix('dfeab0', '9fc460', smooth(.5, .9, r) + (.7 if abs((a / T * 5) % 1 - .5) > .32 and .25 < r < .7 else 0)), mat(**fresh), seed=v + i, wob=.12, rings=20, seg=50, loc=(.24 * math.cos(i * 2.1 + v), .24 * math.sin(i * 2.1 + v), 0)) for i in range(3)])
add('pineapple', lambda v, R: slab(.5, .16, lambda r, a, z: mix('f7cf3a', 'e2a21c', .4 + .6 * math.sin(a * 26) * smooth(.2, .9, r)) if r < .93 else lin('c78a22'), mat(**wet, sss=.3, bump=.3), seed=v, arc=(-.55, .55), loc=(-.27, 0, 0)))
def sprouts(v, R):
    m = mat(**wet, sss=.4, var=.04, bump=.03)
    for i in range(6): a = R.random() * T; x, y = R.uniform(-.14, .14), R.uniform(-.14, .14); d = R.uniform(-.12, .12); c, s = math.cos(a), math.sin(a); tube([(x - .3 * c, y - .3 * s, .02 * i), (x - d * s, y + d * c, .03 + .02 * i), (x + .26 * c, y + .26 * s, .02 * i)], lambda t: .026 * (.35 + .65 * smooth(0, .4, t)), 'faf8ec', m, seg=8, steps=6); blob(.055, .036, .035, 'eedb7a', m, sub=3, loc=(x + .29 * c, y + .29 * s, .02 * i), rot=(0, 0, a))
add('bean sprouts', sprouts)
def glory(v, R):
    m = mat(rough=.4, coat=.2, bump=.1); a = .15 * R.uniform(-1, 1); tube([(-.46, -.05, 0), (0, a, .03), (.4, .02, .03)], .024, '8db84f', m, seg=8, steps=5)
    for i in range(6): t = i / 5; s = 1 if i % 2 else -1; b = s * R.uniform(.4, .8); l = .3; x, y = -.2 + .5 * t, a * .7; leaf(l, .055, '3b7a28', '9cc46a', m, seed=i + v, loc=(x + math.cos(b) * l / 2, y + math.sin(b) * l / 2, .04 + .01 * i), rot=b, nx=24, ny=10, tilt=R.uniform(-.3, .3))
add('morning glory', glory)
add('lettuce', lambda v, R: leaf(.94, .4, '7db83a', 'e2efb4', mat(rough=.35, coat=.25, sss=.2, bump=.15), seed=v, wave=.13, jag=.1, veins=6, nx=70, ny=34, prof=lambda t: (.25 + .75 * smooth(0, .55, t)) * math.sqrt(max(0, 1 - max(0, (t - .62) / .38) ** 2.4))))
add('herbs', lambda v, R: sprig(R, '3c8a2c' if v % 2 else '4f9a36', 'a2cc70', .3, .085, 6)); add('Thai basil', lambda v, R: sprig(R, '2f7030', '8a5a86', .32, .075, 6, '6d3d62', .04)); add('Vietnamese coriander', lambda v, R: sprig(R, '447d32', 'a05a50', .32, .05, 7, 'a4584c', 0)); add('watercress', lambda v, R: sprig(R, '3f8d33', '9acb6a', .2, .08, 9, '86b050', .02))
def feather(c, n, w, L=.2):
    def f(v, R):
        m = mat(rough=.5, bump=.1); a = R.random() * T; 
        for k in range(3):
            b = a + (k - 1) * .55; pts = [(-.4 * math.cos(a), -.4 * math.sin(a), 0), (0, 0, .03), (.38 * math.cos(b), .38 * math.sin(b), .05)]; tube(pts, .011, '6f9b45', m, seg=5, steps=5)
            for i in range(n): t = i / n; x, y = .38 * t * math.cos(b), .38 * t * math.sin(b); s = 1 if i % 2 else -1; q = b + s * R.uniform(.5, 1); l = L * R.uniform(.6, 1) * (1.1 - .5 * t); tube([(x, y, .04), (x + l * .6 * math.cos(q), y + l * .6 * math.sin(q), .06), (x + l * math.cos(q + .2 * s), y + l * math.sin(q + .2 * s), .05)], w, mix(c, '8dbd55', R.random() * .5), m, seg=4, steps=2)
    return f
add('dill', feather('3f7f30', 22, .0065))
def coriander(v, R):
    m = mat(rough=.4, coat=.15, bump=.1); a = R.random() * T; tube([(-.42 * math.cos(a), -.42 * math.sin(a), 0), (0, 0, .03)], .012, '7da84c', m, seg=6, steps=5)
    for k in range(5):
        b = a + (k - 2) * .62; q = .24; tube([(0, 0, .03), (q * math.cos(b), q * math.sin(b), .05)], .009, '7da84c', m, seg=5)
        for j in range(3): g = b + (j - 1) * .75; leaf(.17, .07, '3f8f2f', '9ccb62', m, seed=k * 3 + j, loc=((q) * math.cos(b) + .07 * math.cos(g), q * math.sin(b) + .07 * math.sin(g), .05 + .01 * j), rot=g, jag=.3, nx=16, ny=8, prof=lambda t: .3 + .7 * smooth(.1, .75, t) * (1 - smooth(.85, 1.05, t) * .6))
add('coriander', coriander); add('banana blossom', sticks('e6c9bd', '9c4a62', .017, 18, .32))
add('wood ear', lambda v, R: [blob(.24, .2, .05, lambda p: mix('4a2e22', '1f1310', .5 + n3(p, 5, v)), mat(rough=.25, coat=.5, bump=.2), amp=.5, seed=v * 3 + i, loc=(.17 * math.cos(i * 2.1), .17 * math.sin(i * 2.1), .04 * i), shape=lambda q: (q.x, q.y, q.z + .08 * math.sin(q.x * 16) * math.cos(q.y * 14))) for i in range(3)])
def avocado(v, R): slab(.42, .22, lambda r, a, z: lin('2f4a1e') if r > .96 else mix('f0e58c', '8fbf3f', smooth(.45, .95, r)), mat(rough=.4, coat=.2, sss=.25, var=.04), wob=.12, seed=v); (blob(.15, .15, .15, '6b3d1e', mat(rough=.3, coat=.4), amp=.04, loc=(0, 0, .1), sub=4) if v % 2 else blob(.15, .15, .02, 'd5c86a', mat(rough=.5), loc=(0, 0, .12), sub=4))
add('avocado', avocado); add('avocado flesh', lambda v, R: blob(.4, .3, .22, lambda p: mix('eee07a', 'a5cc4a', .5 + 1.2 * p[1]), mat(rough=.4, coat=.25, sss=.3), amp=.18, seed=v))
# --- meat and fish
def bone(v, R):
    m = mat(rough=.5, sss=.2, bump=.25, bscale=16, var=.1); g = lambda t, a: mix(mix('eadcc4', 'cf9a86', .5 + .8 * n3((t * 4, a, 0), 1, v)), 'b5473c', .5 * smooth(.35, .5, t) * (1 - smooth(.5, .65, t)))
    tube([(-.36, 0, 0), (0, .02, 0), (.36, 0, 0)], lambda t: .1 + .07 * abs(2 * t - 1) ** 2.5, g, m, seg=24, steps=8)
    for x, y in ((-.38, .09), (-.38, -.09), (.38, .09), (.38, -.09)): blob(.11, .11, .11, lambda p: mix('efe3cf', 'd9a896', .5 + n3(p, 7, v)), m, amp=.12, loc=(x, y, .02), sub=4)
add('beef bones', bone)
add('brisket', lambda v, R: blob(.45, .3, .2, lambda p: mix(fibre(p, 'a8433a', 'c4655a', 16, v), 'f1dfca', smooth(.12, .2, p[1] + .05 * n3(p, 5))), mat(**meat), e=3.2, amp=.12, seed=v))
add('brisket slices', lambda v, R: blob(.44, .2, .035, lambda p: mix(fibre(p, '8a5c46', 'b1826a', 20, v), 'ead7bd', smooth(.09, .14, p[1] + .03 * n3(p, 5))), mat(rough=.4, coat=.25, bump=.4), e=3, amp=.14, seed=v))
add('raw beef', lambda v, R: blob(.39, .25, .03, lambda p: mix(fibre(p, 'a8222b', 'cf474c', 9, v), 'f3cfc6', .75 * (1 - smooth(0, .055, abs(n3((p[0] * 1.6, p[1] * 3, 0), 2.4, v))))), mat(**meat), e=2.6, amp=.25, seed=v, shape=lambda q: (q.x, q.y, q.z + .05 * math.sin(q.x * 8 + v) + .03 * math.cos(q.y * 12))))
add('beef cubes', lambda v, R: blob(.32, .3, .28, lambda p: fibre(p, 'a22a2c', 'cf5650', 12, v), mat(**meat), e=5, amp=.1, seed=v, rot=(.15, .1, R.random())))
add('beef shank', lambda v, R: blob(.42, .34, .1, lambda p: mix(fibre(p, 'a5473d', 'c06a5c', 10, v), 'ecd3b6', .9 * smooth(.6, .85, math.sin(math.hypot(p[0], p[1]) * 26 + 4 * n3(p, 3, v)))), mat(**meat), e=2.6, amp=.12, seed=v))
def hock(r, a, z):
    if r > .93: return lin('d9a57e')
    if r > .8: return lin('f5e4d5')
    if r < .22: return mix('f2e6d2', 'c0483c', 1 - smooth(.04, .16, r))
    return mix('c95a55', 'e59a8c', .5 + .6 * n3((r * 6 * math.cos(a), r * 6 * math.sin(a), 0), 1.5, 2))
add('pork hock', lambda v, R: slab(.44, .24, hock, mat(**meat), seed=v, wob=.08))
add('pork belly', lambda v, R: slices(R, .25, belly, .05)); add('belly cubes', lambda v, R: slices(R, .33, belly, .26, .36, 5))
add('pork shoulder', lambda v, R: slices(R, .27, lambda p, H: mix(fibre(p, 'd98a7e', 'e8aa9c', 8, v), 'fbe9df', .8 * smooth(.2, .4, n3((p[0] * 3, p[1] * 7, 0), 1, v))), .04))
add('pork chop', lambda v, R: [blob(.44, .33, .09, lambda p: mix(fibre(p, 'dd8f84', 'eab0a2', 7, v), 'f8e8da', smooth(.2, .27, p[1] + .1 * p[0])), mat(**meat), e=2.7, amp=.16, seed=v), tube([(-.4, -.16, .05), (-.15, -.3, .06), (.12, -.3, .05)], .045, 'efe0c8', mat(rough=.5, bump=.2), seg=12, steps=6)])
def mince(c1, c2): 
    def f(v, R):
        m = mat(**meat, var=.05)
        for i in range(46): a = R.random() * T; q = math.sqrt(R.random()) * .33; x, y, z = q * math.cos(a), q * math.sin(a), .17 * (1 - (q / .36) ** 2); b = R.random() * T; tube([(x, y, z), (x + .07 * math.cos(b), y + .07 * math.sin(b), z + .03), (x + .12 * math.cos(b + .8), y + .12 * math.sin(b + .8), z)], .034, mix(c1, c2, R.random()), m, seg=7, steps=3)
    return f
add('minced pork', mince('d97a70', 'f0b5a6'))
add('patties', lambda v, R: blob(.4, .36, .15, lambda p: mix('d48476', 'eab09c', .5 + 1.1 * n3(p, 9, v)), mat(**meat), e=2.4, amp=.14, freq=2.5, seed=v)); add('filling', lambda v, R: blob(.4, .33, .2, lambda p: mix(mix('d89080', 'eebca6', .5 + n3(p, 7, v)), 'e8771e' if n3(p, 9, 8) > 0 else '3a2a22', smooth(.28, .36, abs(n3(p, 9, 8)))), mat(**meat), amp=.25, freq=3, seed=v))
def chicken(c1, c2):
    def f(v, R):
        m = mat(rough=.35, coat=.3, sss=.3, bump=.35, bscale=45, var=.05); g = lambda p: mix(c1, c2, .5 + n3(p, 3, v)); blob(.33, .26, .24, g, m, amp=.06, seed=v, shape=lambda q: (q.x, q.y * (1 - .25 * smooth(0, .33, q.x)), q.z)); [blob(.2, .1, .1, g, m, amp=.05, seed=v, loc=(.06, .085 * s, .165), rot=(0, 0, -.12 * s), sub=4) for s in (-1, 1)]
        for s in (-1, 1): blob(.2, .1, .11, g, m, amp=.08, loc=(-.2, .2 * s, .05), rot=(0, 0, -.45 * s)); tube([(-.33, .25 * s, .04), (-.47, .2 * s, .04)], lambda t: .045 - .012 * t, c1, m); blob(.13, .055, .06, g, m, loc=(.16, .25 * s, .04), rot=(0, 0, .5 * s), sub=4)
    return f
def bird(legs, wings, breast):  # the same bird with parts taken off, so each cut can be seen
    c1, c2 = 'f3d0a4', 'eeb98c'; raw = lambda p, v: fibre(p, 'f6e6cc', 'e6c69c', 16, v)
    def f(v, R):
        v = 0; m = mat(rough=.35, coat=.3, sss=.3, bump=.35, bscale=45, var=.05); g = lambda p: mix(c1, c2, .5 + n3(p, 3, v)); body = lambda q: (q.x, q.y * (1 - .25 * smooth(0, .33, q.x)), q.z)
        def skin(p):  # pale meat where a leg or wing used to be
            t = 0
            if not legs: t = max(t, 1 - smooth(.09, .125, math.hypot(p[0] + .19, abs(p[1]) - .2)))
            if not wings: t = max(t, 1 - smooth(.05, .075, math.hypot(p[0] - .14, abs(p[1]) - .2)))
            c = g(p) if not t else mix(g(p), mix(raw(p, v), 'c98e78', .8 * (1 - smooth(.02, .045, math.hypot(p[0] + .19 if p[0] < 0 else p[0] - .14, abs(p[1]) - .2)))), t)
            return c if breast else mix('ecd3ac', 'c79a72', .5 + n3(p, 6, 2))
        blob(.33, .26 if breast else .23, .24 if breast else .15, skin, m, amp=.06, seed=v, shape=body)
        if breast: [blob(.2, .1, .1, g, m, amp=.05, seed=v, loc=(.06, .085 * s, .165), rot=(0, 0, -.12 * s), sub=4) for s in (-1, 1)]
        else:  # breastbone and ribs
            b = mat(rough=.45, sss=.2, bump=.15, var=.06); tube([(-.24, 0, .17), (0, 0, .24), (.26, 0, .16)], lambda t: .03 - .012 * t, 'f7ecd6', b, steps=6)
            for i in range(6):
                for s in (-1, 1): x = -.15 + i * .075; tube([(x, .01 * s, .21), (x - .015, .1 * s, .185), (x - .04, .19 * s, .09)], .013, 'f4e6cb', b, seg=8, steps=5)
        for s in (-1, 1):
            if legs: blob(.2, .1, .11, g, m, amp=.08, loc=(-.2, .2 * s, .05), rot=(0, 0, -.45 * s)); tube([(-.33, .25 * s, .04), (-.47, .2 * s, .04)], lambda t: .045 - .012 * t, c1, m)
            if wings: blob(.13, .055, .06, g, m, loc=(.16, .25 * s, .04), rot=(0, 0, .5 * s), sub=4)
    return f
add('whole chicken', bird(1, 1, 1), 1); add('chicken no legs', bird(0, 1, 1), 1); add('chicken no wings', bird(0, 0, 1), 1); add('chicken carcass', bird(0, 0, 0), 1)
def cleg(v, R):
    m = mat(rough=.35, coat=.3, sss=.3, bump=.35, bscale=45, var=.05); g = lambda p: mix('f3d0a4', 'e9ae7c', .5 + n3(p, 3, v)); blob(.24, .19, .13, g, m, amp=.08, seed=v, loc=(.2, .03, 0), rot=(0, 0, .3)); blob(.21, .115, .1, g, m, amp=.05, seed=v + 4, loc=(-.1, -.06, .02), rot=(0, 0, .22), shape=lambda q: (q.x, q.y * (.62 + .38 * smooth(-.2, .1, q.x)), q.z)); tube([(-.26, -.1, .02), (-.4, -.13, .02)], .036, 'f1e2c6', mat(rough=.5, sss=.2), steps=3); blob(.05, .06, .05, 'f4e8d0', mat(rough=.5, sss=.2), loc=(-.42, -.135, .02), sub=3)
add('chicken leg', cleg, 2)
def cwing(v, R):
    m = mat(rough=.35, coat=.3, sss=.3, bump=.4, bscale=45, var=.05); g = lambda p: mix('f3d0a4', 'e9ae7c', .5 + n3(p, 4, v)); blob(.2, .1, .09, g, m, amp=.08, seed=v, loc=(-.2, -.1, 0), rot=(0, 0, .75)); blob(.2, .085, .08, g, m, amp=.08, seed=v + 2, loc=(.06, -.08, 0), rot=(0, 0, -.75)); blob(.15, .05, .05, g, m, amp=.08, seed=v + 5, loc=(.29, -.13, 0), rot=(0, 0, .5), shape=lambda q: (q.x, q.y * (1 - .6 * smooth(0, .15, q.x)), q.z))
add('chicken wing', cwing, 2)
add('chicken breast', lambda v, R: blob(.43, .21, .13, lambda p: mix(fibre(p, 'f8ead2', 'e8cba3', 14, v), 'efbd8c', smooth(.1, .17, p[1] + .04 * n3(p, 4, v))), mat(rough=.4, coat=.2, sss=.25, bump=.35), amp=.08, seed=v, shape=lambda q: (q.x, q.y * (1 - .6 * smooth(0, .43, q.x)) + .12 * q.x * q.x, q.z)), 2)
def cbone(v, R):
    m = mat(rough=.5, sss=.2, bump=.2, var=.08); tube([(-.34, .02, 0), (0, 0, .02), (.34, .03, 0)], lambda t: .034 + .03 * abs(2 * t - 1) ** 3, lambda t, a: mix('f3e6cc', 'c98d6c', .35 + .5 * n3((t * 5, a, 0), 1, v)), m, seg=18, steps=8)
    for x, y in ((-.36, .06), (-.37, -.03), (.36, .08), (.37, -.02)): blob(.062, .06, .06, 'f0dfc2', m, amp=.1, loc=(x, y, .01), sub=3)
add('chicken bone', cbone, 2)
def headon(body, stripe, tail, shell):  # a prawn as you buy it: head, feelers and legs still on
    def f(v, R):
        m = mat(**wet, sss=.3, bump=.12, bscale=25, var=.06); N = 10; P = [(.24 * math.cos(.9 + 3.3 * i / N) + .06, .25 * math.sin(.9 + 3.3 * i / N) - .02, .02) for i in range(N + 1)]
        tube(P, lambda t: .115 * (1 - .5 * t), lambda t, a: mix(body, stripe, .85 * smooth(.55, 1, .5 + .5 * math.cos(t * T * 6 + PI)) * (.35 + .65 * abs(math.sin(a)))), m, seg=18, steps=6)
        for i in range(2, 9): x, y, _ = P[i]; tube([(x, y, -.02), (x + (.08 - x) * .55, y - y * .55, -.05)], .012, stripe, m, seg=6, steps=2)
        x, y, _ = P[0]; blob(.17, .11, .11, lambda p: mix(shell, stripe, .5 + n3(p, 6, v)), m, amp=.04, loc=(x + .11, y - .05, .03), rot=(0, 0, -.5), shape=lambda q: (q.x, q.y * (1 - .65 * smooth(0, .17, q.x)), q.z)); tube([(x + .2, y - .08, .08), (x + .3, y - .11, .1)], lambda t: .02 * (1 - .8 * t), stripe, m, seg=8, steps=3)
        for s in (-1, 1): blob(.022, .022, .022, '15100e', mat(rough=.1, coat=.9), loc=(x + .19, y - .08 + .05 * s, .09), sub=3); tube([(x + .22, y - .1, .05), (x + .1, y + .1 + .02 * s, .05), (x - .25, y + .16 + .03 * s, .03), (-.4, .22 + .05 * s, .02)], .006, stripe, m, seg=5, steps=6)
        e = P[-1]
        for s in (-.5, 0, .5): leaf(.17, .04, tail, stripe, m, loc=(e[0] + math.cos(-.55 + s) * .07, e[1] + math.sin(-.55 + s) * .07, .03), rot=-.55 + s, nx=12, ny=6)
    return f
add('whole prawns', headon('b9b3a6', '6f7d86', '8a7a68', 'a59f92'), 2); add('whole prawns cooked', headon('fde3d2', 'f0653a', 'e2502a', 'f58a5a'), 2)
add('chicken shreds', lambda v, R: [blob(.3, .055, .05, lambda p: fibre(p, 'f3e4c8', 'e0bf92', 30, i), mat(rough=.45, coat=.15, sss=.2, bump=.3), amp=.25, seed=v * 9 + i, sub=4, loc=(R.uniform(-.1, .1), -.25 + i * .072, .02 + .03 * R.random()), rot=(0, 0, R.uniform(-.45, .45))) for i in range(8)])
add('white fish', lambda v, R: blob(.4, .3, .16, lambda p: mix(mix('fbf2e6', 'e8cfbf', smooth(.5, 1, math.sin(p[0] * 34 + 5 * abs(p[1]) * 5))), 'd99a94', .3 * smooth(.1, .3, p[1])), mat(**meat), e=3.4, amp=.12, seed=v))
def steak(r, a, z):
    if r > .93: return mix('5f6660', '9aa09a', .5 + .5 * math.sin(a))
    d = math.hypot(r * math.cos(a), r * math.sin(a) + .05)
    if d < .1: return lin('f4ead8')
    return mix(mix('f2cfc0', 'fae7dc', smooth(.3, 1, math.sin(r * 24))), 'c9605a', .6 * (1 - smooth(.1, .25, d)))
add('catfish', lambda v, R: slab(.43, .18, steak, mat(**meat), seed=v, wob=.14)); add('prawns', lambda v, R: prawn(R, 'b9b3a6', '6f7d86', '8a7a68')); add('prawns cooked', lambda v, R: prawn(R, 'fde3d2', 'f0653a', 'e2502a'))
add('pate', lambda v, R: blob(.4, .32, .16, lambda p: mix('a56f52', '7d4c38', .5 + n3(p, 8, v)), mat(rough=.4, coat=.2, bump=.35), amp=.25, freq=2.2, seed=v)); add('shrimp paste', lambda v, R: blob(.38, .33, .16, lambda p: mix('7b4a5e', '5a3142', .5 + n3(p, 6, v)), mat(rough=.25, coat=.5, bump=.2), amp=.25, freq=2.2, seed=v))
def dollop(c1, c2, rough=.2): return lambda v, R: blob(.4, .36, .16, lambda p: mix(c1, c2, .5 + n3(p, 4, v)), mat(rough=rough, coat=.4, sss=.2, bump=.05), amp=.2, freq=1.8, seed=v, shape=lambda q: (q.x, q.y, q.z + .045 * math.sin(math.hypot(q.x, q.y) * 22 - math.atan2(q.y, q.x)) * (q.z > 0)))
add('mayonnaise', dollop('fbf3d4', 'f2e2ae')); add('peanut butter', dollop('c98d4a', 'a86c32')); add('yoghurt', dollop('fffdf6', 'f1ece0')); add('tamarind', lambda v, R: blob(.38, .32, .17, lambda p: mix('5a2f1a', '321609', .5 + n3(p, 6, v)), mat(rough=.25, coat=.5, bump=.4), amp=.4, freq=2.6, seed=v)); add('butter', lambda v, R: blob(.34, .25, .15, 'f8dd74', mat(rough=.3, coat=.2, sss=.4, var=.04, bump=.05), e=8, amp=.03, seed=v))
# --- dry goods
def anise(v, R):
    m = mat(rough=.5, bump=.3)
    for k in range(8): a = k * T / 8 + R.uniform(-.08, .08); blob(.17, .058, .06, lambda p: mix('7a3c1c', '4a200e', smooth(-.03, .03, p[2]) * .7), m, sub=4, loc=(.185 * math.cos(a), .185 * math.sin(a), 0), rot=(0, 0, a), shape=lambda q: (q.x, q.y * (1 - .7 * smooth(0, .17, q.x)), q.z)); blob(.05, .026, .03, 'a4561f', mat(rough=.12, coat=.8), sub=3, loc=(.2 * math.cos(a), .2 * math.sin(a), .05), rot=(0, 0, a))
add('star anise', anise)
def quill(v, R):
    m = mat(rough=.65, bump=.4, bscale=14)
    for s in (-1, 1): tube([(-.46, .055 * s, 0), (0, .06 * s + .02, 0), (.46, .055 * s, 0)], .07, lambda t, a: mix('9a5528', '6b3315', .5 + .5 * math.sin(a * 5 + t * 9)), m, seg=22, steps=5)
add('cinnamon', quill)
add('coriander seed', lambda v, R: heap(R, 26, lambda i, p: blob(.05, .05, .05, mix('b98a4c', 'd6ae72', R.random()), mat(**dry), sub=3, loc=p), .33, .1))
def nut(v, R):
    for i in range(4): a = i * T / 4 + v; blob(.15, .1, .09, lambda p: mix('d9a45c', 'f0cd92', .5 + n3(p, 8, i)), mat(rough=.4, coat=.15, bump=.15), amp=.1, sub=4, loc=(.2 * math.cos(a), .2 * math.sin(a), 0), rot=(0, 0, R.random() * T))
add('peanuts', nut); add('mung beans', lambda v, R: grains(R, 110, .042, .03, 'f0cf52', 'd9ab30')); add('red beans', lambda v, R: grains(R, 60, .062, .042, '7d1c1a', '4f0f10', m=mat(rough=.15, coat=.6, var=.06)))
add('sticky rice', lambda v, R: grains(R, 190, .034, .021, 'fdfbf2', 'eee9d8')); add('jasmine rice', lambda v, R: grains(R, 170, .048, .014, 'fbf8ec', 'e8e2cc')); add('broken rice', lambda v, R: grains(R, 260, .022, .016, 'fbf8ec', 'e6dfca'))
softrice = lambda c1, c2, n=240, L=.042, r=.019: (lambda v, R: [blob(.36, .35, .16, c2, mat(rough=.5, sss=.2), amp=.1, seed=v), grains(R, n, L, r, c1, c2, .4, .2, mat(rough=.3, coat=.3, sss=.4, var=.04, bump=.03))])
add('cooked rice', softrice('ffffff', 'f3efe2')); add('golden rice', softrice('fbd75a', 'f0b52c')); add('golden sticky rice', softrice('fcd23c', 'eda91c', 220, .036, .024))
add('sugar', lambda v, R: powder(R, 'ffffff', 'f3efe6')); add('flour', lambda v, R: powder(R, 'fffdf8', 'f4efe2', bs=90)); add('turmeric', lambda v, R: powder(R, 'ef9a0c', 'd67a06')); add('ground coffee', lambda v, R: powder(R, '3f2415', '1f0f08', bs=70)); add('black pepper', lambda v, R: heap(R, 90, lambda i, p: blob(.022, .02, .018, mix('2c241e', '8b7a62', R.random() ** 2), mat(**dry), sub=1, loc=p), .36, .06)); add('chilli flakes', lambda v, R: heap(R, 80, lambda i, p: blob(.045, .03, .008, mix('b51a0c', '7c0f08', R.random()) if R.random() < .8 else lin('f0cb7a'), mat(rough=.3, coat=.3), sub=1, loc=p, rot=(R.random(), R.random(), R.random() * T)), .36, .1))
glass = dict(rough=.05, trans=.75, ior=1.31, bump=.12, bscale=6, var=.02)
add('rock sugar', lambda v, R: [blob(.16, .13, .12, 'f8e2a4', mat(rough=.12, trans=.35, sss=.3, bump=.3, bscale=9), e=5, amp=.25, seed=v * 5 + i, sub=4, loc=(.2 * math.cos(i * 1.6), .2 * math.sin(i * 1.6), 0), rot=(R.random(), R.random(), R.random() * 3)) for i in range(4)])
add('ice', lambda v, R: blob(.37, .35, .3, 'f6fcff', mat(rough=.05, trans=.3, coat=.8, sss=.25, bump=.12, bscale=6, var=.02), e=7, amp=.06, seed=v, rot=(R.uniform(-.3, .3), R.uniform(-.3, .3), R.random()))); add('crushed ice', lambda v, R: heap(R, 30, lambda i, p: blob(.1, .08, .07, 'fafeff', mat(rough=.12, trans=.15, coat=.5, sss=.3, bump=.2, var=.03), e=4, amp=.3, seed=i, sub=3, loc=p, rot=(R.random() * 3, R.random() * 3, R.random() * 3)), .32, .14))
add('pandan jelly', lambda v, R: [blob(.13, .12, .11, mix('2fa84a', '1f8436', R.random()), mat(rough=.06, trans=.35, coat=.8, sss=.3, bump=.03, var=.03), e=6, amp=.05, sub=4, seed=i, loc=(.22 * math.cos(i * T / 5 + v), .22 * math.sin(i * T / 5 + v), .02 * i), rot=(0, 0, R.random() * 3)) for i in range(5)])
add('rice paper', lambda v, R: slab(.47, .012, lambda r, a, z: mix('f7f3e6', 'e2dcc6', .4 * smooth(.6, 1, abs(math.sin(r * math.cos(a) * 34)) * abs(math.sin(r * math.sin(a) * 34)))), mat(rough=.35, coat=.2, bump=.2, alpha=.86, var=.03), wob=.01), 2)
def cracker(v, R):
    m = mat(rough=.6, bump=.6, bscale=12); f = lambda x, y: .05 * n3((x * 7, y * 7, 0), 1, v); o = slab(.45, .03, lambda r, a, z: mix('e6bf80', 'c98d44', .5 + n3((r * 9 * math.cos(a), r * 9 * math.sin(a), 0), 1, v)), m, wob=.12, seed=v)
    for q in o.data.vertices: q.co.z += f(q.co.x, q.co.y)
    for i in range(70): a = R.random() * T; q = .43 * math.sqrt(R.random()); x, y = q * math.cos(a), q * math.sin(a); blob(.016, .01, .007, '2a1c12' if i % 3 else 'fbeccb', m, sub=1, loc=(x, y, .022 + f(x, y)), rot=(0, 0, R.random() * 3))
add('sesame cracker', cracker, 2)
# --- noodles
add('flat noodles', lambda v, R: nest(v, R, 'fbf7ec', .024, 46, flat=.3), 3); add('vermicelli', lambda v, R: nest(v, R, 'fdfbf4', .0105, 120), 3); add('thick noodles', lambda v, R: nest(v, R, 'fbf6e8', .024, 46), 3); add('yellow noodles', lambda v, R: nest(v, R, 'f6cf4a', .036, 30, flat=.3), 3); add('glass noodles', lambda v, R: nest(v, R, 'd9d8c8', .008, 90, m=mat(rough=.12, trans=.4, coat=.4, bump=0)), 2)
# --- eggs, bread, finished things
add('egg', lambda v, R: blob(.4, .31, .3, lambda p: mix('d9a577', 'c98c5c', .5 + n3(p, 9, v)), mat(rough=.45, bump=.08, bscale=60, sss=.1, var=.05), amp=0, shape=lambda q: (q.x, q.y * (1 - .18 * q.x / .4), q.z)), 2); add('boiled egg', lambda v, R: blob(.4, .31, .3, lambda p: mix('f3d3a0', 'd9a25e', .5 + n3(p, 2, v)), mat(rough=.2, coat=.5, sss=.4, bump=.02, var=.05), amp=0, shape=lambda q: (q.x, q.y * (1 - .18 * q.x / .4), q.z)), 2)
def yolk(v, R): blob(.27, .27, .16, 'f79a0e', mat(rough=.08, coat=.9, sss=.5, bump=0, var=.03), amp=.02, sub=5, loc=(.02, 0, .05))
add('egg yolk', yolk, 2)
def fried(v, R): slab(.45, .05, lambda r, a, z: mix('ffffff', 'b9742c', smooth(.86, 1, r + .07 * math.sin(a * 11))), mat(rough=.25, coat=.4, sss=.3, bump=.15), wob=.3, seed=v); blob(.17, .17, .11, 'f99b10', mat(rough=.08, coat=.9, sss=.5, bump=0, var=.03), amp=.02, loc=(.02, .02, .03))
add('fried egg', fried, 2)
add('baguette', lambda v, R: blob(.47, .19, .16, lambda p: mix(mix('e0a050', 'b56a24', .5 + n3(p, 4, v)), 'f6dfae', smooth(.55, .95, math.cos(p[0] * 26 + p[1] * 9)) * (1 - smooth(.05, .1, abs(p[1])))), mat(rough=.5, bump=.3, bscale=16, coat=.1), e=2.5, amp=.06, seed=v), 2)
def banhmi(v, R):
    c = lambda p: mix(mix('dc9a48', 'b0641f', .5 + n3(p, 4, v)), 'f2d59c', .5 * smooth(.6, .95, math.cos(p[0] * 26)))
    for s in (-1, 1): blob(.47, .13, .14, c, mat(rough=.5, bump=.3, bscale=16), e=2.5, amp=.06, seed=v, loc=(0, .115 * s, 0))
    for i in range(9): blob(.085, .05, .04, lambda p: mix('8a4a26', 'c27a44', .5 + n3(p, 8, i)), mat(**meat), amp=.2, sub=3, loc=(-.36 + .09 * i, R.uniform(-.02, .02), .1), rot=(0, 0, R.random()))
    for i in range(16): x = R.uniform(-.38, .38); tube([(x - .08, -.04, .14), (x, R.uniform(-.02, .05), .17), (x + .08, .04, .14)], .013, 'ee7a1c' if i % 2 else 'f8f6ea', mat(**fresh), seg=5, steps=3)
    for i in range(9): leaf(.12, .035, '3f8f2f', '9ccb62', mat(rough=.4), seed=i, loc=(-.38 + .095 * i, R.uniform(-.05, .05), .18), rot=R.random() * T, jag=.3, nx=12, ny=6)
    for i in range(4): slab(.04, .02, lambda r, a, z: mix('f3d08a', 'd8170f', smooth(.4, .8, r)), mat(**fresh), rings=8, seg=20, loc=(-.27 + .18 * i, .02, .19))
add('banh mi', banhmi, 1)
def rollcol(c1, c2): return lambda p: mix(c1, c2, .5 + .9 * n3((p[0] * 3, p[1] * 8, p[2] * 8), 1.5, 3) + .2 * math.sin(p[0] * 22 + p[1] * 14))
add('roll', lambda v, R: blob(.44, .15, .14, rollcol('efe3cc', 'e2c4ac'), mat(rough=.3, coat=.3, sss=.4, bump=.1), e=4, amp=.05, seed=v)); add('fried roll', lambda v, R: blob(.44, .15, .14, rollcol('d98f38', 'a9571a'), mat(rough=.35, coat=.35, bump=.7, bscale=26), e=4, amp=.06, seed=v))
def summer(v, R):
    blob(.45, .165, .15, lambda p: mix(mix('f6f3ea', '8dc06a', .75 * smooth(.02, .3, n3((p[0] * 4, p[1] * 5, 0), 1, v))), 'fdfcf6', .25), mat(rough=.15, coat=.6, sss=.4, bump=.05), e=4, amp=.03, seed=v)
    for i in range(3): tube([(-.27 + .27 * i + .095 * math.cos(a), .09 * math.sin(a) + .01, .13) for a in (-.6, .1, .8, 1.6, 2.4, 3.2)], lambda t: .042 * (1 - .5 * t), lambda t, a: mix('fbd9c6', 'ee6a40', smooth(.3, .9, .5 + .5 * math.cos(t * T * 4))), mat(rough=.15, coat=.7, sss=.3), seg=12, steps=4)
add('summer roll', summer, 2)
def crepe(v, R):
    slab(.48, .05, lambda r, a, z: mix(mix('f7c93a', 'e39a1e', .5 + n3((r * 7 * math.cos(a), r * 7 * math.sin(a), 0), 1.6, v)), '8a4a14', .85 * smooth(.86, 1, r + .08 * n3((a * 4, 0, 0), 1, v))), mat(rough=.35, coat=.35, bump=.7, bscale=20), arc=(0, PI), loc=(0, -.2, .1), dome=.08, wob=.04)
    for i in range(12): x = -.38 + .07 * i; tube([(x - .05, -.21, .04), (x, -.26 - R.random() * .03, .05), (x + .07, -.23, .04)], .014, 'faf8ec', mat(**wet), seg=6, steps=3)
    for x in (-.2, .05, .28): tube([(x + .06 * math.cos(a), -.25 + .05 * math.sin(a), .07) for a in (-.4, .5, 1.4, 2.3, 3.2)], lambda t: .03 * (1 - .4 * t), lambda t, a: mix('fbd9c6', 'ee6a40', .5 + .5 * math.cos(t * T * 4)), mat(**wet), seg=10, steps=4)
add('crepe', crepe, 1); add('crepe flat', lambda v, R: slab(.48, .02, lambda r, a, z: mix(mix('f9d355', 'efb02a', .5 + n3((r * 7 * math.cos(a), r * 7 * math.sin(a), 0), 1.6, v)), 'a55d18', .8 * smooth(.9, 1.02, r)), mat(rough=.35, coat=.3, bump=.6, bscale=20), wob=.03), 1)
add('flan', lambda v, R: lathe(curve([(0, .26), (.25, .26), (.31, .235), (.36, .12), (.41, 0)], 8), lambda r, z, a, i: mix('f2c45c', '7a3208', smooth(.17, .24, z)), mat(rough=.08, coat=.9, sss=.4, bump=.02, var=.03)), 1)
add('mung ball', lambda v, R: blob(.38, .37, .33, lambda p: mix('f3d262', 'e0b23c', .5 + n3(p, 9, v)), mat(rough=.7, bump=.4), amp=.06, seed=v), 2); add('red bean paste', lambda v, R: grains(R, 90, .06, .042, '8a2a22', '5a1512', m=mat(rough=.2, coat=.5, var=.06)))
add('fried shallots', lambda v, R: [tube([(R.uniform(-.3, .3) + .07 * math.cos(b), R.uniform(-.02, .02) + (i / 26 - .5) * .6 + .07 * math.sin(b), .03 + .05 * R.random()) for b in (0, .9, 1.8, 2.7)], .016, mix('b9601c', '7a3410', R.random()), mat(rough=.35, coat=.3, bump=.3), seg=6, flat=1.6, steps=3) for i in range(26)])
def bleaf(v, R): leaf(.98, .3, '3f8a35', '8fc060', mat(rough=.3, coat=.3, bump=.1), seed=v, veins=24, nx=130, ny=24, bend=.02, wave=.02, prof=lambda t: math.sin(PI * min(1, max(0, t))) ** .35)
add('banana leaf', bleaf, 1)
# --- before and after cutting, peeling, pounding
def root(c1, c2, tail, top):
    def f(v, R):
        k = R.choice([-1, 1]) * .04; tube([(-.42, 0, 0), (-.2, k, 0), (.1, k * .6, 0), (.44, -k, 0)], lambda t: .135 * (1 - .8 * t ** 1.8) * (.6 + .4 * smooth(0, .08, t)) + .004, lambda t, a: mix(c1, c2, .5 + .8 * math.sin(t * 70 + 2 * n3((a, t * 9, 0), 1, v)) * .4), mat(rough=.4, coat=.25, bump=.15, var=.08), seg=22, steps=10)
        for i in range(7): a = (i - 3) * .22; tube([(-.4, 0, .02), (-.46, .1 * a, .04), (-.5, .22 * a, .05)], .013, top, mat(rough=.5), seg=6, steps=3)
    return f
add('whole carrot', root('ee7a1c', 'd4600f', 0, '4f8a2a')); add('whole daikon', root('faf8ee', 'e4e6d2', 0, '6ea23c'))
def scallion(v, R):
    m = mat(rough=.3, coat=.35, bump=.08, var=.06)
    for i in range(3):
        y = (i - 1) * .09; d = R.uniform(-.06, .06); tube([(-.46, y, .03 * i), (-.2, y + d * .3, .03 * i), (.1, y * 1.2 + d, .03 * i), (.47, y * 1.9 + d, .03 * i)], lambda t: .034 + .02 * (1 - smooth(0, .1, t)), lambda t, a: mix(mix('fbfaf0', 'b9d98a', smooth(.12, .34, t)), '3c8425', smooth(.3, .6, t)), m, seg=12, steps=8)
        for j in range(4): tube([(-.46, y, .03 * i), (-.5, y + (j - 1.5) * .02, .02)], .005, 'e8dcc0', m, seg=5)
add('whole spring onion', scallion)
add('whole cucumber', lambda v, R: blob(.47, .125, .12, lambda q: mix('2f6e22', '7fae4a', .35 + .5 * math.sin(math.atan2(q[2], q[1]) * 10) + .5 * n3(q, 7, v)), mat(rough=.25, coat=.4, bump=.25, bscale=16), e=3, amp=.05, seed=v, shape=lambda q: (q.x, q.y + .1 * q.x * q.x, q.z)))
def wtomato(v, R):
    blob(.4, .39, .33, lambda q: mix('d8200f', 'b5140a', .5 + n3(q, 2, v)), mat(rough=.1, coat=.9, sss=.2, bump=.03, var=.05), amp=.05, freq=1.2, seed=v)
    for i in range(5): a = i * T / 5 + v; tube([(0, 0, .34), (.09 * math.cos(a), .09 * math.sin(a), .36), (.19 * math.cos(a + .2), .19 * math.sin(a + .2), .32)], lambda t: .026 * (1 - .8 * t), '4a8a2a', mat(rough=.5), seg=8, steps=4)
add('whole tomato', wtomato)
add('whole okra', lambda v, R: [tube([(-.4, y, 0), (-.1, y + .03, 0), (.2, y, 0), (.44, y - .03, 0)], lambda t: .062 * (1 - t ** 2.5) * (.7 + .3 * smooth(0, .1, t)) + .004, lambda t, a: mix('5f9c33', '3f7a22', .5 + .5 * math.sin(a * 5)), mat(rough=.5, bump=.1), seg=20, steps=8) for y in (-.17, 0, .17)])
add('whole pineapple', lambda v, R: blob(.45, .33, .32, lambda q: mix('f3c636', 'b9781a', smooth(.55, .95, math.sin(q[0] * 22 + math.atan2(q[2], q[1]) * 4) * math.sin(q[0] * 22 - math.atan2(q[2], q[1]) * 4) + .5 * n3(q, 3, v))), mat(**wet, bump=.4), e=2.8, amp=.05, seed=v), 2)
add('whole avocado', lambda v, R: blob(.45, .33, .31, lambda q: mix('3f5f28', '22381a', .5 + n3(q, 6, v)), mat(rough=.4, coat=.3, bump=.5, bscale=34), amp=.05, seed=v, shape=lambda q: (q.x, q.y * (1 - .38 * smooth(0, .45, q.x)), q.z)), 2)
add('peeled papaya', lambda v, R: blob(.46, .26, .25, lambda q: mix('e4ecc0', 'c6da94', .5 + n3(q, 5, v)), mat(**fresh), amp=.05, seed=v, shape=lambda q: (q.x, q.y * (1 - .3 * smooth(-.1, .47, q.x)), q.z)))
def bits(c1, c2, n=70, a=.034, b=.026):
    return lambda v, R: heap(R, n, lambda i, q: blob(a * R.uniform(.7, 1.3), b, b * .8, mix(c1, c2, R.random()), mat(**fresh, var=.05), e=4, amp=.2, seed=i, sub=2, loc=q, rot=(R.random(), R.random(), R.random() * T)), .36, .09)
add('minced garlic', bits('f8eed4', 'e2cfa2')); add('minced galangal', bits('ecd9b4', 'c99e78')); add('minced lemongrass', bits('eef0cc', 'b9cf86', 80, .04, .018)); add('crushed peanuts', bits('f0cf9a', 'c98f4c', 60, .045, .036))
def sshallot(v, R):
    m = mat(**fresh, var=.04)
    for i in range(6): r = R.uniform(.09, .15); x, y = .25 * math.cos(i * 2.4 + v) * (i > 0), .25 * math.sin(i * 2.4 + v) * (i > 0); [tube([(x + q * math.cos(k * T / 14), y + q * math.sin(k * T / 14), .02 + .02 * i) for k in range(15)], .014, mix('f3e2ea', 'a9486c', .15 + .6 * (j == 0)), m, seg=6, flat=1.5) for j, q in enumerate((r, r * .62, r * .28))]
add('sliced shallot', sshallot)
add('wood ear shreds', sticks('3a2a24', '1c1210', .026, 16, .26)); add('noodle bits', sticks('eef0ea', 'd2d8d2', .012, 34, .2)); add('lime leaf shreds', sticks('2f7a22', '57a03a', .012, 22, .24))
def block(c1, c2, fat, f): return lambda v, R: blob(.45, .31, .24, lambda q: mix(fibre(q, c1, c2, f, v), 'f3dfd0', fat(q, v)), mat(**meat), e=3.4, amp=.13, seed=v)
add('beef block', block('9c1f28', 'c43c42', lambda q, v: .7 * (1 - smooth(0, .05, abs(n3((q[0] * 1.5, q[1] * 3, 0), 2.2, v)))), 9)); add('pork block', block('e09a90', 'f0b8ac', lambda q, v: .8 * smooth(.12, .3, n3(q, 2.4, v)), 8))
add('pork slab', lambda v, R: blob(.47, .3, .18, lambda q: mix('d6655c', 'f7e8dc', smooth(-.15, .3, math.sin(q[1] * 26 + 1.5 * n3(q, 3, v)))) if q[1] > -.24 else lin('e2ac82'), mat(**meat), e=4, amp=.09, seed=v))
def openb(v, R):
    for y in (-.17, .17): blob(.48, .15, .09, lambda q: mix('fdf3d8', 'efd9a4', .5 + n3(q, 9, v)) if (q[2] > .045 and abs(q[1]) < .115 and abs(q[0]) < .43) else mix('c9812f', 'a85f1c', .5 + n3(q, 4, v)), mat(rough=.6, bump=.5, bscale=40), e=3, amp=.03, seed=v, loc=(0, y, 0))
add('open baguette', openb, 1)
def saucebowl(v, R): lathe(curve([(0, -.05), (.3, -.04), (.38, .07), (.45, .2), (.455, .23), (.43, .22), (.36, .1), (.24, 0), (0, 0)], 6), 'f4f1e6', mat(rough=.15, coat=.7, bump=0, var=.02)); lathe([(0, .14), (.2, .145), (.37, .14)], '6e3218', mat(rough=.12, coat=.9, bump=.04, var=.08)); [blob(.03, .022, .02, 'e0ab5c', mat(**dry), loc=(R.uniform(-.2, .2), R.uniform(-.2, .2), .15), sub=2) for i in range(9)]
add('sauce bowl', saucebowl, 1)
def mould(inside, z):
    def f(v, R):
        m = mat(rough=.25, metal=1, bump=0, var=.03); lathe(curve([(.3, -.1), (.36, .08), (.42, .24), (.45, .25), (.44, .23), (.38, .06), (.3, -.02), (0, -.02)], 6), 'd9d9d6', m)
        if inside: lathe([(0, z), (.2, z), (.36 + .05 * (z - .06) / .16, z), (.37 + .05 * (z - .06) / .16, z - .02)], inside, mat(rough=.08, coat=.9, sss=.1, bump=.02, var=.03))
    return f
add('mould', mould(None, 0), 1); add('caramel mould', mould('7a3208', .06), 1); add('custard mould', mould('f7dc92', .2), 1)
add('boiled egg', lambda v, R: blob(.44, .34, .32, 'fffdf8', mat(rough=.22, coat=.4, sss=.15, bump=.02, var=.02), amp=.02, seed=v, shape=lambda q: (q.x, q.y * (1 - .16 * smooth(-.1, .44, q.x)), q.z)), 2)
add('onion', lambda v, R: slab(.43, .2, lambda r, a, z: mix('f9f3e2', 'd8cba6', .4 * smooth(.6, .98, abs(math.sin(r * 11 + .35 * math.sin(a * 2 + v))))) if r < .95 else lin('c98a45'), mat(**fresh, var=.05), seed=v, dome=.05))
if __name__ == '__main__':
    out = sys.argv[1]; names = sys.argv[2:] or list(P); CELL = 260; os.makedirs(out, exist_ok=True)
    scene(4, 1, CELL, 40)
    for nm in names:
        f, n = P[nm]
        for o in [o for o in bpy.data.objects if o.type == 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
        for v in range(n):
            before = set(bpy.data.objects); f(v, random.Random(hash(nm) % 1 + sum(map(ord, nm)) * 31 + v))
            for o in set(bpy.data.objects) - before: o.location.x += v - (n - 1) / 2
        bpy.context.scene.render.resolution_x = n * CELL; bpy.context.scene.camera.data.ortho_scale = max(n, 1); render(f'{out}/{nm.replace(" ", "_")}.png')
    print('done', len(names))
