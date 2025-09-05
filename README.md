## Random Draw Picker

Command-line tool to pick random winner(s) from a CSV, weighted by a multiplier column.

### CSV format

Your CSV must have a header and at least two columns:
- **id column**: identifies the participant (e.g., `name`, `email`, `id`)
- **multiplier column**: non-negative numeric value that determines the weight

Defaults assume columns named `name` and `multiplier`, but you can change these via flags.

Example (`examples/customers.csv`):

```csv
name,multiplier
Alice,1
Bob,3
Carol,2
```

### Run (interactive only)

No dependencies beyond Python 3.8+.

```bash
python3 draw.py
```

You'll be prompted for CSV path, id column, multiplier column, and winner count. If winner count > 1, you'll also be asked whether to draw with replacement. A random seed is always used; there's no seed prompt.

This tool is interactive-only; flags are not supported.

### Example session

```text
Path to CSV file [examples/customers.csv]:
ID column name [name]:
Multiplier column name [multiplier]:
Number of winners [1]:
Draw with replacement? (y/N) [n]:
```

### Notes

- Rows with missing/blank id or zero multiplier are ignored.
- Negative multipliers are not allowed.
- If `--count` is larger than the number of eligible participants without replacement, the command will error.


