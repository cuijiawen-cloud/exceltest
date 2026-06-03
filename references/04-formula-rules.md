# 04 Formula Rules

## Default Strategy

Preserve Excel-like formulas and evaluate them with a spreadsheet formula engine whenever possible.

Do not manually rewrite complex spreadsheet logic into UrhoX Lua just because the formula text is visible. Manual rewrites are easy to get wrong around blanks, rounding, percentages, dates, lookup behavior, and error values.

## Usually Supported

Good candidates:

- arithmetic formulas;
- `IF`, `IFS`, `AND`, `OR`;
- `ROUND`, `ROUNDUP`, `ROUNDDOWN`, `INT`;
- `MIN`, `MAX`, `SUM`, `AVERAGE`;
- simple lookup formulas when the chosen engine supports them;
- percent and date formulas when validated.

## Simple Excel To Lua Mapping

Use this table only for formula sets that qualify for manual translation.

```text
Excel pattern                     UrhoX Lua shape
=A1+B1                            a1 + b1
=A1-B1                            a1 - b1
=A1*B1                            a1 * b1
=A1/B1                            safeDivide(a1, b1)
=SUM(A1:A3)                       sum({a1, a2, a3})
=AVERAGE(A1:A3)                   average({a1, a2, a3})
=MIN(A1:A3)                       math.min(a1, a2, a3)
=MAX(A1:A3)                       math.max(a1, a2, a3)
=ROUND(A1, 2)                     round(a1, 2)
=INT(A1)                          math.floor(a1)
=IF(A1>0, B1, C1)                 if a1 > 0 then b1 else c1 end
=AND(A1>0, B1>0)                  (a1 > 0) and (b1 > 0)
=OR(A1>0, B1>0)                   (a1 > 0) or (b1 > 0)
```

The generated Lua should include helpers when needed:

```lua
local function safeDivide(a, b)
  if b == 0 then return nil, "DIV/0" end
  return a / b
end

local function round(value, digits)
  local factor = 10 ^ (digits or 0)
  return math.floor(value * factor + 0.5) / factor
end

local function average(values)
  if #values == 0 then return nil, "EMPTY" end
  local total = 0
  for _, value in ipairs(values) do total = total + value end
  return total / #values
end
```

## Excel Semantics To Preserve

- Division by zero must produce an error state, not `0`.
- Blank numeric inputs should be treated as invalid unless the workbook explicitly allows blanks.
- Percent inputs must preserve the workbook convention: `20%` should become `0.2` for calculation when Excel would do so.
- Rounding must happen at the same formula step as Excel, not only at final display.
- Boolean values should map `TRUE/FALSE` to Lua `true/false`.
- Formula errors must appear in `validation-report.md`.

## Blockers

Treat these as blockers unless the user explicitly approves a manual rewrite:

- VBA or macros;
- external workbook links;
- unsupported add-ins;
- iterative calculation or circular references;
- volatile formulas whose behavior cannot be reproduced safely;
- formulas that depend on hidden runtime state;
- formulas that fail validation cases.

## Formula Logic Extraction

After formulas are extracted, produce a concise logic summary for simple patterns. This helps the generated UrhoX code stay readable.

Example:

```text
E row: multiplication
F row: division
G row: addition
final result: average of E/F/G results
```

The summary must never replace the raw formulas in `calculator-model.json`.

## Manual UrhoX Lua Translation Rule

Manual translation to UrhoX Lua is allowed only when all conditions are true:

- there are fewer than 20 formula cells;
- formulas use simple arithmetic and basic conditionals;
- formulas only use functions listed in this document or functions explicitly implemented by the generated Lua helpers;
- every translated formula is listed in the report;
- generated outputs pass all validation cases;
- the report states that manual formula translation was used.

Example translation shape:

```lua
local eResult = eVal * 2
local fResult = fVal / 3
local gResult = gVal + 2
local finalResult = (eResult + fResult + gResult) / 3
```

For larger or fragile formula sets, preserve formulas and use a formula engine instead of translating by hand.

## Error Handling

Do not silently coerce formula errors to zero or empty strings.

The validation report should distinguish:

- unsupported formula;
- formula parse error;
- runtime calculation error;
- expected-value mismatch;
- unit or precision mismatch.
