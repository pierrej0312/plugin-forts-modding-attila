# Dirt masks

## What failed

- **Projection per facade**: on a model full of relief, merlons, parapet, brattices and wall overlap in the same island; streaks fell in blocks between merlons and nothing ran down the wall.
- Strengthening the mask fixes nothing if the dirt has almost the tint of the stone.

## Validated recipe (`kit2_salissures.py`)

1. `UVMap_1` = a non-overlapping unwrap of all pieces together (stone, walkway, ends), one mask per building.
2. Cycles bakes in that UV: ambient occlusion, world position and normal, atlas colour (to find the slits).
3. Per texel, in 3D: grime in hollows (occlusion); **streaks under everything that overhangs** (ray upward, distance to the overhang); washed band under high edges; wall foot; dirtier undersides; slits brown-black.
4. Mask 2048 x 1024, black = dirty.

## Rules

- Dirt must be well placed and at the right scale: always check by rendering the mask alone on the model.
- Under parapets, streaks start from the real crenels of the model, not from a regular step.
- **Every piece of a building gets dirt**, joint ends and walkway included, otherwise a cut shows.
- When an element that makes streaks stops before the end of the wall, extend it virtually for the computation.
- **A render sheet always shows atlas + dirt.** A sheet without dirt was taken for an oversight every time.
- Corner chains take the dirt of the wall under them.
- A face of a joint end glued against the main piece becomes visible when the wall breaks: it must not be dirtied like a hollow.
- Not verified: how the game shader combines dirt map and mask. The validated renders darken the dirt map at mix time (about x0.4); in game either a darker dirt map or the same setting will be needed.
- Two neighbouring modules must use the same recipe; streaks do not match to the pixel across a joint.
