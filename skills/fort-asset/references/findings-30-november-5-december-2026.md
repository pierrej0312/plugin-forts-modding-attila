# Findings of 30 November to 5 December 2026

This file holds the facts, measurements, rules, method lessons and author's decisions of the early work on the Jerusalem kit (destruction of walls and rubble mounds, very high walls, vanilla breach, tower types, audits of the gateway, the gatehouse and the Damascus gate, tech audits of towers and gates, language rules, first versions of the plugin) that were not yet written in the plugin, or only in part. It comes from the re-reading of the working conversation, 30 November to 5 December 2026. The defects of the same period are kept in a separate table. Evidence tags, at the end of each statement: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself; `[measured]` read in files; `[doc]` read in a guide, not tried; `[web]` historical or web research; `[hypothesis]` deduction not proven; `[author's decision]`; `[working rule]` a choice of the assistant that the author did not state; `[open]` not settled. **Nothing in this file was tested in game unless a line is tagged `[in game]`.** The models of that period were rebuilt since: a figure about one of OUR models is a state on its date, check the current files.

## 1. Working with the author

- The rule "towers and gates are indestructible" (one state, leaves still breakable, only walls destructible) was applied from 1 Dec 2026 and stated by the author on 4 Dec: « les tours deviennent indestructibles ». `[author's decision]` The assistant wrote on 1 Dec that it comes from a validated instruction of the other developers of the mod, not from modelling convenience; the message that carries that instruction was not found in the turns re-read. The header of the script that applied the rule, `scripts/tech/indestructibles.py` (written on 1 Dec 2026, found on the author's PC on 24 Dec), quotes it: "We are removing the destruction animation from gates and watch towers. It'll still exist for walls." (request of the developers of 1 Dec 2026), with the frame "validated by the user": kit and citadel, leaves (`piece02`) still breakable with the ram, one intact state, arrow emitters kept. `[measured]` That header also says the bastion and the minaret were NOT concerned and stayed destructible; on 24 Dec 2026 the installed `citadelle_bastion` and `citadelle_t4_minaret` have one state, so this changed later (when was not looked for). `[measured]`
- Two wishes to hold together in every design: « il y a toujours un entre deux entre respect histoire et fantasy, imaginaire, triple A ». The author wants a balance that also leans on fantasy, not strict history (4 Dec 2026). `[author's decision]`
- The way the game works is respected, and within its constraints new solutions are looked for: « tout le fonctionnement du jeu doit être respecté et voir si on peu innover selon contraintes du jeu » (4 Dec 2026). `[author's decision]`
- A known leftover is not accepted because it is small. On three small leftovers of the towers (roof 17.5 mm off the gable stone, decor edges merged with body edges, sliver triangles in the top floor) he answered « Oui il faut améliorer, trouver des solutions et détails pour rendre ça plus réaliste et triple a » (5 Dec 2026). `[author's decision]`
- A listed leftover therefore stays on the correction list until the author accepts it. `[working rule]`
- After a rework of the model or its UVs, he asks whether the playable layer still holds: « les eflines, docking etc... sont toujours présentes pour que ça soit jouable en jeu ? », and whether the rampart floor (walls and tunnel) still matches (1 to 4 Dec 2026). `[author's decision]`
- A pure model or UV rework is therefore reported with a line on the state of the tech file (EF lines, docking, platforms on the floor). `[working rule]`
- Before a document of rules is closed, go through his corrections one by one: when he checked the first version, nine points were missing (3 Dec 2026). `[working rule]`
- A comparison panel that shows an OLD state on purpose says so in words on the picture. The label "T1, variante UV v1" was not enough: the author read the panel as a UV error. `[hypothesis]`
- A remark that names one example (« parfois », "sometimes") is not answered by explaining that example: look for the other cases. `[hypothesis]`
- After a push of the plugin to git, the copy installed in Claude is brought up to date before the work goes on: « d'abord met à  jour le plugin sur claude ». The assistant cannot install it: it sends the packaged `.plugin` file and the author accepts it. The two copies had drifted apart (repository 0.6.2, last file sent 0.6.1). One occasion, 4-5 Dec 2026. `[author's decision]`
- A conversation reaches a PC only through the desktop app running on that PC with the folder added. A cold test of the plugin in a fresh conversation was given up because the files were on the author's desktop PC and he was on another machine: « tant pis on s'en occupe ici ». `[author's decision]`
- With Windows "Switch user", the author's session staying open in the background, reading and writing his folders still worked: tested once, one read and one write (5 Dec 2026). `[measured]`
- Logging off should cut that access, and sleep may do so. Not tested. Generation, checks and renders go on in the cloud; only the copy to the PC waits. `[hypothesis]`

### Language

- Every `.md` and `.py` file of the plugin is in English; with the author, explain and ask in French: « tous les fichiers md et py devraient être écrit en anglais puis quand moi je l'utilise tu expliques et pose des questions en français ». `[author's decision]`
- The author's own documents (PC and Project) stay in French: « La docs sur mon PC en français et le plugin en anglais ». `[author's decision]`
- The older French scripts are to be translated after the gates and the final renders. `[author's decision]`
- That translation covers comments, messages and report keys, not variable and function names. `[working rule]`
- Colleagues may write in English, German, Russian or Italian: answer in their language. Never translate building keys, piece names or file names. `[working rule]`

## 2. Vanilla wall `eastern_fort_straight`, state by state

### Triangles

- LOD 0: intact 1 107 triangles, damaged 4 173, destroyed 3 430. `[measured]`
- Damaged state, LOD 0 to 4: 4 173 / 2 949 / 1 430 / 372 / 47 triangles. `[measured]`
- `eastern_fort_tower_end_left` and `eastern_fort_tower_end_right`: 4 337 triangles each at LOD 0. `eastern_fort_gateway_e` main piece: 1 667. `[measured]`

### Damaged state

- The bottom of the breach is at 9.0 to 9.5 m in the centre (x -2 to 2) and at 11.0 to 11.75 m under the end pieces (|x| 7.5 to 9.5), whose base is at 11.0 m: a bowl, deep in the centre and rising to the base of the ends. `[measured]`
- Near the ends the breach is 3.3 to 4 m deep. In the centre it is reported to go through the wall while the walkway on the city side is reported kept at 15 m over the whole length: the two are not reconciled, re-measure before relying on either. `[measured]`
- The end pieces `piece02` / `piece03` are only the upper band of the outer face: |x| 7.9 to 10 (2.1 m wide), y 11.0 to 16.8, a slice of stone 0.84 m thick plus the walkway slab as far as z 3.0. This is why an end piece floats when the breach goes below 11 m next to it. `[measured]`
- Broken state of an end piece: a stump of rubble and broken masonry between y 10.9 and 16.0. `[measured]`
- Look of the debris: stepped stones and torn courses on the edge of the breach; at the foot, recognisable pieces of wall that carry the WALL texture, not blocks covered with break texture on every side, and not a smooth heap with cubes; the end pieces have debris of their own. Read by the assistant on a render of the vanilla model. `[hypothesis]`
- "Stepped stones" is not a recipe: regular steps built from it were refused by the author (« un effet escalier pas naturel »). The kept break surface is irregular facets. `[author's decision]`
- 5 platforms in the damaged state, 4 of them on rubble; 24 in the destroyed state. `[measured]`
- The two end pieces have neither platform nor EF line in the damaged state. `[measured]`

### Destroyed state

- One bumpy mound 3.4 m high spread over 34 m of depth. Almost no wall face is left: 63 triangles, below 0.8 m. `[measured]`
- The mound is a single mass, with no separate block on it (read by the assistant on a render of the vanilla model): « Le vanilla n'en a pas, sa butte est une seule masse bosselée. » `[hypothesis]`

### Falls

- First fall (201 frames): the bulk of the blocks is at rest around frame 130; only a few slide until the end. A clip that is still at its end is not a defect in itself, although some motion exists until the last frame. `[measured]`
- First fall: 15 blocks, of which 13 end resting on the ground and 2 on top; no heap rises. (Read again on 24 Dec 2026: 16 bones, 15 moving, and 31 of the 36 meshes ride a moving bone; "15 blocks" counts bones and "31" counts meshes. See `fort-asset/references/findings-december-2026.md`, section 16.) `[measured]`
- Second fall: the base sinks 9.17 m between frames 39 and 54, and the mound rises 3.5 m at constant speed from frame 0 to frame 73. One script comment gives frame 60 for the end of the sinking: re-read the `.anim` before relying on 54. `[measured]`
- Second fall: 51 blocks; 23 stay on the ground, 17 sink partly, 11 sink deep. `[measured]`
- Sounds run from 0.06 to 7.79 s in the first fall and from 0.04 to 5.06 s in the second. `[measured]`

### Smoke

- The wall smoke is the effect `action_vfx_fire_smoke_small_loop`, in the `vfx` list of each state: 5 in the damaged state, 7 in the destroyed state. `[measured]`
- `vfx_att` is a partition of the collision faces of the state: each face belongs to exactly one emitter, the nearest one (checked on 124 of 124, 32 of 32 and 20 of 20 faces). Adding or removing collision faces means rebuilding the partition. `[measured]`

## 3. Destroyed walls: mounds, way through, breaks

### Rubble mounds

- A mound looks smooth and never shows a cut edge: « faire aussi attention que les bosses de gravas n'aient pas une géométrie coupé mais plutôt smooth et jamaisde coupure visible » (30 Nov 2026). `[author's decision]`
- How it was applied: smooth shading on rubble and flat faces on masonry; the edges of the mound buried in the ground; the breach rubble sunk into the break surface. `[working rule]`
- An ordinary mound stays compact in front of the wall, because the terrain may slope down there and its far end would hang above the ground: « l'amplitude de ground (la bosse de gravas) ne doit pas trop s'étaler sinon, si on a un terrain en pente devant le ground, le tas va être surélevé par rapport au sol » (30 Nov 2026, said about the citadel). `[author's decision]`
- Compact version he chose for the citadel on 30 Nov 2026: crest 3.4 m, 2 m at the foot of the wall, 28 degrees down, edge buried at -2.3 m about 7.5 m from the wall; on the ditch side a steep skirt, not walkable, goes below -18 m so that nothing floats. `[author's decision]`
- That compact mound holds while the terrain drops by no more than about 2 m within the first 8 m in front of the wall. `[hypothesis]`
- The compact rule is for ordinary mounds. The scree ramp of `m6b` (7 Dec 2026) is higher and wider on purpose, and the ground-level wall is high on purpose; they follow their own rules (`destruction-physics.md`, `terreplein-walls.md`). `[hypothesis]`

### The way through

- A destroyed wall is crossed: units go up the mound, over the crest and down inside: « il y a une bosse de gravas avec ground pour marché dessus mais ça doit monter et descendre pour aller à l'intérieur de l'enceinte », and the same for the different versions of the city walls. `[author's decision]`
- Conditions used for the rubble platforms: ONE group linked by shared edges, starting under the ground outside (y -0.2 to -1.2), rising to the crest (1.7 to 3.0 m on the kit of 30 Nov 2026) and going back under the ground inside (y -0.3 to -2.1), with no hole on cuts across the wall. `[measured]`
- Slope of these platforms: at most 30 degrees, which is the maximum read on the destroyed `eastern_fort_straight`. It is a target taken from that model, not a limit of the engine. `[measured]`
- A platform triangle that is too steep is softened by moving its corners, not deleted, so that the path stays linked. `[working rule]`
- Debris that stands above the rubble platforms: 0.3 to 0.7 m in vanilla. Ours stood 0.5 to 1.8 m above them, and 2.9 m on `stairs_stone`, as of 30 Nov 2026 (check the current files). `[measured]`
- Units would be seen passing through debris that stands above the platform. `[hypothesis]`

### Cutting a break

- Do not cut a break with an exact boolean on the open skin of a finished model: it leaves shreds of stone, and black holes at the top of the breach. `[measured]`
- First way: subtract the break while the closed volumes are being assembled. `[working rule]`
- Second way, for a rebuilt wall that is already an open skin (underside removed, walkway in another object): weld, close the openings with temporary faces of a marker material, cut, then delete those faces. Leave the walkway out of it: it is a flat plane. `[working rule]`
- The boolean loses the flat normals of the intact model and leaves smoothed faces, seen as gradients on the walls. Set every masonry piece that comes out of a boolean back to flat faces, in addition to restoring its orientation. `[measured]`
- The break UVs are projected from the TRUE face normal. With a null normal the projection gives stretched bands. `[measured]`
- The broken end pieces are cut with the same surface as the main piece, and the break rises towards the neighbour inside the end piece. The author accepted the result: « C'est beaucoup mieux ». `[seen in TEd]`
- On a broken body, the corner chains stop under the break at the height the break really has at that place, not at a fixed height (a preview cut them at 15.4 m). Of little use while bodies with chains are indestructible. `[hypothesis]`

### Showing a destroyed wall

- Render the destroyed state between two intact neighbours, with its broken ends AND its two bridging columns. Alone, a destroyed wall looked acceptable; in place it showed ends hanging at 11 m, the flat end faces of the neighbours and a mound too low. `[working rule]`
- Both combinations (ends intact, ends broken) must look right, because it is not known when the game switches `piece02` / `piece03` to their broken state, nor what becomes of them once `piece01` is destroyed. `[open]`
- Large fallen blocks may stay at the foot of the damaged wall, on top of the heap: asked whether they suited him before the other walls were regenerated, the author answered « OK passe à la suite alors » without commenting on the look. `[author's decision]`
- A building posed on top of another does not fall with it: a minaret made as a separate building on tower T4 would have stayed in the air if T4 were destroyed, so it was merged into a variant of T4. Moot for towers now; still to be kept in mind for anything placed on a destructible wall. `[hypothesis]`

## 4. Vanilla towers and gates

### Corner tower and end towers

- `eastern_fort_tower_b_corner_with_extension`: the tower is 13 x 13 m at the outer corner. The inner corner is filled by an extension with a cut-off face from (0 ; 12.5) to (-7.5 ; 20), walkable at 15 m. `[measured]`
- Same building: 6 pipes in 2 groups of 3; exits at 15 m by two doors of the tower, one towards each wall; the end `piece03` is at the joint x = 0, the end `piece02` at the joint z = 20. `[measured]`
- The vanilla corner tower offers a terrace 10.1 m wide plus a second path between its two walls. `[measured]`
- `eastern_fort_tower_end_left`: 2 pieces only, `piece01` and one end (`piece02`); box x -5.6 to 10; its wall is on the positive x side. `[measured]`
- Vanilla ground doors of towers are 2.69 m wide. `[measured]`

### Gateway `eastern_fort_gateway_e`

- 63 EF lines of six action types, 6 platforms, one gate collision. `[measured]`
- No arrow emitter at all (the vanilla towers compared have 8). `[measured]`
- "One emitter per slit" is therefore probably a rule of this mod and not a vanilla one. `[hypothesis]`
- No pipe. Our simple gateway follows it and has none (4 Dec 2026): "units climb through every tower" does not apply to the simple gateway. `[measured]`
- Our gateway has 5 pieces: `piece01` stone and walkway, `piece02` leaves, `piece03` / `piece04` ends, `piece05` the brattice above the porch, which takes the slot of the vanilla oil box. `[measured]`

### Doors of the vanilla door wall

- On `eastern_fort_straight_with_doors_a` each stair well has a stone kerb 0.2 m high, open on one side, and a pit only 0.7 m deep with steps in it. `[measured]`
- That wall is not known to have door leaves: the only wood in the model is one horizontal piece of 8 faces. The earlier statement that vanilla has leaves there was withdrawn. `[measured]`

## 5. Our towers

- The corner tower has one path where vanilla has two: its elbow tunnel is the only way between its two walls (18.7 m, one turn, 5.00 m wide, 4.0 m of clear height at the elbow), as of 5 Dec 2026. `[measured]`
- Two separate stair cages do not fit in the corner tower: the mass between tunnel and city is 6.9 x 6.8 m. Hence one common landing of 2.8 x 2.8 m for the two exits. Two cages would need a wider tower. `[measured]`
- The author answered « ok pour les tours » to the version with the common landing, without naming that point. `[author's decision]`
- Decor is clipped at the joint planes on the corner tower too: on 5 Dec 2026 cornice and string course stood 8.5 cm beyond them, roof and rafters up to 35 cm. `[measured]`
- When the platforms of a timber floor were made (corner tower v3, dropped since), they stood 0.25 m back from the railings, and the collision was a 0.3 m slab under the floor. Never tested. `[working rule]`

## 6. Our gates

### Gateway

- The top of the forward block goes down to walkway level (15 m) and is walkable up to its front parapet; crenellated front with a return on each side (L-shaped battlement); no wall parapet behind the block (5 Dec 2026). `[author's decision]`
- Built that way: the front platform and its three firing rows moved 2.5 m forward; 132 platform points of 132 on the floor. `[measured]`
- On the sides of that terrace, standing lines (action 3) are used, because the exact meaning of the front crenel actions is not known: « j'ai utilisé le type de ligne « debout » et non le type des créneaux de front, dont je ne connais pas la signification exacte ». `[working rule]`

### Gatehouse

- The gatehouse has one teleport passage on each side of the gate opening (5 Dec 2026; the gatehouse became a tower alone on 18 Dec, check the current files). `[author's decision]`
- In the gate tunnel of the gatehouse of 3 Dec 2026 there is neither a modelled floor nor a platform: units walk on the terrain, and the terrain is what one sees. Its terrace at 24 m has a visible floor but no platform: nobody goes up there, only the arrow emitters act. Check the current files. `[measured]`
- When the stone of a gate is rebuilt, its leaves, end pieces and chains are rebuilt with it. On the gatehouse they were not: daylight above the closed leaves (0.43 m at the sides, 5.31 m in the middle), crenels 2 m out of phase at both joints, string course stopping 2 m before the joint, 0 of 14 emitters on a slit (5 Dec 2026). `[measured]`

### Damascus gate

- No barbican in front of the gate: « Bof ça va empêcher le bélier d'approcher je préfère pas rajouter ça » (5 Dec 2026, after a render with and without a schematic barbican). The ground in front of the gate stays clear. `[author's decision]`
- With a side entrance the ram would have to turn inside the court to reach the leaves. Not tested. `[hypothesis]`
- What stood there in the 13th century was a Crusader outwork, not a bridge: a forward structure opening to the east, joined to the Roman central portal by an L-shaped walled court, destroyed in 1219/20 by al-Mu'azzam 'Isa. The medieval entrance was at a lower level than the Ottoman gate (sources read: Wikipedia citing Boas; a page of the Israel Antiquities Authority). `[web]`
- No source was found for or against a ditch at that place. `[open]`
- Proportions against the photo, as of 4 Dec 2026: the arch takes about one third of the width of the central wall, against more than two thirds in our model; the turrets sit at the parapet, ours hang between 15 and 20 m. The ratios are estimates read on a photo. Whether to redo the centre was asked twice and not answered; on 6 Dec the author refused to lower the facade, because it must look like the real gate. `[hypothesis]`

### Closed leaves

- No slit between the closed leaves: a gap of 4 mm between them is a defect. `[author's decision]`

## 7. City-side finish and doors of the door walls (5 December 2026)

- The author agreed to these finishes for the city side of the door walls: door leaves, a cornice under the walkway edge, a coping on the stair and landing parapet, and a relieving arch over the doors. Their dimensions, below, were chosen by the assistant. `[author's decision]`
- The two landing doors of `stairs_door` have two plank leaves of 1.0 m each, open at 90 degrees against the jambs so that the passage stays free; no collision, no animation. They use the wood atlas. `[working rule]`
- The leaf is as high as the springing of the arch, because « un vantail cintré ne peut pas s'ouvrir contre un couloir voûté ». `[working rule]`
- Cornice: y 14.75 to 15.0, projection 0.15 m, same profile as outside. `[working rule]`
- Coping: 8 cm thick, 4 cm of overhang. `[working rule]`
- One single flat relieving arch over both doors, because only 0.7 m separates them: span 5.0 m, rise 0.8 m, voussoirs 0.3 m. `[working rule]`

## 8. Tech file

### Pipes (teleports)

- Vanilla pipes have 8 points on the straight tower (`eastern_fort_tower_c_straight_with_extension`), 3 on the corner tower, and none on the two end towers. `[measured]`
- The 8 points of the straight tower: outside at ground, threshold, end of the corridor at ground; three hidden points upstairs at floor + 0.28 m; two exit points: « dehors, seuil, fond du couloir, trois points cachés à l'étage, deux points de sortie ». `[measured]`
- Our pipes had 4 points on all four towers; the author chose 8, as in vanilla. `[author's decision]` They were rebuilt with `tech_tours3.py`, function `huit`; that the game accepts our trace was not verified at that date (5 Dec 2026).
- Vanilla puts the exits outside the tower. Ours came out inside the tunnel, 0.5 m from its wall, and on `tower_end_right` the six pipes came out 0.75 m from the closed wall, facing it, as of 5 Dec 2026 (check the current files). `[measured]`

### EF lines

- Vanilla has no EF line inside the footprint of a tower, and our corner tower had none. Our three straight towers had 24 (`tower`) and 22 (each end tower) facing the tunnel wall at 0.5 m on 5 Dec 2026: no EF line inside a tower tunnel. `[measured]`
- No EF line passes through a pipe exit: on `tower` one line at z 6.50 ran exactly through the six exits (0.00 m, kit margin 0.7 m). `[measured]`

### Emitters

- One emitter per modelled slit gives 13 or 14 per kit tower, against 8 on the vanilla tower compared; the author keeps 13. `[author's decision]`

### Smoke and torches

- Towers and gates of the kit carry smoke and torches like vanilla (5 Dec 2026). `[author's decision]`
- The main piece of the vanilla towers has 4 to 8 smoke effects (`vfx`) and up to 5 torches (`file_refs`). `[measured]`
- The `u` field of a torch file reference runs from 296 to 303 in vanilla. Its meaning is not understood. `[open]`
- Check to make on every piece: each vfx lies on its own piece, and each face index of `vfx_att` points to a collision face that exists. On our corner tower the vfx of the end pieces lay 10 m outside their piece and 10 indices pointed at faces that do not exist (5 Dec 2026). `[measured]`

### Collision and platforms

- Three places to check on the collision of a tower: the top floor and merlons, the brattices, and the joint end pieces. On 5 Dec 2026 ours stopped at 24.0 m under a floor at 25.0 m and merlons at 26.5 m, the brattices stuck out of it by 1.10 m, and the end pieces held 6.4 to 6.9 m³ of collision against 31.6 m³ in vanilla. `[measured]`
- The front edge of the walkway platforms is at z 0.50, as in vanilla, while the inner face of our tower parapet is at z 0.60: 10 cm of platform lie in the parapet. A check "n of n platform points on the floor" can fail there on a position that is vanilla's. `[measured]`
- At a joint the platform of the corner tower does not climb on the 20 cm city-side ledge: z 9.0 and x -11.0, not z 9.3 and x -10.7 (0.30 m of mismatch at both joints on 5 Dec 2026). `[measured]`
- None of the four vanilla tower types compared (straight with extension, corner with extension, end left, end right) has a `ground_ad`. `[measured]`
- The parapet-side posts of a roofed wall stand on the platform and have no collision, as in the older model: units would walk through them. Read in the tech file, not seen in game. `[hypothesis]`

### Platform ground

- "Platform ground" as the author defined it, in English: "a primitive plane on the ground level which defines how and where unit will pass thru your destroyed asset". `[author's decision]`

### The 4.0 m rule, two limits

- A door that is only the entry of a pipe is not a passage of 4.0 m: the ground doors of our towers, 3.08 m wide (vanilla 2.69 m), were judged correct. The reason is a reading of the audit table, not a sentence of the author. `[working rule]`
- Width is measured on the walkable corridor, across the direction of travel, not on a platform polygon: a 2 m slice of a wider walkway is not a narrow passage. `[working rule]`

### Gate state

- The tech of a gate WITH LEAVES has the "broken gate" state on its leaves piece: "one state" is true of the body of a gate, not of `piece02`. Vanilla, the gateway, the gatehouse and the older Damascus file have it; the test tech of the Damascus gate had lost it on 5 Dec 2026. A gate without leaves (`citadelle_p1`) has no `piece02`. `[measured]` What the game does when a ram breaks a gate without that state is not known. `[open]`

## 9. `.meta` files

- A vanilla building with two levels (`eastern_fort_gateway_e`, `eastern_fort_tower_c`) has `piece01_destruct01.meta` and `piece01_destruct01_anim.meta` but no `piece01_destruct02.meta`; a building with three levels also has the `destruct02` ones. `[measured]`
- The vanilla simple gate has no animation for `piece05`: a pack check that reports it missing gives a false alarm. `[measured]`
- The `.meta` of the vanilla tower (`eastern_fort_tower_c_straight_with_extension`) holds 15 EFFECT entries: smoke at the windows and the door, event `capture`. `[measured]`
- Layout of an EFFECT entry: u32 version (5), f32 start, f32 end, three strings with a u16 length (event, effect name, `false`), 3 f32 position, 4 f32 quaternion, i32 (-1), f32 (1.0). `[measured]`

## 10. Textures, atlas and UV

### Sizes and densities

- Among the 297 diffuse maps of `rigidmodels/buildings/textures` in models, models2 and models3, the largest is 4096 x 4096 (one file, `sassanid_palace_of_ctesiphon`); the seven fort stone atlases are 2048 x 4096; vanilla break and rubble are 1024 x 1024; none is 8192. `[measured]`
- Vanilla texel densities: fort stone 100 px/m, break about 90, rubble 80 to 300 depending on the piece, gate leaves 57 (512 px for 9 m). `[measured]`
- Each additional material on a model (timber, chain overlay) costs one draw call: add timber only where it is seen. The effect in game is not measured. `[hypothesis]`

### Very high walls

- The atlas must serve very high walls: « il faut assez de hauteur de texture parce qu'on estr suceptible d'avoir de très hauts murs » (30 Nov 2026). `[author's decision]`
- A bigger image does not solve it: at 100 px/m a 4096 px image covers 40.96 m, 4096 x 4096 adds width and not height, and the highest face was 47 m. The field zones repeat in slices instead. `[hypothesis]`
- Each slice of a field zone gets a random horizontal shift, so that the repetition does not show. Whether the present generators apply the shift was not checked. `[working rule]`
- For the painter: the top and the bottom of the useful height of a field zone are a continuous bed joint, otherwise the seam between two slices shows: « le haut et le bas de ces zones doivent être un joint d'assise continu ». `[working rule]`

### Break and rubble

- Break and rubble have their own images because they repeat in U and in V, which a piece of an atlas cannot do. `[hypothesis]`
- The composition of the wall core (rubble stone and mortar) has no source for Jerusalem: it is a stylisation, « un choix de jeu ». `[working rule]`

### Unwrapping

- The author's own method in Blender: Mark Seam for a clean split, then unwrap together the parts that belong together (lightmap pack, Follow Active Quads). `[author's decision]`
- A curved arch becomes a straight line of stones: « on veut un arc -> ligne droite de pierres comme ça se sont les pierres qui sont inclinées en fonction de l'arc ». A cube unwrap gives an arc in the texture, which is wrong for stone. It needs shared vertices and an arch in one piece. `[author's decision]`

### Leaves atlas

- As of 3 Dec 2026 the staircase diagonal is painted in zone V2 of the leaves atlas: no UV can straighten it. It was covered by six modelled tilted planks; the painted diagonals are still under them (check the current atlas). `[measured]`

### Overlay plates and offsets

- Corner-chain overlay: 12 mm in front of the stone on 5 Dec 2026 (20 mm before). Not closer, for fear of flicker from afar, which cannot be verified outside the game. Since 18 Dec the chains are cut block by block in band P9 (`uv-atlas.md`): check the distance on the current files. `[working rule]`
- Sills, lintels and shutters stop 2 mm in front of the stone and 5 mm away from the edges of their recess, so that no face is coplanar with the back of the recess. `[working rule]`

### Overlay atlas

- As of 3 Dec 2026, in the overlay atlas (`calques`) the crack zone was empty (1 % painted), the soot zone almost empty (6 %) and the reserve empty; no model used them. Check the current file before counting on these zones. `[measured]`

### Alpha

- A DXT1 texture CAN carry a 1-bit alpha that works in game: the author's corner atlas `crusader_christian_atlas_corner_diffuse.dds` is DXT1 with 59.7 % of transparent pixels. "DXT1 has no alpha" is not true of the format, and not of the compiled stone atlas either: read block by block on 24 Dec 2026, it carries a 1-bit alpha and its transparent texels decode as black (`fort-asset/references/findings-december-2026.md`, section 16). `[measured]`
- The house that uses that atlas works in game, as reported by the author on 5 Dec 2026 (« hezekiah houses qui fonctionnent en jeu »). `[in game]`
- The author's route for alpha: alpha channel added in Photoshop, saved as `.tga`; in Blender the transparency is only a preview; the material attributes were set in 3ds Max: « avant je devais passer par 3dsmax avec le shader directx pour ajouter des attributs de matériaux ». This is his description of his own method. `[doc]`

## 11. Dirt

- Mean tint, between 1 and 3 Dec 2026: dirt map 140 / 124 / 101 against stone 176 / 162 / 142. Too close: darkening the mask alone did not make the dirt visible; the dirt map multiplied by 0.4 in the render did. `[measured]`
- Before saying that a dirt seam between a wall and its end piece is fixed, measure the mask on both sides of the joint: the end piece was at 241 against 152 on the wall (255 = clean), because the cornice that makes the streaks stopped at 18 m; with the cornice extended virtually it came to 163. `[measured]`

## 12. Models, exports, slits

- Never hand the author a re-imported game export as a file to edit. The game format splits a vertex wherever the normal or the UV differs, so a re-imported `.rigid_model_v2` shows 2 to 8 points at the same place. Measured: gatehouse 13 506 vertices for 4 056 positions, tower 6 164 / 1 728, T1 3 300 / 1 118, m4 2 157 / 756; only 8 to 76 of them are true duplicates. Give the welded source. `[measured]`
- The rmv2 exporter splits a welded mesh with sharp edges and seams correctly, so the welded source is exported as it is. Round trip on the gatehouse: 17 997 corners compared, same UVs and normals. `[measured]`
- In that round trip 74 triangles came back cut along the other diagonal; their UVs were not compared. `[measured]`
- In an `_anim` model the vertices are stored relative to their bone: add the translation of frame 0 of that bone (read in the `.anim`) before comparing with the intact model or projecting UVs. `[measured]`
- Slits of towers and gates, those of the brattices included, are black and recessed: « les meutrières au murs de la tour gatehouse + celles des machicoulis doivent être noires et renfoncées pour donner cette impression de trou dans murs ». `[author's decision]`
- A black patch in the stone atlas for the slits was refused by the author: « non détecte où sont les meurtrières et applique noirceur ». The slits are found on the model and darkened there. `[author's decision]`

## 13. LODs

- Rule of 5 Dec 2026: vanilla figures, except LOD 1 and LOD 2, which stay richer because « le jeu a tendance à montrer un modèle léger trop tôt ». The LODs were rebuilt on 18 Dec by another method (`lods.md`). `[author's decision]`

## 14. Lessons on checks

- A check must be able to fail: the tower report said "0 unexplained open edges"; redone on `tower` it gave 36 open edges, 24 of them exposed (5 Dec 2026). `[measured]`
