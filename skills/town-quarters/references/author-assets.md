# The author's house assets: catalogue and how to build on them (30 December 2026)

## His recipe for a house (measured on FBX exports of his Hezekiah houses)

One object for the walls (20 to 114 faces), one for the corner chains, one for the details (about 95 % of the triangles), foundations down to -14 or -15 m, vegetation planes, a roof; one UV layer; exported in place. Most objects of his asset collections are named `Cube.xxx`: a module cannot be linked to an asset by its name; it has to be seen and measured.

## Reading his asset FBX without Blender

`scripts/town/assets/fbxread.py` reads a binary FBX 7400 in pure python; `sheet.py` draws numbered contact sheets (front and three-quarter view, width, height, depth). On `assets_christian_quarter.fbx` (root file of the author, read only): 120 objects, 119 meshes, 15 136 faces. Unit: 1 = 1 cm. Fronts face +Z, Y up. Materials: mostly `christian_details`, then `atlas window`, `christian_foundations`, `corner`, `plants`, `CHRISTIAN ROOF`. Catalogue numbers 1 to 117 are the sorted object names.

## Sizes to build on (width x height x depth, metres)

| Element | Asset | Size |
|---|---|---|
| Wall panel | `door 2.012`, `wall basic.030`, `wall basic.032`, `Plane.034` | 3.26 wide, 3.40 to 3.55 high |
| Larger panel | `wall basic.027` | 4.18 x 4.36 |
| Shop arch | `Cylinder.018` | 2.99 x 4.28 x 0.82 |
| Shop arch, deeper | `Cylinder.024` | 2.99 x 4.34 x 1.36 |
| Single arc | `Cylinder.019` | 4.97 x 2.69 x 0.91 |
| Wooden loggia | `Cube.652` | 2.90 x 5.44 x 2.04 |
| Balcony | `Cube.427` | 2.90 x 2.95 x 2.74 |
| Window | `Plane.035` | 2.00 x 2.58 x 0.87 |
| Small window | `Plane.043` | 1.28 x 1.65 x 1.16 |
| Parapet pierced with crosses | `Cube.433` | 4.63 x 1.56 x 0.71 |
| Balustrade | `Cube.436` | 4.83 x 1.57 x 0.44 |
| Banner | `Cube.681` | 1.36 x 3.42 |

A bay is therefore 3.26 m (panel) or 2.99 m (arch), and a level about 3.40 m, with a higher shop ground floor: the first house came out at 13 m for three levels, which the author accepted.

## Mistakes made, to avoid

- **`Cube.603`, `Cube.604` and four similar pieces (4.86 x 2.00) were taken for merlon walls.** The assembly render showed an irregular sloping wall top: they are not. Their real role is not known; ask the author before using a piece whose role was guessed from a thumbnail.
- **The plane of a piece that sits on the wall face was guessed** for two windows, one panel and the Acre arc, and the assembly rendered poorly. Measured offsets from the back: `door 2.012` 0.22 m; front face of `Cylinder.018` 0.78 m; `wall basic.032` 0.53 m. Ask for the FBX of one house he has already assembled: it gives every offset at once.
- Not identified yet: his Jerusalem parapet, his corner chain and foundation pieces.

## Open questions to the author

- Which piece is his Jerusalem parapet, and what the pieces taken for merlon walls are.
- Which plane of his windows and panels sits on the wall face (or an assembled house as reference).
- A mirrored variant of the corner house; a detachable rear stair.
