# Read-back for packbuild7_files.py: same entry names; lists the entries whose bytes differ between two packs.
# usage: python3 packverif_files.py <source pack> <new pack>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~')); from packidx import entries
a, b = sys.argv[1], sys.argv[2]; A = entries(a); B = entries(b); assert [n for n, _, _ in A] == [n for n, _, _ in B]
fa = open(a, 'rb'); fb = open(b, 'rb'); diff = []; i = 0
assert B[-1][2] + B[-1][1] == os.path.getsize(b)
while i < len(A):
    j = i; tot = 0
    while j < len(A) and A[j][1] == B[j][1] and tot < (64 << 20): tot += A[j][1]; j += 1
    if j == i: diff.append((A[i][0], A[i][1], B[i][1])); i += 1; continue
    fa.seek(A[i][2]); fb.seek(B[i][2]); x = fa.read(tot); y = fb.read(tot)
    if x != y:
        for k in range(i, j):
            fa.seek(A[k][2]); fb.seek(B[k][2])
            if fa.read(A[k][1]) != fb.read(B[k][1]): diff.append((A[k][0], A[k][1], B[k][1]))
    i = j
print(os.path.basename(b), '| entries', len(B), '| entries that differ:', len(diff))
for d in diff: print('   ', d)
