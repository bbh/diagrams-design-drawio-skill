# draw.io Layout Reference

## Default Page Types

- System overview: actors, APIs, engines, stores, external systems
- Execution flow: scheduler, verification, locks, runtime, logs, recovery
- Deployment view: hosts, containers, queues, databases, secret stores

If a request mixes more than one of those, default to multiple pages.

## Readability Rules

- One page should answer one primary question.
- Main flow should read left to right.
- Shared datastores and support systems should sit below the main flow when possible.
- External systems should sit on the far right when possible.
- Prefer white space over density.
- Prefer duplicated context across pages over overloaded pages.

## Naming and Abstraction

- Match label specificity to the prompt and the audience.
- For reusable or product-agnostic diagrams, default to role labels such as `Database`, `DBMS`, `Message Broker`, `Queue`, `Secret Store`, `Source Control`, or `Target Systems`.
- Use exact product names only when the user supplied them or when the technology materially changes operations, failure modes, security, scaling, or runbooks.
- Keep one page at one abstraction level whenever possible; avoid mixing `Database` on one edge and `PostgreSQL` on another unless the distinction is intentional.
- If concrete examples help, keep them as examples in reasoning, not as mandatory labels.

## Label Limits

- Vertex labels: prefer 2 to 5 words per line.
- Vertex labels: hard limit 3 lines unless the user explicitly wants a dense reference diagram.
- Edge labels: prefer 1 to 3 words.
- Move detail into notes instead of long edge labels.

## Edge Routing Rules

- One edge should express one meaning.
- Do not use a single long connector as a shared transport path for unrelated relationships.
- Do not let same-color or same-class edges visually collapse into one shared trunk unless the system truly has a shared bus or aggregation point.
- For long edges, set explicit exit and entry anchors and add waypoints.
- Route around labels and notes, not through them.
- Do not route an edge so close to an unrelated dependency that it visually suggests a false connection.
- If an edge visually looks disconnected in preview, treat that as a failure even if the XML is structurally valid.

## Edge Semantics

- Distinguish connector meaning whenever a page mixes more than one relationship type.
- Use both color and line style; do not rely on color alone.
- Recommended default classes:
  - dependency or access: gray solid arrow from caller to dependency
  - async message or wake-up: orange dashed arrow from publisher to consumer
  - runtime action: blue solid arrow from runner or actor to the acted-on system
  - explicit bidirectional sync: paired labeled arrows or a clearly marked double-headed connector
- For databases, secret stores, and similar dependencies, point the arrow from the component that initiates the query, read, or write.
- Do not draw a datastore or secret store as if it pushes state unless that push is truly part of the system behavior.
- Add a small legend whenever 2 or more connector classes appear on the same page.

## Architecture Defaults

- For SRE-facing diagrams:
  - page 1: system overview
  - page 2: request or execution flow
- Show state stores, message brokers, secret providers, source control, and target systems as distinct dependencies when they matter to the story.
- Show database and secret-store access as caller-driven unless the system truly uses pushed state or callbacks.
- Show brokers and queues as async wake-up or event paths, not as general shared transport lines.
- Show source control and target systems as separate external systems unless the user explicitly wants a tighter abstraction.
- If one component talks to multiple external systems, route those edges independently or separate the externals so the paths do not look like one combined channel.
- Do not imply a flow direction between source control and target systems unless that is truly part of the system.

## Visual QA Checklist

- Can the main story be understood in under 10 seconds?
- Does every arrow visibly touch the correct source and target?
- Do any two unrelated edges appear to merge into one line?
- Do any labels sit directly on top of a connector?
- Can I tell access edges from async/event edges and runtime/action edges without guessing?
- Do dependency arrows point from the initiator to the dependency?
- Does any box need to be read word by word because the label is too long?
- Would splitting one page into two reduce crossings significantly?
