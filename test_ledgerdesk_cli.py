import tempfile
import unittest
from pathlib import Path

import ledgerdesk_cli


class TestLedgerDeskCLI(unittest.TestCase):
    def test_summarize_cp949(self) -> None:
        csv_data = "Date,Description,Amount\n2026-12-01,Starbucks Coffee,12.50\n2026-12-02,Adobe Cloud,50.00\n"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "test.csv"
            p.write_bytes(csv_data.encode("cp949"))
            totals = ledgerdesk_cli.summarize_csv(ledgerdesk_cli.decode_csv(p))
            self.assertAlmostEqual(totals["Meals"], 12.50)
            self.assertAlmostEqual(totals["Software"], 50.00)


if __name__ == "__main__":
    unittest.main()
