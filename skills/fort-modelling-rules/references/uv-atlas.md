# UV and stone atlas

The MK1212 stone atlas is 2048 x 4096 at 100 px per metre. Another city gets its own atlas painted by the author, but the **zone logic stays the same**. Read the kit's `atlas_layout_*.json` for exact pixel boxes.

| Zone | Use | V rule |
|---|---|---|
| P1 parapet | vertical faces of parapets and merlons | v = 0 at the walkway or terrace floor |
| P2 cornice | cornices, brackets, crown sides | v = 0 at the bottom of the element |
| P3 string course | string courses, bands, imposts | v = 0 at the bottom |
| P4 voussoirs | archivolts | U = length along the curve, v = 0 at the intrados |
| P5 tops | stone tops and undersides | top view; cut every 2.4 m |
| P6 tower stone | towers, piers, brattice bodies | slices of 10.08 m from z = 0 |
| P7 curtain | walls, passage sides, vaults | slices of 15.20 m from z = 0 |
| P8 foundation | talus and foundations | on a talus, V follows the slope |
| P9 chain | corner chains only | transparent overlay |

## Rules

- Everything below z = 0 goes to P8 and faces are cut at z = 0.
- Nothing but chains in band P9.
- **An arch unwraps as a straight strip**, not as an arc: the stones tilt along the curve.
- **A tilted plank or stone has a tilted UV**: never fake a diagonal with a staircase of straight pieces.
- Vaults unrolled in P7, courses parallel to the vault axis.
- U continuous around corners while the V rule is the same; the seam stays at the loop closure.
- Seams are chosen, not suffered.
- **No mirrored UV:** UV 1 reads from left to right as seen from outside. A mirrored UV would light the relief of the normal map the wrong way `[hypothesis]`, and it cannot be seen while only the diffuse exists.
- Each band has an 8 px margin at its top and bottom that is not painted; usable heights P1 2.40 m, P2 1.12, P3 0.48, P4 0.48, P5 2.40, P6 10.08, P7 15.20, P8 4.96. P5 to P8 tile on four sides, P1 to P4 left to right only.
- No stretched, repeated or wrong-zone texture. If foundation plus talus exceed the P8 height, shift down: the buried foot is squeezed, never the visible top.
- A model whose UVs are still those of an old model cannot receive the new atlas: rebuild it first, and never show it with the vanilla atlas without saying so.

## Corner chains

- Overlay plates on the edge with an alpha texture (band P9), not stones painted into the stone atlas.
- **The plates stand OFF the wall, never embedded in it** (author, 24 Dec 2026: "pour ne pas avoir de bug elles doivent être décollé un peu du mur et pas incrusté"). `[author's decision]` A plate in the plane of the stone, or behind it, flickers or disappears.
  - **The gap is eaten by the export.** The compiled models store positions as plain half floats: the grid is 0.98 mm between 1 and 2 m from the model origin, 1.95 mm (2 to 4 m), 3.9 mm (4 to 8 m), 7.8 mm (8 to 16 m), 15.6 mm (16 to 32 m). A gap smaller than the grid at the place of the plate comes out as 0 or as one step, depending on where the wall falls on the grid. `[measured]`
  - The generators asked for 12 mm. Measured on the installed models (24 Dec 2026): 7.8 to 23.4 mm on most buildings, but **0 mm on half the chain area of `citadelle_t1`**: its two faces at x = +16.906 and x = -18.906 m are beyond 16 m, where the grid is 15.6 mm, and all their plates are coplanar with the stone; its faces at z = +-15.766 m keep 15.6 mm. This is the tower the author pointed at on 18 Dec ("trop superposées / incrusté au mur ?"). `[measured]`
  - **Gap to ask for:** two grid steps at the place of the plate, so that rounding cannot cancel the gap: 15.6 mm for a plate less than 16 m from the model origin (four steps of 3.9 mm, or two of 7.8 mm), 31.2 mm between 16 and 32 m `[working rule]`; or keep the chain faces within 16 m of the origin; The extra precision the add-on can write (a scale stored in the fourth half float) is not an option for Attila: the add-on's own source notes that a model written that way came out scrambled in Attila and that CA's files before version 8 store the coordinates as they are `[doc]`.
  - **Repairing a compiled model without rebuilding it:** `scripts/checks/chain_push.py <out_dir> <file.rigid_model_v2>` writes a copy in which each planar group of plates is moved along its normal by whole grid steps until it is two steps off the stone, at every LOD; the corner vertices of the neighbouring face follow, so the two plates of a corner still meet. Every other mesh is written back byte for byte. At LOD 3 and 4 it clears what stands within 5 cm of the wall and does not go around real overhangs (string courses, corbels).
  - **At LOD 3 and 4 the simplified stone must not pass through the plates.** Measured: stone in front of the plate on 17.9 % of the chain area of `citadelle_t3`, 14.7 % of `citadelle_p1`, 9.7 % of `citadelle_t1`, 6.9 % of `gatehouse`, 2.8 % of `gate_damascus`; none on the four kit towers, `t2`, `t4_minaret`, `t6`, `m12`, `gateway`, `gate_elbow`, `external_corner_terreplein`. `[measured]` Simplify the stone with its corner edges locked, or move the plates with the stone.
  - Check every LOD of every piece with `scripts/checks/chain_offset.py` (it fails when any plate area is coplanar with the stone or behind it). Figures: `fort-asset/references/findings-december-2026.md`, section 17.
