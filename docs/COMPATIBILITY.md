# Compatibility across assistants

One rule: **the repository root is the Claude plugin and stays that way.** Other assistants get manifests and generated files next to it; nothing that Claude loads is moved or duplicated. Checked against the vendors' documentation on 2026-12-04; no route other than Claude's validator has been run.

## Single sources

| Content | Source of truth | Generated from it |
|---|---|---|
| Skills | `skills/*/SKILL.md` and `references/` | nothing; every assistant reads them as they are |
| Review roles | `agents/*.md` | `.codex/agents/*.toml`, review skills in the OpenAI package, sections of `dist/knowledge.md` |
| Shared guidance | `AGENTS.md` | `GEMINI.md`, first section of `dist/knowledge.md` |
| Scripts | `scripts/` | copied into the OpenAI package |

Regenerate with `python tools/build_bundle.py` after any edit.

## Per assistant

| Component | Claude | Codex (local) | ChatGPT plugin | Gemini CLI | Chat only (GPT, Gem) |
|---|---|---|---|---|---|
| Manifest | `.claude-plugin/plugin.json` | `plugin.json` | `plugin.json` in the package | `gemini-extension.json` | none |
| Skills | `skills/` | `skills/` | `skills/` | `skills/` | `dist/knowledge.md` |
| Review roles | `agents/*.md` | `.codex/agents/*.toml` | converted to `review-*` skills | `agents/*.md` (preview feature, header not documented) | sections of the knowledge file |
| Guidance | skills only | `AGENTS.md` | skills only | `GEMINI.md` | `dist/custom-instructions.md` |
| Scripts, game folder | yes with file access | yes | depends on the surface | yes | no |

Facts behind the table:

- OpenAI's guide for existing Claude plugins keeps skills as they are and asks to convert commands and agents to skills; it reads `.claude-plugin/plugin.json` directly for a direct archive upload and needs at least one skill at `skills/<name>/SKILL.md`. Hooks must be removed (we have none).
- Codex custom agents are TOML files in `.codex/agents/` with `name`, `description` and `developer_instructions`; the documentation describes them for local Codex clients.
- Gemini CLI discovers extension skills in `skills/` and loads `GEMINI.md` by default.

## What we took from the "provider-agnostic architecture" proposal, and what we did not

Taken:

- Skills as the shared core, with progressive disclosure.
- A portable root `plugin.json` next to the Claude manifest.
- One source per review role, with generated per-platform forms.
- Generic wording in skills (no assistant-specific tool names without a mapping; see `AGENTS.md`).
- Property-based scenarios to compare assistants: planned, see below.

Not taken, on purpose:

- **`core/` and `adapters/` folders with generated Claude files.** Claude, Codex and Gemini CLI all discover `skills/` at the root of what they install. Moving the sources would break installation from the repository and make every edit depend on a build.
- **A canonical YAML format for agents.** It is not a standard; the Markdown files Claude already loads are the source and the other forms are generated from them.
- **An MCP server.** The plugin has no remote service to expose. It becomes relevant only if the Blender pipeline is offered as tools to assistants without file access.
- **Hooks.** None are needed, and they are the least portable component.
- **Per-platform zip releases committed to the repository.** The OpenAI package is built on demand into `dist/openai/` and ignored by git.

## Planned

- Scenario files in `tests/scenarios/` (a brief with missing references, a design with a 2 m walkway, a render with scattered slits) with expected properties, to run on each assistant and compare.
- Parametrised scripts with relative paths, which is also the main portability debt.
