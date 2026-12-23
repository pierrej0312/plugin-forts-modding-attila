# One-off corrections applied by hand to installed files (19 to 23 December 2026)

These are not tools. Each file is the inline code, copied from the session transcript, that corrected one installed `_tech.cs2.parsed`, db list or Assembly Kit row. They keep the paths of the day and are meant to be READ: they are the only exact record of what was changed. To correct a regenerated file, adapt the code; several of them locate their points by measuring the file as it was BEFORE the correction and find nothing on a corrected file (`t1277` for e2).

| File | What it changed |
|---|---|
| `t1048_narrow_db_lists_removed` | EF and docking lists of `straight_narrow` removed from the db list json |
| `t1058_gatehouse_joint_edges` | first hand version of the gatehouse joint fix (then scripted: `../gatehouse_jonction_bouts.py`) |
| `t1117_narrow_remove_eflines` | 56 EF lines removed from the tech of `straight_narrow` |
| `t1127_docking_line_on_gates_db_list` | docking line added to the 4 gates (the crash at loading) |
| `t1196_market_dome_tech_sans_hard` | hard outline and no-go removed from the market domes (replaced later by the author's BOB compile) |
| `t1211_db_listes_terreplein` | EF and docking lists of the ground-level walls after the small-wall recipe |
| `t1213_*`, `t1231_*`, `t1233_*`, `t1243_*` | bridges: platforms, outline and no-go removed from the tech (relief recipe); rows in the Assembly Kit xml and in the `.tsv` |
| `t1227_massif_tech_sans_ground_ad` | `ground_ad` removed from the tunnel of the citadel massif |
| `t1263_sabats_massif_second_outline_and_rename` | second outline of the two armenian sabats; outlines renamed `outline01_hard` / `outline02_hard` (sabats, massif) |
| `t1277_citadelle_e1_e2_foot_and_top_edges` | foot edge between consecutive outline corners (e1, e2); top edge of e1 split at the bastion corner |
| `t1283_citadelle_m6b_breach_ramp_normal_platform` | destroyed state of m6b: one normal platform with a hard outline under the ramp |

Copied by hand from the displayed transcript (a typing slip is possible; only the Python syntax was checked): `t1058`, `t1243_*`, `t1263`, `t1277`, `t1283`.
