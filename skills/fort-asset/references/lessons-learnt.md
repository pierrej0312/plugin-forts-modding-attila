# Lessons learnt on the MK1212 Jerusalem kit (3 to 23 December 2026)

Each entry: what was first done or believed → what had to be done, and the rule kept. Read it before building anything new: every line cost the author at least one iteration.

## How to work with the author

| First approach | What was right | Rule |
|---|---|---|
| A demo on the plain straight wall | The gatehouse: it has corner chains and arcades that are hard to unwrap | Demonstrate on the hardest model |
| Guess his style | He edits one model himself to show the change | Read his edits and write the rules before touching the others |
| Choose between variants in words | t4: render variants A and B, then ask again | Show images of the options for any visual choice |
| Ask several things in prose | One batch of numbered questions with a recommendation | Use the question tool, one batch |
| Excel with decimal points, columns x, y, z | Columns x, z, y, r with a decimal comma | Placement tables in his format |
| Rebuild packs, compile textures | "BOB and packs, I do them" | Deliver files; never build his packs unless he asks |
| Delete old files | Move them to `_to_delete/<date>_<what>` | Never delete on his PC |
| Generic answers about game behaviour | Measure vanilla or his own compiled models first | Never invent; say what is not tested in game |
| md and py files in French | Plugin files in English; talk to the author in French | Language rule |
| Read his word literally ("massif") | It meant the solid block behind the m6 walls, the bastion | Ask what a word designates when two buildings could match |

## Geometry and junctions
- Face-by-face construction gave 3.3 vertices per point and flipped faces. Closed volumes and exact booleans give one watertight body.
- About a hundred merlons in one union broke the boolean elsewhere. Add them after the booleans, as decor.
- A building placed in several places (p1 / p2) does not adapt; its neighbours do.
- A wall at a 45-degree angle against a straight wall was not what vanilla does: vanilla makes one building containing the elbow.
- Junction defects (kerb stubs, a 1 m return, a wedge crack) were seen by the author on the assembly. Audit every junction on the assembled scene (`audit_jonctions.py`), not model by model.
- **Vertices moved by index:** only one vertex of each decor moved and the cornice twisted. Mark vertices by identity, never by index.
- **A tunnel proposed in plan without measuring the neighbour** ran 2.4 m into t6. Measure the free length on the neighbour's model first.

## UV, textures, chains
- Unwrap by facade projection mixed merlons and wall in one island. Unwrap per atlas zone; arches as straight strips.
- Break and rubble textures were tiled every 2 to 4 m and read as plain beige. Respect the atlas scale of 100 px/m.
- Corner chains pointed to a separate atlas; they belong to the stone atlas band P9.
- **BOB's DXT1 lost the alpha of the chains**, so the gaps came out black. Fill the gaps with real masonry, cut the overlays per block, and read the header of the compiled `.dds`.
- An 18 m foundation squeezed onto 4.96 m of texture. Slice the "fond" zone every 4.96 m along the slope (`FOND_PIED`).
- Renders shown with vanilla atlases without saying so. Always use his atlases, or say which ones are shown.
- Generated source images (1774 x 887, 1254 x 1254) sat next to the atlases. A texture for the game is a power of two on both sides; resize or place the image in a power-of-two atlas first.

## Dirt
- A façade projection put dirt in blocks between merlons. Use the 3D bake: AO, overhang streaks, washed band, foot.
- End pieces without dirt showed a clean seam. Every piece is baked, the end pieces included, and baked with its neighbours.
- The `.dds` was made from the image packed in the blend. Make it from the matched `.png`.
- `.tga` files written by ImageMagick came out upside down; mask alpha was full. Write them with PIL, put the grey in the alpha, and compare each `.tga` with its `.dds`.
- Position caches were not rebuilt after a building moved, so the dirt of its old place came with it.
- `raccord.py` was killed for lack of memory and the shell script copied half-made masks. Process by slices, and stop the script on any failure.

## LODs
- Welding by position then collapsing moved UVs and smoothed sharp edges: dark streaks, "melted" buildings. Use repro mode, then `fixlod_rmv2.py` last.
- Break faces with an alpha material were dropped after LOD 2 as if they were overlays, which opened holes. Check the LODs of every state, not only the intact one.
- Chain overlays vanished at 400 m. Missing materials are put back from the previous LOD.
- `fixlod` hung: substituting per mesh duplicated meshes exponentially. Substitute once per material group.

