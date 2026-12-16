"""This test was AI generated. Claude Opus 5.6"""

import tempfile
import unittest
from pathlib import Path

from src.exceptions import MissingSignalError, UnsupportedFormatError
from src.readers import CsvDataReader, DataReader, MatDataReader, load_measurement
from tests.signals import RAW_SIGNALS, raw_signals, write_csv, write_mat


class TestRegistry(unittest.TestCase):
    """Every reader registers itself for its file format."""

    def test_supported_formats(self) -> None:
        formats = DataReader.supported_formats()
        self.assertIn(".csv", formats)
        self.assertIn(".mat", formats)
        self.assertEqual(formats, sorted(formats))

    def test_for_file_chooses_the_reader_by_suffix(self) -> None:
        self.assertIsInstance(DataReader.for_file("drive.csv"), CsvDataReader)
        self.assertIsInstance(DataReader.for_file(Path("data/drive.mat")), MatDataReader)
        self.assertIsInstance(DataReader.for_file("DRIVE.CSV"), CsvDataReader)  # suffix is not case sensitive

    def test_unknown_suffix_raises_unsupported_format(self) -> None:
        with self.assertRaises(UnsupportedFormatError) as context:
            DataReader.for_file("drive.xlsx")
        self.assertEqual(context.exception.file_format, ".xlsx")

    def test_reader_without_file_format_is_rejected(self) -> None:
        with self.assertRaises(TypeError):

            class NoFormatReader(DataReader):  # pylint: disable=unused-variable
                """Forgot file_format."""

                def read(self, file):
                    raise NotImplementedError

    def test_second_reader_for_the_same_format_is_rejected(self) -> None:
        with self.assertRaises(TypeError):

            class SecondCsvReader(DataReader):  # pylint: disable=unused-variable
                """A second reader for .csv."""

                file_format = ".csv"

                def read(self, file):
                    raise NotImplementedError


class TestToMeasurement(unittest.TestCase):
    """Raw signal names are mapped to the Measurement fields."""

    def test_raw_names_are_mapped(self) -> None:
        data = DataReader.to_measurement(RAW_SIGNALS)
        self.assertEqual(data.speed.tolist(), RAW_SIGNALS["v_x"])
        self.assertEqual(data.curvature.tolist(), RAW_SIGNALS["curv"])

    def test_swa_sign_one_makes_the_angle_negative(self) -> None:
        data = DataReader.to_measurement(RAW_SIGNALS)
        self.assertEqual(data.steering_wheel_angle.tolist(), [0.0, 30.0, -45.0, -30.0, 15.0])

    def test_missing_signal(self) -> None:
        signals = raw_signals()
        del signals["v_x"]
        with self.assertRaises(MissingSignalError) as context:
            DataReader.to_measurement(signals)
        self.assertEqual(context.exception.signal, "v_x")


class TestFileReaders(unittest.TestCase):
    """Reading real files, written to a temporary folder."""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)

    def test_csv(self) -> None:
        data = load_measurement(write_csv(self.folder / "drive.csv"))
        self.assertEqual(data.n_samples, 5)
        self.assertEqual(data.time.tolist(), RAW_SIGNALS["time"])

    def test_mat(self) -> None:
        data = load_measurement(write_mat(self.folder / "drive.mat"))
        self.assertEqual(data.n_samples, 5)
        self.assertEqual(data.latitude.tolist(), RAW_SIGNALS["lat"])

    def test_csv_and_mat_give_the_same_measurement(self) -> None:
        from_csv = load_measurement(write_csv(self.folder / "drive.csv")).to_dataframe()
        from_mat = load_measurement(write_mat(self.folder / "drive.mat")).to_dataframe()
        self.assertTrue(from_csv.equals(from_mat))

    def test_mat_without_signal(self) -> None:
        signals = raw_signals()
        del signals["lat"]
        with self.assertRaises(MissingSignalError):
            load_measurement(write_mat(self.folder / "drive.mat", signals))

    def test_mat_signal_names_are_read_only(self) -> None:
        self.assertIsInstance(MatDataReader().signal_names, tuple)


if __name__ == "__main__":
    unittest.main()
