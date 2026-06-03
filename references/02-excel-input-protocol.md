# 02 Excel Input Protocol

## Workbook Shape

Each workbook represents one calculator.

The required primary sheet is:

```text
Calculator
```

The `Calculator` sheet must be split into three fixed column zones:

```text
A:C   Input zone
D:G   Calculation zone
H:Z   Output zone
```

Optional sheets:

```text
Meta
Lookups
TestCases
UI
```

Do not use color, merged cells, or visual position as the only machine-readable meaning. Maker should rely on the fixed column zones, row headers, keys, formulas, and cell references.

## Input Zone: A:C

Columns `A:C` define values that users can edit in the generated UrhoX interactive tool.

Recommended header row:

```text
A: key | B: label | C: value
```

Rules:

- Column `A` is the stable input key.
- Column `B` is the user-visible label.
- Column `C` is the default value and runtime input cell.
- Formulas should reference the input value cells in column `C`.
- Do not put formula-only intermediate logic in `A:C`.
- Use Excel data validation on column `C` for select-like inputs when possible.
- Put units in the label when no separate unit metadata exists, for example `攻击力(点)`.

Example:

```text
A        | B          | C
atk      | 攻击力(点) | 100
mode     | 模式       | 普通
is_crit  | 是否暴击   | FALSE
```

## Input Type and Control Inference

When no explicit `UI` sheet exists, infer input controls from column `C`.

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

## Calculation Zone: D:G

Columns `D:G` contain formulas, intermediate values, lookup helpers, and reasoning steps.

Recommended header row:

```text
D: key | E: label | F: value_or_formula | G: note
```

Rules:

- Calculation cells are hidden from the final user-facing UrhoX UI by default.
- Formulas in `D:G` may reference input values in column `C`.
- Output cells in `H:Z` may reference formulas or values in `D:G`.
- Keep important intermediate formulas in this zone instead of burying them inside output cells.
- Avoid external workbook references, macros, and VBA.

Example:

```text
D              | E        | F                         | G
base_damage    | 基础伤害 | =C3                       |
mode_multiplier| 模式倍率 | =IF(C4="克制",1.5,1)      |
final_damage   | 最终伤害 | =F3*F4                    |
```

## Output Zone: H:Z

Columns `H:Z` define results shown to users in the generated UrhoX interactive tool.

Recommended header row:

```text
H: key | I: label | J: value_or_formula | K: unit | L: format | M: precision | N: tolerance | O: description
```

Columns `P:Z` are reserved for future display metadata.

Rules:

- Column `H` is the stable output key.
- Column `I` is the user-visible label.
- Column `J` is the output value cell. It may contain a formula or reference a calculation-zone cell.
- Column `K` stores the output unit when applicable.
- Column `L` should be one of `integer`, `number`, `percent`, `currency`, `text`.
- Column `M` controls display precision.
- Column `N` controls validation tolerance.
- Only rows with a non-empty output key in column `H` are exposed as outputs.

Example:

```text
H       | I        | J   | K | L       | M | N
damage  | 预估伤害 | =F5 | 点 | integer | 0 | 0
rate    | 收益率   | =J3/100-1 | % | percent | 2 | 0.0001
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