## Destruction and animation
- Hand-written trajectories looked fake ("ça tombe tout droit"). Every fall is a rigid-body simulation, timber included.
- **The second fall did not start from the damaged state:** stray open faces made the exact boolean invert. Remove stray islands, check that kept + removed = cut volume, and run `anim_depart.py`.
- **Checks were done on in-memory matrices instead of the delivered files.** Read back the delivered model and clip (`anim_readback.py`, `anim_controle.py`). Measure the delivered folder, which comes from the `colonnes2` run, not from `destr2`.
- **Timber vanished at the end of the first fall:** it was absent from the damaged state. Every mesh in view on the last frame must exist in the next state.
- **The foundation pass dragged fallen blocks to -18 m.** Exclude blocks and rubble from it.
- **Blocks stuck in the breach of a battered wall ("elastic"):** the numbers passed, the film did not. Check the travel median and watch the film between two neighbours.
- **The scree relief was centred 0.55 m under its platform:** noise centred on 0 minus 0.5. Centre the relief on the platform.
- **A slab carried by a block jumped 2.75 m in one frame;** the safety tests followed only the centre. Also test the largest move of a corner of the block's box.
- **The simulation does not give the same fall twice.** Re-validate the film after every re-run.
- **Towers were given destruction states by mistake.** Towers and gates are indestructible; only walls and door leaves break.

## Scripts and checks
- **A check script called without its output argument overwrote the model** (2-byte files). Every script refuses an output path of the wrong type.
- **A wrong check gave false defects** ("timber fragment = fewer than 12 triangles"). Read `fort-qa/references/check-pitfalls.md` before trusting a check.
- **Shell:** a one-line `for` loop failed. Write loops over several lines; never `rm` a variable path.
- **Generators:** keep a dated backup before each change (`*_v_avant_<what>.py`).

## First tests in game (19 to 23 December)

| First belief or action | What was right | Rule |
|---|---|---|
| "There are no docking lines" (measured on tech files only) | They are in the `models_building` row; a gate without one crashes the loading | Read the db row of the vanilla sibling, not only its tech |
| The map crashes for lack of memory: reduce the textures | Four other causes, the last one the missing docking line of the gates | Read the crash address and the code around it before changing 139 files |
| The EF lines of the ground-level wall were blamed, then cleared | The `parent` index of the lines was wrong | Say which diagnosis was wrong when it is |
| Walls cannot be manned: "the terrain is no-go" | Every wall was inside the Lite Building zone | Compare the failing map with one that works (Acre), attribute by attribute |
| A bridge with platforms, from rules read in the code | Units refused it; the relief recipe of the vanilla bridge works | A rule read in the code is not a test. Copy the vanilla asset that works first |
| Bridges still fail: look at the bridge | Vanilla rocks with hard outlines under the decks | A hard outline acts in plan; list every outline crossing the path |
| A scree ramp and court stairs as ground platforms inside the outline | Unreachable | Ground platforms stay outside the outline; ramps to a walkway are normal platforms |
| Aligned platform edges "touch", so they are linked | Linked only with the same two corners | Check joints with the rule of the game (1.4 cm), on the assembled plan |
| Tile coordinates given as TEd coordinates, twice | TEd = 2 x tile, z reversed | Convert a building the author placed and compare before sending a position |
| Gate posed at 121.17 degrees, decimals, 1 mm from a tower: "the far end touches nothing" | The check skipped the 8-point body outlines; crash when the ram broke the gate | Check a pose against every outline of every neighbour; gates on the grid |
| The gate crash: look at the destruction animation | "On n'avait pas de crash avec la meme animation avant" | What changed since it last worked comes first |
| Three wall zones overlapping | Firing lines lost once the battle started | One wall, one zone |
| A custom piece delivered as plain volumes | "C'est vraiment basique" | Kit details from the first version |
| LODs and UVs "fine" without a separate UV check | Three UV defects found when the author asked | Run the UV check on the exported file before saying it is done |
| Working scripts kept only in the cloud workspace | The workspace was rebuilt; seven scripts had to be rewritten | Every script that produced an installed file is copied to the PC and to this repository the same day |
| A stale doc said the bridge scripts were "in the repository, not committed" | They were gone | Commit, or say plainly that nothing is saved |

