---
name: diagrams-design-drawio
description: Create, edit, repair, and validate draw.io / diagrams.net XML diagrams. Use when an AI assistant must turn concrete diagram requirements into valid `.drawio` or `.xml` files, modify existing mxGraphModel or mxfile content, decode or preserve compressed diagram payloads, or lint draw.io XML with explicit cells, geometry, styles, and references.
---

# draw.io XML

Produce working draw.io XML, not pseudo-XML. Emit concrete nodes, explicit geometry, and fully wired relationships that can be pasted into diagrams.net or saved as a `.drawio` or `.xml` file.

## Workflow

1. Choose the container before editing.
- Prefer an uncompressed `<mxfile>` wrapper for new files.
- Keep raw `<mxGraphModel>` only when the user is editing a single page via `Extras > Edit Diagram`, or when the existing artifact is already raw and the user wants a surgical edit.
- If the input file uses compressed `<diagram>` text, decode it before reasoning. Re-emit compressed content only when the user explicitly asks to preserve that encoding.

2. Capture a preflight before drawing.
- Decide the audience: SRE, developers, leadership, onboarding, or mixed.
- Decide the abstraction level: product-specific or role-based.
- Decide the page set: system overview, execution flow, deployment view, or a justified subset.
- Decide the connector classes the page needs: access, async, runtime, or explicit bidirectional sync.
- If any of those are not stated by the user, infer the least risky default and state it as an assumption.

3. Translate requirements into an explicit cell table before writing XML.
- List each page name and page id.
- List each vertex with `id`, label, parent, `x`, `y`, `width`, `height`, and style.
- List each edge with `id`, source, target, label, parent, and style.
- Record every unresolved item as a question or an assumption. Never hide it inside the XML.

4. Choose the diagram decomposition before drawing.
- Each page should answer one primary question.
- If the request mixes system context and runtime flow, default to at least 2 pages:
  - page 1: system overview or deployment context
  - page 2: execution flow, request flow, or failure/recovery flow
- Do not force topology, runtime sequence, and operational notes onto one crowded page.
- If you need a starting layout, pick the closest archetype from [references/patterns.md](./references/patterns.md).

5. Use readability-first layout rules.
- Keep the main story left-to-right.
- Put storage and shared support systems below the main flow unless the user requests another layout.
- Put external systems on the far right unless the user requests another boundary model.
- Match naming specificity to the prompt and audience. Default to role labels such as `Database`, `Message Broker`, or `Secret Store` unless the user supplied exact technologies or the product choice materially affects operations.
- Use one edge for one meaning. Do not create shared "highway" connectors that represent multiple unrelated flows.
- Do not visually merge unrelated edges into one trunk, even when they use the same connector class or color.
- If the page mixes dependency access, async messages, and runtime actions, make those edge classes visually distinct.
- Use color plus line style, not color alone, when more than one connector class appears on the same page.
- Add a small legend whenever a page uses 2 or more connector classes.
- Point dependency arrows from the caller to the dependency unless the user explicitly wants to show a pushed data flow.
- Keep vertex labels to at most 3 lines and prefer 2 to 5 words per line.
- Keep edge labels to 1 to 3 words. If a longer explanation is needed, move it into a note or the connected node.
- Prefer duplication across pages over cramming more detail into one page.

6. Use the canonical authoring pattern for new diagrams.
- Start every new page with the minimal root skeleton from [references/format.md](./references/format.md).
- Use unique ids.
- Put user-visible cells under layer `1` unless the user asked for multiple layers.
- Give every vertex a concrete `mxGeometry` with width and height.
- Give every edge an `mxGeometry relative="1" as="geometry"` and explicit `source` / `target` when the endpoints are known.
- For long or crowded connectors, use explicit `entryX`, `entryY`, `exitX`, `exitY`, and waypoint `mxPoint` values so the route is deliberate rather than accidental.

7. Keep the XML literal and complete.
- Do not emit placeholders such as `...`, `TODO`, `etc`, or "add more cells as needed".
- Do not omit geometry, parent references, or ids.
- Do not invent labels, links, metadata, or relationships that were not requested.
- If a default is necessary, state it in a short `Assumptions` block outside the XML.

8. Validate every artifact before returning it.
- Run `python3 scripts/validate_drawio_xml.py <path>` for existing files.
- Run `python3 scripts/validate_drawio_xml.py --canonical <path>` for newly authored diagrams.
- Run `python3 scripts/validate_drawio_xml.py --canonical --readability <path>` for new architecture diagrams or any page intended for human review.
- Fix all reported errors. For new diagrams, fix warnings too unless the user explicitly asked to preserve a non-canonical legacy structure.

9. Run a visual QA pass when a rendering or screenshot is available.
- Check that every arrow visibly touches the intended box.
- Check that no label sits on top of another edge.
- Check that no edge visually appears to continue through an unrelated box or label.
- Check that direction is obvious without reading every label.
- Check that connector style matches meaning: access, async message, runtime action, or explicit bidirectional sync.
- Check that stores and secret systems are not accidentally drawn as if they push data into callers.
- If the page still feels busy, split it again instead of squeezing labels tighter.

## Safe Defaults

Use these only when the user clearly wants a simple boxes-and-arrows diagram and has not specified a visual language:

- Node style: `rounded=1;whiteSpace=wrap;html=1;`
- Decision style: `rhombus;whiteSpace=wrap;html=1;`
- Start/end style: `ellipse;whiteSpace=wrap;html=1;`
- Connector style: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;`
- Dependency/access edge: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#6B7280;`
- Async message edge: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;dashed=1;strokeColor=#C2410C;`
- Runtime action edge: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#1D4ED8;`

If those defaults would change meaning, ask one concise question instead of guessing.

## Output Contract

- If the user asks for XML only, return XML only.
- If the user asks for explanation, keep the explanation short and list assumptions separately.
- If the user asks for a file, save `.drawio` or `.xml` according to the current artifact type unless they explicitly ask to convert formats.

## Resources

- Read [references/format.md](./references/format.md) when you need the exact structural invariants, compressed-vs-raw rules, or the minimal working XML skeleton.
- Read [references/layout.md](./references/layout.md) when you are authoring architecture or workflow diagrams and need layout rules, page decomposition guidance, or the visual QA checklist.
- Read [references/patterns.md](./references/patterns.md) when you want a reusable page archetype for system overview, execution flow, or deployment view.
- Run [`scripts/validate_drawio_xml.py`](./scripts/validate_drawio_xml.py) to catch missing ids, broken references, invalid wrappers, and non-canonical page scaffolding.
