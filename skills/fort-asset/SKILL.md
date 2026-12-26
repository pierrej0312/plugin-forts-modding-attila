---
name: fort-asset
description: Orchestrates the creation of a complete fortification asset for a Total War Attila mod (wall, tower, gate, citadel part, custom piece) from a brief to a pack working folder. Use when the user asks to "create a tower", "build a rampart", "make a gate", "new siege asset", "fort kit for Damascus / Aleppo / Krak", or wants an existing asset rebuilt, restyled or fixed.
---

# Fort asset: from brief to pack folder

The deliverable is always a **pack working folder**: every file that goes into the mod `.pack`, usable in TEd and WCE and playable in game. A `.blend` and a render sheet are intermediate deliverables, never the end.

Never invent. Anything not measured in files or tested in game is labelled as such in every report. Never modify WCE or the user's game files; produce test copies and install only on approval.

## Workflow

Run the steps in order. Do not skip a gate.

0. **Workspace.** Find and read `forts-workspace.json`. If it is missing or a path no longer exists, load the `fort-setup` skill first. Everything produced goes into the work folder; the game folder and the Assembly Kit are read only.

1. **Brief gate.** A brief can arrive in two ways; accept both and combine them:
   - **Conversation**: the user's request, answers to questions, and reference images if any.
   - **Research dossier**: research already done, as a markdown file handed over, or as a project folder or project knowledge base holding the research of a city (for example `mk1212/docs` for Jerusalem and Damascus). Search and read it before asking anything; never ask the user for what the dossier already answers. See `references/research-dossier.md`.

   Launch the `brief-intake` agent with the request, the attachments and the dossier location. If it returns missing items, ask the user for them (one batch of questions) before any modelling. Target: the right result in one or two prompts.
2. **History and gameplay opinions**, in parallel, before modelling:
   - `historian` agent: what existed at the mod's date, with sources. Give it the research dossier: it starts from it and searches the web only for the gaps and for claims without a source.
   - `gameplay-tester` agent: is the proposed layout playable, and what would make it interesting.
   Present both to the user with a recommendation. History, playability and stylisation are three separate opinions; the author decides.
3. **Reverse engineering.** Load the `fort-reverse-engineering` skill. Find the closest vanilla building, extract and measure it (pieces, joints, platforms, pipes, emitters, triangle count per LOD). Reuse vanilla conventions unless the author decided otherwise.
4. **Model.** Load `fort-modelling-rules`. Build by closed volumes and exact booleans, then openings, UV by atlas zone, corner chains, doors, dirt mask.
4 bis. **Textures.** Load `fort-textures`: check that every atlas the asset uses has its whole set of maps, decide whether the asset needs a new zone or atlas, and put what is missing in `textures_to_work/` with a brief. A provisional texture is allowed on render sheets if labelled.
5. **Tech file.** Load `fort-tech-file`. Generate the tech file together with the model, never afterwards (exception: the layout study of a whole site, done in plain volumes and approved before any tech): platforms, pipes, EF lines, emitters, hard outline, collision, and for walls the destruction states.
6. **QA gate.** Load `fort-qa` and run the scripted checks, then launch `geometry-qa`, `uv-texture-qa`, `tech-qa` and `art-director` in parallel on the result. For anything animated (wall collapses, joint ends, door leaves) also launch `animator-3d`: animations must be cheap (count the animated pieces against the vanilla clip and report the difference; on the kit walls the author kept blocks of 3 m in the second fall, so a higher count there is his decision, see `agents/animator-3d.md`) and good to watch (weight, staggered starts, no pop). Fix and re-run until every blocking item passes.
7. **Deliver.** Render sheet (atlas + dirt, compared with the reference face by face), `.blend` (Blender 4.3), test tech file, and the pack folder described in `references/pack-folder.md`. On the author's PC everything goes into the `working_models` tree described in `references/working-models-layout.md` (key naming, per-model folders, Textures, final_mod, db rows). State what was not tested in game and list remaining gaps with the reference.
8. **Write the rule.** Every correction the author or another dev asks for becomes a rule in the project docs the same day.

## Reporting

Lead with the result. Give numbers (triangles vs vanilla, platform points on floor, emitters with recess, passage widths). List what differs from the reference instead of letting the user discover it. Keep old versions; deliver new files with a version suffix.

9. **Place and test.** Before the author tests in game, load `fort-siege-map`: positions in TEd values, gates on the grid, outlines of the neighbours, zones, and the checks on the compiled tile. A bridge follows `fort-modelling-rules/references/bridges.md`.

## Current limits of the pipeline

Read the four findings files in date order: `references/findings-22-30-november-2026.md` (vanilla formats, wall, gate, tower and collapse in numbers, texture formats, joints, first decisions of the author), `references/findings-30-november-5-december-2026.md` (wall destruction and rubble mounds, very high walls, vanilla breach, tower and gate audits), `references/findings-5-15-december-2026.md` (city side of gates, leaves, citadel towers and walls, simulated falls, junctions) and `references/findings-december-2026.md` (facts about textures and BOB, dirt, LODs, doors, columns, junctions, destruction, tech and db rows, with their evidence) and `references/status.md` (last section first) before promising anything: it lists what was seen working in game, what failed and what is open. Open questions of the first weeks, each marked open, answered later or in conflict: `references/open-questions-22-nov-15-dec-2026.md`. The scripts still contain paths of the machine they were written on.

Read `references/delivery-gate.md` for the working method with the author, the final renders required before anything enters his pack, and the content of the final pack folder. Read `references/working-models-layout.md` for where everything goes on the author's PC and how a rebuilt building is installed.

Read `references/lessons-learnt.md` before starting any new asset: the mistakes already made on the Jerusalem kit, what had to be done instead, and the rule each one produced.

## Language (restored in 0.9.3 from 0.7.9)

Answer in the language the user writes in; write documents in the `doc_language` of `forts-workspace.json` (asked by `fort-setup`).