- Before a pack is replaced: TEd, WCE, the game and the launcher are closed (Windows refuses the move otherwise).
- The author's vocabulary: "massif gateway" is the citadel massif with the tunnel, not the kit gateway.
- A reply about a failed test ends with one discriminating question, not with three hypotheses.

## 19 Dec 2026 — straight citadel walls (block written that day, lost with the workspace, restored from the transcript)
- A kit wall placed at an angle to its neighbours needs filler corner blocks, and these never look clean (dirt, cornice, walkway breaks). Place kit walls straight on the grid and trim the neighbouring custom blocks to meet them instead.
- After any pose change, refresh every tool that reads poses: junction audit, per-texel dirt caches, neighbour lists for baking. A tool that stops at the first pose line silently audits the old layout.
- A neighbour baked against an oblique wall keeps a stair-stepped dark band (the oblique edge rasterised in texels): re-bake both sides after the move.
- Destruction film: put a citadel wall on flat ground; a sloped ground shows buried rubble as a heap before the fall starts.

## Statements of 0.9.0 that went further than the evidence (corrected in 0.9.2)
- "The WCE export crashes on this map": every export of that night carried the malformed deployment zones; WCE was never retried.
- "At least 10 m clear for the ram": no threshold is known; only one failing and one working case were measured.
- "A 3.5 m link was refused by the units": widening it to 5.05 m changed nothing.
- "BOB traces only the outer contour of a no-go area [in game]": it is a reading of the WCE doc.
- "`citadelle_m10b` has 4 EF lines with no platform": a false alarm of a check that tests the middle of the line.
- Rule: an evidence tag is copied from the source of the statement, never chosen while writing the rule. When writing rules from memory of a long session, re-read the passage first.

## What the re-reading of 22 November - 15 December showed (0.9.3)

