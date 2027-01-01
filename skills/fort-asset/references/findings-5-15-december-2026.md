# Asset-side findings of 5 to 15 December 2026

This file holds the facts, measurements, working rules and decisions of the author stated between 5 and 15 December 2026 (city side of the gates, gate leaves, citadel towers and walls, simulated falls, junctions, kit plan, pilots of the angled walls and stepped bastion, first BOB runs, tidy-up of `working_models`) that were not, or only partly, written in the plugin. It comes from the re-reading of the working conversation. Later work changed some assets: a line that describes an asset says "as of <date>" and must be checked against the current files; `findings-december-2026.md` (15-24 December) wins where the two differ. Evidence tags, at the end of each statement: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[doc]` read in a guide, not tried by us; `[web]` historical or web research; `[hypothesis]` deduction not proven; `[author's decision]`; `[working rule]` a choice of the assistant that the author did not state; `[open]` not settled. **Nothing in this file was tested in game unless it is tagged `[in game]`; no statement here has that tag.**

## 1. Method and work with the author

- For the citadel the level of detail is fixed on one pilot tower (`t3`) before any other building is touched. The draft was made for the plan and the play, so every model is reworked with the kit rules: "il y aura surement des détails et corrections à faire pour rendre les models réalistes et beaux" (6 Dec 2026). `[author's decision]`
- The list of remaining defects of a lot is corrected before new models are started: "Oui corrige et après on passe aux autres models" (5 Dec 2026). `[author's decision]`
- The wall of the Damascus gate was not lowered to solve a gameplay problem: "je veux garder l'aspect de damascus gate pour qu'il ressemble au vrai" (6 Dec 2026). `[author's decision]` The general form, the look of a real monument comes before a gameplay addition, is a reading of that sentence. `[hypothesis]`
- Measure before offering an option to the author. For `m6a` "destructible" was offered before the wall had been measured, he chose it, and the kit breach then turned out not to fit; the option had to be withdrawn. `[working rule]`
- Read every reference image for its volumes before asking or modelling: number of volumes, relative heights, position of each element, paired details. The author asked for it on `t4` ("regardes bien les images", "analyse toutes les images"). `[author's decision]`
- "La tour n'est pas complète" (`t4`, 6 Dec 2026) meant missing volumes, not missing detail. `[hypothesis]`
- The author asks for a logic plan drawn from the tech files (outlines, platforms by height, EF lines, pipes, emitters) to check a set of buildings, and he draws on it: "me ressortir ici le plan de la citadelle (le dernier) pour que je vérifie (passages, arrow emiters, eflines, etc...)". Script: `cit_plan_logique.py`. `[author's decision]`
- When a layout has been missed, give him that plan to draw on. `[hypothesis]`
- Reading his sketch: read the colours by pixel against the plan scale, repeat his legend with the values understood, name every ambiguous line, before building. `[working rule]`
- On the plan he traces the HARD OUTLINE, which includes the batter: his `t4` came out 2.1 m further west and 1.75 m further south than the body of the tower. Say so before building. `[measured]`
- On the citadel the author counts heights from the walkway (ramparts + N m), with the walkway at 15 m. Walls +10 = 25 m, platform +9 = 24 m, machicolations of `t4_minaret` "remparts + 4 mètres, 2m de hauteur" = 19 to 21 m (raised the same day to 3.5 m high, 19 to 22.5 m; their style was fixed on 7 Dec 2026). The conversion is the assistant's and was not contradicted. `[hypothesis]`
- A trial that changes only the model must say so for the function the author cares about: he believed the teleports to the ramparts were lost ("on a perdu les accès téléportation vers ramparts") while the tech file had not been touched. The reports did say "no tech file" and he still read it as a loss: name the function itself (here, the teleports still work as before). `[hypothesis]`
- The author asked twice to see destruction animations as videos: every citadel and kit wall (first fall, then second fall, at real speed), then the gate leaves broken by the ram ("visualiser en vidéo"), 7-8 Dec 2026. `[author's decision]`
- Fifteen videos sent in small packets over several messages were not all seen by the author, and one had never been sent. They were sent again in one message, numbered 01 to 15, with one zip holding all of them: send a set of deliverables that way. `[hypothesis]`
- The hours written in a note are read on the clock, not estimated: estimated hours were 10 to 30 minutes ahead (6 Dec 2026). `[working rule]`

## 2. Towers: shape, openings, top

- A tower must not carry too many arrow slits: "Attention de ne pas avoir trop de archeres" (6 Dec 2026). `[author's decision]`
- Reference counts: 13 or 14 emitters on the kit towers, 8 on the vanilla towers. `[measured]`
- The citadel towers were therefore cut to 13-14 firing points, brattices included (one row of slits plus the brattices); `t1` had 39 slits, `t2` 27, `t3` 20. The author gave no number. A slit removed from the model is also removed from the emitter list. `[working rule]`
- The top of `t3` is a full flat crenellated terrace, not a ring around a sunken court, with a block 4 to 5 m higher on one corner (decor, not walkable) and brattices on corbels: "Terrasse et tourelle d'angle [...] un bloc de 4 à 5 m de plus sur un coin (décor, non praticable) et des bretèches sur corbeaux" (6 Dec 2026). The terrace was to be at 24 m. A state noted later the same day describes `t3` with a playable court at 15 m and only its wall tops at 24 m: check the current files. `[author's decision]`
- That shape was chosen as the closest to the model and the lithograph of his `Inspi` folder. No historical source was checked for the 13th century: the images show the present state and the 19th century. `[hypothesis]`
- As of 6 Dec 2026 (`t1`, `t4_minaret` changed later: check the current files): the tops of `t1` (30 m), `t2` (court at 25 m) and `t3` (wall tops at 24 m) are decor without platform; `t3` keeps a playable court at walkway level (15 m). `[author's decision]`
- At the same date only `t6` had a playable terrace (20 m), reached by a walked stair, and `t4_minaret` had no platform, no EF line and no pipe at all. `[measured]`
- A decor stair on a tower top is decided tower by tower. On `t1` the author asked for one ("porte à 3 mètres sous le sol du sommet de la tour + escalier en L vers sol", in the middle of the width, one third from the rear); on `t3` he had it removed the same day. `[author's decision]`
- When such a stair is removed, also remove its arch, its door and its collision wedge, and extend the platform and the collision over the place it occupied. `[working rule]`
- A stair, even a decorative one, does not end against a wall: "l'escalier en haut de la tour donne sur un mur donc soit on l'enlève soit on le tourne et qu'il donne sur la cour" (`t2`, 6 Dec 2026). `[author's decision]`
- The minaret of the present citadel dates from 1635-1655 (Ottoman) and the nearby mosque from 1310-1311: it did not exist in the mod's period. It is kept as a landmark, at the author's request. `[web]`

## 3. Tower tunnels, doors and stairs

- Every tower tunnel keeps the kit section: 5 m wide, drop arch, springing at 18 m. One wide vault (9.85 m) over two mouths offset by 5 m was refused on `t2`: "Le tunnel a l'air beaucoup plus grand que les tours de la ville". `[author's decision]`
- When the two mouths are not aligned, turn the tunnel instead of widening it. `t1`: 14.4 degrees for an 8.07 m offset; a 5 m oblique tunnel measures 5.16 m on the face. `[measured]`
- Measure the walkway of BOTH neighbours before fixing the axis of a tunnel. On `t2` the walkways of `p1` and `m3a` were offset by 4.85 m and had only 3.65 m in common: a straight 5 m tunnel overshot the kerb of `p1` by 0.95 m and bit 0.4 m into the parapet of `m3a`. `[measured]`
- For `t2` the author chose an oblique tunnel 5 m wide with its mouths centred on the two walkways (14.1 degrees, 5.16 m on the faces). He refused an oblique one at 7 degrees with 0.5 m margins and a straight tunnel narrowed to 3.65 m. His verdict: "Ok parfait". `[author's decision]`
- On `t2` the three exits were moved to the east wall of the tunnel, because on the west side the south stair cage (4.6 m deep) no longer fits in the tower. `[author's decision]`
- On `t2` the south mouth is 0.2 m off the middle so that the joint tile stays clear of the jamb. `[working rule]`
- The rule "two ground doors, six pipes" has exceptions in the citadel. As of 6 Dec 2026 (check the current files): `t1` one door (3 pipes), `t2` three doors (9 pipes), `t3`, `t6` and `t4_minaret` none. `[measured]`
- No teleport on `t3`, and the ground door of `t1` beside the joint with `m12`, are the author's choices. `[author's decision]`
- `t1` has only one door because 5.6 m of face are free north of `m12`, and a second door on the north face would cross the corridor of the first. `[measured]`
- Before filling a walkway, check what opens onto it: a full-width flight of steps would have walled up two tunnel mouths. `[measured]`
- Tower ground doors have two wooden leaves, open at 90 degrees against the reveals: "Oui c'est déjà bien mais à voir si c'est suffisant" (5 Dec 2026). `[author's decision]`
- Those leaves are 1.5 m long, so that they end before the first step, and set 2 cm off the reveal (flush would be the same plane). `[measured]`
- The floor of a ground door is 3 cm above y = 0; at y = 0 it is coplanar with the terrain (flicker not seen in game). `[measured]`
- The joint tile at the foot of a stair inside a tower is flat, like all kit tiles, behind a flat 2 m landing. The draft tile of `t6` sloped from 15 to 16.2 m; made flat, its stair became 38.4 degrees instead of 31. Submitted to the author, no answer. `[working rule]`
- Each step crosses the platform slope at its middle, so a sampled point may be up to 12.5 cm off the step without being a defect. The tolerance is quoted from project doc 21. `[working rule]`
- The masonry guard wall of a stone stair (1 m high, 0.3 m thick on `e2`) stands on the open side OUTSIDE the free width of the flight; the footprint and the hard outline are therefore wider than the passage (0.3 m more than the draft on `e2`, whose free passage is 6.0 m). `[working rule]`

## 4. Gates, city side

- No gate has a projecting portal ("arcade") on its city side: the passage opens flush in the rear wall (kit: z 9.3) with its archivolt only. It applies to the Damascus gate, the gateway and the leafless gateway of the citadel: "c'est beaucoup mieux donc je ne veux pas l'arcade à l'arrière également pour gateway et gateway sans portes (pour la citadelle)" (6 Dec 2026). `[author's decision]`
- When such a portal is removed, its collision, outline notch, bounding box and torches go with it. `[working rule]`
- A large plain face on the city or court side is not left smooth: "les tours à l'arrière manquent d'éléments ou de formes pour que ça ne fasse pas tout lisse", then "comme des baie géminée fenetre emmurées" (6 Dec 2026). `[author's decision]`
- Set validated on the Damascus gate ("c'est beaucoup mieux"): walled-up twin windows above the ground doors (relieving arch of 3 m, two lights of 1 m recessed 0.30 m and filled with stone, frame and sill), a cornice at walkway level (14.75 to 15 m), the low string course continued, three stone spouts under the crown. `[author's decision]`
- On the rear wall of the kit gateway, `p1` and `p2`: one walled-up twin window each side of the passage (the author answered "Oui"). `[author's decision]`
- Those windows are 2.3 m wide instead of the 3 m of the Damascus gate, because only 2.7 m are free there. `[measured]`
- The same motif was used on the court face of `t1`, with blind pointed bays at ground level where the face is free. `[working rule]`
- A decor piece is placed from the plane of the wall it touches, not from an overhang that exists on other faces only: six stone spouts floated 0.25 m in front of the rear wall of the Damascus gate. `[measured]`
- State of the gates as of 6 Dec 2026 (check the current files): gateway with a walkable terrace, blind octagonal oculi (radius 0.45, 0.15 deep) and 9 emitters; Damascus gate with medallions, flat court, 27 emitters and 12 pipes. `[measured]`
- Gatehouse as of 6 Dec 2026: one ground door per pier on the city side, one exit in the wall of the walkway tunnel, 20 emitters. It was cut to the tower alone on 18 Dec: check the current files. `[measured]`
- The vanilla gateway has no arrow emitter at all; one emitter per slit on our gates is our own rule. `[measured]`
- Alternating jamb courses (ablaq) were modelled as 3 cm relief bands; on the render the assistant found that they barely read, and proposed a dark stone zone in the stone atlas for a real contrast (asked to the author four times, not answered as of 6 Dec 2026). `[working rule]` The round and octagonal medallions are done in relief, without new texture. `[measured]`

## 5. Gates without leaves

- The inner gates `p1` and `p2` have no leaves and their passage stays open, because, according to the author, "l'IA du jeu ne peux détruire que les portes extérieures" (6 Dec 2026). `[author's decision]`
- The AI limit itself is only the author's statement: no test and no source was cited. `[hypothesis]`
- A leafless gate has no `piece02` at all in its tech: remove its closed-gate collision, its 3 type-19 lines and its 3 no-go rings. The draft of `p1` had kept `piece02` with no model: "une porte invisible mais fermée". `[measured]`
- The solid panel above the passage (left over from the tympanum of the leaves) stays on the leafless gates: "Non ça tu peux laisse". `[author's decision]`

## 6. Gate leaves

- The inner edges of the two closed leaves both lie at x = 0; a 4 mm gap showed a line of daylight. Check on any gate: the smallest |x| of the leaves mesh is 0. `[measured]`
- The author confirmed three choices on 14 Dec 2026 ("Oui pour les 3"): open angle 88 degrees (vanilla 94); bar whole when shut and cut in the middle, each half riding its leaf, when the gate opens; a notch of 0.3 m x 1 m at about 3 m high on each leaf in the broken open state. The exact shape of the vanilla notch was not read. `[author's decision]`
- Reason for 88 degrees: at 94 the tip of our thicker leaf would be 0.31 m inside the passage wall. The passage half width is 4.50 m, measured by ray casts over the whole depth and height of the three gates. `[measured]`
- Vanilla has 8 `.meta` files for `piece02`. Six hold sounds only (1 to 3 `SOUND_BUILDING` each, at 0.01 to 0.27 s). `[measured]`
- `piece02_destruct01_gate_closed.meta` has 14 fire points: the 7 on the outer side (z 1.0) are kept, the 7 on the city side (z 2.26 to 2.51, inside or against our leaf) are moved back 0.28 m. `[measured]`
- `piece02_destruct01_gate_open.meta` has 10 fire points at x +-3.77, inside our thicker open leaves: they are put 0.25 m in front of each leaf face (x +-3.35 to +-3.44). The effect points of the tech itself were kept: they fall on our leaves. `[measured]`
- Closed-gate destruction copied from vanilla, gateway: 54 meshes, 36 bones and 893 triangles against 29 meshes, 19 bones and 856 triangles in vanilla. The pieces could be grouped back to the 17 vanilla trajectories (not done). `[measured]`
- Our broken pieces are cut by planes (blocks with cut corners), not the modelled splinters of vanilla. `[measured]`

## 7. Citadel: what is destructible

- `m1`, `m3b` and `m6a` are indestructible (one state per piece), 6 Dec 2026: "Ok m3b indestructible". `[author's decision]` The installed files agree: one state on every piece and no `.anim` (read on 24 Dec 2026). A list written by the assistant on 8 Dec that counts `m1` and `m3b` among the destructible walls is wrong. `[measured]`
- `m3a` is indestructible; `m6c`, the bastion and `e2` have one state only (8 Dec 2026: "m3a : destructible ou non ? indestructible"; "m6c, bastion, e2 : un seul état (indestructibles), tu confirmes ? oui"). `[author's decision]`
- Length test for a destructible wall: a kit breach lies between the two bridging columns, which take 4.2 m each, 8.4 m for the two, at the ground. A wall is a candidate only if its free straight part leaves room beyond that. Free parts measured: `m1` 5.01 m on the court side and 9.71 m outside, oblique end; `m6a` 6.95 m and 7.44 m, the rest being the corner block; `m6c` 6.0 m and 7.5 m. `[hypothesis]`
- `m3a` (13.15 m) could take a breach of about 4.75 m at the ground (passage rule: at least 4.0 m). It was first made indestructible on a wrong figure (8.4 m per column); the author then confirmed "indestructible" on 8 Dec. `[measured]`
- The author plans second walls 10 to 15 m in front of the citadel walls and 15 m lower, destructible too and also turning into ramps: "devant , 10 ou 15 mètres plus loin on aura des seconds murs 15 mètres plus bas en altitude" (6 Dec 2026). It is his reason for a steep scree with a short footprint. `[author's decision]`

## 8. Walls and junctions

- A defect at a junction between a destructible wall and a one-state block is fixed on the one-state block. Touching a destructible wall means redoing its three states, its two falls (never the same twice, so to validate again on film) and its two bridging columns; a block needs only model, LODs, mask and final files. Applied to the kerb stub between `m10` and `massif`, fixed on `massif`. `[working rule]`
- Crenels of a wall whose length is not a kit multiple: on `m3a` (13.15 m) the kit phase left 7.5 cm of merlon at each end, so the crenels were shifted (centres at 0.425 + 4k) until no sliver of merlon remained and no EF slot straddled a piece boundary. `[measured]`
- A custom wall takes the crenel phase of the neighbour it continues (`m3b` pan A on `m3a`; `m6a` and `m6c` on `m6b`). `[working rule]`
- Arcaded wall `straight_arches`: two open bays of 5.5 m per 20 m module, piers of 4.5 m with half a pier at each end so that the spacing stays regular from module to module; 3.25 m of curtain behind the bays; springing 8.0 m, crown 12.76 m, under the walkway slab. `[measured]`
- The author wanted the two stair wells of `massif` "plus décalés du bord du mur" (13 Dec 2026). `[author's decision]`
- Distances of a well from the wall face: 0.75 m on the kit door wall and on `massif` since lot v40 (0.43 m in v39); 4.95 m on `m12` (parapet 0.7 + 4.0 m of free walkway + kerb 0.25), a choice of the assistant. `[measured]`
- Stepped bastion pilot (14 Dec 2026), three choices submitted and not answered: tower stone above 15 m, battered base at 0 m, smooth flank without batter facing the high wall. `[working rule]`

## 9. Modelling

- Decor strips, door frames and arch rings are closed at both ends; open underneath, they are seen from below at every door frame. `[measured]`
- An open single quad keeps the facing given by its builder and is skipped by a global normal recalculation, which cannot know which side is outside (stone flashing had been turned inward). `[hypothesis]`
- A parapet with no crenel at all is one block from the walkway to the merlon top: a low wall plus a merlon of exactly the same footprint breaks the boolean (stub of `m6c` towards `m7`). `[measured]`
- Old decor is measured on the old model and checked against the openings added since: the upper medallion of the old model fell on a new slit and was moved onto the slit axis. `[measured]`
- A decor placed by a fixed offset can pass the end of its face: on `t2` the last gargoyle of the south face, at x 16.0, stood beyond the west face (15.76) and hung in the air at 29.8 m (0.26 x 0.60 x 0.20 m); moved to x 14.5. `[measured]`
- The 3ds Max "Attribute Holder" attributes (`piece_INFO`, `destruct_ID`, `lod01`, `collision3d`...) are used by BOB to name and sort what it compiles. A direct export carries the same information in the result: piece and state in the file name, the 5 LODs inside each file, the collision in the tech. `[hypothesis]`

## 10. Tech file: firing lines and platforms

- EF pattern of the 15 m kit wall, measured on `jerusalem_fort_straight`: a first row 1 m inside the outer platform edge, slots 0.5 m long every metre, actions 19 / 18 / 21 / 20 on a 4 m period in phase with the crenels (18 and 21 at the two sides of a crenel); then two rows of action 3, one and two metres further in; direction vector of length 0.38 pointing outward. `[measured]`
- On a wall in several pans the rows stop before the corners so that they do not cross. Each line lies on one polygon, its parent: a slot astride two platform polygons is dropped, and platform polygons are split on a slot boundary. `[working rule]`
- On a stub with a solid parapet the first row is 19 / 20 / 19. `[working rule]`
- The playable terrace of `t6` reuses this pattern on its three outer parapets and takes the kit parapet so that the period fits: 158 lines as of 6 Dec 2026 (212 in the draft, on a 2.2 m merlon period). No lines on the rear parapet nor on the stair. `[working rule]`
- No EF line in a tunnel, on a landing that faces a blank wall, or in a court facing a blind wall. Where a crenel goes down to the floor, use standing lines (action 3): the low-wall actions 18 to 21 face nothing there. `[working rule]`
- On the rebuilt `m12` and `massif` (13 Dec 2026) 14 and 11 EF lines had their two ends on different polygons and knowingly kept the parent polygon of the draft. After the court face of `m12` moved back 2.0 m (15 Dec) it had 149 lines instead of 151, and 14 straddling two polygons. Check the current files. `[measured]`
- The arrow emitter stands 0.1 m behind the wall face, behind its slit, pointing outward (convention of our scripts, in the headers of `tech_cit_t1.py` and `tech_cit_t6.py`). `[working rule]`
- The slopes of walked surfaces in vanilla: ground `stairs` 26.7 degrees with flags (0, 1, 0); 41.6 degrees on rubble; 47.3 degrees on `global_ground_large_ramp`. Kit: tower stairs 33.7, wall stairs 34.8. No in-game limit is known. `[measured]`

## 11. Tech file: pipes and doors

- Pipes of towers and gates have 8 waypoints: outside at ground, threshold, deep in the corridor, three hidden points upstairs, two exits. Pipes of door walls have 4, as vanilla `eastern_fort_straight_with_doors_a`. `[measured]`
- Every vanilla passage read starts from the ground; none was seen linking two high levels (sample size not stated). Whether the game accepts one is unknown. `[measured]`
- Doors of `massif` (lot v40) and `m12` (lots v41 / v42), 13-14 Dec 2026: the module of the kit door wall, which replaces the single draft door (porch, five pipes, landing at 11.4 m). Six type-30 pipes in two groups of three; entries 0.5 m apart in front of each door, 1.0 m in front of the face, outside the hard outline; second point 0.5 m above the floor and 0.3 m inside the face; the last two points are the kit points, measured from the common axis and from the near edge of the wells. `[measured]`
- With that module the landing polygon is removed and the sloped polygon becomes a flat one at 15 m. The hole of the two wells is 5.7 x 2.3 m on `massif` (5.7 x 2.0 m on the kit wall). The hard outline of `massif` had 12 points (no porch) at that date; the block was changed again on 15 Dec: check the current files. `[measured]`
- On `t2` the ground doors are on the west and the exits on the east wall, so the hidden segment of each pipe crosses the tunnel in plan at 15.28 m. The last two hidden points stand behind the east wall, inside the stair cage, so that men come out through the bay. `[measured]`

## 12. Tech file: outlines, collision, effects

- Collision above an arched opening is made of stepped boxes that follow the arch: never a slab from the springing (it closes the arch), never nothing (a through hole above the leaves). `[measured]`
- Collision at wall ends follows the batter: the plain end box stood 1.9 m in front of the wall face. `[measured]`
- Vanilla towers have 4 to 8 smoke loops. `[measured]`
- Every main piece gets smoke anchors and torches, and every collision face is attached to one anchor. The anchors of joint pieces copied from the 20 m wall are moved to the real joint. `[working rule]`
- `piece02` of a gate keeps both its states when a generator trims every piece to its intact state. `[measured]`
- The hard outline of the kit straight wall overhangs its court face by 1.2 m (the rubble zone). When the wall stands against a solid block, that outline lies on the footprint of the block (`m6b` against the bastion). `[measured]`
- After the faces of `m12` and `massif` were run 1.0 m into `t6` / `t1` and 0.5 m into `p1`, their hard outlines followed the model and overlapped the neighbours by 0.5 to 1.0 m; lot v43 added 0.5 m of the `massif` neck into `p2` (14 Dec 2026, check the current files). `[measured]`
- No joint end piece is given towards a neighbour that has no platform (`m6a` towards `t4_minaret`). `[working rule]`
- When the court face of `m12` went back 2.0 m, its 6 smoke points copied from the draft were not moved, and the 6 passage entries were kept 1.0 m in front of the face (15 Dec 2026). `[measured]`

## 13. Falls and rubble

- The author keeps blocks of 3 m in the second fall of the kit walls: "on peut rester à 3m" (8 Dec 2026), although blocks of about 4 m (about forty per wall) were offered to come back towards vanilla. `[author's decision]`
- Cost of that choice on the nine kit walls: second falls of 135 to 172 animated meshes against 98 in vanilla, 9 900 to 21 800 triangles against 9 376; first falls of 51 to 81 meshes against 36, 3 248 to 7 627 triangles against 3 764. No performance test in game. `[measured]`
- The generator caps the grid of blocks: at most 80 cells per fall (`blocs_max`) and 2 layers in the thickness (`nz_max`); the cells grow by 1.08 per step, up to 3 times the asked size, until they fit. Without the cap the 36.7 m wall `m4` cut at 3 m gave 240 cells for the second fall; with it `m4` got blocks of 4 to 5 m. `m6b` keeps `nz_max` 4 and `blocs_max` 400. Setting in `scripts/tech/kit_destruction.py`. `[measured]`
- Blocks of the first fall that stay on the walkway join the simulated blocks of the second fall (7 blocks on `m6b`); they no longer follow a written path. `[measured]`
- Vanilla `eastern_fort_straight` (201 frames, `anim_frames.py`), first fall / second fall: meshes ending farther than 0.5 m from the next state 0 / 49; frames flagged faster than gravity 2 / 33; meshes still moving at the end 1 / 22; meshes ending more than 0.5 m under the ground 2 / 67. `[measured]`
- A wall with arcades is shown from the court side as well as from outside, on the sheets and on the films; otherwise the collapse of the arcades is not seen. `[hypothesis]`
- Scree of `m6b`, first shape: a flat ramp at 40 degrees whose foot lay 8.5 m in front of the wall face, with gaps between the rubble and the stumps. Refused: "ça ne fait pas très réaliste, un éboulement s'étale et donc pas de trous sur les côtés la pente doit être raide" (6 Dec 2026). `[author's decision]`
- Scree of `m6b`, second shape (6 Dec 2026, shown to the author, not explicitly approved; units did not climb its ramp in game on 22 Dec and the ramp was redone on 23 Dec: for the current recipe see "Scree ramp" in `fort-tech-file/references/tech-elements.md`): 47 degrees; foot 4.5 m in front of the wall face, 2.5 m beyond the foot of the neighbours' battered base; still 4.8 m high at the wall face; full height over the whole breach and into the stumps of the columns, up to 1 m from each end of the wall; then 50 degrees sideways, overflowing by about 4 m over the foot of the neighbouring walls; rubble relief on the whole slope except the last metres, so that the arrival on the block is level. `[measured]`
- Joint pieces: on 6 walls out of 8 the static joint carries 0.15 m of cornice that the joint clip does not have, so it vanishes when the fall starts; same defect on the arcaded wall (6 Dec 2026; `narrow` not measured). `[measured]`

## 14. LODs

- Very small pieces and oblique ends do not bear reduction. `m1` (225 triangles, oblique end) at a ratio of 0.55: 573 back-face rays out of 640 000 at the oblique end, so LOD 1 and 2 = LOD 0 and LOD 3 has 203 triangles (option `RATIOS=1,1,1,1,1` of `lods_rmv2.py`). `m6a` (corner wall, 542 triangles) at LOD 3: 374 back-face rays out of 1 155 625 at 0.4, 7 at 0.6. The LOD method was replaced on 18 Dec 2026 (see `fort-modelling-rules/references/lods.md`). `[measured]`
- With the edge-collapse method the author's targets for far LODs (LOD 3 at 9 %, LOD 4 at 1.2 % of LOD 0) could not be held: holes reopened under 25 % (40 % for the gateway porch, 45 % for thin arches), and LOD 4 was a copy of LOD 3. According to the assistant, the author accepted the last tower LOD until the in-game test. The method was replaced on 18 Dec 2026 (see `fort-modelling-rules/references/lods.md`). `[measured]`

## 15. Textures: names, BOB, materials

- Texture names follow the sets the author made himself in the Assembly Kit: `jerusalem_fort_stones_atlas` (with an s), `jerusalem_fort_floor_atlas`, `jerusalem_fort_wood_atlas` (5 Dec 2026). `[author's decision]` The other names were chosen by the assistant on the same pattern: `jerusalem_fort_breaks_atlas`, `jerusalem_fort_rubble_atlas`, `jerusalem_fort_doors_atlas`, `jerusalem_fort_dirtmap`, `<key>_dirtmask`. One passage says the author accepted them on 5 Dec, another that `breaks`, `rubble`, `doors`, `corners` and `dirtmap` were still not confirmed on 14 Dec; they are used as settled since. `_corners_atlas` was abandoned on 16 Dec. `[working rule]`
- Sources are 32-bit `.tga` in `raw_data/art/battle/land/models/architecture/crusader/Textures/`; models point to `rigidmodels/buildings/textures/<set>_<map>.dds`. `[measured]`
- Look for the author's own textures in that folder before naming anything; the folder is read, never written. `[working rule]`
- BOB recognises by name `_normal.tga` (special normal treatment), `_gloss_map.tga`, `_smoothness.tga` with `_metalness.tga`, and also `_mask1/2/3.tga`, `_colormask.tga`, `_factionmask.tga`, `_displacement.tga`, `_level.tga`, `_gloss.tga` (not used by the kit). Read in the strings of `BOB_Texture.AssemblyKit.dll`. `[measured]`
- `_diffuse`, `_specular`, `_roughness`, `dirtmap` and `dirtmask` are not in that list: BOB compiles them all the same, as ordinary textures. A `.tga` with a misspelt suffix (`_rooughness.tga`) came out as a `.dds` of the same name. `[measured]`
- BOB merges `_smoothness.tga` and `_metalness.tga` into one `<atlas>_material_map.dds` (line "Convert material map" in `bob.log`); no `.dds` named `_smoothness` or `_metalness` comes out. Output per atlas: 6 `.dds` (diffuse, normal, gloss_map, specular, material_map, roughness), 18 for the three atlases. `[measured]`
- In the BOB run of 14 Dec 2026 the three `_normal` maps came out in DXT5 and every other map (diffuse, gloss_map, specular, material_map, roughness) in DXT1, all with their full mip chain. Only headers and dates were checked, not the images. `[measured]`
- The vanilla model packs hold no `_material_map` nor `_roughness` texture, and none of the author's 472 models calls `_material_map`, `_roughness`, `_metalness` or `_reflectivity`. BOB converts every `.tga` of the folder, but a model names only four maps per atlas. `[measured]`
- The author's house compiled by BOB from 3ds Max (opaque, shader `default_dry`) has the `rigid_material` `ship_ambientmap`: diffuse, normal, specular, gloss, `test_mask`, plus an ambient-occlusion slot filled with `test_white`, and no dirt slot. `[measured]`
- Our walls and towers use `tiled_dirtmap`, the material of the vanilla ramparts: same shader, same four maps, `test_mask`, no ambient-occlusion slot, dirt map plus building dirt mask. The difference is intended: with `ship_ambientmap` there is no slot for the dirt. `[measured]`
- The vanilla packs `models`, `models2` and `models3` contain no `.agf` and no `.model_statistics`, while the author's pack contains some; both are plain text files. `[measured]`
- The game should therefore not need them. `[hypothesis]`

## 16. Blender views and what is not a defect

- The `.blend` files read `working_models\Textures`, a copy of the author's Assembly Kit `.tga`, by relative path. If he repaints a `.tga` in the Assembly Kit the blends do not see it until the copy is redone: compare the copy with the Assembly Kit by date and size. He was offered a direct absolute link and kept the copy ("Non ça me va"). `[author's decision]`
- The black stains on the walkway floors in the Cycles views come from the author's floor normal map at full strength under a low sun; rendered without it the paving is clean. The stains themselves are not painted in the game files `[measured]`; what the game does with this normal map is not known `[open]`.
- The normal map stays at full strength in the blends (15 Dec 2026). `[author's decision]`
- Not a defect: on the sheet of one building alone, large dark or brown faces are the faces glued to a neighbour, hidden once the citadel is assembled (foot of `t1` and `t2`, city side of `t4_minaret` against the bastion, bastion, `m1`, `m6b`, `m6c`, `m3a`, `t3`). `[measured]`
- Not a defect: the light / dark checkerboard look of towers in large blocks is in the author's stone texture; checked by rendering the diffuse alone. `[measured]`
- Black "teeth" at tower corners in a Blender view are back faces rendered by the review material; make back faces transparent there. Whether the game culls them is not verified. `[measured]`
- A defect found on one building is then checked on every model, kit included, and on the final files: "il va falloir aussi vérifier les murs, tours, portes (hors citadelle donc kit) ?" (15 Dec 2026). `[author's decision]`

## 17. db rows and data files

- Column order of `battlefield_buildings` (`TWaD_battlefield_buildings.xml`): `key, category, model, audio_material, hit_points, gun_type, onscreen_name, ignition_threshold, radar_icon, visible_in_public_ted, fortwall_penetration_chance, collision_3d, destruct_thresholds, joiner, auxiliary, burn_rate, height_map_mesh, can_burn, visibility_mode, blood_pack_model_override_folder`. `[measured]`
- Vanilla `eastern_fort` rows, common values: `audio_material` `stone`, `collision_3d` true, `visible_in_public_ted` true, `fortwall_penetration_chance` 0, `joiner` false, `height_map_mesh` false, `visibility_mode` `basic`. `[measured]`
- Vanilla `eastern_fort` straight, door, angled and corner walls: category `fort_wall`, 1250 hit points, `destruct_thresholds` 0.8, `ignition_threshold` 1250, `can_burn` false, `burn_rate` 1, `onscreen_name` `fort_wall`. Bridging columns: the same with `auxiliary` true. `[measured]`
- Vanilla stepped bastions and solid bastion: `unbreachable_fort_wall`, 1250 hit points, no destruct threshold. Towers: `fort_tower`, `gun_type` `att_tower_stone`, `ignition_threshold` 1750, `onscreen_name` `fort_tower`. Gates: `gate`, `burn_rate` 10, `onscreen_name` `gate`. `[measured]`
- The author's houses: `generic`, `wood`, 500 hit points, `onscreen_name` `building`, `ignition_threshold` 300, `can_burn` true, `burn_rate` 1.0. `[measured]` These values do not suit ramparts: according to the assistant, the category is what tells the game that a building is a wall, a tower or a gate. `[hypothesis]`
- The 4th field of a `models_building` row is an integer, 1 on the author's rows; its name is not in the Assembly Kit definition (`TWaD_models_building.xml`). `[measured]`
- `display_path` is the folder under which the building is shown in the editor (the author's houses: `Crusader/Jerusalem/houses/christian/`). `[measured]`
- In the author's `bob_building_<key>_models_building.xml` the field `cs2_file` points to a `.cs2` exported from 3ds Max; a directly exported building has none. `[measured]`

## 18. Vanilla references measured

- The seven vanilla angled / corner walls (from `models2.pack`, 14 Dec 2026): wall from z -2 to 10.5 (12.5 m), top at 16.8 m; 4 to 7 platform polygons per building at the intact state, cut as a fan at the elbow; two bridging columns called at the destroyed state, one at each end. `[measured]`
- Ends (column position and angle), pans and EF lines of these seven walls: `[measured]`

| `eastern_fort_...` | First end | Second end | Pans | EF lines |
|---|---|---|---|---|
| `angled_joiner` | (-7.07 ; 7.07) at 135 | (-12.93 ; 12.93) at -45 | 8.27 m | 19 |
| `external_angled_to_grid_joiner` | (0 ; 0) at 180 | (-32.93 ; 12.93) at -45 | 17.88 + 16.25 m | 103 |
| `external_grid_to_angled_joiner` | (0 ; 0) at -90 | (12.93 ; -32.93) at 135 | 17.96 + 16.17 m | 105 |
| `internal_angled_to_grid_joiner` | (0 ; 0) at 90 | (-12.93 ; 32.93) at -45 | 22.0 + 20.40 m | 115 |
| `internal_grid_to_angled_joiner` | (0 ; 0) at 0 | (32.93 ; -12.93) at 135 | 22.04 + 20.33 m | 115 |
| `external_corner` | (0 ; 0) at 180 | (-20 ; 20) at -90 | two branches of 15 m | 100 |
| `internal_corner` | (0 ; 0) at 90 | (-20 ; 20) at 0 | two branches of 25 m | 122 |

- Two angled walls plus one `angled_joiner` (ends at 7.07 and 12.93) bring the line back onto the 20 m grid. `[measured]`
- Vanilla stepped bastions: bastion to z -7 on 17 m of width, top at 26.8 m; 3 pieces, the low end piece with a platform at 15 m and the high end piece at 25 m; 2 942 triangles (up) and 2 845 (down), 57 and 56 EF lines. `[measured]`
- `global_ground_large_ramp` has platforms at 47.3 degrees that rise 10 m in one piece and covers 19 m of height in several polygons. No vanilla polygon at that slope is higher than 10 m (survey of 786 vanilla tech files). `[measured]`
- The small walls `barbarian_fort_straight` and `eastern_fort_small_wall_straight` and their bridging columns have sloped platforms: a destroyed state is walked there. `[measured]`

## 19. What the checks do not see

- `audit_jonctions.py` measures only levels and slots seen from above. It does not check the alignment of vertical faces between neighbours (the `m6c` / bastion misalignment was seen by the author, not by the tool), the continuity of string courses and cornices, nor the crenel phase from one building to the next. `[hypothesis]`
- The UV review in the assembled scene (97 faces flagged, 24 reached from outside, 73 flush against a neighbour) does not count a face hidden by a neighbouring wall that becomes visible again when that wall falls. `[hypothesis]`
- `floating_groups.py` does not report a thin part still attached at one end: the 0.77 m coping lips of the gateway end pieces were found by reading faces. `[measured]`
- `anim_depart.py` was run on `m4`, `m10`, `m10b`, `m6b`, `m7` and the 9 kit walls (2 falls each), not on the columns nor on the broken ends (9 Dec 2026). `m1` and `m3b` were listed as not run too, but their installed files have one state and no `.anim`: there is no fall to check. `[measured]`
- Rotation sense of a map editor: a pose table gives for each building its origin, its angle and the position in the assembly of its local points (10 ; 0) and (0 ; 10); placing one building and looking where the two points land gives the sense for all. The question itself was settled later by the yaw formula of `fort-siege-map/SKILL.md`, section 1. `[hypothesis]`