- **On the main outer corners of every tower-like body**: kit towers, gate towers, gatehouse, gateway block, citadel towers. From above the string course to under the brackets.
- Not on wall ends, door jambs, buttresses or re-entrant corners.
- At a corner hidden by a brattice or an extension, the chain stops under it or starts above it.
- The chain receives the dirt of the wall it covers (`chaine_sale.py` copies the wall's mask UV), otherwise it reads as a clean strip on a dirty wall.
- Known issue: in the current atlas the chain band has the same mean tint as the tower stone, so chains read poorly from afar. Contrast is a texture decision for the author.

## Rules learnt from 16 to 18 December 2026

- **Corner chains use the stone atlas, band P9**, and not a separate `corners_atlas` (author, 29 Nov, repeated 16 Dec). The courses of the chain and of the tower stone share the same heights (18 courses of 0.50 to 0.62 m on 10.08 m) `[working rule]`. `retarget_textures.py` sends the old names there.
- **The compiled stone diffuse is DXT1 with a 1-bit alpha; its transparent texels decode as black whatever colour the `.tga` stored, and the stone material shows that black** (file blocks read on 24 Dec 2026, `fort-asset/references/findings-december-2026.md`, section 16; the earlier wording "compiled without its alpha" was wrong; that the material does not test the alpha is a deduction from the black seen in TEd). The transparent gaps between chain blocks come out black. 73 % of the band was transparent with a black colour when this was first measured; 1 718 m² of LOD 0 stone faces fell on those gaps. On the installed atlas of 24 Dec, 47.3 % of band P9 is transparent and black, the chain meshes read 0 % of it, and the arrow slits read it on purpose.
  - Fill every transparent texel of the band with real masonry, copied from 1 280 rows higher, in the diffuse, normal, gloss and specular maps. Keep the alpha. Measured on 24 Dec 2026: this fill exists only in the `.tga` of 18 December (`working_models/Textures/a_traiter/corrige_pour_bob`); it was never compiled, the three compiled diffuse files still hold black there, and with the alpha kept at 0 a compile of the same kind would give black again (the colour under a transparent texel is discarded). It is the second measure, the cut block by block, that removed the black from the chains: the chain meshes read 0 % of transparent texels on the installed atlas. The arrow slits need one transparent texel of this band to stay as it is (`openings.md`).
  - Cut the chain overlays block by block in UV space (`chaines_rmv2.py`: 36 opaque blocks read in the alpha of the `.tga`, with a 2 px margin). Then nothing depends on the alpha.
- **Foundations and batters (`FOND_PIED`).** "Fond" faces (zone P8, useful height 4.96 m) are sliced every 4.96 m, measured vertically on the straight part, then **along the slope** on a battered part, with V following that length. Without it, 18 m of foundation was squeezed onto 4.96 m of texture. Check: UV area / 3D area = 1.00.
  - **Do not use the "fond" zone on a visible vertical face:** it follows the slope and stripes it. Straight plinths and batters above ground are in wall stone (`courtine`).
- **Cut faces of broken door leaves get zone V4** (`v4_faces_coupees.py`): u 0.5 to 1, file v 0.9453 to 1 (file v = 1 - Blender v), 113.8 px/m along the cut. A cut face is a face whose UVs do not fit its geometry, unless the same UV triangle already exists on the intact leaves. **Run it again after any rebuild of a `piece02`.**
- **Floor gloss.** Round spots above 200 (up to 255) on 6 % of the floor gloss map looked like black stains on the platforms. Above 160, the excess was divided by 5. Probable cause, not verified in game.
- **Floor specular:** median 127, against 37 in vanilla. Not changed.