| What went wrong | How it was found | Rule kept |
|---|---|---|
| The 0.8.0 commit merged the installed 0.7.30 line with the GitHub 0.7.9 line and dropped 105 lines of rules (language, tower and gate tech audits, 8-waypoint pipes, city side of gates, slit between closed leaves, wood in broken states); the commit message did not say so | Two readers of the conversation looked for rules of 5-6 December and found them only in the git history | After a merge, compare every rule file with BOTH parents and account for each removed line in the commit message |
| Seven files that the scripts load by path (`meta_dust.py`, `jerusalem_wall_kit.py`, `kit_final_logic.py`, `indestructibles.py`, `mk1212_dds.py`, `bc1a.py`, `atlas_layout_mk1212.py`) were never committed: the destruction generator could not run from the plugin alone | A reader noticed one; a search of the scripts for files opened by path found the others | Before each release, search the scripts for `/root/`, `spec_from_file_location` and imports of local modules, and check that each target exists in the plugin |
| The plugin said the 10 vanilla gates have one docking line; the first reading (28 Nov) said two, and a later sentence replaced it without a new measurement | The two readings were set side by side and the table was read again: two lines, one per state of `piece01` | When two measured values disagree, measure again; never let the more recent sentence win by date alone |
| The plugin called `citadelle_m7` "not destructible" | The installed tech has 3 states and 4 `.anim` files | The state of a building is read on its installed files, not recalled |
| On 18 Dec the author asked whether the chains of `t1` were "trop superposées / incrusté au mur"; the answer was "not the overlap", from the generator's 12 mm, without reading the compiled model | On 24 Dec he stated the rule himself; the compiled `t1` has half its chain area coplanar with the stone | A value asked of a generator is not the value in the compiled file: positions are stored on a grid (15.6 mm beyond 16 m). When the author proposes a cause, measure it before setting it aside |
| `lod_audit.py` was called with a model as its first argument; that argument is the output JSON, and both `piece01` models of the stepped bastions were overwritten with `{}` (24 Dec) | The header says `-- <out.json> <file> ...`; the files were re-exported and gave the same counts | Read the usage line of a script before the first call on real files; a check should never be handed a deliverable as its first argument |
| The cumulative EF / docking list file of 19 to 21 Dec was about to be given to `packbuild4.py` for a pack that had later changes (24 Dec) | `packbuild4.py` re-fills the lists of every row whose key is in the JSON; a JSON with the two new keys only leaves the other rows alone | Give the pack builder only the keys that change |
| A destroyed corner showed black patches on the render; three guesses (open cut planes, bad normals, shadow) before a probe (24 Dec) | Rays cast through the patch hit two coincident meshes each time: the column model and the straight's broken end piece held the same faces | When a render shows something wrong, cast a ray and read what it hits before changing the model |
| "Oui" was the author's answer to a question offering two different next steps (24 Dec) | Taken as the first option, the one that installs nothing, and said so at the top of the reply | Do not put two actions in one yes-or-no question; if it happens, take the reading that changes nothing outside the work folder and say which one was taken |
| The first corners got docking lines from a rule of ours ("one line per arm", "stop 8 m before a re-entrant corner"), with the note "vanilla has no docking line on its corners" (24 Dec) | Docking lines are in the `models_building` row, never in the tech; the vanilla rows give one 0.25 m segment near the middle of each pan (25 Dec) | "Vanilla has none" is only true of the file that was read. Before writing a working rule, read the vanilla value where the game keeps it |
| The second falls of the first corners had 132 and 150 bones; nobody had counted the vanilla ones (24 Dec) | Vanilla: 30 on `angled_joiner`, 53 on the straight, 63 to 74 on the joiners, 100 at most | Count meshes, bones and triangles against the vanilla file of the same piece before delivering a fall (the rule was already in destruction-physics.md) |
| A new check of the falls gave 10 % of differing cells on a composed piece; it looked like a defect of the composition (24 Dec) | Run on the kit straight itself, the same check gave 10.1 %: its own second fall starts without the walkway floor on 17 of 20 m | Run a new check on the reference object first; a figure means something only beside the reference's |
| The fallen blocks of a damaged state were first taken from the straight's static model and cut again on the mitre; the fall's own blocks were cut at their start pose: the two did not match at the change of state | Baking the fall's blocks at its last frame gives the damaged state its blocks: 0.2 to 0.6 % of cells differ instead of 5 % | What a state shows after a fall is taken from the last frame of that fall, not rebuilt another way |
| The stepped bastions kept the fire lists (`vfx_att`) of the vanilla tech while their collision mesh was rebuilt smaller (24 Dec); the game crashed a few seconds into every assault once they stood on the map (26 Dec) | A list number is a face of the collision mesh; beyond the face count the game reads outside the mesh | Run `vfxcheck.py all` before every pack; rebuild the lists with the collision mesh |
| The crash left no report and the first static checks found nothing (26 Dec) | The Windows event gave module and offset; ProcDump (`procdump -e -w attila.exe <folder>`) gave a dump; the disassembly at the offset showed 88-byte faces and lists of u16, which pointed to `vfx_att` | When the game leaves no trace: Event Viewer for the offset, ProcDump for the dump, `scripts/pack_map/mdmp.py` to read registers and stack, objdump on the dll |
| I gave a `procdump.exe` command as if the tool were on the PC (26 Dec) | It is not part of Windows | Give the download and the full path with any tool that is not installed |
| Two gates had a 9 m passage between hard outlines, 3.5 and 7.1 m deep; rams did not move (26 Dec) | Vanilla and our working gateway leave 10.2 to 10.5 m | Compare the hard outline in front of the leaves with a gate where the ram works before delivering a gate |
| The map crashed at the deployment screen whenever the author defended (26 Dec); he suspected the forest textures painted that day, I suspected his ambush hint polygons | Neither: the `AIH_FORT_PERIMETER` polygon had disappeared from the TEd project between two regenerations; the battle AI reads the fort object without testing it | Run `checks/aihints.py` on the compiled tile after every regeneration; when a crash appears, compare the compiled files of the last good pack with the bad one FILE BY FILE before naming a cause |
| I named a cause (ambush polygons) from a minidump that did not show the object (26 Dec) | A minidump has registers and stack only | Ask for a full dump (`procdump -ma`) at once; `pack_map/mdmp2.py` reads the heap, and the strings reached from the vtables of the objects name the subsystem |
| Kit stairs were not climbed for a week (door walls, stone and wood stair walls, elbow piece) while width and slope were blamed | The stair platforms carried the GROUND flag and the hard outline was an open line that left the stair outside; a stair with NORMAL platforms inside a closed outline is climbed at 4 m and 45 degrees | Stairs: normal platforms, closed outline, several polygons per flight, foot edge between two consecutive outline corners |
| I asked "where does the roof go" and offered a canopy over the landing; the roof of `stairs_door_toit` was the shelter of the whole walkway (27 Dec) | I had not read what the existing roof was before asking | Read the existing asset before asking a question about it |
| I told the author rams have room on our bridges (16.2 m against 10.5 m); he had seen them struggle on the flat ones (27 Dec) | A width measured between outlines is not a behaviour seen in game | Give a measure as a measure; what the author saw in game outranks it until the cause is found |
| The elbow stair was not climbed; I cut the flight in slices, added `ground_ad`, narrowed the lane, then proposed 45 degrees (28 Dec) | The author pointed at citadel stairs e1 and e2, which work at 36 to 39 degrees with one polygon: the only difference left was the foot 0.3 m inside the piece behind a notch of the outline | Before proposing a cause, compare with the piece that WORKS, element by element, and keep only the differences; ask the author which pieces work |
| Units stopped at the end of `gate_damascus`; three outline edits in a row changed nothing (28 Dec) | Two platforms of the gate itself overlapped over 1 m at the end edge | When neighbours are "joined" by count and units still stop, look for overlapping platforms inside each building before touching outlines |
| I blamed go zones for the bridge, then `collision_3d` (28 Dec) | The author had seen the same refusal on Jerusalem where neither applied | One hypothesis, one test, and check it against everything the author already saw before proposing it |
| I told the author to regenerate the map after each outline change (28 Dec) | Building outlines are read from the tech at load; the compile was useless | Say "new packs" or "new compile" from section 9 of `fort-siege-map`, not by habit |
| A pack swap failed with "permission denied" and my journal line already said installed (26 and 28 Dec) | The game or TEd held the packs | Check the size and one changed entry of the live pack after every swap; write "installed" after that check |
| I read a pack index as (name, offset, size) and the process read gigabytes (28 Dec) | `packidx.entries` returns (name, size, offset) | Unpack as `for n, s, o in entries(...)` |
| I withdrew "engines ignore go zones" when the author objected that Jerusalem rams refuse where the ground is not steep, and spent the day on the bridge building (28 Dec) | My Jerusalem measure of 11 to 30 m mixed relief and go zones, so it refuted nothing; four causeway tests by the author showed the relief alone decides | Do not drop a hypothesis on a measure that does not isolate it; propose the test that changes ONE thing, as the author did with the causeway |
| I announced "about 14 m between outlines" for 22 m of flat, then "14 to 18 m" for the 24 m bridge; the compiles gave 10 m (for 20 m of flat) and 12 m (29 Dec) | The steep outline sits 4 to 5 m inside each edge, on a 2 m grid, and a relief edge 1 cm off a grid line loses a whole cell | Give a predicted width as a guess, measure every compile before the author plays it, and tell him the measured value |
| The author's "Parfait" came after a message ending with an install question (29 Dec) | It answered the render | An approval of the look is not an approval to install: ask again, one action |
| Captured towers kept shooting at the author; I listed capture points, db fields, script functions, concluded "no mod can do it" and offered a tower that goes silent or manned towers (31 Dec) | The other devs had announced the behaviour on Discord; their own pack on the author's disk held the method (towers in category `gate`) | When the team says a behaviour exists, ask for their exact message and open their pack before concluding it cannot be done |
| I edited the `.tsv` of `final_mod` and was about to rebuild the packs with the usual builder (31 Dec) | The builder only adds missing rows; the 9 changed rows would have stayed as they were, silently | After a db change, read the changed rows back from the new pack (`packverif_db.py`), not from the `.tsv` |
| Units fell on the terre-plein ramp in game (31 Dec); the ramp had passed every check since 19 Dec | My generator listed the ramp corners clockwise seen from above; the only normal check compared slopes with the sign dropped | Check the winding of every platform polygon (`platform_winding.py`); when a check is added, write what it cannot see |
