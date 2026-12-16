"""This test was AI generated. Claude Opus 5.6"""

import unittest

from src.exceptions import (
    InvalidMeasurementError,
    MeasurementError,
    MissingSignalError,
    NoGpsDataError,
    UnsupportedFormatError,
)


class TestExceptions(unittest.TestCase):
    """Every error carries the data that explains the problem."""

    def test_all_errors_derive_from_measurement_error(self) -> None:
        for error in (UnsupportedFormatError, MissingSignalError, InvalidMeasurementError, NoGpsDataError):
            with self.subTest(error=error.__name__):
                self.assertTrue(issubclass(error, MeasurementError))

    def test_unsupported_format_carries_its_data(self) -> None:
        error = UnsupportedFormatError(".xlsx", [".csv", ".mat"])
        self.assertEqual(error.file_format, ".xlsx")
        self.assertEqual(error.supported_formats, [".csv", ".mat"])
        self.assertEqual(str(error), "No reader for '.xlsx' files, supported are: .csv, .mat")

    def test_missing_signal_carries_the_signal_name(self) -> None:
        error = MissingSignalError("v_x")
        self.assertEqual(error.signal, "v_x")
        self.assertEqual(str(error), "The signal 'v_x' is missing in the file")


if __name__ == "__main__":
    unittest.main()
