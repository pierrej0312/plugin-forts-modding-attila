# Findings of 22 to 30 November 2026 (first weeks of the kit)

This file holds the facts, vanilla measurements, method lessons and standing decisions of the first weeks of work on the MK1212 Jerusalem kit: vanilla file formats, the first walls, the gateway, the Damascus gate, the gatehouse, the first towers, the citadel in plain volumes, the first destruction and texture tooling. It comes from the re-reading of the working conversation of 22 to 30 November 2026. What concerns the campaign map and the tiles is in `skills/fort-siege-map/references/campaign-tile.md`. **Nothing in it was tested in game: only a line tagged `[in game]` would have been seen by the author in a battle, and there is none.** The layouts, counts and states of that period were replaced later and are left out; a line that gives the state of an asset says "as of <date>": check the current files. Evidence tags: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render (in this period: renders only); `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[doc]` read in a guide or a tool's documentation, not tried by us; `[web]` historical or web research; `[hypothesis]` deduction not proven; `[author's decision]`; `[working rule]` a choice of the assistant that the author did not state; `[open]` not settled.

## 1. Vanilla fort families

- Pieces with a tech file, per family: `sassanid_fort` 35, `eastern_fort` 33, `roman_fort` 19, `barbarian_fort` 15, `western_fort` 14 (small walls only), `egyptian_fort` 8, `persian_fort` 6 (with round towers), `greek_fort` 4. `[measured]`
- A complete 15 m family holds: straight, internal and external corner, angled joiners, stepped up and down with bastion, `straight_with_doors_a`, solid squared bastion, `tower_b` corner, `tower_c` straight, end towers left and right, `gateway_e`, bridging columns. `[measured]`
- The 8 m version adds: curves of 20 m and 60 m radius, curved bastion, kink left and right, step up and down, endcaps. `[measured]`
- `eastern_fort` exists in a 15 m and an 8 m version: it is the reference family for the crusader kit. `[working rule]`
- Frames differ between families: `barbarian_fort_straight` (8 m) runs from x 0 to 20, outside on -z, ground at y 0, mesh buried to y -2; the 15 m walls are centred, x -10 to 10; the Gondor walls of The Dawnless Days run from x -10.5 to 10.5. `[doc]`
- On stepped pieces the steps are only visual: the surface units walk on is a slope. `[doc]`
- Vanilla walls (read on the `eastern_fort` corners and joiners) turn only by 45 or 90 degrees, always inside a piece, each walkway end squared to the wall that arrives there. Corner pieces have their origin on one end (x 0), not in the centre. Any other angle has no vanilla precedent. `[measured]`
- Slopes: vanilla ramps climb at 27 degrees and stepped bastions at 40. `[measured]`
- A 15 m climb in one flight over 13 m would be 49 degrees, judged too steep: two flights with a landing. "Too steep above 40" is not a proven limit (`global_ground_large_ramp` has 47.3 degrees). `[working rule]`

## 2. The vanilla 15 m wall, `eastern_fort_straight`

- Frame: x -10 to 10. Hard outline and no-go from z -2.0 (outer face) to 10.5. Walkway at y 15.0, z 0.5 to 9.0, so 8.5 m wide. End pieces x 8 to 10 and -10 to -8. Top of the parapet at y 16.8. Collision z -2 to 9.5. `ground_ad` at z 5.0. `[measured]`
- Intact state: 4 platforms, 11 `action_vfx_fire_smoke_small_loop` nodes. `[measured]`
- EF lines of the intact state: 55 on `piece01` and 4 on each end piece. Action 3 (Overflow) 38 lines, actions 18 to 21 (crenels) 4 each, action 0 (LowWall) 1. `[measured]`
- Position of these rows: crenel lines at z 1.5, one per metre, actions in the cycle 19 / 18 / 21 / 20; Overflow at z 2.5 and 3.5, lines 0.5 m long, one every metre; two Overflow rows at z 6.5 and 7.5; one long LowWall line at z 8.5, on the inner edge. The outer rows look outwards, the inner ones towards the court. `[measured]`
- The rows at z 6.5 and 7.5 are described once as lines of 0.5 m every metre and once as continuous lines: see the vanilla file before copying them. `[open]`
- Lines whose ends fall off the platform at an oblique cut are dropped. `[working rule]`
- Damaged state: 5 platforms, 62 EF lines (21 of action 0, 41 of action 3), 1 `soft` element. The end pieces have no EF line once broken. `[measured]`
- Destroyed state: 24 rubble platforms, y -2 to 3.5, and 2 references (the bridging columns). `[measured]`
- In the damaged state only the front strip falls: the parapet and the front of the walkway become rubble that can be walked, 1 to 11 m in front of the wall. The back of the walkway (z 3 to 9) stays. The breach of the destroyed state is a rubble ramp about 3 m high. `[measured]`
- Region zones, file `eastern_fort_straight_zone_tech.xml`: `region_zone01` x +-11.5, z 0 to 6.0; `region_zone02` z 6.2 to 9.3; `go_regions` and `no_go_regions` empty. The bands run 1.5 m past each end of the 20 m piece. Their role was not stated. `[measured]`
- `eastern_fort_straight_with_doors_a`: the pipes start on the ground at z 13 on the city side and end on the walkway at y 15, z 6 to 8. The hard outline is widened to z 12 between x -5.8 and 5.8; the two ends of the piece stay those of the straight wall. `[measured]`
- `eastern_display_const_wall_left` and `_right` link the 15 m walkway to the ground on foot: ground platforms `[0,1,0]` that start on the walkway of `eastern_fort` (y 15, z 0.6 to 8.1) and go down to y -2.6 in slopes of 20 to 34 degrees, with no pipe. Whether the game uses these "display" buildings in a playable siege was not checked, and their hard outline was not described. `[measured]`
- The earth bank of the vanilla 8 m walls is climbed on foot from the ground: seen in game by the authors of WCE, not by the author. `[doc]`
- The game's siege towers are made for 15 m walls (assets `siege_tower_15m_*`). `[measured]`
- That is the reason for keeping the kit walkway at 15 m. `[hypothesis]`

## 3. The vanilla gates

- The three 15 m gates (`eastern_fort_gateway_e`, `roman_fort_gateway_e`, `sassanid_fort_gateway_e`) have the same pieces and the same logical dimensions: 20 m wide like the straight wall, passage 9.0 x 8.5 m, walkway at 15 m, an oil piece. `[measured]`
- The gates of the low walls (`eastern_fort_small_wall_gateway_a`, `sassanid_fort_small_wall_gateway_a`, `western_fort_small_wall_gateway_a`, `barbarian_fort_gateway_a`) are 40 m wide, passage 9.3 x 5.4 m, walkway at 8 m; only the western and barbarian ones have the oil piece. `[measured]`
- Pieces of `eastern_fort_gateway_e`: `piece01` masonry; `piece02` leaves; `piece03` and `piece04` the walkway ends (they are `piece02` and `piece03` on a wall); `piece05` the oil box. `[measured]`
- `piece01` has 2 states, two type-5 outlines (x -10 to -4.5 and 4.5 to 10, running to z 12.2 on the city side), `ground_ad` at z 1.75, 4 platforms at 15 m, 55 EF lines like the straight wall, 4 `torch_sconce` references and 3 effects. `[measured]`
- There is no pipe at all in a vanilla gate: units do not reach the walkway through it. Towers and `_with_doors_a` walls do that. `[measured]`
- In the broken state the "closed" collision of the gate takes the shape of the "open" one, so a broken gate is a free passage. `[measured]`
- The ground outlines continue on each side of the passage on the city side: x 4.5 to 5.25, up to z 12.15, about 2.5 m beyond the wall. The model has masonry at the same place (x 4.5 to about 5.8, up to z 12.4, 11.6 m high). `[measured]`
- Do not remove or shrink that masonry while keeping the vanilla logic: units would bump into invisible walls. `[hypothesis]`
- Oil: `piece05` has a collision named `..._collision3d_boiling_oil`, a box overhanging the gate (x +-6.4, y 9.8 to 14.4, z -0.3 to 2). The game data has a key `settlement_boiling_oil_enabled`, a projectile `boiling_oil` and rules `boiling_oil_flow_duration` and `boiling_oil_flow_distance_multiplier`. `[measured]`
- That the engine finds this piece by its name and pours oil from it is a supposition. Our gateway puts a stone brattice on `piece05` and keeps the vanilla collision, which stands further back than the brattice. `[hypothesis]`
- `piece05` has no `_anim` file in vanilla: a check that asks for one clip per piece reports a false defect. `[measured]`
- No vanilla piece is known that is a gate passage without leaves (stated without a listed survey). `[hypothesis]`

### What can be changed on a gate (judgement of the assistant on 28 November 2026, not tested)

- Low risk: the look of the masonry in the same envelope; the look of the leaves with 2 bones and the same states; a brattice in place of the oil box with the same collision name; the number of torches; an arch that only LOOKS higher than 8.5 m. `[hypothesis]`
- To test first: another opening clip; a portcullis (no vanilla gate has one, and an "ajar" collision that rises was never seen); pipes inside a gate. `[hypothesis]`
- High risk: a passage other than 9 m (outlines, collisions, ram docking line and siege AI must change together); a gate tower in one building; a bent entrance. `[hypothesis]`
- Probably breaks the gate: removing `piece02`, or renaming `gate_closed`, `gate_ajar` or the type-19 outlines. `[hypothesis]`
- Two options for a passage without leaves: declare the building as a wall with a passage on the ground, or keep the gate logic with invisible leaves that are always open (fallback, never tried) `[hypothesis]`. The first one has worked since: the tunnel of the massif, declared in a wall category, is walked since 22 December `[in game]`. Whether the game accepts a building of category `gate` without a leaves piece is still `[open]`.

## 4. The vanilla towers

- In `roman_fort_tower_c_straight_with_extension` and its Sassanid equivalent the tower stands at the front and the walkway passes BEHIND it in the open: platforms at y 15 from z 5.55 to 9, a strip of 3.45 m. Nothing above 15 m is playable, although the boxes rise to 25.9 m and 30.8 m. `[measured]`
- `eastern_fort_tower_c` has eight arrow emitters at 21.1 m, 4.8 m under the top, in the intact state only. Its table category is `fort_tower`, its `gun_type` `att_tower_stone`. `[measured]`
- One flag marker per tech file. On `eastern_fort_tower_c_straight_with_extension` it is at the top (0 ; 27.2 ; -0.35); on walls near the outer face at 18 m. Its role is not documented. `[measured]`
- Our generator places the flag at the centre of the tower, 1.3 m above the top. `[working rule]`

## 5. Tech file, db rows and formats

- Collision face in a `.cs2.parsed` of version 13: 81 bytes = i32 index, u8 0, 3 x u32 vertices, 3 edges x (u32 vertex 1, u32 vertex 2, i32 face, i32 edge number 0 / 1 / 2, i32 neighbouring face or -1), i32 0. Normals point outwards, (b - a) x (c - a) in the game frame. Read on `eastern_fort_straight` and `eastern_fort_gateway_e`. `[measured]`
- The Attila Toolkit's specification of `.cs2.parsed` has errors: it says 77 bytes for that face while its own table adds up to 81; there is no `hit_points_threshold` in a state; a reserved u32 stands before `file_refs` and another after the EF lines; the effects come in the order vfx, vfx2, attachments, attachments 2. `[measured]`
- Vanilla platforms are convex polygons wound clockwise seen from above (signed area in (x, z) negative). `[measured]`
- Cut a non-convex floor into convex parts, and add a vertex wherever a neighbour has one. `[working rule]`
- `cs2rw.py` does not reproduce every vanilla tech byte for byte; one file it cannot read is `giant_ballista` (version 8). Do not rewrite a vanilla tech without the read-back. `[measured]`
- `battlefield_buildings`, row of `eastern_fort_straight`: `fort_wall`, `hit_points` 1250, `ignition_threshold` 1250, `can_burn` 0, `burn_rate` 1, `collision_3d` 1, `destruct_thresholds` 0.8, `audio_material` stone, `fortwall_penetration_chance` 0. `[measured]`
- `battlefield_buildings`, row of the vanilla gate: category `gate`, `hit_points` 1250, `ignition_threshold` 1250, `can_burn` 0, `burn_rate` 10, `destruct_thresholds` EMPTY, stone. `[measured]`
- The column `visible_in_public_ted` of `battlefield_buildings` exists; it must be 1 for the building to appear in the list of the editor. `[hypothesis]`
- Docking lines by type of vanilla piece: one along the outer face of a straight wall, a polyline of short lines on a curve, none on stepped (level change) pieces. `[doc]`
- Docking lines of the gates: each of the 10 vanilla gateways has TWO, `DockingLine_piece01_destruct01_line01` and `DockingLine_piece01_destruct02_line01`, with the same values, (0.126 ; 0.5) -> (-0.126 ; 0.5), direction (0 ; -1), 0.252 m long. On `eastern_fort_gateway_e` every piece (01 to 05) has two states, so this is one line per state of `piece01`. Our four gates have one line and their `piece01` has one state (read on 24 Dec 2026 in the vanilla table, the vanilla tech and the installed tech files). `[measured]` The map loads and a ram breaks our gate with that one line. `[in game]`
- Ladders and siege towers hook onto the docking line (WCE documentation). `[code]`
- The ram hooks onto it too (tutorial of Mr.Jox). `[doc]`
- Signature of a bad joint: with joints shifted by 0.2 to 1.2 units, or turned by about 1 degree, ladders and siege towers dock, but units do not pass from the ladder or tower onto the wall, nor from one piece to the next. Seen in game by the authors of WCE, not by the author. `[doc]`
- The game drops the `EFFECT`, `VOLUMETRIC_EFFECT` and `SOUND_TRIGGER` entries of the `.meta` of a normal, standing piece; only `SOUND_BUILDING` is kept. Torches put there do not burn; the fires of Attila go through `burning_entity*`. Only a binary patch would change that. The `.meta` of a collapse (dust, sounds) is another case and is played. Read by the authors of WCE in the disassembly; they saw in game on 7 November 2026 that the torches do not burn. `[code]`
- When the game skips a destruction state (0 to 2) it plays `destruct01_anim`, then `destruct02_anim`. `[code]`
- First frame of a collapse clip = the intact piece, last frame = the ruins of the next state: an assumption of WCE that agrees with the method of Mr.Jox. `[hypothesis]`
- Most vanilla houses have no collapse (WCE documentation). `[doc]`

### `.anim` files of buildings

- Collapse clip of the vanilla `roman_fort_straight`: 36 blocks for 16 bones, 20 images per second, 10 s (WCE documentation). `[doc]`
- Version 5: u32 5, u32 0, fps f32, skeleton name (`building`), duration f32, bone count, bones (name + parent -1), translation table and rotation table (i32 per bone), translation count, rotation count, frame count, then per frame float3 translations and 4 x int16 quaternions (/ 32767). No static frame. File sizes match exactly. `[measured]`
- Clips of the vanilla wall: 16 pieces in the first fall, 53 in the second, 3 per end piece; 201, 201, 199 and 101 frames at 20 images per second. Vanilla clips therefore do NOT all have the same length. `[measured]`
- Some debris of the second fall end at y -292: they sink under the ground to disappear. `[measured]`

### `.meta` files of a fall

- Version 2: header u32 version, u32 count. Each entry: u16 + name, u32 version, f32 start, f32 end, u16. `[measured]`
- `VOLUMETRIC_EFFECT` = u16 + effect name, then 20 floats, of which numbers 7 to 9 are the centre and 10 to 12 the size of the dust box. Effect: `destruction_vfx_area_dust_light` for the first fall, `destruction_vfx_area_dust_heavy` for the second. `[measured]`
- `SOUND_BUILDING` = u32 sound id, then 4 floats, the first three being the position. `[measured]`
- `*_destructNN.meta` holds one `VOLUMETRIC_EFFECT`; the `_anim.meta` has the same effect plus `SOUND_BUILDING` events (14 and 16 on `piece01`, 3 on the ends). The `destruct01` ones of the end pieces are empty (8 bytes). `[measured]`
- The dust box of the vanilla file fits a 20 m wall: resize it for a wider piece and spread the sounds. The sounds are timed on the vanilla blocks: a copied file is not in step with our fall. `[working rule]`

## 6. The vanilla wall collapse in numbers (`eastern_fort_straight`)

- First fall: the blocks land about 4 m outwards and stay at the foot of the wall. No heap rises; the rubble comes with the damaged state. The 4 m is a horizontal distance taken when a block passes under 3 m. `[measured]`
- Second fall: 53 moving blocks collapse on the spot (mean sideways drift nil); the base of the wall sinks 9.2 m from 2 s on; a mound rises about 3.5 m from the ground in 3.7 s; on the last frame 24 blocks lie on the ground and 16 are buried. `[measured]`
- Damaged state: front face broken down to about 9 m, rubble on the broken top and on the front face too, walkway kept behind at 15 m; 4 walking surfaces on the rubble; 5 fire smoke points. `[measured]`
- Destroyed state: mound 2.4 to 3.2 m high, about 24 m wide and 34 m deep; 24 walking surfaces on the rubble, y -2 to 3.5; 7 fire smoke points. `[measured]`

## 7. LODs of vanilla

- On 22 pieces of `roman_fort_*`, median number of vertices against LOD 1: 0.81 / 0.51 / 0.16 / 0.05 for LOD 2 to 5 (minimum 0.60 / 0.37 / 0.09 / 0.01, maximum 1.0 / 1.0 / 0.91 / 0.27). The last LOD sometimes drops sub-objects (5 meshes to 3). `[measured]`
- On 29 November 2026 automatic edge collapse had already been tried and dropped for the citadel because it broke the silhouettes. The replacement was: merge coplanar faces and remove small detached parts (slits, brackets and imposts first, merlons at the last two levels). The lesson was not written down and was paid for again on 18 December: write a rule the day it is learnt. `[measured]`

## 8. Textures: vanilla formats

- `eastern_fort_stonewall_atlas`: diffuse 2048 x 4096 DXT1; normal 2048 x 4096 DXT5; specular and gloss only 256 x 512 DXT1, dark and nearly uniform, i.e. one eighth of the size of the diffuse. We chose one quarter. `[measured]`
- The shared vanilla dirt mask is 2048 x 512 and its dirt is read in its alpha; the repeated dirt map is 1024 x 1024. The outer face of the wall spans u 0 to 1 over 20 m, about 100 px per metre. `[measured]`
- Vanilla building normal maps are stored R = 255, G = Y, B = 0, A = X. `[measured]`
- They follow the **DirectX** convention: green points to the bottom of the image. Method: the relief rebuilt from the normal map was compared with the dark joints of the diffuse; correlation +0.35 as DirectX, -0.08 as OpenGL, same result on two zones. `[measured]`
- From a commercial PBR set take the `normal_directx` file. Our own `.dds` were not tested in game. `[working rule]`
- A normal map in the OpenGL direction shows its joints in relief instead of hollow. `[hypothesis]`
- The vanilla gloss map uses two channels: R mean 105, G mean 50, B = 0. G is about 0.48 x R (median) without being a plain copy of it; its role is not known. `[measured]`
- The vanilla stone specular map is grey, mean 36 / 255 (stone that shines little). `[measured]`
- From a PBR set: gloss = inverted roughness; the exact curve is not verified. `[hypothesis]`
- DDS header of the vanilla maps: flags 0xA1007, caps 0x401008, full mip chain (13 levels for 2048 x 4096), plus the flag 0x80000000 on the normal map only. `[measured]`
- Material 63 has two float parameters, 0 and 1: 2.0 / 4.0 on the stone, 2.0 / 1.0 on the walkway. They equal the size of the diffuse divided by 1024. The documentation of the add-on (`FORMATS.md`) calls them "UV scale X, Y"; their exact role is not verified. `[measured]`
- The same rule was applied to our atlases (wood 1.0 / 1.0). `[working rule]`
- Vanilla dirt mask: the second UV set is a unique unwrap, and each piece has its own cell in a mask shared by several buildings (`greek_forts_together_large_dirtmask`, 2048 x 512; on `eastern_fort_straight` the stone has u 0 to 0.125 and v 0 to 1, the walkway v 0.365 to 0.479). Density 10.7 px per metre. `[measured]`
- The islands fall exactly on the streaks under the crenels, the shadow under the cornice and the grime of the foot: the mask is a bake, black = dirty, white = clean (read from the picture, not from the game). `[measured]`
- Vanilla rubble meshes have no dirt slot. On the same model without `_anim` the second UV runs outside 0..1 (u up to +-281). `[measured]`

### Alpha on vanilla buildings

- Scan of every `_destruct01` model of the packs `models`, `models2` and `models3`: no building uses a decal material (71, 72, 77). `[measured]`
- Alpha mode 1 (int parameter 0) is on 694 sub-meshes of the `_destruct01` models of 976 vanilla buildings (count of 29 November 2026); the count of 28 November, by material, gave 635 of material 68, 23 of material 63 and 20 of material 64. Material 68 is by far the usual carrier. `[measured]`
- The real cut-outs (ivy, plants, `western_alpha`, `sassanid_domestic_alpha`, `egyptian_domestic_alpha`) are DXT1 with 1-bit transparency, 56 to 64 % of transparent blocks, mostly on material 68. `[measured]`
- Mode 1 is also set on opaque stone atlases of `greek_fort_*` with material 63, without effect. The walls of `eastern_fort` are in mode 0. No vanilla model combines material 63, mode 1 and texels that are really transparent. `[measured]`
- Give transparent texels the colour of the nearest stone, never black, and threshold the alpha at 50 % at each mip. This was known on 29 November, was lost, and the black corner chains of 18 December came from black under the transparent texels. `[working rule]` Measured on 24 Dec 2026: this rule cannot work with the DXT1 files as compiled, because a transparent texel decodes as black whatever colour the `.tga` stored (`fort-asset/references/findings-december-2026.md`, section 16); it only helps formats that keep the colour under the alpha. `[measured]`
- Method proposed for impacts, plaster and soot: an overlay sub-mesh 1 to 2 cm in front of the wall, material 68, alpha mode 1, with its own atlas. `[hypothesis]`

## 9. The stone atlas: layout and unwrap

- The author wants a dedicated and well-built stone atlas, laid out from bottom to top so that it fits a cube unwrap, with enough textures and a specular map for variation; and transparent textures for impacts or plaster ("un atlas dédié mais bien contruit (toujours de bas en haut (ça correspond au unwrap cub)) avec assez de textures cquand même (specular pour variation)"; "des impacts ou enduit"). `[author's decision]`
- He wants atlas templates (patterns, layout, exact sizes and zones) before he paints in Photoshop ("je veux des images (patterns, layout) pour pouvoir créer sur photoshop en respectant les dimensions et zones"). `[author's decision]`
- Each band of the stone atlas has an 8 px margin at its top and at its bottom that must not be painted: the converter fills it by repeating the band (fields) or copying the edge (strips), otherwise lines show in the mipmaps. `[working rule]`
- Usable heights: P1 2.40 m, P2 1.12, P3 0.48, P4 0.48, P5 2.40, P6 10.08, P7 15.20, P8 4.96. `[measured]`
- Fields (P5 to P8) tile on four sides; strips (P1 to P4) tile left to right only. `[working rule]`
- Do not paint the shape of the merlons in P1: the geometry makes it. `[working rule]`
- UV 1 reads from left to right as seen from outside, never mirrored: with a mirrored UV the relief of the normal map is lit in the opposite direction. The mirror cannot be seen while only the diffuse exists. `[hypothesis]`
- The kit unwrap clamps the height inside an atlas band. With a clamp of 0.5 px the faces above the band all took its last row of texels, and on the placeholder atlas they looked like a hole. The clamp was set to 4 px; it hides the symptom only, tall towers need a real unwrap. `[measured]`
- Corner chains: the author likes staggered corner stones on the towers, as a transparent overlay, in the RESERVE band at the bottom of the stone atlas ("j'aime bien avoir les pierre en quinquence qui font l'angle des murs comme fortification avec un overlay"). The decision dates from 29 November 2026. `[author's decision]`
- The courses of the chain and of the tower stone share the same heights (18 courses of 0.50 to 0.62 m on 10.08 m), so that the joints meet. `[working rule]`

## 10. Walls: standing decisions and rules

- The template of the kit wall is the vanilla `eastern_fort_straight`: walkway at 15 m and 8.5 m wide ("comme eastern_fort oui"). `[author's decision]`
- **Never trade the 8.5 m walkway for the historical thickness of a wall.** A 2.5 m walkway was refused ("pas assez large pour que les unités se placent et puissent combattre sur les murs"). A thin wall also reads as too high, at the same height. `[author's decision]`
- Wall types asked for: straight with arches; parts with stairs to go up; a plain part with neither. `[author's decision]`
- He prefers real stairs to teleport doors, in two flights with a half-way landing, with stone AND wood as two options. `[author's decision]`
- Variants asked for on the walkway: a plank roof on posts; a stone stair to half height with an arched door and a teleport; both together. The half-height teleport failed in game later (22-23 December, see `tech-elements.md`). `[author's decision]`
- A variant (hoardings, for example) is a separate piece with its timber in the model and the logic of the bare wall. `[author's decision]`
- A new variant keeps ALL the details of the validated model (copings, slits, string course, cornice, gargoyles): the author refused a plainer one ("je trouve qu'on a perdu les détails des géométries originales"). `[author's decision]` Rule drawn from it: a simplification is proposed, never applied without his word. `[working rule]`
- Fine detail goes through the normal map; geometry is spent where the silhouette counts. `[working rule]`
- When there is room, a stair is wider than the 4.0 m minimum ("on peut élargir l'escalier ? on a la place"). `[author's decision]`
- The width he then accepted on tower T6 is 8.5 m, the width of the walkway, so that a formation climbs without narrowing. `[working rule]`
- **Arcaded walls** (kit and citadel alike): wide and few arches, with real wall between them. `[author's decision]`
- Values accepted by the author: opening 5.5 m, about 9 m from arch to arch, never less than 2 m of wall; a 20 m module has 2 arches, 4.5 m of wall between them and 2.25 m at each end, so the spacing stays regular from piece to piece. `[working rule]`
- The wall between two arches uses the curtain stone, not the pier stone (which read as separate panels). An arch cannot exceed about 6.3 m while it springs at 8 m and stays under the slab at 14.2 m. An arch never falls on a bend of the wall. A wall with a stair against it stays solid there. `[working rule]`
- The citadel walls m4, m7, m10 and m3b were to become arcaded walls with their details and merlons kept ("remplace m4, m7, m10, m3b par les remparts avec voutes et garder les détails avec merlons"), as of 29 November 2026; m3b was not found as arcaded: check the current files. `[author's decision]`
- Two surfaces at the same height flicker (seen on renders by the assistant): the top of the masonry is lowered 2 cm under the walkway surface. `[working rule]`

### Foundations

- The foundations go to about the depth of the height of the wall (-18 m, against 16.8 m at the parapet) because the author will dig ditches in the terrain in front of the citadel ("n'oubli pas qu'en fasse on aura des fossé"; "encore plus, quasi l'équivalent de la hauteur"). Decided on the citadel on 29 November 2026, after -12 m was refused; extended to the kit on 18 December. `[author's decision]`
- **Two slopes:** the visible batter keeps its angle; the part under the ground leans less ("fondations en dessous du sol, moins inclinées"). Same rule on walls and towers. `[author's decision]`
- Values accepted on T6: 0.7 m over 2.5 m above the ground, 1.5 m over 18 m below. `[working rule]`
- A battered base is one continuous mitred ring: offset the outline with mitres, one vertex per vertex in the same order. Never one batter per face (holes at each corner), never pairing by nearest vertex (wrong at re-entrant corners). The author wants no break at the corners. `[author's decision]`
- Every face of a block goes to the same depth. One face left at -2 m among faces at -18 m opens the block from below: check the lowest point face by face (a check of the lowest point of the building passes), and look at one render without ground. `[measured]`

## 11. Joints between pieces

- The game imposes no width for a gate and has no anchor point. `[code]`
- For pieces in a straight line with the same rotation, the distance between two centres is width A / 2 + width B / 2 (arithmetic, not a measure). Examples with 20 m walls: a 40 m gate has its neighbours at +-30 and +-50, a 60 m gate at +-40 and +-60; a 30 m gate gives +-25 and +-45 and breaks the 20 m grid. The 40 m gatehouse and the 60 m Damascus gate of that time were cut to their towers on 18 December: use the current widths. `[working rule]`
- A piece must be playable and above all placeable: it sticks to the walls ("ça doit être jouable et surtout plaçable ( se colle aux murs)"). `[author's decision]`
- **Join two pieces on the middle line of the wall, not on the local origin.** In the kit z = 0 is the outer face and the middle line of the 9.4 m thick wall is z = 4.6. A neighbour attached to the origin of the gate is 4.6 m off. Compute every point of a junction in the local frame of the gate. `[measured]`
- The porch of the kit gateway stands about 2.4 m proud of its wall (as of 29 November 2026, check the current files): what meets the gate from outside aims knowingly at the front corner of the porch or at the wall face. `[measured]`
- No break may be visible where a wall meets a gate, even when the bend is inside the wall piece, 3 m from the joint ("toujours le même problème il ne doit pas y avoir de cassures la jointure doit être droite"). Accepted solution: both faces of the gate run on in straight lines, and a solid block further on takes up the change of direction. It is a rule of look for the citadel, not a ban on elbow pieces. `[author's decision]`
- A re-entrant hollow between neighbouring buildings is filled by a solid block level with the walkway ("je ne suis pas fan du creux, ce serait mieux de remplir creux?"). `[author's decision]`
- The kerbs and parapets of the walls that border such a block are removed on that side, so that nothing stands in the middle of the platform. `[working rule]`
- A wall lands whole on ONE face of a tower: its full section (9.4 m) falls on a single face, at least 0.3 m from the corners; otherwise move the axis of the wall or change the tower. `[working rule]`
- Nothing stands in front of the exit of a gate. `[author's decision]`
- At a joint of a kit module that must snap, the geometry (batter, crown and cornice included), the hard outline and the end platform all stop on the joint line, and nothing sticks out. `[working rule]`
- A building whose model starts above the ground of its own frame (the first minaret started at 19 m) stands right only if the building under it is posed on the same ground level. `[hypothesis]`

### How WCE and TEd snap pieces

- WCE Tile tool, "snap to points" on: a piece dragged within 4 m of the end of another snaps to it if both keys contain `_fort_` and each end has a small platform of 2 m along the wall by about 2.5 m across (2.2 to 2.8 accepted), at walkway level, on the outer side, in a piece other than `piece01`. `[WCE]`
- The joint is the side of that platform furthest from the body. The dragged piece turns to face the other, outer faces on the same side, walkway heights aligned. Without such ends WCE uses the x extent of the building. Neither the geometry nor the hard outline is used (`wce_tile_editor/src/tile_document/walls.rs`, `snap_piece`; `wce_walls/src/logic.rs`, `ends`). `[WCE]`
- Replayed on our files, 1 014 pairs of the kit fall exactly; never tried in WCE itself. `[measured]`
- WCE's procedural walls draw a wall between two buildings placed by hand from a base piece (curves, mitred corners, sloped steps, welded platforms, EF lines, collision, stairs) and check it with `wall_tech_check` (gaps, stacked platforms, lines off their platform). `[doc]`
- They attach with a magnet at 8 m and an attachment at 0.5 m. The end used is the x extent of the platforms of the intact state, or the bounding box when the two differ by more than 0.5 m. Only keys that contain `_fort_` and do not start with `wce_` serve as anchors. `[WCE]`
- The generated wall starts from a list of vanilla bases hard-coded in WCE: our kit cannot be the wall drawn without changing WCE, and WCE is not to be touched ("il ne faut pas toucher à wce"). Walls are therefore placed by typed coordinates. `[author's decision]`
- The author wants the pieces to stick to each other in TEd when dragged, like `fort_straight`. `[author's decision]`
- `TEd.AssemblyKit.exe` only holds generic snap modes (`SF_SNAP_TO_GRID`, `ANGLE`, `EDGES`, `VERTICES`, `snap_facing`), no text such as joint, attach or socket; `snap_mode` is empty in `Ted.xml`. On five `eastern_fort` pieces the visible geometry, `hard01` and the end platforms all stop on the same line (straight x +-10; corners x 0 and z 20), so vanilla cannot tell which one TEd uses. `[measured]`

## 12. Gates of the kit

- The standard gateway follows the style of the Jaffa gate. Special gates (Damascus) are separate pieces. `[author's decision]`
- A gate may be higher than the walls ("ce type de gateway m'intéresse (plus haut que les murs)"). `[author's decision]`
- The aim of measuring vanilla gates first is also to find where we can differ without breaking the game ("voir là où on peut faire differement sans casser le jeu"). `[author's decision]`
- **Gates inside the enclosure have no leaves** (p1 and p2 of the citadel): according to the author the AI does not know how to break a gate that stands inside the enclosure ("des gateway sans porte (IA ne sais pas casser porte interieur enceinte)"). He gives it as known; no test is described. `[author's decision]`
- City side of the gateway: the two return walls are 11.6 m high and joined by a segmental arch (springing 8.5 m, rise 1.6 m), as of 28 November 2026; check the current files. `[working rule]`
- A gate passage is vaulted over its whole depth; nothing of the inside of the building may show ("il faut un plafond en arche, arcade sur toute la profondeur"). `[author's decision]`
- A string course or band never crosses an arch: it stops at the edge of the archivolt. `[author's decision]`
- The gatehouse tower protrudes in front of the wall and behind it, the walkway crosses it in a vaulted passage, and its rear is as detailed as its front. `[author's decision]`
- Damascus gate: the two towers stand well in front of the wall; the machicolation is on the corner that faces the gate and covers two faces of the tower; it is at the same height as the one above the gate. `[author's decision]`
- A teleport door is open and followed by a corridor, at the bottom and at the top, so that units appear inside the tower and the player does not see them pop; the ground entries are on each side of the gate ("pour ne pas voir le pop des unités"). The dead-end shape of these corridors was refused later: the reason stays, not the shape. `[author's decision]`

## 13. Towers and brattices

- Tower of the city wall: it covers the whole thickness of the wall, protrudes in front and behind, and the walkway goes through it by a vaulted passage. The vanilla layout, half tower and half open walkway, is not wanted ("moi je préfère tour qui pend entiereté épaisseur mur avec passage vouté pour laisser unités aller de l'autre coté, traverser tour et tour dépasse devant et derriere l'épaisseur du mur"). `[author's decision]`
- Towers of the citadel, as of 29 November 2026 (check the current files): complete towers, not cut into a landing and a terrace, one storey higher (T2) or two (T1), no stair to the top, crossed by ONE vaulted passage at walkway level with no crossing nor side corridor inside ("pas de croisements dans la tour"). `[author's decision]`
- A corner tower may be a plain tower that only shoots, its top not reachable, with the walkway passing behind it ("ça peut être une simple tour qui tire des fleches", said of T3; T4 "pas obligé d'accéder au sommet"), as of 29 November 2026. Whether the rebuilt towers kept this is to check. `[author's decision]`
- Values then chosen by the assistant: storey 5 m; passage 5 m wide, springing 3.5 m above the walkway. `[working rule]`
- Tops of t2, t3 and t4, as of 29 November 2026: a court open to the inside, whose walls are arcaded on the inside, with the wall on the side of the enclosure removed ("une sorte de cour où les mur du sommet de la tour sont voutés à l'interieur et le mur côté interieur de l'enceinte est enlevé"). t2: floor 25 m, wall tops 30 m; t3 and t4: floor 19 m, tops 24 m. Since 6 December the court of t2 is decor only (`cit_t2.py`). `[author's decision]`
- The bastion (m6a, m6b, m6c) is one solid block with its top at 15 m, meant to take units and defensive artillery, as of 29 November 2026 (check the current files). Whether Attila lets artillery stand there is not known. `[author's decision]`
- m12 is one solid block that joins m1 and whose end is hexagonal; there is no separate hexagonal tower (as of 29 November 2026, check the current files). `[author's decision]`
- **A brattice on a corner is aligned with the two faces and wraps the corner**, its back buried in the masonry; never a box set diagonally, whose back shows. `[author's decision]`
- A brattice stays thin: 1.6 m of projection was refused, 0.8 m accepted. `[author's decision]`
- **A brattice grows downwards:** to make it taller keep its top fixed under the terrace and lower its bottom ("plus on aggrandit plus on les descend"). Accepted on T6: 3.0 m high, top 0.7 m under the terrace; corbels and slits follow. `[author's decision]`
- Brattices stand on the corners AND in the middle of the outer faces, at the same height. `[author's decision]`
- No brattice in the middle of a face when an arriving wall covers that middle. `[working rule]`

## 14. The citadel as a whole

- The citadel is a set of separate fort buildings, each with its own key, health and states: with one single model one could not break just one part ("si un seul model en jeu alors on ne peut pas casse juste une tour"). Keys approved on 29 November 2026: `jerusalem_citadel_fort_<part>`. Towers became indestructible later; the reason still holds for the walls. `[author's decision]`
- The citadel may be simplified ("elle peut être simplifiée"). `[author's decision]`
- It is wanted in its present state (Mamluk 1310, Ottoman 1537-1541), with the minaret as a separate optional piece (decision of 28-29 November 2026). `[author's decision]` The installed kit has a single building `t4_minaret` `[measured]`: whether the minaret can still be left out is `[open]`.
- Look accepted for the minaret: square base, wide shaft, thinner upper part, dome, no balcony, centred on T4. Its dimensions are not sourced. `[author's decision]`
- Game walls are 9.4 m thick with their batter, against about 3 m in reality (estimate without a source): at true scale the two walls that arrive on a small tower cover its whole faces. The plan of the citadel mock-up was enlarged 1.35 times for that reason (about 150 x 190 m instead of 110 x 140 m), as of 28-29 November 2026. `[working rule]` The author was asked about this scale in every reply for a while and never answered: tacitly followed, not approved. `[open]`
- Legend of the author's plan: red = tower, blue = wall, violet = impassable ("impraticable (mur avec rempart niveau sol)"), orange = gate, green = stairs. `[author's decision]`

## 15. Destruction

- A kit piece keeps its own look in every state: each wall type has its own damaged and destroyed states and clips, on the model of the vanilla behaviour (the top falls, a heap rises from the ground, dust, and a hump that units have to climb over: "une sorte de bosse que les unités devront enjamber"). A variant never turns into the plain vanilla wall when it is hit. `[author's decision]`
- Check that goes with it: no state file of ours is identical to a vanilla file (compare file fingerprints). `[measured]`
- After a change of shape everything that depends on it is made again, animations included ("il faudra de nouveau tout regénérer y compris animation de destruction"). `[author's decision]`

## 16. Making and checking models

- The author's Blender is 4.3. Since Blender 5.0 the file header is new (`BLENDER17-01v0503`) and 4.3 crashes on opening. Blender 4.5 LTS reads the new format and writes the old one: re-save in 4.5, then in 4.3. Set the render engine to `BLENDER_EEVEE_NEXT` (the 5.x name does not exist in 4.x). Check: the first bytes of the file read `BLENDER-v403`. 19 files were converted this way, 1 775 objects identical. `[measured]`
- `recalc_face_normals` turns the open surfaces of a passage (vault, lunette, walls) towards the masonry: invisible from inside, so one sees through them. The generator imposes the direction of such faces, and each is checked on the exported file. `[measured]`
- A bay cut out of a pier block runs 5 cm past both faces. Bays that ended within a few millionths of a metre of the face became closed holes and the front face covered the arches. The script stops when a hole is left. `[measured]`
- A 2D polygon difference (shapely: tower footprint minus stair) can leave a there-and-back edge, a spike; a parapet generated along the outline then crosses the opening. Remove 180 degree returns and double points from every polygon before generating parapets, kerbs, batters or platforms, and test that none is left. `[measured]`
- Review renders show ALL the pieces of a building, and three modules end to end. The parapet of `piece01` stops 2 m before each end; the last 2 m are `piece02` and `piece03` with their own parapet, so a preview of `piece01` alone looks like a defect. `[measured]`
- Before the second fix of the same joint, draw the plan view with the axes: four fixes in a row (29 November) treated the symptom, and the cause was found only on that drawing. `[working rule]`
- Cell Fracture is no longer shipped with Blender since 4.2: do not count on it (asserted, no source given). `[hypothesis]`
- The rmv2 add-on lost 69 of 1 773 triangles of one sub-mesh of the vanilla `piece01_destruct02` on import then export; "probably degenerate", not checked. `[measured]`
- A logic test may copy `destruct01` into `destruct02`, in model and in tech: the wall then does not collapse. Never played. `[hypothesis]`

## 17. Tools and the older 3ds Max way

- The rmv2 Blender add-on writes `.rigid_model_v2` (with LODs and pieces tied to bones) and `.anim`. It writes neither `_tech.cs2.parsed` nor `.cs2`. The add-on that would (`total_war_cs2_addon`) is quoted by the Toolkit and WCE docs and was not found. The kit writes its tech with `cs2rw.py`. `[measured]`
- WCE is used from its compiled folder (`wce.exe` in `wce-0.0.2-nightly.20261108-windows-x64`), copied out of `Program Files`, with the RPFM schemas installed (Help > Update Manager). The README of the source code (cargo) is not needed. `[measured]`
- The author's `empire.retail.dll` has the PE timestamp 0x69CE1786 (Steam 1.6.0), the build described by `attila_engine_map.md` and by the Toolkit notes: their addresses apply on his PC. The GOG version differs and a game update would break them. More than half of the ~8 270 names of that map rest on one clue only. `[measured]`
- The author's own chain for one house: district, atlas, concept art, modules, Blender (1 to 2 days), unwrap, LODs, FBX, 3ds Max 2014 (destruction, names, shader), CS2, BOB, pack folder and db rows, TEd. What takes him most time is imagining the districts ("ce qui me prend le plus de temps c'est imaginer les quartiers que je cible"). `[author's decision]`
- Movie pack for TEd, mod pack for the game (Mr.Jox): to see an asset in TEd, a separate pack of type movie that holds ONLY the db tables; for the game, all the files in a pack of type mod; remove the movie pack afterwards, because it crashes the launcher. WCE's documentation confirms that a movie pack of buildings left in `data` causes crashes at launch. `[doc]`
- Object names of a 3ds Max scene (Mr.Jox 2017): `pieceNN_destructNN_lodNN`; `_collision3d` (options `_gate_ajar`, `_gate_closed`); `building_pieceNN_destructNN_anim`, the SAME name for all the fragments of a piece; `_file:<name>`; `_hardNN`; `_ground_ad`; `_platformNN`; `_platform_ground`; `EFline_piece.._destruct.._lineNN`; `DockingLine_...`; `region_zoneNN`; `_pipe_wall_doorNN`; `_arrow_emitterNN`; `flag` (one per asset). `[doc]`
- In that chain: EF lines have unique ids per state, and one bad line makes the conversion fail; there is no docking line at the last state; `rigid_material` = `ship_ambientmap`. `[doc]`
- Each Max object carries an Attribute Holder with 20 attributes: `metadata_versionNO`, `rigid_TYPE`, `class_TYPE` (DISPLAY or TECH), `piece_INFO`, `destruct_ID`, `graphics_OPTION`, `class_rigidINFO`, `assigned_object`, `rigid_OBJECT` and 11 booleans. `[doc]`
- The 2015 tutorial of Mr.Jox is obsolete by its author's own words; Krn3ll's wall guide is for Rome 1 and does not apply. `[doc]`

### Animated flags and cloth

- The author wants animated flags on his buildings ("j'aurais aimé faire aussi des drapeaux animés sur mes batiments"). `[author's decision]`
- The model format has simulated cloth (a simulation mesh, material 60, that drives a displayed mesh, material 58; seen on ship sails) and per-vertex wind (material 29). `[measured]`
- Every building model of the installed packs whose name contains banner, flag, cloth or sail is static (material 64 or 68, 17 vertices for the vanilla banners): no cloth, no wind, no animation. `[measured]`
- The Assembly Kit holds CA's source scenes of simulated sails: `raw_data\art\battle\naval\models\ships\attila_dromon_large` (`dromon_sails_assembly_kit.max`, `sails_dromon_large_*.CS2`, objects `sim_...`, `display_...`, `rope_mesh_...`, `sphere_collider_...`). `[measured]`
- So cloth does go through CS2 and BOB for ships. Nothing read says that it works on a BUILDING. `[hypothesis]`
- Fallbacks named for a flag: the wind material of the vegetation, or a `_looped_anim`. `[hypothesis]`

## 18. History behind the designs

- City wall of a crusader town (Boas 2001): rubble faces roughly squared, 2.5 to 3.25 m thick; forewall about 9.5 m in front, about 3 m thick; ditch 14 to 19 m wide, at least 7 m deep; square towers with arrow slits, 14 to 35 m; most gates with a bent entrance. No merlon, crenel, machicolation or hoarding is mentioned. `[web]`
- So the shape of merlons and crenels in the kit is a game choice. `[hypothesis]`
- Wall of Jerusalem in 1212: the excavated Ayyubid tower measures 23 x 23 m, with a central pillar, four cross-vaulted bays, 5 to 6 embrasures in three of its four walls, and stones with drafted margins and bosses; the medieval curtain near Zion Gate is 3.25 m thick, against 8.5 m of walkway in the game (read through search extracts only). `[web]`
- Not found: the height of the curtain and the shape of the merlons and parapet in 1212. `[open]`
- Approach kept: the frame of the game, dressed with the Ayyubid look. `[working rule]`
- Continuous machicolations on corbels are Mamluk, so not for 1212; box brattices are attested at the citadel of Damascus (1203-1216). `[web]`
- Citadel of Jerusalem: today's look is mostly Mamluk (rebuilt 1310), and the monumental east gate is Suleiman's. The state of 1212 is little known. `[web]`
- The cylindrical minaret was added between 1635 and 1655 (Wikipedia, "Tower of David"), after the period of the mod: that is why it was planned as an optional piece (it is now part of the building `t4_minaret`, see section 14). `[web]`
- Damascus gate: Ottoman (1537-1538). No published dimension was found for it or for the citadel: the proportions are estimated from photos and from the Roberts lithograph. `[web]`
- Hoardings: no evidence found for the Levant. `[web]`
- How the real tower terraces were reached is not documented: the stairs are a gameplay choice. `[web]`
- The set of *Kingdom of Heaven* is a source of mood, not of history, and is not copied exactly because the mod is public. `[working rule]`

## 19. Working with the author

- Look at EVERYTHING the existing tools can do before proposing a method; no invented solution ("ne m'invente pas encore des solutions foireuses avec un process de merde"). `[author's decision]`
- What interests him in reverse engineering: automating changes, and mods that add features and interesting gameplay. `[author's decision]`
- Research and methods are kept as `.md` files, one per topic, in his `attila modding` folder. `[author's decision]`
- Establish from sources what a piece looked like before building it ("il faut qu'on sache exactement à quoi ça doit ressembler selon ce qu'on peut trouver sur internet"). `[author's decision]`
- A question mark in his message is a question: answer it before building. On "option 2 ?" five variants were built, and he refused their section at the next message. `[working rule]`
- He prefers to decide at once on a reasoned recommendation rather than have two versions built to compare ("oui je préfère trancher tout de suite 3 mètres"; the value itself is now 4.0 m). `[author's decision]`
- He corrects by drawing on the render, and the drawing is the instruction ("je ne comprend pas pourquoi tu ne continue simplement pas comme la ligne verte"). Say in one line what each stroke is taken to mean, apply it as drawn, and report any deviation with its reason. `[working rule]`
- Read the marked area of his picture before naming the element: a "sorte de toit en bois" was built as hoardings. `[working rule]`
- For a stair, ask from where to where it goes before building it. `[working rule]`
- The plan of a real monument is traced over the scaled plan he supplies (scale bar, north), and he corrects the trace before any geometry. A plan drawn from a text description was refused at once. `[working rule]`
- Do not model a real monument from a generic shape: get a picture of the real one first (the minaret took three corrections in a row). `[working rule]`
- For a whole layout: plain volumes first, then tower by tower; logic and packs only once the layout is approved ("ok on ne peut pas plutôt continuer dans les models ?"). The first tech files were thrown away by the layout changes. This concerns a LAYOUT; a delivered piece in plain volumes stays refused. `[author's decision]`
- He checks claims against vanilla himself and expects a measured comparison ("regarde l'animation du rampart vanilla"; "9A CORRESPOND BIEN AU VANILLA ?"). "Done" had been said of walls that still used vanilla states. `[author's decision]`

## 20. Campaign gameplay and scripting (outside the fort kit)

- Wish of the author: western commanderies whose small armies fight INSIDE a besieged city ("pouvoir aider dans un siege et pas renfort en dehors des murs"); crusaders who rest in the castles of the kingdom; conquests handed over to the kingdom. `[author's decision]`
- Garrison units given by a building go through the tables `building_level_armed_citizenry_junctions` and `armed_citizenry_units_to_unit_groups_junctions`. `[measured]`
- This is the way proposed for the commanderies. `[hypothesis]`
- Lua names present in the DLL: `create_force`, `transfer_region_to_faction` (MK1212 uses it to hand over Jerusalem), `force_make_vassal`, `teleport_to`, `join_garrison`, `apply_effect_bundle_to_region`. Not found: `force_grant_military_access`, `force_alliance`, `force_military_alliance`, `grant_unit_to_character`, `add_building_to_settlement`. `[measured]`
- Siege events in the DLL (heuristic extraction): `BattleUnitAttacksWalls`, `BattleUnitUsingWall`, `BattleUnitDestroysBuilding`, `CharacterBesiegesSettlement`. `[measured]`
- Lua pitfalls (Toolkit notes): an unknown event name never fires and says nothing; an argument of the wrong type poisons the event and the game crashes later elsewhere; the game's `string.find` refuses a 4th argument; numbers are 4-byte floats, so integers above 16 777 216 lose precision; only booleans, numbers and strings can be saved; no `pcall` in listeners. `[doc]`
