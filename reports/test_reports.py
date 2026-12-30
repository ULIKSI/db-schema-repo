"""Check the MariaDB demo against the published fictional workbook."""

import argparse
import subprocess
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
DATABASE = None


def run_sql(script):
    result = subprocess.run(
        ["mariadb", "--batch", "--skip-column-names", "--abort-source-on-error",
         "--database=" + DATABASE],
        cwd=ROOT, input=script, text=True, stdout=subprocess.PIPE, check=True,
    )
    return [tuple(line.split("\t")) for line in result.stdout.splitlines()]


def as_text(rows):
    return [tuple(map(str, row)) for row in rows]


def timing(year, durations):
    mean = Decimal(sum(durations)) / len(durations)
    rounded = mean.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return year, len(durations), rounded, min(durations), max(durations)


class DiplomaReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DATABASE:
            raise unittest.SkipTest("Run this file with a local demo database name")
        cls.maxDiff = None
        book = load_workbook(
            ROOT / "Diploma_Verification.xlsx", read_only=True, data_only=True
        )
        rows = list(book["LISTA"].iter_rows(min_row=8, values_only=True))
        dashboard = list(book["GRAFIKA"].values)
        book.close()

        cls.cases = [(r[1], r[4], r[7], r[11], r[12], r[13]) for r in rows]
        cls.annual = [r[1:5] for r in dashboard[31:37]]
        cls.grades = [(r[6], r[7], r[9]) for r in dashboard[31:36]]
        cls.collection = [r[12] for r in dashboard[31:34]]

        # Read back the temporary table before this one client session closes.
        results = run_sql("""SOURCE reports/demo.sql;
            SELECT Nr_Serik, DATE(Data_Aplikimit), DATE(Data_vendimit),
                   Grada, Statusi, Terheqja FROM aplikantet ORDER BY Nr_Serik;
        """)
        cls.output, cls.loaded = results[:-len(rows)], results[-len(rows):]

    def test_all_six_fields_for_every_case(self):
        self.assertEqual(len(self.cases), 144)
        expected = []
        for name, applied, decision, grade, status, collected in self.cases:
            number = int(name.removeprefix("DEMO-"))
            expected.append((
                number, applied.date(), decision.date() if decision else "NULL",
                "SEC" if grade == "Secondary" else grade,
                {"Verified": "V", "Declined": "D", "Pending": "P"}[status],
                {"Yes": "Y", "No": "N", None: "NULL"}[collected],
            ))
        self.assertEqual(self.loaded, as_text(sorted(expected)))

    def test_every_report_row(self):
        expected = [(y, a, d, v, d - v) for y, a, d, v in self.annual]
        pending, durations = {}, {}
        for _, applied, decided, _, status, _ in self.cases:
            if status == "Pending":
                pending.setdefault(applied.year, []).append(applied.date())
            else:
                days = (decided.date() - applied.date()).days
                durations.setdefault(decided.year, []).append(days)

        for year, dates in sorted(pending.items()):
            expected.append((year, len(dates), min(dates)))
        for year, days in sorted(durations.items()):
            expected.append(timing(year, days))
        expected.append(timing("All", [x for group in durations.values() for x in group]))

        verified = sum(self.collection)
        expected.append((verified, *self.collection, f"{100 * self.collection[0] / verified:.2f}"))
        for grade, total, verified_count in sorted(self.grades, key=lambda r: (-r[1], r[0])):
            statuses = [r[4] for r in self.cases if r[3] == grade]
            expected.append((
                grade, total, verified_count, statuses.count("Declined"), statuses.count("Pending")
            ))
        self.assertEqual(self.output, as_text(expected))

    def test_year_boundary_and_no_verified_cases(self):
        # Isolate DEMO-0013. The year with only a decision must still have a row.
        result = run_sql("""
            CREATE TEMPORARY TABLE aplikantet AS
            SELECT DATE '2021-12-09' AS Data_Aplikimit, DATE '2022-02-17' AS Data_vendimit,
                   'Spec.' AS Grada, 'D' AS Statusi, CAST(NULL AS CHAR(2)) AS Terheqja;
SOURCE reports/queries.sql;
        """)
        self.assertEqual(result, as_text([
            (2021, 1, 0, 0, 0), (2022, 0, 1, 0, 1),
            (2022, 1, "70.00", 70, 70), ("All", 1, "70.00", 70, 70),
            (0, 0, 0, 0, "NULL"), ("Spec.", 1, 0, 1, 0),
        ]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", help="Name of an empty local MariaDB demo database")
    DATABASE = parser.parse_args().database
    unittest.main(argv=["test_reports.py"], verbosity=2)
