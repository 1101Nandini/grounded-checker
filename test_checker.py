import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from checker import check


ROOT = Path(__file__).resolve().parent


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        cases = json.loads((ROOT / "examples.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["name"]):
                results = check(case["reference"], case["answer"])
                self.assertEqual([row["verdict"] for row in results], case["expected"])
                for row in results:
                    if row["verdict"] == "supported":
                        self.assertIn(row["evidence"]["text"], case["reference"])
                    else:
                        self.assertIsNone(row["evidence"])

    def test_cli_keeps_negation_amounts_and_conditions(self):
        with TemporaryDirectory() as folder:
            reference = Path(folder) / "reference.txt"
            answer = Path(folder) / "answer.txt"
            reference.write_text(
                "Guest passes are not refundable.\n"
                "A day pass costs $2.50.\n"
                "Staff can waive the fee if the venue closes early.",
                encoding="utf-8",
            )
            answer.write_text(
                "1. Guest passes are refundable.\n"
                "2. A day pass costs $2.50.\n"
                "3. A day pass costs $5.00.\n"
                "4. Staff can waive the fee.",
                encoding="utf-8-sig",
            )
            process = subprocess.run(
                [sys.executable, str(ROOT / "checker.py"), str(reference), str(answer)],
                check=True,
                capture_output=True,
                text=True,
            )
        rows = json.loads(process.stdout)
        self.assertEqual(
            [row["verdict"] for row in rows],
            ["unsupported", "supported", "unsupported", "unsupported"],
        )
        self.assertEqual(rows[1]["evidence"], {"line": 2, "text": "A day pass costs $2.50."})


if __name__ == "__main__":
    unittest.main()
