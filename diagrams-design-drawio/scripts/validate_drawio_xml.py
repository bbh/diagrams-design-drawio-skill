#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path


TRUE_VALUES = {"1", "true", "yes"}
HTML_BREAK_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"<[^>]+>")


@dataclass
class CellEntry:
    logical_id: str
    wrapper: ET.Element
    cell: ET.Element
    parent: str | None
    source: str | None
    target: str | None
    is_vertex: bool
    is_edge: bool


@dataclass
class ValidationResult:
    diagrams: int = 0
    cells: int = 0
    vertices: int = 0
    edges: int = 0
    compressed_diagrams: int = 0
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def truthy(value: str | None) -> bool:
    return value is not None and value.strip().lower() in TRUE_VALUES


def find_first_child(element: ET.Element, child_name: str) -> ET.Element | None:
    for child in element:
        if isinstance(child.tag, str) and local_name(child.tag) == child_name:
            return child
    return None


def plain_label_lines(raw_value: str | None) -> list[str]:
    if raw_value is None:
        return []
    with_breaks = HTML_BREAK_RE.sub("\n", raw_value)
    plain_text = unescape(HTML_TAG_RE.sub("", with_breaks))
    return [line.strip() for line in plain_text.splitlines() if line.strip()]


def parse_xml(text: str, label: str, result: ValidationResult) -> ET.Element | None:
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        result.errors.append(f"{label}: XML parse error: {exc}")
        return None


def try_parse_xml(text: str) -> ET.Element | None:
    try:
        return ET.fromstring(text)
    except ET.ParseError:
        return None


def decode_diagram_payload(payload: str, label: str, result: ValidationResult) -> ET.Element | None:
    stripped = payload.strip()
    if not stripped:
        result.errors.append(f"{label}: empty <diagram> payload")
        return None
    if stripped.startswith("<"):
        return parse_xml(stripped, label, result)

    padded = stripped + ("=" * (-len(stripped) % 4))
    decoded: bytes | None = None

    try:
        decoded = base64.b64decode(padded, validate=True)
    except Exception:
        result.errors.append(f"{label}: diagram payload is neither raw XML nor base64 text")
        return None

    inflate_attempts = (
        ("raw-deflate+url-decode", lambda: urllib.parse.unquote(zlib.decompress(decoded, -15).decode("utf-8"))),
        ("zlib+url-decode", lambda: urllib.parse.unquote(zlib.decompress(decoded).decode("utf-8"))),
        ("raw-deflate", lambda: zlib.decompress(decoded, -15).decode("utf-8")),
        ("zlib", lambda: zlib.decompress(decoded).decode("utf-8")),
    )

    for _, loader in inflate_attempts:
        try:
            xml_text = loader()
        except Exception:
            continue
        parsed = try_parse_xml(xml_text)
        if parsed is not None:
            return parsed

    result.errors.append(f"{label}: could not decode compressed diagram payload")
    return None


def resolve_models(root: ET.Element, result: ValidationResult) -> list[tuple[str, ET.Element, bool]]:
    root_name = local_name(root.tag)
    if root_name == "mxGraphModel":
        return [("diagram[1]", root, False)]
    if root_name != "mxfile":
        result.errors.append(
            f"document root <{root_name}> is not supported; expected <mxGraphModel> or <mxfile>"
        )
        return []

    models: list[tuple[str, ET.Element, bool]] = []
    diagram_index = 0
    for child in root:
        if not isinstance(child.tag, str) or local_name(child.tag) != "diagram":
            continue
        diagram_index += 1
        label = f"diagram[{diagram_index}]"
        model = find_first_child(child, "mxGraphModel")
        if model is not None:
            models.append((label, model, False))
            continue
        parsed = decode_diagram_payload(child.text or "", label, result)
        if parsed is not None:
            models.append((label, parsed, True))

    if diagram_index == 0:
        result.errors.append("<mxfile> does not contain any <diagram> elements")

    return models


