"""Lint inventory CSV files using only the standard library."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = ('sku', 'name', 'quantity', 'price')


def lint_inventory(path):
    """Return readable diagnostics; an empty list means the file is valid."""
    issues = []
    seen = set()
    try:
        with Path(path).open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream, strict=True)
            headers = reader.fieldnames or []
            missing = [field for field in REQUIRED if field not in headers]
            if missing:
                return ['missing columns: ' + ', '.join(missing)]
            if len(headers) != len(set(headers)):
                return ['duplicate column names']

            for row in reader:
                prefix = f'line {reader.line_num}: '
                if None in row or any(value is None for value in row.values()):
                    issues.append(prefix + 'column count does not match header')
                    continue
                values = {key: value.strip() for key, value in row.items()}
                sku = values['sku']
                if not sku:
                    issues.append(prefix + 'sku is required')
                elif sku in seen:
                    issues.append(prefix + f'duplicate sku: {sku}')
                else:
                    seen.add(sku)
                if not values['name']:
                    issues.append(prefix + 'name is required')
                try:
                    if int(values['quantity']) < 0:
                        raise ValueError
                except ValueError:
                    issues.append(prefix + 'quantity must be a nonnegative integer')
                try:
                    price = Decimal(values['price'])
                    if not price.is_finite() or price < 0:
                        raise InvalidOperation
                except InvalidOperation:
                    issues.append(prefix + 'price must be a finite nonnegative number')
    except (OSError, UnicodeError, csv.Error) as error:
        issues.append(f'cannot read inventory: {error}')
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='inventory CSV to check')
    args = parser.parse_args(argv)
    issues = lint_inventory(args.file)
    if issues:
        for issue in issues:
            print(issue)
        return 1
    print('Inventory OK')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
