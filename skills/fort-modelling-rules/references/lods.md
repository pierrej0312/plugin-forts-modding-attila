# LODs (author, 18 December 2026)

Author: "I do not want UV or texture bugs when we move away from the model, especially since LOD2 shows very quickly and our buildings are big, so seen from far away."

Distances are the vanilla ones: 100, 200, 400, 500 and 1000 m. `_anim` models have one LOD, like vanilla.

## How the LODs are made (`scripts/kit2/lods_rmv2.py`, `LODMODE=repro`, default)

- **LOD 1 and 2:** coplanar faces of one UV island are merged (`decime_uv`). No vertex moves, so the UVs stay exact.
- **LOD 3 and 4:** the input geometry (`LOD3SRC=input`) or a COLLAPSE. Their UVs are reprojected from LOD 0 (`repro_uv`). Edges sharper than 30 degrees are split. `RATIO3=auto`.
- **Never weld by position and then collapse** (the old `joint()`; collapse had already been dropped on 29 Nov because it broke the silhouettes, and the lesson was lost because it was not written). The moved vertices carried UVs of other faces: 10 % of stone stretched at LOD 1, 16 % at LOD 3. Welding across sharp edges also smoothed them, which gave large dark streaks (5 500 m² on 152 files). On a render, Damascus, t2 and the massif looked "melted".

## Final pass, always last (`scripts/kit2/fixlod_rmv2.py <in> <out>`)

It is the last step of every rebuild chain: `refait_mur.sh`, `refait_tour.sh`, `refait_damas.sh`, `refait_gatehouse.sh` and `refait_terreplein.sh`.

1. Every corner of LODs 1 to 4 takes the LOD 0 normal at the same place. A face whose winding contradicts its normal is turned over.
2. For each material, a LOD that is worse than LOD 0 takes back that material from the previous LOD. The material is compared with LOD 0 on:
   - UV stretch: anisotropy above 2;
   - texture density: outside 0.5x to 2x of the LOD 0 median;
   - dirt mask stretch;
   - cracks;
   - vertices pulled to the foundations.

   Thresholds: texture 1 % at LODs 1 and 2, 3 % at LODs 3 and 4; dirt mask 2 % at every LOD.
3. If more than 1 % of the LOD 3 surface is more than 30 cm away from LOD 0, LODs 3 and 4 are rebuilt by merging the faces of one plane (10 degrees), without moving a vertex.
4. A model under 300 faces keeps its LOD 2 as LOD 3 and LOD 4.
5. A material missing at LOD 3 or 4 is put back from the previous LOD. **Corner-chain overlays included:** they used to vanish at 400 m. Keeping them is not enough: at LOD 3 and 4 the simplified stone passes in front of the plates on five buildings (up to 17.9 % of the chain area on `citadelle_t3`, measured 24 Dec 2026). The plates must stay off the stone at every LOD (`uv-atlas.md`, corner chains; `scripts/checks/chain_offset.py`).
6. Several meshes can share one material: group them by material signature and substitute once per group. Substituting per mesh duplicated the meshes exponentially and the run never ended.

## Audit (re-measure after any change)

For each LOD and each material against LOD 0, check:
- UV anisotropy;
- texture density;
- atlas zone;
- null UVs;
- dirt mask stretch;
- normals that contradict the face;
- cracks;
- missing materials;
- share of the surface more than 30 cm away from LOD 0.

Result on the 233 multi-LOD files of the kit and the citadel:
- 0 materials worse than LOD 0;
- 0 missing;
- 32 m² of wrong shading in total at LODs 3 and 4, against 4 435 m² before;
- LOD 0 unchanged, checked on vertices, UVs and normals.