def build_cell_entry(node: ET.Element, label: str, result: ValidationResult) -> CellEntry | None:
    if local_name(node.tag) == "mxCell":
        cell = node
        wrapper = node
    else:
        cell_children = [
            child
            for child in node
            if isinstance(child.tag, str) and local_name(child.tag) == "mxCell"
        ]
        if len(cell_children) != 1:
            result.errors.append(
                f"{label}: <{local_name(node.tag)}> must contain exactly one child <mxCell>"
            )
            return None
        wrapper = node
        cell = cell_children[0]

    logical_id = cell.attrib.get("id") or wrapper.attrib.get("id")
    if not logical_id:
        result.errors.append(
            f"{label}: <{local_name(wrapper.tag)}> is missing a logical cell id"
        )
        return None

    return CellEntry(
        logical_id=logical_id,
        wrapper=wrapper,
        cell=cell,
        parent=cell.attrib.get("parent") or wrapper.attrib.get("parent"),
        source=cell.attrib.get("source") or wrapper.attrib.get("source"),
        target=cell.attrib.get("target") or wrapper.attrib.get("target"),
        is_vertex=truthy(cell.attrib.get("vertex") or wrapper.attrib.get("vertex")),
        is_edge=truthy(cell.attrib.get("edge") or wrapper.attrib.get("edge")),
    )


def validate_geometry(entry: CellEntry, label: str, canonical: bool, result: ValidationResult) -> None:
    geometry = find_first_child(entry.cell, "mxGeometry")
    if not entry.is_vertex and not entry.is_edge:
        return
    if geometry is None:
        result.errors.append(f"{label}: cell '{entry.logical_id}' is missing <mxGeometry>")
        return

    if entry.is_vertex:
        if geometry.attrib.get("width") is None or geometry.attrib.get("height") is None:
            result.errors.append(
                f"{label}: vertex '{entry.logical_id}' must declare geometry width and height"
            )
        if canonical and geometry.attrib.get("x") is None:
            result.errors.append(
                f"{label}: canonical vertex '{entry.logical_id}' must declare geometry x"
            )
        if canonical and geometry.attrib.get("y") is None:
            result.errors.append(
                f"{label}: canonical vertex '{entry.logical_id}' must declare geometry y"
            )

    if entry.is_edge and not truthy(geometry.attrib.get("relative")):
        message = (
            f"{label}: edge '{entry.logical_id}' should use "
            "<mxGeometry relative=\"1\" as=\"geometry\" />"
        )
        if canonical:
            result.errors.append(message)
        else:
            result.warnings.append(message)


def validate_model(
    label: str,
    model: ET.Element,
    compressed: bool,
    canonical: bool,
    readability: bool,
    result: ValidationResult,
) -> None:
    if local_name(model.tag) != "mxGraphModel":
        result.errors.append(f"{label}: expected <mxGraphModel>, found <{local_name(model.tag)}>")
        return

    result.diagrams += 1
    if compressed:
        result.compressed_diagrams += 1
        result.warnings.append(
            f"{label}: uses a compressed <diagram> payload; prefer uncompressed XML when authoring new files"
        )

    root_node = find_first_child(model, "root")
    if root_node is None:
        result.errors.append(f"{label}: <mxGraphModel> is missing <root>")
        return

    entries: dict[str, CellEntry] = {}
    parentless_ids: list[str] = []

    for child in root_node:
        if not isinstance(child.tag, str):
            continue
        entry = build_cell_entry(child, label, result)
        if entry is None:
            continue
        if entry.logical_id in entries:
            result.errors.append(
                f"{label}: duplicate logical cell id '{entry.logical_id}'"
            )
            continue
        entries[entry.logical_id] = entry
        if entry.parent is None:
            parentless_ids.append(entry.logical_id)
        if entry.is_vertex:
            result.vertices += 1
        if entry.is_edge:
            result.edges += 1
        validate_geometry(entry, label, canonical, result)

    result.cells += len(entries)

    for entry in entries.values():
        if entry.parent and entry.parent not in entries:
            result.errors.append(
                f"{label}: cell '{entry.logical_id}' references missing parent '{entry.parent}'"
            )
        if entry.source and entry.source not in entries:
            result.errors.append(
                f"{label}: edge '{entry.logical_id}' references missing source '{entry.source}'"
            )
        if entry.target and entry.target not in entries:
            result.errors.append(
                f"{label}: edge '{entry.logical_id}' references missing target '{entry.target}'"
            )

    if not parentless_ids:
        result.errors.append(f"{label}: no root cell was found")
    elif len(parentless_ids) > 1:
        result.warnings.append(
            f"{label}: multiple parentless cells found ({', '.join(sorted(parentless_ids))})"
        )

    root_message = f"{label}: canonical root cell id '0' is missing"
    layer_message = f"{label}: canonical layer cell id '1' with parent '0' is missing"

    if "0" not in entries:
        if canonical:
            result.errors.append(root_message)
        else:
            result.warnings.append(root_message)

    layer_parent = entries["1"].parent if "1" in entries else None
    if layer_parent != "0":
        if canonical:
            result.errors.append(layer_message)
        else:
            result.warnings.append(layer_message)

    if readability:
        validate_readability(label, entries, result)


