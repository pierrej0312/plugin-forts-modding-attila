# quick look at the angled walls: usage python biais_vue.py -- <blend> <out prefix> [sale]
import bpy, sys, math, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); sc = bpy.context.scene
obs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in obs:
    if not o.users_scene: sc.collection.objects.link(o)
P = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; r = max(hi.x - lo.x, hi.y - lo.y)
gm = bpy.data.meshes.new('sol'); gm.from_pydata([(c.x - 200, c.y - 200, 0), (c.x + 200, c.y - 200, 0), (c.x + 200, c.y + 200, 0), (c.x - 200, c.y + 200, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go)
m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(m)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 16)); sc.cycles.device = 'CPU'; sc.render.resolution_x = 1100; sc.render.resolution_y = 700; sc.render.resolution_percentage = int(os.environ.get('PCT', 70))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1000
V = eval(os.environ.get('VUES', "[(45, 38), (135, 38), (225, 38), (315, 38)]"))
for az, el in V:
    a = math.radians(az); e = math.radians(el); d = r * float(os.environ.get('FD', 1.35)) + 18; ZT = float(os.environ.get('ZT', 8.0))
    cam.location = (c.x + d * math.cos(e) * math.cos(a), c.y + d * math.cos(e) * math.sin(a), ZT + d * math.sin(e)); t = Vector((c.x, c.y, ZT)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sun.rotation_euler = (math.radians(50), 0, math.radians(az + 90 + 40)); sc.render.filepath = f'{A[1]}_{az}.png'; bpy.ops.render.render(write_still=True)
os._exit(0)
