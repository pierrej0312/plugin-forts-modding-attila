---
name: fort-setup
description: First-use setup of the fort modding workspace - locates the Total War Attila game folder (data and Assembly Kit), creates the work folder, records where atlases and textures are, and checks the required tools (Blender, Python, rmv2 add-on, pack tool). Use on first use of the plugin, when no forts-workspace.json is found, or when the user says "set up the fort plugin", "configure my workspace", "change the game folder", "where do the files go".
---

# Workspace setup

Nothing can be measured in vanilla or delivered as a pack folder without a configured workspace. Run this once per machine, and again whenever a path changes.

## 0. Is it already set up?

Look for `forts-workspace.json` at the root of the folders this session can reach. If it exists, read it, verify that each path still exists, report what changed and stop there. Otherwise run the steps below.

If the session cannot reach the user's computer at all, say so plainly and explain that the game folder and the work folder must be made available to the session first. Do not pretend a path was checked.

## 1. Ask, in one batch

Ask only what cannot be found by looking. Use the question tool when available.

1. **Game folder** of Total War: Attila (the folder that contains `data`).
2. **Work folder**: where research files, kits in progress and the pack output will live. Propose creating a new empty folder; never use the game folder.
3. **Existing atlases and textures**: does the user already have atlases or textures for this mod, and where? (diffuse, normal, gloss or specular, dirt map, atlas layout files)
4. **Existing research**: a folder of markdown research for the cities of the mod, if any.
5. **Mod name and key prefix** used for building names.

## 2. Verify the game folder (read only)

- `data` exists and contains the vanilla packs. The fort models and tech files measured so far were extracted from `models2.pack`.
- **Assembly Kit**: look for it inside the game folder. If it is not there, ask the user where it is installed; if it is not installed, ask them to install the Total War: ATTILA Assembly Kit from their Steam library tools, and stop the setup until it is done. TEd is part of it and is needed for the placement tests.
- Never write, move or delete anything in the game folder, the Assembly Kit or WCE. Work on copies in the work folder.

## 3. Check the tools

For each tool, test that it runs and record its path and version. If one is missing, tell the user exactly which one and ask them to install it; do not install software on their computer without asking.

| Tool | Needed for | Check |
|---|---|---|
| Blender 4.3 | building, baking dirt, rendering | run it headless with `--version`; delivered `.blend` files are 4.3: a file saved by Blender 5 crashes 4.3. Convert by saving in 4.5 LTS, then in 4.3, engine `BLENDER_EEVEE_NEXT`; the first bytes must read `BLENDER-v403` |
| Python 3 with numpy and Pillow | scripts outside Blender, render sheets | import test |
| rmv2 import/export add-on for Blender | reading vanilla models, exporting ours (`.rigid_model_v2`, `.anim`; it writes neither `_tech.cs2.parsed` nor `.cs2`: the tech is written by `scripts/tech/cs2rw.py`) | import test inside Blender's Python; not bundled with the plugin |
| WCE (read only) | checking platforms and tiles | compiled `wce.exe`, folder copied out of `Program Files`, RPFM schemas installed (Help > Update Manager); its source is not needed |
| A pack tool able to read Attila packs | extracting vanilla files, building the mod pack | ask which one the user uses and where |
| An image editor | atlases and textures are painted by the author | nothing to check |

Say where the scripts will run: on the user's computer, or in the session's own workspace with files staged back and forth. Rendering and dirt baking take minutes per asset on CPU.

## 4. Create the work folder

```
<work folder>/
  forts-workspace.json        configuration written by this skill
  research/<city>/            research dossiers (markdown), one folder per city
  references/<city>/<asset>/  reference images, with their date and what they show
  vanilla/<topic>/            read-only copies of extracted vanilla files
  atlas/<kit>/                atlases, texture sets, atlas layout json
  textures_to_work/<name>/    maps still to paint: brief, layout, UV template, diffuse to start from
  kits/<kit>/<asset>/         .blend versions, render sheets, check reports, test tech files
  pack/<mod>/                 output: files and folders to put in the .pack
  docs/                       rules and decisions of the mod
```

Do not move the user's existing files into this layout without asking. Record their current locations in the configuration instead.

## 5. Write `forts-workspace.json`

```json
{
  "mod": "", "key_prefix": "",
  "doc_language": "",
  "game_dir": "", "data_dir": "", "assembly_kit_dir": "",
  "work_dir": "",
  "research_dir": "", "atlas_dirs": [], "texture_dirs": [],
  "tools": { "blender": {"path": "", "version": ""}, "python": {"path": "", "version": ""},
             "rmv2_addon": {"path": "", "version": ""}, "pack_tool": {"name": "", "path": ""} },
  "scripts_run_on": "user_computer or session_workspace",
  "checked_on": ""
}
```

Leave a value empty rather than guessing it, and list the empty ones in the report.

## 6. Report

State what was found, what was created, what is missing and blocks which step (no Assembly Kit: no TEd test; no pack tool: no vanilla extraction; no atlases: renders without textures). Then offer the next step: start a research dossier for a city, or brief a first asset.

## Language (restored in 0.9.3 from 0.7.9)

Ask which language the written deliverables should use (rule documents, audit reports, texture briefs) and record it as `doc_language` in `forts-workspace.json`. Conversation always follows the language the user writes in. Identifiers, file names and script options are never translated. The older scripts under `scripts/` have French comments and report keys: explain and translate them in the answer for users who do not read French.
