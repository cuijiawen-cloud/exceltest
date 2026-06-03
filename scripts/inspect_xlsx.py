#!/usr/bin/env python3
"""Inspect an .xlsx workbook by reading its ZIP/XML structure.

This script intentionally uses only the Python standard library so the skill
can run in restricted Maker environments without installing Excel packages.
"""

from __future__ import annotations

import argparse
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


def zone_for_column(column: str) -> str | None:
    if "A" <= column <= "C":
        return "input"
    if "D" <= column <= "G":
        return "calculation"
    if "H" <= column <= "Z":
        return "output"
    return None


def cell_value(cell: ET.Element, strings: list[str]) -> str | None:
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


def inspect_sheet(zf: zipfile.ZipFile, sheet: dict[str, str], strings: list[str]) -> dict:
    path = sheet.get("path") or ""
    root = read_xml(zf, path)
    cells: list[dict] = []
    zone_counts = {"input": 0, "calculation": 0, "output": 0}
    if root is None:
        return {**sheet, "cells": cells, "zoneCounts": zone_counts, "missingXml": True}

    for cell in root.findall(".//main:c", NS):
        address = cell.attrib.get("r", "")
        column = column_name(address)
        zone = zone_for_column(column)
        formula_el = cell.find("main:f", NS)
        formula = formula_el.text if formula_el is not None else None
        value = cell_value(cell, strings)
        if zone:
            zone_counts[zone] += 1
        cells.append(
            {
                "address": address,
                "column": column,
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
        sheets = workbook_sheets(zf)
        inspected = [inspect_sheet(zf, sheet, strings) for sheet in sheets]
        return {
            "workbook": str(path),
            "isXlsxZip": True,
            "files": files,
            "sharedStringCount": len(strings),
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
