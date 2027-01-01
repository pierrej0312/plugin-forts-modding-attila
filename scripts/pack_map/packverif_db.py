# Read-back of a pack made by packbuild6_db.py (31 Dec 2026): every byte outside our battlefield_buildings table
# must be identical to the source pack; prints the rows that changed, field by field, and the categories.
# usage: python3 packverif_db.py <source pack> <new pack>
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~'))
from packidx import entries; from dbcodec import parse
a, b = sys.argv[1], sys.argv[2]; A = entries(a); B = entries(b); assert [n for n, _, _ in A] == [n for n, _, _ in B]
DBN = os.environ.get('DBN', 'db\\battlefield_buildings_tables\\crusader_battlefield_buildings'); fa = open(a, 'rb'); fb = open(b, 'rb'); bad = 0
ia = [i for i, (n, _, _) in enumerate(A) if n == DBN][0]
def cmpblk(oa, ob, ln):
    global bad
    fa.seek(oa); fb.seek(ob)
    while ln:
        c = min(ln, 32 << 20)
        if fa.read(c) != fb.read(c): bad += 1
        ln -= c
for (n, s, o), (n2, s2, o2) in zip(A, B):
    if n != DBN and s != s2: bad += 1
if ia > 0: cmpblk(A[0][2], B[0][2], A[ia][2] - A[0][2])
if ia + 1 < len(A): cmpblk(A[ia + 1][2], B[ia + 1][2], os.path.getsize(a) - A[ia + 1][2])
assert B[-1][2] + B[-1][1] == os.path.getsize(b)
fa.seek(A[ia][2]); ra = parse(fa.read(A[ia][1]), 'battlefield_buildings_tables'); fb.seek(B[ia][2]); rb = parse(fb.read(B[ia][1]), 'battlefield_buildings_tables')
names = [n for n, _ in ra[2]]; d = [(x[0], [(names[i], p, q) for i, (p, q) in enumerate(zip(x, y)) if p != q]) for x, y in zip(ra[3], rb[3]) if x != y]
print(os.path.basename(b), '| entries', len(B), '| different blocks outside the table:', bad, '| db rows', len(rb[3]), 'of which changed', len(d))
for x in d: print('   ', x)
print('   categories:', dict(collections.Counter(r[1] for r in rb[3])))
