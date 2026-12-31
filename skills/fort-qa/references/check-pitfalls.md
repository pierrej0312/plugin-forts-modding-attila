# Check pitfalls and known non-defects (Dec 2026)

Read this before writing or trusting a check. Each line cost at least one wasted iteration.

## A check must be able to fail
- Run every new check once on a case known to be bad. "0 unexplained open edges" came from a test that could not fail.
- Say for every figure whether it is measured, seen on a render, or not verified.

## Checks that were wrong
- "Timber fragment = fewer than 12 triangles": intact timbers have 8, 10 or 12 triangles (hidden faces removed). Compare triangle counts of islands with volume against the counts present in the intact model.
- Islands by shared edges: vertices are split at hard edges, so one piece becomes several islands. Group by vertex position. Conversely, touching pieces merge by position: classify long pieces face by face.
- "Floating" by ray to the model only: in the destroyed state the ground is the mound OR the terrain (y = 0). And a rail held at one end does not float by that test: also check unsupported span.
- Back-face percentage of a `_left` bridging column: apply its half turn first, or exterior and city are swapped.
- Animated models store vertices relative to bones: never compare them to a static model without applying the clip.
- Pipes with 8 waypoints: only the last two are exits; waypoints 3 to 6 are hidden inside the mass on purpose.
- A step measured by a vertical ray is meaningless under a kept roof.
- LOD 0 is the collection with the smallest camera distance, never found by name (names are cut at 63 characters).

## Not defects
- The oil box of a gateway (`piece05`) has no fall clip, as in vanilla: a check must not ask for one clip per piece.
- Stone is an open skin underneath (buried part removed); the walkway floor is a separate plane.
- 11 to 24 triangle pieces with walkway texture in damaged states are floor lids welded to fallen blocks.
- Stumps of a parapet left by the break (0.4 to 0.9 m) are intended.
- End pieces meet the main piece with a 0.2 to 0.5 m step at the facing edge.
- Second-collapse blocks rest then sink under ground; the mound rises from frame 0 like vanilla.
- On the sheet of one building alone, large dark or brown faces are the faces glued to a neighbour, hidden once the citadel is assembled. `[measured]`
- The light / dark checkerboard look of towers in large blocks is in the author's stone texture (checked by rendering the diffuse alone). `[measured]`

## Review protocol
- Geometry and animation reviews run on the assembled lot only, read-only, each in a fresh agent given the files and this list.
- After a review, fix, re-measure, then say what was not re-checked. Do not report a defect as fixed on the strength of the fix alone.

## Lessons of the finalisation pass (5 Dec 2026)

- **A float check that only looks under each island is wrong both ways.** The first version reported the walkway mesh as floating (it ignored the stone mesh below) and missed a hoarding roof with 0.25 m of air under it. `scripts/kit2/check_floating.py` tests every mesh island against all the other islands: vertex within 0.12 m, then face overlap within 0.1 m, then nearest surface. Found with it: the hoarding roof resting on nothing (fixed with rafters, a purlin and posts on the merlons) and a strut left "hanging" in the breach, 1.86 m from anything (the wall it hung from is gone in that state).
- **A blocks-in-rubble report is not a float**: an island with the heap surface above its top is buried, not floating. Check which side of the surface it is on before reporting.
- **Emitter check must read every piece.** `controle_tech.py` only loaded the stone of piece01 and reported the three brattice slits of the gateway (its brattice is piece05) as having no recess. Read all pieces.
- **Count slivers on the exported file, not in the bmesh you just edited.** A fix that splits an edge and welds leaves quads; a counter that only looks at triangles reports success (94 -> 8) while the exporter triangulates the quads again (real result 94 -> 57). Always reopen the exported model to measure.
- **Measure vanilla before calling something a defect**: vanilla models have 0 to 8 sliver triangles (none thinner than 3.2 mm); ours had 90 to 170. After `sliver_fix.py` the lot went from 2 340 to 951; what stays are caps stitching aligned vertices of comb-shaped faces, which need a different cut in the builders.
- **"Decor edges coincide with body edges" is not a visible defect by itself**: what flickers is coplanar faces. `check_geometry_defects.py` looks for same-facing faces within 3.5 mm (0 on the tower) and separates that from open edges that exist by design (open-backed decor, stone and walkway split in two meshes). An open END of a decor band that is seen from a walkable or ground position is a defect (three gates, 5 Dec 2026), not a design.
- **A tech file copied from an older shape keeps describing the older shape**: the gateway collision still had the wall parapet behind the forward block and the block top at 16 m. Rebuild the collision from boxes read on the builder's constants, then re-attach every collision face to the nearest vfx anchor (`vfx_att`).
- **Texture retargeting is the last pass on the textures, on the delivery copy, but `chaines_rmv2.py` runs AFTER it** (it does not recognise the chain before and cuts nothing: `refait_corner_terreplein.sh`). (`retarget_textures.py`): the chain reads 'stonewall' / 'walkway' in the template paths while it works. Wood needs a path of its own from the first export (`fort_eastern_walkway_BOIS`), otherwise nothing can tell wood from walkway afterwards. After retargeting, read every file back and list the diffuse texture per mesh.
- **Review LOD 3 and LOD 4 by looking through them.** Triangle counts said nothing: the geometry review cast rays from 25 directions and found 0.5 to 7.7 % of faces seen from behind and holes up to 42 m2 at LOD 3 / LOD 4 on all 31 assets (collapse decimation at 9 % and 1.2 % per open mesh), and 51 models whose LOD 4 is not lighter than LOD 3. A LOD check must measure see-through, not only counts.
- **A tech review must compare the hard outline, bounding boxes and every non-main piece with the model**, not only platforms, lines, emitters and pipes: the gateway kept the vanilla outline, bbox and oil-box piece. Also compare platform adjacency with vanilla (vanilla platforms always share whole edges).
- **Run the review agents before the final renders, and before saying a lot is final**: both reviews of lot v7 came back with blocking findings after the author had been told what was done.

