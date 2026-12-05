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
- Stone is an open skin underneath (buried part removed); the walkway floor is a separate plane.
- 11 to 24 triangle pieces with walkway texture in damaged states are floor lids welded to fallen blocks.
- Stumps of a parapet left by the break (0.4 to 0.9 m) are intended.
- End pieces meet the main piece with a 0.2 to 0.5 m step at the facing edge.
- Second-collapse blocks rest then sink under ground; the mound rises from frame 0 like vanilla.

## Review protocol
- Geometry and animation reviews run on the assembled lot only, read-only, each in a fresh agent given the files and this list.
- After a review, fix, re-measure, then say what was not re-checked. Do not report a defect as fixed on the strength of the fix alone.
