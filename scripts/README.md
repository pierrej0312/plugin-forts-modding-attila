# Pipeline scripts

Reference implementation of the rules, as used on the MK1212 Jerusalem kit. Blender 4.3 Python, run headless. Comments are in French.

**Not portable yet**: absolute paths (`/root/w/...`), the Blender venv path and the Jerusalem keys are hard-coded. Read them to see how a rule is implemented; parametrising them per kit is planned for v0.2.

## Typical chain for one asset

```
KIT=<kit>  python kit2/<asset>2.py -- <base.blend> <out.blend>      # volumes, booleans, decor, UV, chains
           python kit2/tech_<asset>.py                              # test tech file (never the kit's tech)
KIT=<kit>  python kit2/verif_s.py                                   # geometry, UV, platforms on floor
           python kit2/controle_tech.py -- <out.blend> <tech>       # emitters with recess, pipes free
           python kit2/kit2_salissures.py -- <out.blend> <dirty.blend> <collection> <mask.png>
           python kit2/chaine_sale.py -- <dirty.blend>              # dirt on corner chains
KIT=<kit>  python kit2/rendu_s.py sale                              # render sheet views (env: VUES, ECH, PCT)
```

Each script ends with `os._exit(0)`.

## Map

| File | Role |
|---|---|
| `gh2/gh2_build.py` | primitives with roles (`prism`, `box`, `arch_cut`, `drop_arch`, `pyramid`, `open_box`), exact `boolean` |
| `kit2/kit2_lib.py` | `finish` (cuts, roles to UV zones, seams, stone and walkway split), `anneau` (arch rings), `to_object` |
| `kit2/kit2_bois.py` | timber: `membre`, `membre_y`, `couverture`, `panneau` |
| `kit2/kit2_cfg.py` | list of kits and file locations (`KIT` environment variable) |
| `kit2/straight2.py` | straight wall and its variants (roof, hoarding, narrow, stairs, teleport doors) |
| `kit2/tower2.py` | current tower and end towers |
| `kit2/tower_corner2.py` | corner tower with guardhouse extension |
| `kit2/gateway2.py`, `gate_damascus2.py` | gates |
| `kit2/vantaux_ref.py`, `gh2/gh2_porte.py` | door leaves |
| `kit2/kit2_salissures.py`, `chaine_sale.py` | dirt mask bake, dirt on chains |
| `kit2/verif_s.py`, `controle_tech.py`, `mesure2.py`, `verif_col.py` | checks |
| `kit2/tech_*.py` | test tech generators per asset |
| `kit2/destr2.py`, `bouts2.py`, `colonnes2.py`, `etats.py` | wall destruction states and bridging columns |
| `kit2/coupe_tour.py`, `tour_detruite_apercu.py` | break-surface rules and the blade check |
| `tech/cs2rw.py` | read and write `.cs2.parsed` |
| `tech/kit_fort_logic.py` | tech generator: platforms, outline, collision, pipes, emitters, EF lines |
| `clean/clean_geo.py`, `cmpvis.py`, `roundtrip.py` | clean imported models, prove visibility unchanged, rmv2 round trip |
| `van/*.py` | measure and render vanilla buildings |
| `atlas/atlas_layout_mk1212.json` | stone atlas zones |
