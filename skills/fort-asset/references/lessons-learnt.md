# Lessons learnt on the MK1212 Jerusalem kit (3 to 18 December 2026)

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
