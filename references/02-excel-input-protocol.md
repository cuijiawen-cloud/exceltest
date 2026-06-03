# 02 Excel Input Protocol

## Workbook Shape

Each workbook represents one calculator.

The required primary sheet is:

```text
Calculator
```

The `Calculator` sheet is split into three zones by background fill color, not by column letters:

```text
red fill     Input zone
yellow fill  Calculation zone
green fill   Output zone
```

Optional sheets:

```text
Meta
Lookups
TestCases
UI
```

Do not use `A:C`, `D:G`, `H:Z`, merged cells, or visual position as the machine-readable zone meaning. Maker should rely on background fill color, row headers, keys, formulas, and cell references.

## Color Zone Detection

Background fill is the only zone signal inside the `Calculator` sheet:

- Red background fill marks input cells that users can edit in the generated UrhoX interactive tool.
- Yellow background fill marks calculation cells, intermediate formulas, lookup helpers, and reasoning steps.
- Green background fill marks output cells shown to users in the generated UrhoX interactive tool.

Rules:

- Every production workbook must include at least one red input zone and one green output zone.
- Yellow calculation zones are recommended whenever formulas or intermediate values exist.
- Zone detection must read cell fill style from the workbook XML or spreadsheet API, not column position.
- Header cells should use the same background fill as the rows they describe.
- If a cell has no recognized red, yellow, or green fill, it is ignored for zone parsing unless referenced by a formula.
- If a required field is split across multiple colors, stop and report a broken contract.
- If a workbook uses theme or tinted colors that cannot be resolved to red, yellow, or green, report an ambiguous color mapping in `validation-report.md`.

## Input Zone: Red Fill

Red-filled cells define values that users can edit in the generated UrhoX interactive tool.

Recommended header names inside a red zone:

```text
key | label | value
```

Rules:

- `key` is the stable input key.
- `label` is the user-visible label.
- `value` is the default value and runtime input cell.
- Formulas should reference the input `value` cells, not a fixed column.
- Do not put formula-only intermediate logic in red input zones.
- Use Excel data validation on the `value` cell for select-like inputs when possible.
- Put units in the label when no separate unit metadata exists, for example `攻击力(点)`.

Example:

```text
red fill
key      | label      | value
atk      | 攻击力(点) | 100
mode     | 模式       | 普通
is_crit  | 是否暴击   | FALSE
```

## Input Type and Control Inference

When no explicit `UI` sheet exists, infer input controls from the red-zone `value` cell.

Inference priority:

1. Excel data validation on the value cell.
2. Explicit hints in the `UI` sheet.
3. Default value shape.
4. Number format.
5. Label text and unit hints.

Use these rules:

```text
data validation list      -> select
TRUE/FALSE                -> boolean
numeric integer           -> integer
numeric decimal           -> number
percent format or % label -> percent
date format               -> text unless date handling is explicitly supported
otherwise                 -> text
```

For UrhoX output, map inferred types like this:

```text
number   -> TextField with numeric parsing
integer  -> TextField with integer parsing
percent  -> TextField with percent parsing and visible % unit
select   -> Select-like control when available, otherwise TextField plus allowed-value validation
boolean  -> Toggle or checkbox when available, otherwise TextField accepting TRUE/FALSE
text     -> TextField
```

Validation rules:

- Reject empty required values unless the workbook explicitly allows blanks.
- Show the input label and unit near the control.
- Preserve the raw input string until parsing succeeds.
- Do not coerce invalid input to zero silently.
- If a type cannot be inferred confidently, use `text` and add a warning to `validation-report.md`.

## Calculation Zone: Yellow Fill

Yellow-filled cells contain formulas, intermediate values, lookup helpers, and reasoning steps.

Recommended header names inside a yellow zone:

```text
key | label | value_or_formula | note
```

Rules:

- Calculation cells are hidden from the final user-facing UrhoX UI by default.
- Formulas in yellow zones may reference red input value cells.
- Green output cells may reference formulas or values in yellow calculation zones.
- Keep important intermediate formulas in yellow zones instead of burying them inside output cells.
- Avoid external workbook references, macros, and VBA.

Example:

```text
yellow fill
key             | label    | value_or_formula      | note
base_damage     | 基础伤害 | =<atk value cell>      |
mode_multiplier | 模式倍率 | =IF(<mode cell>="克制",1.5,1) |
final_damage    | 最终伤害 | =<base>*<multiplier>   |
```

## Output Zone: Green Fill

Green-filled cells define results shown to users in the generated UrhoX interactive tool.

Recommended header names inside a green zone:

```text
key | label | value_or_formula | unit | format | precision | tolerance | description
```

Rules:

- `key` is the stable output key.
- `label` is the user-visible label.
- `value_or_formula` is the output value cell. It may contain a formula or reference a yellow calculation-zone cell.
- `unit` stores the output unit when applicable.
- `format` should be one of `integer`, `number`, `percent`, `currency`, `text`.
- `precision` controls display precision.
- `tolerance` controls validation tolerance.
- Only rows with a non-empty output key in a green zone are exposed as outputs.

Example:

```text
green fill
key     | label    | value_or_formula | unit | format  | precision | tolerance
damage  | 预估伤害 | =<final_damage>   | 点   | integer | 0         | 0
rate    | 收益率   | =<rate_formula>   | %    | percent | 2         | 0.0001
```

## Meta

`Meta` is optional but recommended for production tools.

Recommended columns:

```text
key | value
```

Recommended keys:

```text
title
slug
description
author
contract_version
locale
default_precision
```

## Lookups

Use `Lookups` for coefficient tables, score bands, level curves, enum maps, and other data tables referenced by formulas.

Rules:

- Prefer rectangular tables.
- Avoid merged cells in machine-read ranges.
- Keep lookup keys stable.

## TestCases

Use one row per validation scenario.

Recommended shape:

```text
case_id | input.<input_key> | output.<output_key> | note
```

Rules:

- Include a default case.
- Include at least one edge case for production tools.
- If `TestCases` is missing, validate only default workbook values and mark coverage as weak.

## UI

Use `UI` only for display hints. The calculator must still work without it.

Suggested columns:

```text
target_type | target_key | property | value
```
