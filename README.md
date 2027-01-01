# forts-modding-attila

A Claude plugin for building **complete, placeable fortification assets for Total War: Attila mods**: walls, towers, gates, gatehouses, citadel parts and custom pieces, in the style of a given city and period.

It packages what was learned while building the MK1212 Jerusalem wall kit: the modelling rules, the logic-file rules, the habit of measuring vanilla before guessing, a set of review agents, and the Blender pipeline scripts.

The goal is that another dev of the mod gets the same level of quality on another city (Damascus, Aleppo, Cairo, Krak des Chevaliers) in one or two prompts. Textures and atlases are still painted by hand; the modelling and logic rules live here.

> **Status: v0.9.19 (31 December 2026). The Jerusalem kit and citadel are packed and played in game since 21 December.** Seen working in a battle: walls, towers and gates manned and crossed, stairs climbed, rams over relief bridges and through a gate glued to a wide bridge, captured towers firing for the side that holds them. Installed but not yet seen in game: the terre-plein ramp fix and the wall hit points of 31 December. What works, what failed and what is open is in `skills/fort-asset/references/status.md`, last section; the mistakes already made are in `skills/fort-asset/references/lessons-learnt.md`. The paragraph below describes v0.1 and is kept for the record.
>
> *v0.1:* The plugin reliably produces rule-compliant LOD 0 models with UVs, dirt masks and test tech files, judged on Blender renders and scripted checks. LODs, rmv2 export of the rebuilt models, door animations, docking lines and the final pack folder are not done. See `skills/fort-asset/references/status.md`.

## What is inside

### Skills

| Skill | Use |
|---|---|
| `fort-setup` | First use: game folder and Assembly Kit, work folder, atlases, tools check |
| `fort-asset` | The workflow from brief to pack working folder; start here |
| `fort-modelling-rules` | Geometry, UV per atlas zone, openings, corner chains, wood, doors, dirt, towers, gates, walls |
| `fort-textures` | Complete map sets per atlas, `textures_to_work` briefs, when a new atlas is needed |
| `fort-tech-file` | Platforms, pipes, EF lines, arrow emitters, hard outline, collision, destruction states |
| `fort-reverse-engineering` | How to extract and measure vanilla buildings before designing |
| `fort-qa` | The quality gate: scripted checks, review agents, delivery report |
| `town-quarters` | Streets, blocks and houses of a quarter inside a siege map: measuring the author's map, layout on relief with stairs and arches, reading his house concept plates, plans built on his own assets. Sketches and plans only; nothing tested in game |
| `fort-siege-map` | Placing the kit on a siege map and making it load and play: TEd coordinates, gates on the grid, wall zones, Lite Building zone, slopes, crashes at loading, checks on the compiled tile |

### Agents

| Agent | Role |
|---|---|
| `brief-intake` | Is there enough information and reference imagery? Returns the questions to ask |
| `historian` | What existed at the mod's date, with web sources; documented / plausible / stylisation |
| `gameplay-tester` | Playability and interest: widths, paths, siege engines, firing positions |
| `geometry-qa` | Floating or broken geometry, flipped faces, doubles, blades, triangle budget |
| `uv-texture-qa` | Stretched textures, wrong atlas zone, corner chains, slits, dirt |
| `tech-qa` | Tech file against the model and against a vanilla sibling |
| `art-director` | Fidelity to the reference, organisation of openings, coherence, finish |
| `house-plan-reviewer` | A house reading or plan sheet against the author's concept plate, hero view first, before the author sees it |
| `animator-3d` | Destruction and door animations: few pieces, weight, timing, no pop; cost against vanilla |

### Scripts (`scripts/`)

The reference implementation used for the Jerusalem kit (Blender 4.3 Python).

| Folder | Content |
|---|---|
| `gh2/` | Primitives with roles, exact booleans, gatehouse build, door leaves, first dirt recipe |
| `kit2/` | Common finishing library, wood library, walls, towers, gates, dirt bake, renders, checks, test tech generators, wall destruction states, bridging columns |
| `tech/` | `.cs2.parsed` reader and writer, tech generator, destruction logic |
| `clean/` | Cleaning of imported models, visibility proofs, rmv2 round trip |
| `van/` | Measuring and rendering vanilla buildings |
| `atlas/` | Layout of the MK1212 stone atlas (zones P1 to P9) |
| `town/` | Working scripts of the street layout of the Christian quarter, the asset FBX reader and the first house sheets (29 and 30 December 2026); none runs as is |
| `checks/` | Scripted checks run on tech files, models and compiled map tiles: platform normals and winding, points on floor, fire lists, LODs, poses, AI hints, bridge widths, map load |
| `pack_map/` | Pure python tools run on the author's PC: pack index, builders (whole pack, db fields only, named files only) and their read-backs, db codecs, compiled tile readers |
| `kit2/archive/` | Earlier versions kept for comparison |

