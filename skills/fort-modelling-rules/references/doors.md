# Door leaves

Leaves atlas: 2048 x 1024 at 113.8 px per metre. Script: `gh2_porte.py`; `vantaux_ref.py` extracts the validated leaves once so every gate reuses them.

- All gates of the kit share the same passage (9 x 8.5 m) and the same leaves.
- **V1 = the whole door seen from outside**, laid once over both leaves; **V2 = the whole door seen from the city**; V3 = edges. Never keep vanilla UVs: each leaf showed the whole texture.
- Two leaves of 4.5 x 8.5 m, 0.5 m thick, simple boxes.
- **Diagonal braces are real tilted planks**, UV rotated with the plank.
- **Closing bar modelled**, the most protruding piece on the city side, held by four cramps, in its own vertex group.
- Vertex groups prepared: left leaf, right leaf, bar.

To do: game files of the leaves piece (closed, open, opening, closing, broken) are still vanilla; animate the bar when the door is broken by a ram; decide what the bar does when the door opens normally; "broken door" state.

## Ground in front of a gate

The ram needs flat, straight ground up to the leaves. The model's threshold is at terrain level; the ground comes from the battle map, not from the building. A bent-entrance barbican may be more historical but blocks the ram's straight line: it is a gameplay decision for the author.

## Broken leaves and the closed-door slit (5 Dec 2026)

- **No slit between the closed leaves.** The shared leaves had a 4 mm gap at x = 0 (visible daylight line). The inner-edge vertices of both leaves sit at x = 0. A scripted check on any gate: the smallest |x| of the leaves mesh is 0.
- **Gate bodies and towers have no destruction state; only the leaves do.** Script: `scripts/kit2/vantaux_casses.py` (`KIT=<gate>`), one clip for every gate of the kit because they share passage and leaves.
  - Three bones: bar, left leaf, right leaf. The bar snaps and drops; one leaf bursts open toward the city on its hinges, rebounds and stays open against the passage wall; the other is torn off, falls flat toward the city and slides.
  - The broken static state (`piece02_destruct02`) is the last frame of the clip, so nothing pops at the state change.
  - Pitfalls met: a swing with the wrong sign opens the leaf toward the attacker (test: the open leaf must end at larger z than at rest); a hinge pivot at the leaf's mid-thickness and a 100 degree swing push the leaf into the passage wall (pivot on the city-side face, peak under 90 degrees, test |x| of the open leaf against the passage half-width); when rendering frames, hide every helper copy of the final pose or it shows in frame 0.
  - A leaf as tall as the passage is long sticks out on the city side once fallen (8.5 m leaf, 7 m of passage behind it): show it to the author.
- Render sheet of the clip: `RENDER="x,y,z,tx,ty,tz" SIDE=<name> python vantaux_casses.py`.
