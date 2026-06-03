# 06 Maker Git Invocation

## Invocation Flow

Maker should use this flow:

1. Receive a user request and an Excel workbook.
2. Resolve the configured skill repository URL, branch, and optional commit pin.
3. Pull or refresh the repository into an isolated runtime directory.
4. Read `manifest.json`.
5. Read `SKILL.md`.
6. Load the reference file for each workflow step as needed.
7. Convert the workbook.
8. Return generated artifacts and a validation report.

## Pull Policy

Use `refresh_on_invocation` by default:

- If no local cache exists, clone the repository.
- If a cache exists, fetch the configured branch and refresh the runtime copy.
- Record the resolved commit SHA in the conversion report.
- Prefer a pinned commit for published production tools.
- Use branch latest only for development or preview runs.

## Runtime Isolation

Do not write generated calculator artifacts back into the skill repository during normal invocation.

Do not read the user's source Excel workbook from the skill repository. The workbook must come from the current user request, upload, or job input path.

Use a separate job workspace:

```text
job-workspace/
  input/
    calculator.xlsx
  skill/
    taptapmaker-excel-calculator/
  output/
    calculator-model.json
    urhox-tool/
    validation-report.md
```

## Request Shape

Suggested request:

```json
{
  "skill_repo_url": "https://github.com/org/taptapmaker-excel-calculator.git",
  "skill_ref": "main",
  "skill_commit": null,
  "workbook_file": "input/calculator.xlsx",
  "output_mode": "urhox_tool",
  "strictness": "production",
  "formula_strategy": "auto",
  "theme": "maker_default",
  "locale": "zh-CN"
}
```

Field notes:

- `skill_repo_url`: Git repository URL for this skill package.
- `skill_ref`: branch or tag to fetch when `skill_commit` is empty.
- `skill_commit`: optional exact commit SHA for reproducible production generation.
- `workbook_file`: path or uploaded file handle for the source workbook.
- `output_mode`: `urhox_tool`; `single_html_preview` is allowed only for preview or debugging.
- `strictness`: `preview` allows warnings; `production` blocks on color-zone contract, formula, and validation failures.
- `formula_strategy`: `auto`, `engine`, or `manual_small_only`.
- `theme`: Maker theme token or style preset.
- `locale`: display locale; workbook `Meta.locale` wins when present.

## Skill Repo vs User Workbook

The GitHub repository provides:

```text
SKILL.md
manifest.json
references/
assets/excel-template/
scripts/
```

The user request provides:

```text
input/calculator.xlsx
```

Templates in `assets/excel-template/` are only blank structure examples. They are not the user's calculator. For this experiment, the source workbook must use red fill for input cells, yellow fill for calculation cells, and green fill for output cells.

## Response Shape

Suggested response:

```json
{
  "status": "ready",
  "resolved_skill_commit": "abc123",
  "contract_version": "0.1.0",
  "artifacts": {
    "model": "output/calculator-model.json",
    "urhox_tool": "output/urhox-tool/",
    "report": "output/validation-report.md"
  },
  "summary": {
    "inputs": 3,
    "outputs": 2,
    "formulas": 12,
    "test_cases": 2,
    "passed": 2,
    "failed": 0
  },
  "warnings": [],
  "blockers": []
}
```

Status values:

```text
ready
ready_with_warnings
blocked
invalid_workbook
skill_fetch_failed
validation_failed
```
