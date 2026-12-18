import json, math, sys, collections
out = json.load(open(sys.argv[1])); sel = sys.argv[2].split(';') if len(sys.argv) > 2 and sys.argv[2] else None; dist = float(sys.argv[3]) if len(sys.argv) > 3 else 26
J = collections.OrderedDict()
for o in out: J.setdefault((o['a'], o['b'], o['sect']), o)
V = []
for (a, b, s), o in J.items():
    nm = f"{a}-{b}-{s*45}"
    if sel and nm not in sel: continue
    th = math.radians(s * 45); nx, nz = -math.cos(th), -math.sin(th)
    V.append(f"{nm}:{o["x"]+nx*dist:.1f},{o["z"]+nz*dist:.1f},20:{o["x"]},{o["z"]},9:{(s*45+90+35)%360}")
print(';'.join(V))
