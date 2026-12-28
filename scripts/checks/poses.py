# Poses of the fort pieces in a compiled building_list.xml (28 Dec 2026).
# A kit piece placed with a rotation of 89.972 degrees instead of 90, or 4 cm off, no longer shares its walkway corners with its
# neighbour (tolerance 1.4 cm in plan): the walkway is cut, no unit placement, seen in game. This lists every piece whose TEd
# position is not a whole number or whose rotation is not a multiple of 45 degrees.
# usage: python3 poses.py <building_list.xml> [key prefix, default crusader_jerusalem_fort] [substrings to skip, comma separated]
#        e.g. python3 poses.py building_list.xml crusader_jerusalem_fort citadelle,bridge,narrow
# Exit code 1 when a piece is off. Pieces placed freely on purpose (citadel set, bridges) are skipped by the third argument.
import sys, re, math

def main():
    tx = open(sys.argv[1], encoding='utf-8', errors='replace').read()
    pre = sys.argv[2] if len(sys.argv) > 2 else 'crusader_jerusalem_fort'
    skip = [s for s in (sys.argv[3].split(',') if len(sys.argv) > 3 else []) if s]
    n = bad = 0
    for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>", tx):
        k = m.group(1); d = dict(re.findall(r"(\w+)='([^']*)'", m.group(2)))
        if not k.startswith(pre) or any(s in k for s in skip):
            continue
        n += 1
        X = 2 * float(d['position_x']); Y = 2 * (1024 - float(d['position_z']))      # TEd values
        i, j, kk, w = (float(d['orientation_' + c]) for c in 'ijkw')
        yaw = math.degrees(2 * math.atan2(j, w)) % 360
        tilt = math.degrees(2 * math.asin(min(1.0, math.hypot(i, kk))))
        dx = abs(X - round(X)); dy = abs(Y - round(Y)); dr = abs(yaw - 45 * round(yaw / 45))
        if dx > 1e-4 or dy > 1e-4 or dr > 1e-3 or tilt > 1e-3:
            bad += 1
            print('%-52s TEd X %.4f Y %.4f | rotation %.4f deg (off %.4f) | tilt %.4f' % (k.replace(pre + '_', ''), X, Y, yaw, dr, tilt))
    print('pieces read %d | off the whole-number grid or off a multiple of 45 degrees: %d' % (n, bad))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
