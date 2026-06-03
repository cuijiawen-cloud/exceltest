---
name: taptapmaker-excel-calculator
description: Convert user-provided color-zoned Excel calculator workbooks into UrhoX interactive web tools through TapTapMaker. Use when the user says they want to make a calculator, build a calculator from Excel, convert an Excel calculator into an UrhoX interactive tool, web page, or Maker tool, or provides an Excel workbook with red input cells, yellow calculation cells, green output cells, explicit formulas, and validation cases.
---

# TapTapMaker Excel Calculator

## Goal

Convert a user-provided color-zoned Excel calculator into an UrhoX interactive web tool while preserving the workbook's calculation behavior.

This skill is intentionally not a general "any Excel to UrhoX" converter. It works best when the workbook follows the six-step contract below and marks calculator regions by background fill color.

The source Excel workbook is supplied by the user at invocation time. The GitHub repository contains the skill instructions, templates, and helper scripts only; it should not contain the user's calculator workbook.

## Six-Step Workflow

1. Define the scenario.
   - Read `references/01-scenario-definition.md`.
   - Confirm the task is a user-provided fixed-format Excel calculator to UrhoX interactive web tool conversion.

2. Validate the input protocol.
   - Read `references/02-excel-input-protocol.md`.
   - Confirm the main calculator sheet uses red fill as the input zone, yellow fill as the calculation zone, and green fill as the output zone.

3. Run the conversion flow.
   - Read `references/03-conversion-flow.md`.
   - Use `scripts/inspect_xlsx.py` when a deterministic workbook inspection is useful.
   - Inspect, parse, build `calculator-model.json`, and generate the UrhoX interactive tool.

4. Apply formula rules.
   - Read `references/04-formula-rules.md`.
   - Preserve formulas with a spreadsheet formula engine unless manual translation is explicitly safe.

5. Produce and validate outputs.
   - Read `references/05-output-protocol.md`.
   - Return generated files and `validation-report.md`.

6. Follow the Maker Git invocation contract.
   - Read `references/06-maker-git-invocation.md`.
   - Record the pulled skill version, Git ref, and resolved commit.

## Decision Gates

- If the workbook is not the color-zoned calculator format, stop and ask the user to convert it to the input protocol.
- If required color zones, input mappings, or output mappings are missing, stop and report the broken contract.
- If formulas use blockers such as VBA, external workbook links, circular references, unsupported add-ins, or unsupported volatile behavior, stop unless the user approves a manual rewrite.
- If validation fails, do not mark the generated calculator as production-ready.

## Required Artifacts

Return these artifacts for every successful conversion:

```text
calculator-model.json
urhox-tool/
validation-report.md
```

## Template Files

Use the files in `assets/excel-template/` as content sketches for the first workbook template. When turning the sketch into an `.xlsx`, apply red fill to input cells, yellow fill to calculation cells, and green fill to output cells; the CSV files themselves cannot store background colors.
