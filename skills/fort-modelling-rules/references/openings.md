# Openings: arrow slits, windows, doors

## Placement is never random

Origin of the rule: on the first Damascus gate another dev wrote "the arrow slits don't match; they're more organized in the reference and kinda random in the generation". The slits were at 7, 12 and 18.8 m with no common axis.

- **Registers.** Openings sit in horizontal rows at a height common to all faces of the model.
- **Vertical alignment.** Openings of two registers are stacked on the same axis.
- **Centred or evenly spread** on each face, and **symmetric** about the model axis.
- **Start from the reference image**: count the registers, read their relative height and the position on each face before modelling. Heights read from a photo are estimates; say so.
- A face not visible on the reference follows the same rule and is reported as unverified.
- An opening is never placed "where room is left". If another element prevents following the reference (an arch too wide, a turret too low), say it and propose to fix the proportions.

Worked example, Damascus gate v2: two registers common to all faces (9.6 to 11.2 m and 15.6 to 17.2 m), one stacked pair in the middle of each tower face, of each oblique flank, of the outer side, and of the central block between arch and tower.

## Link with arrow emitters

Each firing slit matches one arrow emitter of the tech file and the reverse. When one moves, move the other, then re-run the check that there is a recess of 0.2 to 0.8 m in front of each emitter.

## Look

- Slits of towers, gatehouses, brattices and niches are **recessed 35 to 45 cm and darkened**. The tone is brown-black, not raw black, to suggest the inside of the tower.
- Small slits of rampart merlons are **real through holes**, not darkened.
- Do not add a black patch to the atlas. The back face of the recess has its UV folded onto transparent pixels of the chain band (their colour is black and the stone material ignores alpha; since 18 December these texels are filled with masonry, `uv-atlas.md`, so what the slits read now is to be checked: not re-measured `[open]`); the dirt mask adds about 60 percent dirt, which gives the brown. Not verified in game: it holds only if the DDS export keeps that black under the alpha.
- A slit never crosses a string course or a cornice.

## Doors and stairs seen through openings

- One must never see where a corridor ends. Behind a ground door: a landing, then a straight flight going up into the mass, sloped ceiling, last steps and back wall darkened so the top is lost in the dark.
- Never a dead-end corridor: behind an upper exit, a landing, steps going down, a quarter turn, darkness only at the very end.
- Little black overall: never a large black face seen from above.
