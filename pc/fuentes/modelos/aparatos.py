"""Modelos 3D propios de Onda para las tarjetas de conexion. Genericos a proposito: no copian los de ninguna marca.
   python3 aparatos.py SALIDA [cuales] [cuadros] [lado]   -> SALIDA/nombre/0000.png ... con fondo transparente
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector
pi = math.pi


def limpia(lado):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 28; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.04
    s.render.resolution_x = s.render.resolution_y = lado; s.render.film_transparent = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.use_persistent_data = True
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = 0.35
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.48, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    for pos, tam, luz, col in (((-3.4, -3.2, 4.6), 3.2, 330, (1, .97, .95)), ((4.2, -1.6, 2.2), 2.4, 190, (1, .72, .62)), ((0.4, 4.4, 3.4), 3.6, 420, (.78, .72, 1)), ((0, -4.6, -1.2), 2.6, 46, (1, 1, 1))):
        l = bpy.data.lights.new("l", "AREA"); l.energy = luz; l.size = tam; l.color = col; o = bpy.data.objects.new("l", l); s.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector((0, 0, 0)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c = bpy.data.cameras.new("c"); c.lens = 70; o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o; o.location = (0, -7.4, 2.05); o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()


def mat(n, col, rug=0.3, met=0.0, capa=0.0, luz=0):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = met; b.inputs["Coat Weight"].default_value = capa; b.inputs["Coat Roughness"].default_value = 0.08
    if luz: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = luz
    return m
PERLA = lambda: mat("perla", (.80, .78, .84), .26, 0, .7)
NEGRO = lambda: mat("negro", (.022, .018, .032), .34, 0, .35)
GOMA = lambda: mat("goma", (.045, .035, .06), .72)
METAL = lambda: mat("metal", (.72, .70, .78), .2, 1)
CORAL = lambda: mat("coral", (.86, .13, .06), .28, 0, .6)
VIDRIO = lambda: mat("vidrio", (.012, .010, .022), .05, 0, 1)
def luz(c=(1, .35, .2), f=4): return mat("luz%s" % (c,), c, .4, 0, 0, f)


def pon(o, m, papa=None, bisel=0, sub=0):
    o.data.materials.clear(); o.data.materials.append(m)
    if bisel: b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 6; b.limit_method = "ANGLE"; b.angle_limit = 0.6
    if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
    for p in o.data.polygons: p.use_smooth = True
    o.parent = papa; return o
def esfera(r, pos, esc=(1, 1, 1), rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pos, segments=72, ring_count=40, rotation=rot); o = bpy.context.object; o.scale = esc; return o
def cil(r, h, pos, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=pos, rotation=rot, vertices=96); return bpy.context.object
def toro(R, r, pos, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=pos, rotation=rot, major_segments=96, minor_segments=28); return bpy.context.object
def losa(x, y, z, r, pos=(0, 0, 0), rot=(0, 0, 0)):
    """Caja con las esquinas de planta bien redondas."""
    bm = bmesh.new(); v = []
    for cx, cy, a0 in ((x / 2 - r, y / 2 - r, 0), (-x / 2 + r, y / 2 - r, pi / 2), (-x / 2 + r, -y / 2 + r, pi), (x / 2 - r, -y / 2 + r, 1.5 * pi)):
        for i in range(17): a = a0 + i * pi / 32; v.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), -z / 2)))
    f = bm.faces.new(v); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z), verts=[q for q in e["geom"] if isinstance(q, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    d = bpy.data.meshes.new("losa"); bm.to_mesh(d); bm.free(); o = bpy.data.objects.new("losa", d); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = rot; return o
def tubo(puntos, r, ciclico=False):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 10; c.use_fill_caps = True; s = c.splines.new("NURBS"); s.points.add(len(puntos) - 1); s.order_u = 4; s.use_endpoint_u = not ciclico; s.use_cyclic_u = ciclico; s.resolution_u = 24
    for p, q in zip(s.points, puntos): p.co = (*q, 1)
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.convert(target="MESH"); return bpy.context.object


def audifonos(p):
    arco = [(1.0 * math.cos(a), 0, 0.28 + 1.02 * math.sin(a)) for a in [pi * i / 14 for i in range(15)]]
    b = pon(tubo(arco, .075), METAL(), p); b.scale = (1, 1.25, 1)
    dentro = [(.93 * math.cos(a), 0, .28 + .95 * math.sin(a)) for a in [pi * (.16 + .68 * i / 12) for i in range(13)]]
    c = pon(tubo(dentro, .10), GOMA(), p); c.scale = (1, 2.1, 1)
    for s in (-1, 1):
        x = s * 1.0
        pon(cil(.052, .52, (x, 0, .12)), METAL(), p)
        pon(esfera(.60, (x + s * .02, 0, -.40), (.34, .82, 1)), PERLA(), p)
        pon(toro(.44, .165, (x - s * .20, 0, -.40), (0, pi / 2, 0)), GOMA(), p).scale = (1.12, .86, 1)
        pon(cil(.30, .012, (x + s * .222, 0, -.40), (0, pi / 2, 0)), CORAL(), p, .004).scale = (1.05, .82, 1)
        pon(cil(.12, .03, (x + s * .226, 0, -.40), (0, pi / 2, 0)), METAL(), p, .01)
def botones(p):
    """Audifonos chiquitos con su estuche."""
    pon(losa(1.75, .78, .62, .385, (0, .30, -.62)), PERLA(), p, .16); pon(losa(1.74, .77, .03, .38, (0, .30, -.29)), GOMA(), p)
    t = pon(losa(1.75, .78, .30, .385, (0, .74, .02), (math.radians(-68), 0, 0)), PERLA(), p, .13)
    pon(esfera(.034, (0, -.092, -.62), (1, .5, 1)), luz((.35, 1, .55), 5), p)
    for s in (-1, 1):
        g = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(g); g.parent = p; g.location = (s * .47, -.10, .34); g.rotation_euler = (math.radians(14), s * math.radians(-16), s * math.radians(24))
        pon(esfera(.27, (0, 0, 0), (1, .78, 1.08)), PERLA(), g); pon(esfera(.155, (-s * .20, .02, -.02), (1, .9, .9)), GOMA(), g); pon(cil(.105, .02, (s * .10, -.196, .05), (pi / 2 - .1, 0, s * .4)), CORAL(), g, .006)
        pon(losa(.17, .15, .30, .07, (s * .05, -.02, -.27)), PERLA(), g, .05); pon(cil(.022, .01, (s * .05, -.098, -.33), (pi / 2, 0, 0)), NEGRO(), g)
def control(p):
    g = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(g); g.parent = p; g.rotation_euler = (math.radians(58), 0, 0); g.location = (0, 0, .1)
    m = bpy.data.metaballs.new("m"); m.resolution = m.render_resolution = .035; m.threshold = .5; o = bpy.data.objects.new("m", m); bpy.context.collection.objects.link(o)
    for x, y, z, r in [(0, .12, 0, .62), (-.45, .16, 0, .66), (.45, .16, 0, .66), (-.86, .05, 0, .62), (.86, .05, 0, .62), (-1.0, -.32, -.04, .50), (1.0, -.32, -.04, .50), (-1.08, -.68, -.08, .40), (1.08, -.68, -.08, .40)]: e = m.elements.new(); e.co = (x, y, z); e.radius = r
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.convert(target="MESH"); o = bpy.context.object; o.scale = (1, 1, .62); pon(o, PERLA(), g, 0, 1); z = .245
    for x, y in ((-.78, .22), (.34, -.20)): pon(cil(.235, .05, (x, y, z)), NEGRO(), g, .02); pon(cil(.085, .14, (x, y, z + .07)), GOMA(), g); pon(cil(.165, .06, (x, y, z + .155)), GOMA(), g, .025)
    pon(losa(.36, .125, .09, .03, (-.34, -.20, z + .02)), NEGRO(), g, .02); pon(losa(.125, .36, .09, .03, (-.34, -.20, z + .021)), NEGRO(), g, .02)
    for i, c in enumerate([(.9, .16, .08), (.18, .62, .34), (.95, .66, .12), (.22, .42, .95)]): a = i * pi / 2; pon(cil(.082, .09, (.78 + .165 * math.cos(a), .22 + .165 * math.sin(a), z + .02)), mat("b%d" % i, c, .2, 0, .8), g, .03)
    pon(cil(.105, .04, (0, .34, z + .04)), luz((1, .38, .22), 2.6), g, .01)
    for s in (-1, 1): pon(cil(.045, .04, (s * .22, .20, z + .035)), NEGRO(), g, .01); pon(losa(.55, .16, .13, .07, (s * .72, .60, .06), (0, 0, -s * .16)), NEGRO(), g, .05)
def teclado(p):
    g = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(g); g.parent = p; g.rotation_euler = (math.radians(34), 0, 0)
    pon(losa(2.75, 1.12, .12, .13), METAL(), g, .035); filas = [[1] * 13, [1.4] + [1] * 11 + [1.4], [1.7] + [1] * 10 + [2.0], [2.2] + [1] * 9 + [2.5], [1.2, 1.2, 1.2, 5.4, 1.2, 1.2, 1.2]]
    for f, ks in enumerate(filas):
        w = 2.58 / sum(ks); x = -1.29
        for i, k in enumerate(ks): a = k * w; pon(losa(a - .034, .172, .07, .034, (x + a / 2, .41 - f * .205, .085)), CORAL() if (f, i) == (0, 0) else NEGRO() if (f in (0, 4) or i in (0, len(ks) - 1)) else PERLA(), g, .016); x += a
def raton(p):
    g = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(g); g.parent = p; g.rotation_euler = (math.radians(20), 0, 0); g.scale = (1.5, 1.5, 1.5)
    rx, ry, rz, z0 = .50, .80, .40, -.08
    alto = lambda x, y: z0 + rz * math.sqrt(max(0, 1 - (x / rx) ** 2 - (y / ry) ** 2))
    pon(esfera(1, (0, 0, z0), (rx, ry, rz)), PERLA(), g); pon(losa(.78, 1.26, .10, .385, (0, 0, -.375)), NEGRO(), g, .04)
    # La raya que separa los botones sigue la curva del lomo
    pon(tubo([(0, y, alto(0, y) + .001) for y in [-.06 + .74 * i / 14 for i in range(15)]], .0085), NEGRO(), g)
    pon(tubo([(x, -.06 - .10 * (x / .42) ** 2, alto(x, -.06 - .10 * (x / .42) ** 2) + .001) for x in [-.42 + .84 * i / 18 for i in range(19)]], .0065), GOMA(), g)
    pon(cil(.118, .085, (0, .36, alto(0, .36) - .035), (0, pi / 2, 0)), GOMA(), g, .02); pon(toro(.119, .010, (0, .36, alto(0, .36) - .035), (0, pi / 2, 0)), CORAL(), g)
    for y in (.13, -.10): pon(losa(.05, .19, .055, .024, (-.475, y, .02), (0, .5, 0)), NEGRO(), g, .018)
def parlante(p):
    pon(cil(.74, 1.75, (0, 0, 0)), GOMA(), p, .16)
    for i in range(30): pon(toro(.744, .011, (0, 0, -.66 + i * .0455)), NEGRO(), p)
    pon(cil(.70, .03, (0, 0, .872)), NEGRO(), p, .012); pon(toro(.60, .022, (0, 0, .888)), luz((1, .38, .22), 3.4), p); pon(losa(.46, .30, .012, .05, (0, -.744, .02), (pi / 2, 0, 0)), CORAL(), p, .005)
    for x, w in ((-.2, .15), (.2, .15)): pon(losa(w, .04, .012, .018, (x, 0, .892)), METAL(), p)
    pon(losa(.04, .15, .012, .018, (.2, 0, .892)), METAL(), p)
def celular(p):
    g = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(g); g.parent = p; g.rotation_euler = (pi / 2 - .06, 0, 0)
    pon(losa(1.12, 2.32, .13, .19), METAL(), g, .04); pon(losa(1.07, 2.27, .012, .17, (0, 0, .066)), VIDRIO(), g)
    m = mat("pan", (1, 1, 1), .25); n = m.node_tree; b = n.nodes["Principled BSDF"]; t = n.nodes.new("ShaderNodeTexCoord"); r = n.nodes.new("ShaderNodeValToRGB"); q = n.nodes.new("ShaderNodeSeparateXYZ"); n.links.new(t.outputs["Generated"], q.inputs[0]); n.links.new(q.outputs[1], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.10, .03, .16, 1); e[1].color = (.13, .08, .32, 1); x = e.new(.45); x.color = (.85, .22, .16, 1); x = e.new(.62); x.color = (.55, .14, .34, 1); n.links.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Coat Weight"].default_value = 1
    pon(losa(1.0, 2.2, .006, .145, (0, 0, .0745)), m, g); pon(losa(.26, .075, .004, .037, (0, .98, .079)), VIDRIO(), g)
    pon(losa(1.08, 2.28, .012, .18, (0, 0, -.066)), PERLA(), g); pon(losa(.27, .62, .06, .135, (.32, .74, -.09)), NEGRO(), g, .02)
    for c in (.88, .60): pon(cil(.088, .05, (.32, c, -.115)), VIDRIO(), g, .012); pon(toro(.091, .010, (.32, c, -.139)), METAL(), g)
    pon(cil(.034, .02, (.10, .95, -.074)), mat("flash", (1, .93, .8), .4), g); pon(losa(.30, .055, .006, .027, (0, -.72, -.0735)), CORAL(), g)


TODOS = dict(audifonos=audifonos, botones=botones, control=control, teclado=teclado, raton=raton, parlante=parlante, celular=celular)
AJUSTE = dict(audifonos=(1.0, .06), botones=(1.18, .12), control=(1.02, 0), teclado=(.95, 0), raton=(1.0, .02), parlante=(1.02, 0), celular=(.98, 0))
if __name__ == "__main__":
    sal = sys.argv[1]; que = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else list(TODOS); n = int(sys.argv[3]) if len(sys.argv) > 3 else 40; lado = int(sys.argv[4]) if len(sys.argv) > 4 else 440
    for q in que:
        limpia(lado); p = bpy.data.objects.new("todo", None); bpy.context.collection.objects.link(p); TODOS[q](p); k, z = AJUSTE[q]; p.scale = (k, k, k); p.location.z = z; os.makedirs(f"{sal}/{q}", exist_ok=True)
        for i in range(n):
            f = f"{sal}/{q}/{i:04d}.png"
            if os.path.exists(f): continue
            p.rotation_euler.z = 2 * pi * i / n + (math.radians(-24) if n < 5 else 0); bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
