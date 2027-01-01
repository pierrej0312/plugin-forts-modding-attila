# Street layout of a quarter: methods and figures (Jerusalem, 29 December 2026)

Reference map: Jerusalem compile of 29 December 2026, 17:55. Nothing below is tested in game.

## Methods (reusable on another town)

- **Coordinates:** TEd units are metres. TEd X = 2 x tile x; TEd Y = 2 x (1024 - tile z).
- **Painted streets:** channel 5 (base 0) of the raw `blend_map.tif`. Pixel (row r, column c) gives X = 2c - 256, Y = 2r - 256. Clean the mask with a closing of 1 then an opening of 2.
- **Height map:** one point every 4 m, row = Y / 4, column = X / 4.
- **Real footprint of a building:** triangles of the collision of its tech file (81-byte face: u32 id, u8, then 3 x u32 vertex indices at byte 5), projected on the ground.
- **Pose on the map:** X = X0 + x cos a + z sin a; Y = Y0 - x sin a + z cos a, with a the rotation of the building list. The sign was checked on the pieces of the north rampart.
- **Inside of the ramparts:** flood fill from an inner point, not a hand-drawn polygon (a hand polygon cut off a piece of plateau).
- **Real plan:** "Modern Jerusalem", 19th century, 1.76 m per pixel (calibrated on 0.9 km2 inside the walls; measured perimeter 3 995 m for 4 018 m stated). Too coarse for the smallest lanes. A thin-plate warp anchored on 13 landmarks of the painted streets carries it to the map.
- **Before counting a "real street" on the plan, check its two black edge lines.** A brightness threshold took open ground for streets north of the Sepulchre street ("47 % without equivalent" was mostly a 0.51 ha field).
- **A warp anchored on the old paint follows the old paint.** After a street was moved, the warp still put the real street on its old band and another one inside the church: unreliable around a moved landmark; pin the report on the landmark itself there.

## How the author transformed the real town

- The map is 0.97 of the real town east-west and 0.80 north-south: squeezed by 20 % in height, not stretched in width.
- Landmarks displaced: Holy Sepulchre by 66 m, north-west corner of the rampart by 86 m against a plain scaling.
- 188 m of painted street per hectare; median width 28 m (quartiles 23 and 36). Painted streets cover 47 % of the free ground of the quarter.
- A model trained to predict which real lanes he keeps did no better than chance (76 % against 79 % for "always kept"): do not reuse.

## How the author cuts his blocks (861 houses, 87 models, whole map)

- Footprint of a house: median 83 m2 (quartiles 50 and 127); median sides 7.4 x 10.6 m.
- 97 % of the houses touch or overlap a neighbour; 70 % overlap one over more than 10 % of their footprint (median 23 %).
- 85 packs of houses; median 5 houses, maximum 70; 20 isolated houses.
- Packs of 4 houses and more (48): 35 x 60 m in median; ground covered at 64 %; **75 houses per hectare**; 3 different models for 4 houses.
- Alignment: 71 % of the houses of a pack within 5 degrees of the angle of the pack.
- Passages lined on both sides: median 10.8 m, quartiles 4.3 and 19.7; 20 % under 4 m.
- 56 closed courts, free central area 36 m2 in median.
- Relief: the ground is already sculpted in plateaus; 62 % of neighbouring terrace slabs at the same level; median step 5.7 m; houses placed at ground level (within 0.5 m); median slope 25 % under the houses.
- Street arches `crusader_jerusalem_road_arcade-tiny` (span 5.1 m, 1 m thick): 50 placed, in series of 2 to 5, 9.6 m to the next arch in median; 66 % over a painted wide street.
- Two large sabats exist (31 x 15 m and 23 x 21 m), too big for lanes; a small sabat with a room over the lane would be a module to create.

## Rules used by the generator (retained version `mix7.py`)

- Threshold to turn a lane into stairs: 8 % of slope (chosen, not a limit of the game).
- A module is accepted on a slope if the ground varies by 11 m at most under its footprint (two heights of kit retaining wall); on a stone plateau, in terraces beyond 5.5 m.
- **Stairs first:** stretches above 8 % are lengthened by 4 m at each end and get modules on both sides before anything else; then façades on wide streets; then the other lanes.
- Street arch on lanes of 5 m or less lined on both sides (house within 3 m of the edge) over at least 6 m: one every 9.6 m or so, 5 at most per series.
- The old painted trace of a moved wide street is given back to the blocks (2 480 m2 on Jerusalem).
- Module sizes are those of the plates, not of finished models: 8 x 7, 8 x 7.5, 8 x 10, 10.8 x 8.4, 14.6 x 9.5, 15.4 x 13.4.

## Retained sketches (Christian quarter)

- **Wide streets after the move:** Sepulchre street 18 m wide; Patriarch street 14 m wide on axis X 661, Y 1150 to 1316.
- **South, playable:** 130 modules, 93 per hectare (author 75), 62 % covered (author 64 %), 69 on a stone plateau, 14 terraced (9.6 m at most), 25 street arches. Stairs 240 m: 75 m lined on both sides, 92 m on one side, 73 m bare. Counted per side (480 m): 242 m with a house, 113 m against paint, existing buildings or rampart, 73 m outside the zone, 43 m another lane or court, 9 m free and unfilled: 96 % of the sides where a house can stand have one.
- **North, decor:** garden belt of 22 m, one real lane extended as a dead end of 10 m to 3 m from the display rampart; 141 modules, 63 % covered. Four rampart joints still not hidden.
- **Whole quarter:** 312 modules (130 south, 41 around the Holy Sepulchre, 141 north) plus the Patriarch's palace. By type: flat-roof 8 x 7: 121; corner house 8 x 7.5: 88; workshop 8 x 10: 52; merchant 10.8 x 8.4: 27; 14.6 x 9.5: 20; 15.4 x 13.4: 4.
- **Against the real plan, south, before the lanes were re-set:** real lanes 109 m per hectare, sketch 413 m per hectare; ground farther than 10.6 m from a lane 35 % real, 1 % sketch; 88 % of the real lanes followed within 10 m.

## Known defects and limits

- Denser than the author (93 against 75 modules per hectare) for an equal covered share: the modules of the sketch are smaller than his placed houses.
- In the version just before the retained one (`mix6.py`), 47 modules needed a base of more than 3 m, 12 of them in terraces; not recounted on `mix7.py`. To judge on a grey volume before modelling.
- Arch span 5.1 m against lanes of 3 to 4 m: the arch runs 0.5 to 1 m into each house; not checked on the models.
- One real lane overshoots into the moved Patriarch street (should stop near X 654); its stair is counted wrongly. Not corrected.
- No verified historical source on the frequency of sabats in 13th century Jerusalem (a web search gave nothing usable): the rules come from the author's assets and habits.
- The generator uses random draws: two runs give slightly different counts (146 then 141 modules in the north).
