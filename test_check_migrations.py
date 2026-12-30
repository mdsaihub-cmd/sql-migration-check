from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("check_migrations.py")


class CheckMigrationsTests(unittest.TestCase):
    def run_checker(self, *filenames, directory_exists=True):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory) / "migrations"
            if directory_exists:
                directory.mkdir()
            for filename in filenames:
                (directory / filename).touch()
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(directory)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_accepts_numbered_files_with_gaps(self):
        result = self.run_checker("0001_create.sql", "0003_update.sql", "README.md")
        self.assertEqual(result.returncode, 0)
        self.assertIn("2 SQL migration file(s)", result.stdout)

    def test_accepts_timestamp_prefixes(self):
        result = self.run_checker("20260101090000_create.sql", "20260102100000_update.sql")
        self.assertEqual(result.returncode, 0)

    def test_rejects_duplicate_prefixes_and_mismatched_widths(self):
        result = self.run_checker("0001_create.sql", "0001_update.sql", "01_archive.sql")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Duplicate migration version 1", result.stderr)
        self.assertIn("equal width", result.stderr)

    def test_rejects_malformed_filename(self):
        result = self.run_checker("initial.sql")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid migration filename", result.stderr)

    def test_rejects_directory_without_sql_files(self):
        result = self.run_checker("README.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("No SQL migrations found", result.stderr)

    def test_reports_missing_directory(self):
        result = self.run_checker(directory_exists=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Cannot read migration directory", result.stderr)


if __name__ == "__main__":
    unittest.main()
