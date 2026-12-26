# Scripts recovered from the session transcript (23-24 December 2026)

Between 19 and 23 December part of the work ran in a cloud workspace that was reset (between the m6b correction and the elbow piece, night of 22 to 23 December) before its scripts were copied out. Their text was still in the transcript of the session: it was re-read turn by turn and every edit was replayed here in its original order.

**State: every script and edit that was listed as missing in 0.9.0 is back. They compile. NONE has been re-run:** the vanilla extracts, working blends and draft files they read are not in the workspace any more. Before trusting one to rebuild an installed file, run it and compare its output with the installed file.

| Script | How it came back | Check done |
|---|---|---|
| `kit2/cit_mur.py` (terre branch v2, ramp in steps, v4 ground as a surface) | v2 re-typed from turn 1001; v3 and v4 replayed as patches | the patches of v3 / v4 assert the text they replace and all matched on top of the re-typed v2 |
| `kit2/sol_terrain.py` (v2, left columns, `SOL_COIN_X`) | full file re-typed, then 2 patches | patches matched |
| `kit2/tech_terreplein.py` (`bandes`, ramp in 4 bands) | patches | matched |
| `kit2/kit2_salissures.py` (`SAL_TALUS`, `SAL_TALUS_L`) | 4 patches in order | matched |
| `kit2/colonnes2.py` (cut surface to z 20.5) | 1 replacement | matched |
| `kit2/kit_biais_terre.py` | head of `kit_biais.py` + recovered body | **the head comes from the `kit_biais.py` of 18 Dec, not from the one of 20 Dec: it may differ** |
| `kit2/coin_tp_etats.py` (v1 and v2 in `archive/`) | full file + 5 patches | matched |
| `kit2/tech_corner_terreplein.py` (v1 in `archive/`), `kit2/refait_corner_terreplein.sh` | full files + 3 patches | matched |
| `kit2/jonctions_plateformes.py` | full file | reads `cit_ensemble.py` and a pose table as they were on 19 Dec: not checked against today's |
| `kit2/gatehouse_jonction_bouts.py`, step in `refait_gatehouse.sh` | full file copied by hand | syntax only |
| `kit2/ef_parents.py` | full file | re-run in control mode on m10b: 308 lines, 4 with no platform |
| `kit2/rendu_s.py` (bridge views) | 3 patches | matched |
| `checks/lod_audit.py`, `checks/chute_readback.py` | full files + patches | matched |
| `pack_map/dumpctx.py`, `desas.py`, `desas2.py`, `techdump.py`, `geo7.py`, `carte7.py`, `plan_porte.py` | full files | `pack_filtre.py`, `dds_reduc.py` and `chmf.py`, recovered the same way, are byte-identical to the originals kept on the author's PC |
| corrections made by hand to installed files (e1, e2, m6b, massif, sabats, narrow, gates, bridges) | `kit2/oneoff/`, as records to read | see its README |

Not recovered, because never written as a script: `anim_video.py` (`SOL_PLAT`, `DEMI`) and `audit_jonctions.py` (poses of 19 Dec) were not looked for in the turns before 1001; `kit2/tech_cit_rampe.py` still writes the ground-platform ramp that failed in game (the working recipe is in `kit2/oneoff/t1283_*`).

Rule kept in `lessons-learnt.md`: every script that produced an installed file is copied to the author's PC and committed here the same day.

## 24 December 2026 (0.9.3): files that plugin scripts load and that were never committed

Found by searching the scripts for files opened by path: `tech/meta_dust.py`, `tech/jerusalem_wall_kit.py`, `tech/kit_final_logic.py`, `tech/indestructibles.py`, `atlas/mk1212_dds.py`, `atlas/bc1a.py`, `atlas/atlas_layout_mk1212.py`. All seven were on the author's PC (`working_models/docs/scripts`, copies of 28 Nov - 4 Dec 2026) and are now here, byte for byte; they compile and were not run. The callers still look for the first two in `/root/w/`. `rmv2_format` is a module of the Blender add-on `io_scene_rmv2`. `ef_sol.py`, named by a restored rule of 5 Dec, is in neither place. Details in `README.md`, section 0.9.3.
