# 01 Scenario Definition

## Purpose

Define when this skill should run and what success means.

## Target Scenario

Use this skill for:

```text
user-provided color-zoned Excel calculator -> UrhoX interactive web tool
```

The source workbook is not a free-form spreadsheet. It is a calculator authored in Excel, with red-filled input cells, yellow-filled calculation cells, green-filled output cells, explicit formula logic, user-visible outputs, and optional validation cases.

The workbook is provided by the user at invocation time. The GitHub repository is only the skill package: instructions, templates, and helper scripts. Do not expect the user's actual calculator workbook to live in GitHub.

## User Intent

Typical requests:

- make a calculator;
- build a calculator;
- 做个计算器;
- 搓一个计算器;
- convert this Excel calculator into an UrhoX interactive tool;
- convert this Excel calculator into a web tool;
- turn this Excel into a calculator page;
- make this spreadsheet calculator usable in TapTapMaker;
- generate a single HTML calculator from this workbook;
- validate that the generated UrhoX interactive tool matches Excel.

Trigger this skill whenever the user's goal is to create a calculator-like tool and the source of truth is, or can be shaped as, a color-zoned Excel workbook.

## In Scope

- Color-zoned `.xlsx` calculator workbooks.
- Runtime workbook upload or file input supplied by the user.
- Red background fill marks the input zone.
- Yellow background fill marks the formula and intermediate calculation zone.
- Green background fill marks the output zone.
- Optional lookup tables in `Lookups`.
- Optional test cases in `TestCases`.
- UrhoX interactive tool output as `urhox-tool/`.

## Out of Scope

- Arbitrary spreadsheets without a calculator color-zone contract.
- Workbooks that depend on VBA, macros, or external files.
- Full Excel editor recreation.
- Chart-only dashboards.
- Multi-workbook financial models unless manually scoped.

## Success Criteria

A run is successful only when:

- the user-provided workbook is available to the conversion job;
- the workbook follows the color-zone input protocol;
- a calculator model is produced;
- an UrhoX interactive tool is generated;
- formulas are preserved or safely translated;
- validation passes within tolerance;
- the report records the skill version and Git commit.

## Default Product Positioning

Treat this skill as a production converter, not a fuzzy reverse-engineering assistant. If the workbook is unclear, ask for the color-zone format rather than guessing hidden meaning from layout, column position, or unlabeled cells.
