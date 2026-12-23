# Scripts that are missing from this repository (23 December 2026)

Between 19 and 23 December part of the work ran in a cloud workspace that was rebuilt before its scripts were copied out. The FILES THEY PRODUCED are installed in the author's `working_models` / `final_mod` and in the packs, so the mod is not affected. But the scripts below cannot rebuild those files: **do not regenerate a file of the 'affected' column from the scripts of this repository without redoing the change by hand.** What each one did is written in the rule files and in the project docs named here.

| Missing script or edit | What it did | Affected files | Where the method is written |
|---|---|---|---|
| `cit_mur.py` (terre branch v2 to v4), `sol_terrain.py` v2 + `SOL_COIN_X`, `tech_terreplein.py` v2+, `kit2_salissures.py` (`SAL_TALUS`, `SAL_TALUS_L`), `colonnes2.py` (cut surface to z 20.5) | ground-level wall with stone plateau, kerb, ground as a surface, streaks under the parapet | `straight_terreplein` and its two columns | `terreplein-walls.md`, project doc 36 |
| `kit_biais_terre.py`, `coin_tp_etats.py`, `tech_corner_terreplein.py`, `refait_corner_terreplein.sh` | salient corner of the ground-level wall, three states composed from the straight | `external_corner_terreplein` | `terreplein-walls.md`, project doc 41 |
| `jonctions_plateformes.py` | corners added or aligned on platform edges so that neighbours share them | tech of citadel p1, t2, t1, m10b, massif, m6b, bastion | `engine-facts.md` (Platform links), project doc 40 |
| `gatehouse_jonction_bouts.py` (step of `refait_gatehouse.sh`) | gatehouse joint edges at z 0.5 / 3 / 9 | `gatehouse` tech | project doc 42 |
| edits of the tech of e1 and e2 | foot edge between consecutive outline corners; top edge of e1 split at the bastion corner | `citadelle_e1`, `citadelle_e2` | `tech-elements.md` (Stairs and ramps) |
| new destroyed state of m6b (`tech_cit_rampe.py` here still writes the ground-platform ramp that failed in game) | scree ramp as a normal platform with an outline at its foot | `citadelle_m6b` | `tech-elements.md` (Scree ramp) |
| removal of `ground_ad` and renaming of the outlines of the massif | open tunnel walked in game | `citadelle_massif` | `tech-elements.md` (Open gate) |
| removal of the EF lines of `straight_narrow`; `anim_video.py` (`SOL_PLAT`, `DEMI`); `audit_jonctions.py` (poses of 19 Dec) | | | project docs 38, 39 |

`kit2/ef_parents.py` was rewritten from the session transcript and run again on one tech (control mode).

**Recovered since, re-typed from the transcript, compiled but NOT re-run (the vanilla and working files they need are not in the workspace any more):** terre-plein v2 of 19 Dec, 16 h 30: `cit_mur.py` (stone plateau, retaining step, coping, `*_sol` object), `sol_terrain.py` v2 (alpha 0, split at z 4.6, left columns), `tech_terreplein.py` (`bandes`), `colonnes2.py` (cut surface to z 20.5). Still missing for the straight wall: v3 (streaks `SAL_TALUS`, ramp in 4 steps) and v4 (ground as a surface).

Rule kept in `lessons-learnt.md`: every script that produced an installed file is copied to the author's PC and committed here the same day.