## LODs after the v7 geometry review (5 Dec 2026)

- **Never collapse open meshes one by one.** Stone, walkway and break faces are separate meshes that share borders; collapsed separately the borders tear (holes up to 42 m2 at LOD 3, 1 m2 already at LOD 2). `lods_rmv2.py` now joins the opaque meshes of a model, welds them by position, collapses once and splits back per source mesh.
- **Timber is not collapsed at the far LODs** (open plank sheets crumple: a shelter roof was seen from behind on 3 % of the rays). Same planes merged only; if that is heavier than the LOD before, the LOD before is reused.
- **Ratios found by measuring, not by rule**: at 9 % the Damascus gate reopened (13.8 m2), at 15 % towers showed 0.7 % of faces from behind, at 25 % 0.02 %. A floor of 160 triangles per model at LOD 3 keeps a plain wall whole (vanilla wall: 201, probably the intact state; the damaged state has 372 at LOD 3). LOD 4 is a copy of LOD 3: every lighter LOD 4 tried reopened holes. A really light far LOD (vanilla tower: 130 triangles) needs a model built for it, not a reduction.
- **Planar merging alone does not reduce these models** (a wall is 306 triangles at LOD 0 and 286 after merging): our LOD 0 is already lighter than the vanilla LOD 2 for walls (422 against 504, probably the intact state; the damaged state has 1 430 at LOD 2).
- **The check**: `scripts/checks/lod_see_through.py` (written by the geometry review): rays from 25 directions on the assembled pieces; reports the share of faces seen from behind and the largest see-through area. Compare each LOD with LOD 0 of the same asset: a tunnel or an open shelter is see-through by design. Result on lot v8 at LOD 3: 0.0001 to 0.05 % of faces from behind on the 15 assets; see-through equal to LOD 0.

## Lessons of the v9 reviews (5 Dec)

- **An alpha material is not always an overlay.** `lods_rmv2.py` kept every non-opaque mesh whole at LOD 0 to 2 and dropped it after. The break faces also carry an alpha material: every damaged wall and bridging column was an open shell at LOD 3 and 4 (1 to 4.6 % of faces seen from behind, holes of 23 to 87 m2). Only the corner-chain overlays (`calques` / `corners` in the texture path) are overlays now; break faces go in the joint collapse. After the fix: damaged walls 0.003 to 0.11 %, columns 0.004 to 0.14 %, one column still at 1.2 % (`bridgingcolumn_stairs_door_left`).
- **Run the LOD check on every state**, not only the intact one. The author's check covered 15 intact assets and missed this.
- **Test the delivered animation files, not the generator's memory.** The gate-leaf clip was right on the generator's sheet and in its asserts (both used the matrices in memory), but the delivered model had its vertices in the last pose: the motion applied twice (leaf in the wall, leaf 9 m under ground). Cause: a model made of custom trajectories only was exported with the armature on its last keyed pose. `kit_destruction.export_anim_model` now sets frame 0 before the export, and `scripts/checks/anim_readback.py` re-imports model + clip and compares first and last frame with the two static states (0.001 m and 0.004 m on the three gates).
- **Stitch platforms in every destruction state.** `tech_common.stitch` only did the intact state; T-junctions were left in the damaged state of four walls. It now loops over the states.

## Lessons of the fixes after the v9 reviews (lot v10, 5 Dec)

