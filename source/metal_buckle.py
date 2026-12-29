"""Builds the Metal buckle node group from two Metal bars: a frame and a tongue. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


LEVELS = 'Hero', 'Standard', 'Background'
CONDITION = ('Unevenness', .5, 'Slightly wavy, from being forged by hand'), ('Hammer marks', .4, 'Shallow, overlapping dents'), ('Edge wear', .5, 'Rubbed, softened edges'), ('Pitting', .3, 'Small rust pits. Hero only')


def condition(I, S):   # the settings every metal part shares
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number')
    for n, d, tip in CONDITION: S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material'); return S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')


def level(q, which, target):   # every part has its own Detail menu, so pass the choice on by name
    n = q.N('GeometryNodeIndexSwitch', data_type='MENU'); n.index_switch_items.new(); q.L(which, n.inputs[0]); q.L(n.outputs[0], target)
    for i, name in enumerate(LEVELS): n.inputs[i + 1].default_value = name


def part(q, group_, which, menus, **k):   # one of our other models, used inside this one
    n = q.N('GeometryNodeGroup', node_tree=group_); [q.L(q.gi[c[0]], n.inputs[c[0]]) for c in CONDITION]; q.L(q.gi['Metal'], n.inputs['Metal']); [q.put(v, n.inputs[name.replace('_', ' ')]) for name, v in k.items()]; level(q, which, n.inputs['Detail'])
    for name, v in menus.items(): n.inputs[name.replace('_', ' ')].default_value = v
    return n.outputs[0]


def turn(q, geo, move=(0., 0., 0.), rot=(0., 0., 0.)):
    n = q.N('GeometryNodeTransform'); q.L(geo, n.inputs[0]); q.put(move, n.inputs['Translation']); q.put(rot, n.inputs['Rotation']); return n.outputs[0]


def build(bar):
    g, I, S = group('Metal buckle')
    p = I.new_panel('Frame'); S(p, 'Strap width', 'Float', .028, .004, 1, 'DISTANCE', 'The widest strap that fits through, along Y'); S(p, 'Length', 'Float', .032, .006, 1, 'DISTANCE', 'Along the strap, between the middles of the two bars'); S(p, 'Bar width', 'Float', .0045, .001, .1, 'DISTANCE'); S(p, 'Squareness', 'Float', .6, 0, 1, 'FACTOR', '0 is oval, 1 is almost a rectangle'); S(p, 'Flatness', 'Float', .15, 0, .8, 'FACTOR')
    p = I.new_panel('Tongue'); S(p, 'Tongue width', 'Float', .0036, .0008, .1, 'DISTANCE'); S(p, 'Overhang', 'Float', .002, 0, .1, 'DISTANCE', 'How far it reaches past the front bar'); S(p, 'Angle', 'Float', 0., 0, 3.1, 'ANGLE', 'Lifts the tongue. 0 rests it on the front bar'); detail = condition(I, S)
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx; lvl = q.choose('Detail', LEVELS); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); B, t = gi['Bar width'], gi['Tongue width']; rb, rt = mul(B, .5), mul(t, .5); hx, hy = mul(gi['Length'], .5), mul(add(gi['Strap width'], B, .002), .5)
    # frame: a round ring, pushed out into a rounded rectangle. The bar keeps its thickness
    big = mul(add(hx, hy), .5); ring = part(q, bar, lvl, dict(Shape='Ring', Section='Round'), Length=mul(big, 2.), Height=mul(big, 2.), Bar_width=B, Flatness=0., Seed=gi['Seed'])
    k = add(2., mul(gi['Squareness'], 6.)); far = m('SQRT', add(mul(pos[0], pos[0]), mul(pos[2], pos[2]))); c, s = div(pos[0], far), div(pos[2], far); sg = lambda v: m('SIGN', v); f = q.pw(add(q.pw(q.ab(c), k), q.pw(q.ab(s), k)), div(-1., k)); bx, by = mul(c, f, hx), mul(s, f, hy)
    nx, ny = div(mul(sg(c), q.pw(mul(q.ab(c), f), sub(k, 1.))), hx), div(mul(sg(s), q.pw(mul(q.ab(s), f), sub(k, 1.))), hy); ln = m('SQRT', add(mul(nx, nx), mul(ny, ny), 1e-12)); out = sub(far, big); frame = q.move(ring, q.xyz(add(bx, mul(div(nx, ln), out)), add(by, mul(div(ny, ln), out)), mul(pos[1], sub(1., gi['Flatness'])))); fl = q.N('GeometryNodeFlipFaces'); q.L(frame, fl.inputs[0]); frame = fl.outputs[0]
    # tongue: a straight bar whose start is curled round the back bar
    R = add(rb, rt, .0002); roll = mul(R, 5.0); reach = add(gi['Length'], rb, gi['Overhang']); L_ = add(roll, reach); straight = part(q, bar, lvl, dict(Shape='Straight', Section='Round', End_1='Cut', End_2='Rounded'), Length=L_, Bar_width=t, Taper=.3, Seed=add(gi['Seed'], 7.))
    along = add(pos[0], mul(L_, .5)); psi = div(mx(sub(roll, along), 0.), R); r = add(R, pos[2]); past = mx(sub(along, roll), 0.); x, z = sub(past, mul(r, m('SINE', psi))), mul(r, m('COSINE', psi)); far_ = q.gt(lvl, 1.5); x, z = q.sw(far_, x, mul(along, div(reach, L_))), q.sw(far_, z, r)
    A = mul(gi['Angle'], -1.); ca, sa = m('COSINE', A), m('SINE', A); tongue = q.move(straight, q.xyz(sub(add(mul(x, ca), mul(z, sa)), hx), pos[1], sub(mul(z, ca), mul(x, sa))))
    q.L(join(q, frame, tongue), q.N('NodeGroupOutput').inputs[0]); detail.default_value = 'Hero'; return g
