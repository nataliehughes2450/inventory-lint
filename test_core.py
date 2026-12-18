import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from inventory_lint import lint_inventory, main


class InventoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'inventory.csv'

    def write(self, text):
        self.path.write_text(text, encoding='utf-8')
        return self.path

    def test_valid_inventory_with_quoted_name(self):
        self.write('sku,name,quantity,price\nA1,"Cup, blue",3,12.50\nB2,Plate,0,0\n')
        self.assertEqual(lint_inventory(self.path), [])

    def test_duplicate_sku_after_trimming(self):
        self.write('sku,name,quantity,price\nA1,Cup,1,2\n A1 ,Plate,1,3\n')
        self.assertEqual(lint_inventory(self.path), ['line 3: duplicate sku: A1'])

    def test_reports_all_invalid_fields(self):
        self.write('sku,name,quantity,price\n,,1.5,NaN\n')
        self.assertEqual(lint_inventory(self.path), [
            'line 2: sku is required',
            'line 2: name is required',
            'line 2: quantity must be a nonnegative integer',
            'line 2: price must be a finite nonnegative number',
        ])

    def test_rejects_negative_and_infinite_values(self):
        self.write('sku,name,quantity,price\nA,Cup,-1,-2\nB,Plate,0,Infinity\n')
        self.assertEqual(lint_inventory(self.path), [
            'line 2: quantity must be a nonnegative integer',
            'line 2: price must be a finite nonnegative number',
            'line 3: price must be a finite nonnegative number',
        ])

    def test_missing_and_duplicate_headers(self):
        self.write('sku,name\nA,Cup\n')
        self.assertEqual(lint_inventory(self.path), ['missing columns: quantity, price'])
        self.write('sku,name,quantity,price,sku\n')
        self.assertEqual(lint_inventory(self.path), ['duplicate column names'])

    def test_wrong_column_counts(self):
        self.write('sku,name,quantity,price\nA,Cup,1\nB,Plate,2,3,extra\n')
        self.assertEqual(lint_inventory(self.path), [
            'line 2: column count does not match header',
            'line 3: column count does not match header',
        ])

    def test_malformed_csv(self):
        self.write('sku,name,quantity,price\nA,"unfinished\n')
        issues = lint_inventory(self.path)
        self.assertEqual(len(issues), 1)
        self.assertTrue(issues[0].startswith('cannot read inventory: '))

    def test_cli_output_and_status(self):
        self.write('sku,name,quantity,price\nA,Cup,1,2\n')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main([str(self.path)])
        self.assertEqual(status, 0)
        self.assertEqual(output.getvalue(), 'Inventory OK\n')

        self.write('sku\n')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main([str(self.path)])
        self.assertEqual(status, 1)
        self.assertEqual(output.getvalue(), 'missing columns: name, quantity, price\n')


if __name__ == '__main__':
    unittest.main()