- **Imported game meshes have their vertices split per face.** Any outline search on a mesh read back from a rigid_model_v2 must follow POSITIONS, not vertex identity. `ferme_coupes` looked for closed edge loops by vertex and found none: no cut timber end was ever capped (holes_fill before it failed for the same reason). Outlines are now followed by position, one per solid (faces grouped by shared edges) and per chain; cuts inside a piece that continues on both sides are left alone. Result: 0 open edge on the cut planes of the damaged hoarding and roof (54 to 210 m before); faces seen from behind 0.009 to 0.011 % (0.053 to 0.060 %).
- **A classification by height can swallow a face of the neighbour.** The top face of the plank wall (y 17.3) was classed with the roof (y >= 17.25) and fell with it, leaving the wall open on top.
- **Importing a generator module can run it.** `citadel_logic` rewrites its test files on import; shared classes are taken from `kit_fort_logic`.
- **A check file left over from an earlier run is a false "done".** A render chain waited on a `.done` file that still existed from the previous run and started on a lot that was being rebuilt. Remove the marker before launching what will write it.
- **Tech, measured on vanilla:** ground torches at y 0.69 (9 of 9 read), gateway torches 0.31 to 0.36 m in front of the wall, pipe ends 1 m outside and 1 m inside the hard outline, inner face of the parapet collision on the platform edge (z 0.5). A walkway cut around a hole is made of polygons that share whole edges (triangles where needed), never a T at the module edge.
- **Joints**: every wall joint needs its own collapse clip and metas (vanilla has them); a joint clip must start on the static joint including what `post_lot` adds to it afterwards (cornice band: 0.15 m off on 6 kit walls of 8 and on the arcaded wall, `narrow` not measured, 5-6 Dec 2026; not re-measured since the falls were simulated).

## Damascus gate, 6 Dec: when a raised firing position has no room, drop it

- Firing steps as wide as the block (14.8 m) left 2.6 m in front of each tunnel mouth: refused. A staircase inside the towers was tried twice (roofed: 2 m door under the crown, "tiny hole"; open to the sky: "ugly") and needed the tunnel narrowed to 4.4 m. The author will not lower the facade (it must look like the real gate).
- Kept: flat court at walkway level, top of the central block not reachable, arrow emitters only at the centre, ground-to-walkway pipes untouched. Ask this question (can units reach it within the 4 m rule without spoiling the look?) BEFORE modelling a raised firing position.

## Arcaded wall, 6 Dec

- Before rebuilding a variant, read what the first generator and the kit tech really say: `straight_arches` and the citadel wall were the same model there, with the tech file of the plain wall (solid collision: units do not enter the arcades).
- Thin arches crumple at the default LOD 3 ratio: 0.28 % of faces seen from behind at 25 %, 0.0004 % at 45 % (`RATIO3=0.45`). Measure LOD 3 of every new shape, do not assume the kit ratio.
- A collapse seen from the city side shows nothing of the first fall (the breach opens on the outer face): render the first sheet from outside, AND a second view from the court for a wall with arcades, otherwise the collapse of the arcades is not seen.
- **`ef_parents.py` tests the MIDDLE of each EF line.** A 0.5 m line of an end piece that overhangs its platform by 0.4 m at a joint is reported as "no platform under it" (`citadelle_m10b`, 4 lines): a false alarm. Author's rule: no platform is added on a shared edge; if anything, the line is moved back and the db list updated.
- **A bridging column has no dirt mask of its own:** it calls its wall's mask. The columns of the kit walls have no tech file either (measured 15 Dec), while those of the ground-level wall have one (their scree platforms, 19 Dec). Checks "one mask per building" and "one tech per building" must treat the columns apart.

## 24 Dec 2026: read the content, not the label

- "DXT1, so no alpha" was written from the header of the stone atlas and kept for six days. The blocks say the opposite: 1-bit alpha present, transparent texels decode as black. Before stating what a compiled texture holds, decode it and read the texels at the UVs the model uses.
- A fix prepared in a source file (`.tga` of 18 December) was recorded as done. No compiled file held it. A fix is done when the installed file shows it.
- Platform normals: compare the normal stored in each platform polygon with the normal of its geometry. 54 polygons of the kit differ by more than 1 degree, none in the vanilla files read. Effect in game not known.
- A slope quoted for "the kit stairs" was the slope of other stairs. Give the building key with every measured figure.
- **`platform_normals.py` compares the slope of the stored normal with the slope of the geometry, sign dropped**: a polygon wound upside down passes it. That is how the terre-plein ramp went through every check from 19 to 31 Dec. The winding has its own check, `platform_winding.py`. A check written for one defect does not cover its neighbour: say what a check does not see when adding it to a gate.
