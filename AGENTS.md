# forts-modding-attila: guidance for any coding agent

This repository is a skill pack for building fortification assets (walls, towers, gates, citadel parts) for Total War: Attila mods. It was written for Claude and is laid out so that other agents (Codex and ChatGPT, Gemini CLI) can use the same files.

## How to use this repository

- The knowledge lives in `skills/<name>/SKILL.md`, each with a `references/` folder. Read a skill's `SKILL.md` when its description matches the task, then only the reference files it points to.
- Start any asset request with `skills/fort-asset/SKILL.md`. On first use, or when `forts-workspace.json` is missing from the work folder, start with `skills/fort-setup/SKILL.md`.
- `agents/*.md` are review roles: `brief-intake`, `historian`, `gameplay-tester`, `geometry-qa`, `uv-texture-qa`, `tech-qa`, `art-director`, `animator-3d`. If your environment can launch sub-agents, launch one per file with the file body as its instructions and only the inputs listed there. If it cannot, perform each review yourself, one role at a time, as a separate pass that re-reads the files and does not rely on what you remember from building.
- `scripts/` is the reference Blender pipeline of the MK1212 Jerusalem kit. It still contains absolute paths of the machine it was written on; read it to see how a rule is implemented before running anything.

## Rules that always apply

1. Never invent. A statement is measured in files, sourced, or labelled "not verified". Say at each delivery what was not tested in TEd or in game.
2. The game folder, the Assembly Kit and WCE are read only. Work on copies in the work folder. Install nothing into game files without the author's approval.
3. Never overwrite a file the author edited; deliver a new version with a suffix and keep the old one.
4. Measure vanilla before designing (`skills/fort-reverse-engineering`).
5. Openings in registers, aligned and symmetric; every walkable place at least 4.0 m wide; corner chains on main outer corners; dirt on every piece; towers and gates indestructible.
6. History, playability and stylisation are three separate opinions; the author decides.
7. Every correction from the author or another dev becomes a written rule the same day, in the relevant `references/` file and in the mod's docs.
8. The final deliverable is a pack working folder, not a render.

## Tool names

The skills were written with Claude's tool names. Map them to your own: "question tool" is your way of asking the user structured questions; "launch an agent" is your sub-agent or task mechanism; "load a skill" is reading its `SKILL.md`.

## Status

Version 0.6. Nothing has been tested in game. See `skills/fort-asset/references/status.md` for what the pipeline does not do yet (LODs, rmv2 export, door animations, docking lines, final pack folder).

## Language

- Talk to the user in the language they write in (English, French, German, Russian, Italian...). The skills and agents are written in English; that is not a reason to answer in English.
- Written deliverables (rule documents, audit reports, briefs for texture artists) use the documentation language recorded in `forts-workspace.json` (`doc_language`). If it is missing, ask once and record it. A team that shares documents should agree on one language; English is the default for anything shared outside the author's own notes.
- Never translate identifiers: building keys, piece names (`piece01_destruct01`), file names, tech-file element names, script names and their options stay as they are.
- The pipeline scripts under `scripts/` carry French comments, messages and report keys (they come from the Jerusalem kit). When a user does not read French, explain what a script does and translate its report in your answer; do not rename anything in the scripts.

Author decision of 5 Dec 2026: every `.md` and `.py` file of this plugin is written in English (new scripts from now on; the existing French scripts are translated after the gates and final renders: comments, docstrings, messages and report keys, not identifiers). The author's own rule documents on his PC and in his Project stay in French. With the author, explain and ask in French.
