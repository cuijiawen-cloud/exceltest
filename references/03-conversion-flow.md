# 03 Conversion Flow

## Phase 1: Inspect

Read workbook metadata, sheet names, used ranges, formulas, named ranges, merged cells, comments, number formats, data validation, cached values, cell fill styles, and the three color zones in the `Calculator` sheet.

Do not trust the file extension. If an uploaded file has a misleading extension such as `.txt` but the content is a valid `.xlsx` package, treat it as `.xlsx`.

`.xlsx` is a ZIP package containing XML files. A low-level inspection path may unzip the workbook and read files such as:

```text
xl/workbook.xml
xl/sharedStrings.xml
xl/worksheets/sheet1.xml
xl/worksheets/sheet*.xml
xl/styles.xml
```

Use these XML files to extract:

- cell positions such as `A1`, `B2`, `D5`;
- raw values;
- text labels from shared strings;
- formulas;
- sheet names and relationships;
- cell style indexes and fill colors;
- number formats and cached formula results when available.

When available, run:

```bash
python3 scripts/inspect_xlsx.py <workbook.xlsx> --out workbook-inspection.json
```

The script performs low-level `.xlsx` ZIP/XML inspection with Python standard library only. Use its output as the starting point, then apply the fill-color zone rules in this document.

Required output:

```text
workbook-inspection.json
```

The inspection should list:

- sheets found;
- whether the `Calculator` sheet exists;
- whether red, yellow, and green fill colors can be parsed as input, calculation, and output zones;
- formulas by sheet and cell;
- raw cells by address, value, formula, resolved text label, style index, fill color, and inferred zone;
- candidate unsupported features;
- named ranges;
- workbook-level warnings.

## Phase 2: Parse

Parse the `Calculator` sheet zones by background fill:

- red-filled cells as inputs;
- yellow-filled cells as calculation formulas and intermediate values;
- green-filled cells as outputs.

Then parse optional `Meta`, `Lookups`, `TestCases`, and `UI` sheets when present.

Required output:

```text
contract-parse.json
```

The parse result should include normalized field definitions and all contract errors.

When the workbook is parsed from raw XML, reconstruct the visible table from cell addresses, shared strings, and fill styles before applying the red/yellow/green zone rules.

## Phase 3: Model

Build `calculator-model.json`.

Minimum shape:

```json
{
  "meta": {},
  "inputs": [],
  "outputs": [],
  "sheets": {},
  "formulas": [],
  "formulaLogicSummary": [],
  "lookups": [],
  "testCases": [],
  "warnings": []
}
```

Rules:

- Preserve original cell references.
- Preserve formulas as formula strings.
- Preserve raw formula cells even if a later phase translates simple formulas into UrhoX Lua.
- Track each input key to its red-zone `value` cell.
- Track formulas in the yellow calculation zone.
- Track each output key to its green-zone `value_or_formula` cell or output formula.
- Include formatting and unit metadata.
- Include a short `formulaLogicSummary` only after formulas have been extracted, for example "multiply input A by B", "divide A by B", or "average intermediate results".

## Phase 4: Generate

Generate an UrhoX interactive tool from `calculator-model.json`.

Required output shape:

```text
urhox-tool/
  tool.json
  main.lua
  calculator-model.json
```

Optional preview-only output:

```text
calculator.html
```

Rules:

- Generate the first UrhoX view from the red input zone.
- Allow users to manually enter or change input values.
- Build the UI with UrhoX components such as `TextField` for inputs, `Button` for calculation, and `Label` for output display when those components are available.
- Provide a clear calculate button.
- After the user clicks calculate, run the yellow calculation zone and display green output-zone values.
- Treat output-zone values as display-only; do not generate editable controls for outputs.
- Do not display the calculation zone in the user-facing UrhoX UI.
- Do not require the original Excel workbook at runtime.
- Keep calculation logic separate from visual theme when using multi-file output.

## Phase 5: Validate

Run default workbook values and every `TestCases` row.

Required output:

```text
validation-report.md
```

The report must include:

- skill version and Git commit;
- workbook title and contract version;
- formula engine or calculation strategy;
- test case count;
- passed cases;
- failed cases;
- unsupported formulas;
- ambiguous mappings;
- production readiness.
