# diagrams-design-drawio-skill

Portable draw.io XML skill for AI assistants that need to create, edit, repair, and validate diagrams.net diagrams as real `.drawio` or `.xml` artifacts.

## What this repo contains

- `diagrams-design-drawio/`: installable skill folder
- `diagrams-design-drawio/SKILL.md`: core workflow and authoring rules
- `diagrams-design-drawio/references/`: draw.io structure, layout, and reusable page patterns
- `diagrams-design-drawio/scripts/validate_drawio_xml.py`: deterministic XML validator for canonical and readability checks
- `diagrams-design-drawio/agents/openai.yaml`: OpenAI-compatible metadata for skill UIs

## Highlights

- Produces real draw.io XML, not pseudo-XML
- Prefers uncompressed, reviewable `mxfile` output for new diagrams
- Separates diagram validity from readability and visual QA
- Distinguishes dependency, async, and runtime connector semantics
- Supports reusable patterns for system overview, execution flow, and deployment view pages

## Install

Copy `diagrams-design-drawio/` into the skill or prompt-resource directory used by your AI system.

For Codex or other OpenAI-compatible local skill loaders, place the folder at a path such as:

```text
$CODEX_HOME/skills/diagrams-design-drawio/
```

You can also vendor the same folder into a repository-local `skills/` directory when the AI runtime supports local project skills.

## Validate a diagram

```bash
python3 diagrams-design-drawio/scripts/validate_drawio_xml.py --canonical --readability path/to/diagram.drawio
```

## License

MIT. See [LICENSE](LICENSE).
