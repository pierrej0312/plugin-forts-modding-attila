"""Inventory of texture sets, and preparation of the textures_to_work folder.

For every atlas or texture found in the given folders, checks that the whole set exists (diffuse, normal, specular, gloss_map,
as measured on vanilla eastern_fort_* materials) and writes what is missing to <work>/textures_to_work/<name>/ with a brief for
the artist: size, pixels per metre, the layout file if one exists, and the diffuse to start from.

usage : python texture_inventory.py <work_dir> <texture_dir> [<texture_dir> ...]
No Blender needed. Reads only; writes only under <work_dir>/textures_to_work/."""
import sys, os, re, json, shutil, struct

MAPS = ('diffuse', 'normal', 'specular', 'gloss_map')              # per material, measured on vanilla
SHARED = ('dirtmap', 'dirtmask', 'mask')                           # per kit or per building, see the skill
EXT = ('.png', '.dds', '.tga', '.psd', '.tif', '.tiff')


def png_size(p):
    try:
        with open(p, 'rb') as f:
            h = f.read(24)
        return struct.unpack('>II', h[16:24]) if h[:8] == b'\x89PNG\r\n\x1a\n' else None
    except OSError:
        return None


def main(work, dirs):
    sets = {}
    for d in dirs:
        for root, _, files in os.walk(d):
            if 'textures_to_work' in root: continue
            for f in files:
                stem, ext = os.path.splitext(f)
                if ext.lower() not in EXT: continue
                m = re.match(r'^(.*)_(diffuse|normal|specular|gloss_map|gloss|dirtmap|dirtmask|mask)$', stem, re.I)
                if not m: continue
                kind = 'gloss_map' if m.group(2).lower() == 'gloss' else m.group(2).lower()
                sets.setdefault(m.group(1), {}).setdefault(kind, []).append(os.path.join(root, f))
    out = os.path.join(work, 'textures_to_work'); os.makedirs(out, exist_ok=True); report = {}
    for name, have in sorted(sets.items()):
        if set(have) <= set(SHARED) or re.search(r'(dirtmap|dirtmask|mask)$', name, re.I): continue   # a dirt map or a mask is not a material set
        missing = [m for m in MAPS if m not in have]
        report[name] = dict(present=sorted(have), missing=missing)
        if not missing: continue
        d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
        src = (have.get('diffuse') or next(iter(have.values())))[0]; size = png_size(src)
        layout = [p for p in sum((
            [os.path.join(r, f) for f in fs if f.startswith('atlas_layout') and f.endswith('.json')]
            for dd in dirs for r, _, fs in os.walk(dd)), [])]
        lines = [f'# {name}: maps to paint', '',
                 f'Source to start from: `{src}`' + (f' ({size[0]} x {size[1]} px)' if size else ''), '',
                 '| Map | File to deliver | Status |', '|---|---|---|']
        for m in MAPS:
            lines.append(f'| {m} | `{name}_{m}.dds` (work file `{name}_{m}.psd` or `.png`) | ' + ('present' if m in have else '**missing**') + ' |')
        lines += ['', 'Rules:', '- Same size and same layout as the diffuse: every map must line up pixel for pixel.',
                  '- Do not move a zone of an atlas: the UVs of every model of the kit point at it.',
                  '- Keep the scale of the layout file (pixels per metre) and its tiling edges.',
                  '- Keep transparent pixels of overlay bands black under the alpha: darkened openings fold their UVs onto them.',
                  '- Deliver DDS next to the work file; say which compression was used.', '']
        if layout:
            lines += ['Layout file(s) found: ' + ', '.join(f'`{p}`' for p in layout), '']
        open(os.path.join(d, 'TO_PAINT.md'), 'w', encoding='utf-8').write('\n'.join(lines))
        if os.path.splitext(src)[1].lower() == '.png' and not os.path.exists(os.path.join(d, os.path.basename(src))):
            shutil.copy(src, d)
    json.dump(report, open(os.path.join(out, 'inventory.json'), 'w'), indent=1)
    done = [n for n, r in report.items() if not r['missing']]; todo = {n: r['missing'] for n, r in report.items() if r['missing']}
    print(json.dumps(dict(complete=done, to_paint=todo), indent=1))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
