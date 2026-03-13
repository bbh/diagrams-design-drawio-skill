# draw.io XML Reference

## Containers

- `Extras > Edit Diagram` exposes a single page as raw `<mxGraphModel>...</mxGraphModel>`.
- Saved `.drawio` and `.xml` files usually use `<mxfile><diagram>...</diagram></mxfile>`.
- A `<diagram>` element may contain a child `<mxGraphModel>` or a compressed text payload.

## Canonical New-File Skeleton

```xml
<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" type="device">
  <diagram id="page-1" name="Page-1">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="850" pageHeight="1100" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="service-a" value="Service A" style="rounded=1;whiteSpace=wrap;html=1;" parent="1" vertex="1">
          <mxGeometry x="80" y="140" width="140" height="60" as="geometry" />
        </mxCell>
        <mxCell id="service-b" value="Service B" style="rounded=1;whiteSpace=wrap;html=1;" parent="1" vertex="1">
          <mxGeometry x="320" y="140" width="140" height="60" as="geometry" />
        </mxCell>
        <mxCell id="edge-a-b" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;" parent="1" edge="1" source="service-a" target="service-b">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

## Logical Cells

- `mxModelCodec` writes the model as a flat sequence of cell nodes under `<root>`.
- Direct children of `<root>` can be bare `<mxCell>` nodes or wrapper nodes such as `<object>` that contain a single `<mxCell>`.
- When a wrapper is present, treat the wrapper `id` as the logical cell id if the inner `mxCell` does not have its own `id`.
- Use unique ids across every logical cell in the page.

## Vertex Pattern

- Set `vertex="1"`.
- Set `parent="1"` for the default layer unless the diagram intentionally uses other layers or groups.
- Include `<mxGeometry ... as="geometry" />`.
- For authored top-level nodes, provide explicit `x`, `y`, `width`, and `height`.

## Edge Pattern

- Set `edge="1"`.
- Set `parent="1"` for the default layer unless the existing file requires another parent.
- Set `source` and `target` when the endpoints are known.
- Include `<mxGeometry relative="1" as="geometry" />`.
- Optional waypoints live inside the geometry as child `mxPoint` elements.

## Canonical Root and Layer Cells

- New diagrams should contain root cell `0`.
- New diagrams should contain layer cell `1` with `parent="0"`.
- Put user-visible cells under layer `1` unless the user explicitly asks for multiple layers or the existing file must be preserved exactly.

## Compression

- draw.io documents may store compressed diagram XML as text inside `<diagram>`.
- For authored output, prefer uncompressed XML because it is easier to diff, review, and repair.
- Do not trust the `compressed` attribute by itself. Inspect whether the `<diagram>` actually contains child XML or encoded text.

## Sources

- `https://www.drawio.com/doc/faq/diagram-source-edit` for raw page XML in `Extras > Edit Diagram`
- `https://www.drawio.com/doc/faq/diagram-source-save` for saving page XML as `.drawio` or `.xml`
- `https://jgraph.github.io/mxgraph/docs/js-api/files/io/mxModelCodec-js.html` for the flat `<root>` cell sequence
- `https://jgraph.github.io/mxgraph/docs/js-api/files/io/mxCellCodec-js.html` for wrapper nodes that embed an `mxCell`
- `https://jgraph.github.io/mxgraph/docs/js-api/files/model/mxGeometry-js.html` for vertex and edge geometry behavior
- `https://jgraph.github.io/drawio-diagrams/` for real draw.io example files
- `https://drawio-app.com/blog/extracting-the-xml-from-mxfiles/` for compressed `<diagram>` payloads
- `https://github.com/jgraph/drawio/issues/3106` for the historical `compressed="false"` mismatch