def validate_readability(
    label: str,
    entries: dict[str, CellEntry],
    result: ValidationResult,
) -> None:
    vertex_count = 0
    edge_count = 0

    for entry in entries.values():
        lines = plain_label_lines(entry.wrapper.attrib.get("value") or entry.cell.attrib.get("value"))
        if entry.is_vertex:
            vertex_count += 1
            if len(lines) > 3:
                result.warnings.append(
                    f"{label}: vertex '{entry.logical_id}' uses {len(lines)} label lines; prefer at most 3"
                )
            for line in lines:
                if len(line) > 24:
                    result.warnings.append(
                        f"{label}: vertex '{entry.logical_id}' has a label line longer than 24 characters"
                    )
                    break

        if entry.is_edge:
            edge_count += 1
            edge_label = " ".join(lines)
            if edge_label:
                if len(edge_label.split()) > 3:
                    result.warnings.append(
                        f"{label}: edge '{entry.logical_id}' label should use 1 to 3 words"
                    )
                if len(edge_label) > 18:
                    result.warnings.append(
                        f"{label}: edge '{entry.logical_id}' label is longer than 18 characters"
                    )

    if vertex_count > 14 and edge_count > 18:
        result.warnings.append(
            f"{label}: page density is high ({vertex_count} vertices, {edge_count} edges); consider splitting the diagram"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate draw.io / diagrams.net XML structure."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="Path to a .drawio/.xml file, or '-' to read XML from stdin.",
    )
    parser.add_argument(
        "--canonical",
        action="store_true",
        help="Require the canonical new-diagram scaffold with cells 0 and 1.",
    )
    parser.add_argument(
        "--readability",
        action="store_true",
        help="Add readability-oriented warnings for long labels and dense pages.",
    )
    return parser.parse_args()


def read_input(path_arg: str) -> str:
    if path_arg == "-":
        return sys.stdin.read()
    return Path(path_arg).read_text(encoding="utf-8")


def main() -> int:
    args = parse_args()
    result = ValidationResult()

    try:
        xml_text = read_input(args.input)
    except OSError as exc:
        print(f"ERROR: could not read input: {exc}", file=sys.stderr)
        return 1

    root = parse_xml(xml_text, "document", result)
    if root is None:
        for error in result.errors:
            print(f"ERROR: {error}")
        return 1

    models = resolve_models(root, result)
    for label, model, compressed in models:
        validate_model(label, model, compressed, args.canonical, args.readability, result)

    for warning in result.warnings:
        print(f"WARNING: {warning}")
    for error in result.errors:
        print(f"ERROR: {error}")

    if result.errors:
        return 1

    print(
        "VALID: "
        f"{result.diagrams} diagram(s), "
        f"{result.cells} logical cell(s), "
        f"{result.vertices} vertex cell(s), "
        f"{result.edges} edge cell(s)"
    )
    if result.compressed_diagrams:
        print(
            f"INFO: decoded {result.compressed_diagrams} compressed diagram payload(s)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
