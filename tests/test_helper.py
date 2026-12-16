"""This test was AI generated. Claude Opus 5.6"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.app_config import FOOTER_HTML, FOOTER_TEXT
from src.config import DATA_DIRECTORY, ROOT_DIRECTORY
from src.helper import get_files_in_directory


class TestHelper(unittest.TestCase):
    """File list, data directory and footer."""

    def test_files_of_one_format_sorted_by_name(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            for name in ("b.csv", "a.csv", "c.mat"):
                (Path(folder) / name).touch()
            with patch("src.helper.DATA_DIRECTORY", Path(folder)):
                files = get_files_in_directory(".csv")
        self.assertEqual([file.name for file in files], ["a.csv", "b.csv"])

    def test_data_directory_is_below_the_root(self) -> None:
        self.assertEqual(DATA_DIRECTORY, ROOT_DIRECTORY / "data")

    def test_footer_shows_the_text(self) -> None:
        self.assertIn(FOOTER_TEXT, FOOTER_HTML)


if __name__ == "__main__":
    unittest.main()
