#!/usr/bin/env python3
"""Inspect an .xlsx workbook by reading its ZIP/XML structure.

This script intentionally uses only the Python standard library so the skill
can run in restricted Maker environments without installing Excel packages.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pkgrel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

INDEXED_COLORS = {
    "2": "FFFFFF",
    "3": "FF0000",
    "4": "00FF00",
    "5": "0000FF",
    "6": "FFFF00",
    "10": "008000",
    "13": "FF0000",
    "14": "FFFF00",
    "17": "800000",
    "43": "00FF00",
    "50": "008000",
}


def read_xml(zf: zipfile.ZipFile, name: str) -> ET.Element | None:
    try:
        return ET.fromstring(zf.read(name))
    except KeyError:
        return None


def shared_strings(zf: zipfile.ZipFile) -> list[str]:
    root = read_xml(zf, "xl/sharedStrings.xml")
    if root is None:
        return []
    values: list[str] = []
    for si in root.findall("main:si", NS):
        parts = [t.text or "" for t in si.findall(".//main:t", NS)]
        values.append("".join(parts))
    return values


def workbook_sheets(zf: zipfile.ZipFile) -> list[dict[str, str]]:
    workbook = read_xml(zf, "xl/workbook.xml")
    rels = read_xml(zf, "xl/_rels/workbook.xml.rels")
    if workbook is None:
        return []

    rel_map: dict[str, str] = {}
    if rels is not None:
        for rel in rels.findall("pkgrel:Relationship", NS):
            rid = rel.attrib.get("Id")
            target = rel.attrib.get("Target", "")
            if rid:
                if target.startswith("/"):
                    path = target.lstrip("/")
                elif target.startswith("xl/"):
                    path = target
                else:
                    path = "xl/" + target
                rel_map[rid] = path

    sheets: list[dict[str, str]] = []
    for sheet in workbook.findall("main:sheets/main:sheet", NS):
        rid = sheet.attrib.get(f"{{{NS['rel']}}}id", "")
        sheets.append(
            {
                "name": sheet.attrib.get("name", ""),
                "sheetId": sheet.attrib.get("sheetId", ""),
                "path": rel_map.get(rid, ""),
            }
        )
    return sheets


def column_name(address: str) -> str:
    match = re.match(r"([A-Z]+)", address)
    return match.group(1) if match else ""


def color_from_element(color: ET.Element | None) -> tuple[str | None, str | None]:
    if color is None:
        return None, None

    rgb = color.attrib.get("rgb")
    if rgb:
        normalized = rgb.upper()
        if len(normalized) == 8:
            normalized = normalized[2:]
        return normalized, f"rgb:{rgb}"

    indexed = color.attrib.get("indexed")
    if indexed:
        return INDEXED_COLORS.get(indexed), f"indexed:{indexed}"

    theme = color.attrib.get("theme")
    if theme:
        tint = color.attrib.get("tint")
        suffix = f":tint:{tint}" if tint is not None else ""
        return None, f"theme:{theme}{suffix}"

    return None, None


def parse_style_fills(zf: zipfile.ZipFile) -> list[dict[str, str | None]]:
    root = read_xml(zf, "xl/styles.xml")
    if root is None:
        return []

    fills: list[dict[str, str | None]] = []
    for fill in root.findall("main:fills/main:fill", NS):
        pattern = fill.find("main:patternFill", NS)
        rgb = None
        source = None
        pattern_type = None
        if pattern is not None:
            pattern_type = pattern.attrib.get("patternType")
            color = pattern.find("main:fgColor", NS)
            if color is None:
                color = pattern.find("main:bgColor", NS)
            rgb, source = color_from_element(color)
        fills.append({"rgb": rgb, "source": source, "patternType": pattern_type})

    style_fills: list[dict[str, str | None]] = []
    for xf in root.findall("main:cellXfs/main:xf", NS):
        try:
            fill_id = int(xf.attrib.get("fillId", "0"))
        except ValueError:
            fill_id = 0
        style_fills.append(fills[fill_id] if fill_id < len(fills) else {"rgb": None, "source": None, "patternType": None})

    return style_fills


def zone_for_fill(rgb: str | None) -> str | None:
    if not rgb or not re.fullmatch(r"[0-9A-Fa-f]{6}", rgb):
        return None

    r = int(rgb[0:2], 16)
    g = int(rgb[2:4], 16)
    b = int(rgb[4:6], 16)
    hue, lightness, saturation = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    hue_degrees = hue * 360

    if saturation < 0.18 or lightness < 0.08:
        return None

    if hue_degrees >= 345 or hue_degrees <= 15:
        return "input"
    if 35 <= hue_degrees <= 70:
        return "calculation"
    if 80 <= hue_degrees <= 160:
        return "output"
    return None


def cell_value(cell: ET.Element, strings: list[str]) -> str | None:
    if cell.attrib.get("t") == "inlineStr":
        parts = [t.text or "" for t in cell.findall(".//main:is//main:t", NS)]
        return "".join(parts)

    value = cell.find("main:v", NS)
    if value is None:
        return None
    raw = value.text or ""
    if cell.attrib.get("t") == "s":
        try:
            return strings[int(raw)]
        except (ValueError, IndexError):
            return raw
    return raw


def fill_for_cell(cell: ET.Element, style_fills: list[dict[str, str | None]]) -> tuple[str | None, str | None, str | None]:
    style_index = cell.attrib.get("s")
    if style_index is None:
        return None, None, None
    try:
        style_id = int(style_index)
    except ValueError:
        return style_index, None, None
    if style_id >= len(style_fills):
        return style_index, None, None
    fill = style_fills[style_id]
    return style_index, fill.get("rgb"), fill.get("source")


def inspect_sheet(zf: zipfile.ZipFile, sheet: dict[str, str], strings: list[str], style_fills: list[dict[str, str | None]]) -> dict:
    path = sheet.get("path") or ""
    root = read_xml(zf, path)
    cells: list[dict] = []
    zone_counts = {"input": 0, "calculation": 0, "output": 0}
    if root is None:
        return {**sheet, "cells": cells, "zoneCounts": zone_counts, "missingXml": True}

    for cell in root.findall(".//main:c", NS):
        address = cell.attrib.get("r", "")
        column = column_name(address)
        style_index, fill_color, fill_source = fill_for_cell(cell, style_fills)
        zone = zone_for_fill(fill_color)
        formula_el = cell.find("main:f", NS)
        formula = formula_el.text if formula_el is not None else None
        value = cell_value(cell, strings)
        if zone:
            zone_counts[zone] += 1
        cells.append(
            {
                "address": address,
                "column": column,
                "styleIndex": style_index,
                "fillColor": fill_color,
                "fillColorSource": fill_source,
                "zone": zone,
                "type": cell.attrib.get("t"),
                "value": value,
                "formula": formula,
            }
        )

    return {**sheet, "cells": cells, "zoneCounts": zone_counts}


def inspect(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        files = sorted(zf.namelist())
        strings = shared_strings(zf)
        style_fills = parse_style_fills(zf)
        sheets = workbook_sheets(zf)
        inspected = [inspect_sheet(zf, sheet, strings, style_fills) for sheet in sheets]
        return {
            "workbook": str(path),
            "isXlsxZip": True,
            "zoneDetection": "cell_background_fill",
            "files": files,
            "sharedStringCount": len(strings),
            "styleFillCount": len(style_fills),
            "sheets": inspected,
            "hasCalculatorSheet": any(s.get("name") == "Calculator" for s in inspected),
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect .xlsx ZIP/XML contents.")
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    try:
        result = inspect(args.workbook)
    except zipfile.BadZipFile:
        print(json.dumps({"workbook": str(args.workbook), "isXlsxZip": False}, ensure_ascii=False, indent=2))
        return 2

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