Known debt: these scripts still contain absolute paths of the workstation they were written on and the Jerusalem kit keys. They show how each rule is implemented; they are not yet a parametrised tool. The older scripts have French comments, messages and report keys: the author asked (5 Dec 2026) for them to be translated after the gates and the final renders; identifiers stay (see Languages).

## Requirements

- Blender 4.3 with its Python, Cycles on CPU is enough.
- The community rmv2 import/export add-on for Blender (not bundled; install it yourself and respect its licence).
- A pack tool to read the vanilla packs. Vanilla files are read only; the plugin never writes to game files or to WCE.
- The kit's atlases (diffuse at least) to render with textures.

## Install

In Claude Code:

```
/plugin install forts-modding-attila --marketplace pierrej0312/plugin-forts-modding-attila
```

In the Claude app, add the packaged `forts-modding-attila.plugin` file.

## Other assistants (ChatGPT, Codex, Gemini)

The same `skills/` folder is used everywhere; only the manifest differs. None of these routes has been tested yet.

| Assistant | Files in this repository | How |
|---|---|---|
| Codex and the ChatGPT desktop app | `plugin.json`, `.agents/plugins/marketplace.json`, `AGENTS.md`, `.codex/agents/*.toml` | `codex plugin marketplace add pierrej0312/plugin-forts-modding-attila`, then install the plugin from the app. `AGENTS.md` is read when the agent works inside a clone of the repository |
| Gemini CLI | `gemini-extension.json`, `GEMINI.md` | `gemini extensions install https://github.com/pierrej0312/plugin-forts-modding-attila` |
| A custom GPT, a ChatGPT project or a Gemini Gem (chat only) | `dist/custom-instructions.md`, `dist/knowledge.md` | paste the first into the assistant's instructions and attach the second as its knowledge file |

Notes:

- The review roles in `agents/` are loaded as sub-agents only where the assistant supports that folder; elsewhere the assistant plays each role in turn, as `AGENTS.md` says.
- The chat-only route cannot reach the game folder or run Blender: it covers briefs, research, design decisions and reviews of renders, not building.
- To upload the plugin to ChatGPT, run `python tools/build_bundle.py` and use `dist/openai/forts-modding-attila.zip`: in that package the review roles are converted to `review-*` skills, as OpenAI's guide for Claude plugins asks.
- After editing a skill or a review role, run `python tools/build_bundle.py` to regenerate `dist/`, `GEMINI.md` and `.codex/agents/`.
- Design decisions and what was checked: `docs/COMPATIBILITY.md`.

## How to use

Ask for an asset and attach references:

> Build the corner tower of the Aleppo citadel for the mod (13th century). Photos attached: front, flank, city side. It connects to our 20 m wall modules.

The `fort-asset` skill then runs the brief gate, the history and gameplay opinions, the vanilla measurements, the build, the tech file, the QA gate and the delivery.

## Core rules in one page

1. Never invent: measured, sourced or labelled "not verified".
2. Closed volumes and exact booleans; clean geometry; no floating piece.
3. Openings in registers, aligned, symmetric; one emitter per firing slit.
4. Every walkable place at least 4.0 m wide, otherwise change the circulation.
5. Units go up and down through every tower: tunnel, doors, stairs.
6. Corner chains on the main outer corners; dirt on every piece; sheets with atlas and dirt.
7. Towers and gates are indestructible; walls have damaged and destroyed states and stay passable.
8. LOD 0 triangles of the same order as vanilla; LODs before any performance claim.
9. History, playability and stylisation are three opinions; the author decides.
10. Every correction becomes a written rule the same day.

## Contributing

When a model is corrected after feedback, add the rule to the relevant reference file with the date and the example, and update `status.md`. Keep old script versions in `archive/`.

## Languages (restored in 0.9.3 from 0.7.9)

The plugin is written in English and works in any language the assistant speaks: it answers in the language you write in, and writes documents in the language chosen at setup (`doc_language`). The older pipeline scripts under `scripts/` still have French comments, messages and report keys (known debt, like the absolute paths); identifiers are never translated.

Author decision of 5 Dec 2026: every `.md` and `.py` file of this plugin is written in English (new scripts from now on; the existing French scripts are translated after the gates and final renders: comments, docstrings, messages and report keys, not identifiers; this translation had not been done on 24 December 2026). The author's own rule documents on his PC and in his Project stay in French. With the author, explain and ask in French.
