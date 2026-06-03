# 05 Output Protocol

## Required Outputs

Every successful conversion must return:

```text
calculator-model.json
urhox-tool/
validation-report.md
```

## calculator-model.json

The model is the machine-readable bridge between Excel and the generated UrhoX interactive tool.

It must include:

- workbook metadata;
- normalized inputs;
- normalized outputs;
- formulas and source cells;
- lookup tables;
- test cases;
- units, precision, and formatting;
- warnings and unsupported features.

## UrhoX Tool Output

The final user-facing deliverable is an UrhoX interactive tool package:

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

Do not treat `calculator.html` as the final production deliverable unless the user explicitly asks for a standalone HTML preview.

Behavior requirements:

- the first UrhoX view is generated from the red input zone;
- input values are editable manually;
- a calculate action triggers calculation;
- outputs are displayed only after the user clicks calculate;
- outputs are read-only display values and must not be editable;
- the yellow calculation zone is not shown in the user-facing UrhoX UI;
- units are visible beside values;
- invalid input states are clear;
- default values match the workbook;
- output precision follows output-zone precision metadata or `Meta.default_precision`.

## tool.json

The UrhoX tool package should include a `tool.json` manifest with at least:

```json
{
  "type": "urhox_interactive_tool",
  "title": "",
  "entry": "main.lua",
  "model": "calculator-model.json",
  "version": "0.1.0"
}
```

## UrhoX UI Mapping

Use UrhoX UI components when available:

```text
input value  -> TextField
calculate    -> Button
output value -> Label
```

Rules:

- Create one editable `TextField` or equivalent input component for each red input-zone row.
- Create one calculate `Button`.
- Create one read-only `Label` or equivalent display component for each green output-zone row.
- Keep yellow calculation-zone logic inside Lua or the calculator runtime; do not create visible controls for it.
- Wire the calculate button to read input values, execute the translated formulas or formula engine, then update output labels.

## main.lua Structure

Generate `main.lua` with this structure:

```text
load model/constants
create root UI
create input TextFields
create calculate Button
create output Labels
define parsing helpers
define calculation helpers
define calculate()
bind calculate() to Button
initialize default input values
```

Required functions or equivalent blocks:

```lua
local model = require("calculator-model")

local inputs = {}
local outputs = {}

local function parseInputs()
  -- read TextField values, parse by inferred input type, return values or errors
end

local function calculate(values)
  -- execute translated formulas or formula engine logic
end

local function renderOutputs(results)
  -- update Label values only
end

local function onCalculate()
  local values, errors = parseInputs()
  if errors then
    -- show validation errors and stop
    return
  end
  local results, calcErrors = calculate(values)
  if calcErrors then
    -- show formula errors and stop
    return
  end
  renderOutputs(results)
end
```

Rules:

- Keep UI construction separate from calculation logic.
- Keep output labels read-only.
- Keep all generated formula code in one clearly marked calculation block.
- Put generated helper functions above the calculation block.
- Never require the original Excel file at runtime.
- Use `calculator-model.json` as the traceable source of field names, units, formulas, and output metadata.

## Generic UI Type Mapping

Map input types to controls:

```text
number   -> numeric input, optional slider when UI.control=slider
integer  -> numeric input with step=1
percent  -> numeric input with percent label
select   -> select or segmented control
boolean  -> checkbox or toggle
text     -> text input
```

Group inputs and outputs by `group`, sorted by `order`.

## validation-report.md

The report must include:

- skill version;
- resolved Git commit;
- workbook title;
- workbook contract version;
- calculation strategy;
- test cases run;
- pass/fail counts;
- failed case details;
- blockers;
- warnings;
- readiness status.

Use readiness status:

```text
ready
ready_with_warnings
blocked
validation_failed
```

Production-ready means:

- required workbook checks pass;
- formula support checks pass or warnings are accepted;
- validation passes within tolerance;
- generated UI loads without runtime errors;
- the report records the skill Git commit and workbook version.
