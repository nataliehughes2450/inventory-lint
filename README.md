# inventory-lint

Check an inventory CSV without installing dependencies. Requires Python 3.9+.

```sh
python inventory_lint.py inventory.csv
python -m unittest -v
```

Example input:

```csv
sku,name,quantity,price
CUP-01,Blue cup,12,4.50
PLATE-02,Dinner plate,0,8.00
```

Prints `Inventory OK` and exits with `0` when valid. Otherwise prints diagnostics and exits with `1`. Invalid CLI arguments exit with `2`. The tool never modifies the input.

## Checks

- Required, unique headers: `sku`, `name`, `quantity`, `price`, in any order. Extra columns are allowed.
- Nonempty SKU and name; unique, case-sensitive SKUs after trimming whitespace.
- Nonnegative integer quantity and finite, nonnegative decimal price.
- Consistent column counts, valid CSV quoting, and readable UTF-8 input. A UTF-8 BOM is accepted.

Blank lines are ignored. A header-only inventory is valid. Diagnostic line numbers refer to physical CSV lines; multiline records report their ending line.

## Python usage

```python
from inventory_lint import lint_inventory

issues = lint_inventory('inventory.csv')
```

Returns a list of diagnostic strings, empty on success. Read failures become diagnostics too.

Maintained by Elang Halim, Depok.
