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
