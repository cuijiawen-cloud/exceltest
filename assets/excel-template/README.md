# Excel Template Notes

The CSV files in this folder are content sketches only. CSV cannot store cell background colors.

For the color-zone experiment, create or edit an `.xlsx` workbook and apply these fills in the `Calculator` sheet:

```text
red fill     input cells
yellow fill  calculation cells
green fill   output cells
```

Do not rely on `A:C`, `D:G`, or `H:Z` column positions for zone detection. The converter should read the workbook cell fill style and infer the zone from red, yellow, or green background color.

Within each colored zone, keep the semantic headers stable:

```text
input:       key | label | value
calculation: key | label | value_or_formula | note
output:      key | label | value_or_formula | unit | format | precision | tolerance | description
```
